"""Import saved PR reviews, grade their claims, and report paired results."""

import argparse
from contextlib import closing
from itertools import combinations
import json
from pathlib import Path
import sqlite3
from urllib.parse import urlsplit


PLAN = Path(__file__).with_name("plan.json")
TERMINAL = {"completed", "timeout", "quota", "error"}
VERDICTS = {"verified", "unsupported", "conditional"}


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def required_string(record, key):
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} must be a nonempty string")
    return value


def https_url(value):
    url = urlsplit(value)
    if url.scheme != "https" or not url.hostname:
        raise ValueError("a valid HTTPS source URL is required")
    return value


def import_review(db, plan, record):
    provider, case, attempt, status = (
        required_string(record, key) for key in ("provider", "case", "attempt", "status")
    )
    if provider not in plan["providers"] or case not in plan["cases"]:
        raise ValueError("provider and case must be in the plan")
    if status not in TERMINAL | {"pending"}:
        raise ValueError("invalid status")
    if (record.get("base"), record.get("head"), record.get("context")) != (
        plan["base"], plan["cases"][case]["head"], plan["context"]
    ):
        raise ValueError("base, head, and context must match the plan")
    if status == "completed":
        https_url(required_string(record, "review_url"))
        if not isinstance(record.get("body"), str):
            raise ValueError("save the original review body, using an empty string if absent")
    else:
        required_string(record, "detail")
    claims = record.get("claims", [])
    if not isinstance(claims, list) or (claims and status != "completed"):
        raise ValueError("claims must be a list and require a completed review")
    claim_ids = set()
    for claim in claims:
        claim_id = required_string(claim, "id")
        if claim_id in claim_ids:
            raise ValueError(f"repeated claim ID {claim_id}")
        claim_ids.add(claim_id)
        required_string(claim, "text")
        https_url(required_string(claim, "url"))

    key = (provider, case, attempt)
    payload = json.dumps(record, sort_keys=True, ensure_ascii=False)
    previous = db.execute(
        "SELECT status, payload FROM reviews WHERE provider=? AND case_id=? AND attempt=?", key
    ).fetchone()
    if previous and previous[0] in TERMINAL:
        if previous[1] != payload:
            raise ValueError("terminal attempt is immutable; use a new attempt ID for a retry")
        return
    if previous and status in TERMINAL:
        db.execute(
            "UPDATE reviews SET sequence=(SELECT max(sequence)+1 FROM reviews) "
            "WHERE provider=? AND case_id=? AND attempt=?", key
        )
    db.execute(
        "INSERT INTO reviews (provider, case_id, attempt, status, payload) VALUES (?, ?, ?, ?, ?) "
        "ON CONFLICT(provider, case_id, attempt) DO UPDATE SET status=excluded.status, "
        "payload=excluded.payload",
        (*key, status, payload),
    )


def grade(db, args):
    row = db.execute(
        "SELECT payload FROM reviews WHERE provider=? AND case_id=? AND attempt=? AND status='completed'",
        (args.provider, args.case, args.attempt),
    ).fetchone()
    if row is None or args.claim not in {claim["id"] for claim in json.loads(row[0]).get("claims", [])}:
        raise ValueError("claim must belong to a completed review")
    for key in ("issue", "evidence"):
        required_string(vars(args), key)
    related = db.execute(
        "SELECT DISTINCT verdict FROM grades WHERE provider=? AND case_id=? AND attempt=? "
        "AND issue=? AND claim<>?",
        (args.provider, args.case, args.attempt, args.issue, args.claim),
    ).fetchall()
    if related and related != [(args.verdict,)]:
        raise ValueError("claims grouped under one issue must share a verdict")
    db.execute(
        "INSERT INTO grades VALUES (?, ?, ?, ?, ?, ?, ?) "
        "ON CONFLICT(provider, case_id, attempt, claim) DO UPDATE SET "
        "issue=excluded.issue, verdict=excluded.verdict, evidence=excluded.evidence",
        (args.provider, args.case, args.attempt, args.claim, args.issue, args.verdict, args.evidence),
    )


def cell(value):
    return str(value).replace("|", "&#124;").replace("\n", " ").replace("\r", " ")


def report(db, plan):
    print("# AI review benchmark\n")
    print(f"Context: {plan['context']}. Base: `{plan['base']}`.\n")
    cases = plan["cases"]
    providers = plan["providers"]
    print("| Provider | " + " | ".join(cases) + " |")
    print("| --- |" + " --- |" * len(cases))
    scores = {}
    completed = set()
    repeats = 0
    for provider in providers:
        cells = []
        for case, spec in cases.items():
            rows = db.execute(
                "SELECT attempt, status, payload FROM reviews WHERE provider=? AND case_id=? "
                "ORDER BY sequence",
                (provider, case),
            ).fetchall()
            entries = []
            first_completed = True
            for attempt, status, payload in rows:
                review = json.loads(payload)
                if status == "completed":
                    label = f"[completed](<{review['review_url']}>)"
                    if first_completed:
                        completed.add((provider, case))
                        first_completed = False
                        grades = db.execute(
                            "SELECT issue, verdict FROM grades WHERE provider=? AND case_id=? AND attempt=?",
                            (provider, case, attempt),
                        ).fetchall()
                        if len(grades) == len(review.get("claims", [])):
                            grouped = {verdict: set() for verdict in VERDICTS}
                            for issue, verdict in grades:
                                grouped[verdict].add(issue)
                            expected = set(spec["expected"])
                            verified = grouped["verified"]
                            scores[provider, case] = (
                                len(expected & verified), len(expected - verified),
                                len(verified - expected), len(grouped["unsupported"]),
                                len(grouped["conditional"]),
                            )
                        else:
                            label += " (grading pending)"
                    else:
                        repeats += 1
                        label += " (repeat)"
                else:
                    label = f"{status} ({cell(review['detail'])})"
                entries.append(f"{cell(attempt)} {label}")
            cells.append(", ".join(entries) or "unattempted")
        print(f"| {cell(provider)} | " + " | ".join(cells) + " |")
    print(f"\n{len({p for p, _ in completed})}/{len(providers)} providers and "
          f"{len({c for _, c in completed})}/{len(cases)} cases with a completed review, "
          f"{len(completed)} completed pairs, {repeats} completed repeats.\n")
    print("## Paired scores\n")
    print("| Comparison | Shared cases | Provider | Hits | Misses | Unexpected verified | Unsupported | Conditional |")
    print("| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |")
    for left, right in combinations(providers, 2):
        shared = [case for case in cases if (left, case) in scores and (right, case) in scores]
        pair = cell(f"{left} / {right}")
        if not shared:
            print(f"| {pair} | None fully graded | — | — | — | — | — | — |")
            continue
        for provider in (left, right):
            totals = map(sum, zip(*(scores[provider, case] for case in shared)))
            print(f"| {pair} | {', '.join(shared)} | {cell(provider)} | "
                  + " | ".join(map(str, totals)) + " |")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default="benchmark.sqlite")
    parser.add_argument("--plan", default=PLAN)
    commands = parser.add_subparsers(dest="command", required=True)
    importer = commands.add_parser("import")
    importer.add_argument("review")
    grader = commands.add_parser("grade")
    for field in ("provider", "case", "attempt", "claim", "issue"):
        grader.add_argument(field)
    grader.add_argument("verdict", choices=sorted(VERDICTS))
    grader.add_argument("evidence")
    inspector = commands.add_parser("inspect")
    for field in ("provider", "case", "attempt"):
        inspector.add_argument(field)
    commands.add_parser("report")
    args = parser.parse_args()
    try:
        plan = read_json(args.plan)
        with closing(sqlite3.connect(args.db, isolation_level=None)) as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS reviews (
                    sequence INTEGER PRIMARY KEY, provider TEXT NOT NULL, case_id TEXT NOT NULL,
                    attempt TEXT NOT NULL, status TEXT NOT NULL, payload TEXT NOT NULL,
                    UNIQUE(provider, case_id, attempt)
                );
                CREATE TABLE IF NOT EXISTS grades (
                    provider TEXT NOT NULL, case_id TEXT NOT NULL, attempt TEXT NOT NULL,
                    claim TEXT NOT NULL, issue TEXT NOT NULL, verdict TEXT NOT NULL, evidence TEXT NOT NULL,
                    PRIMARY KEY(provider, case_id, attempt, claim)
                );
                CREATE TABLE IF NOT EXISTS protocol (id INTEGER PRIMARY KEY CHECK(id=1), plan TEXT NOT NULL);
            """)
            db.execute("BEGIN IMMEDIATE" if args.command in {"import", "grade"} else "BEGIN")
            with db:
                frozen = json.dumps(plan, sort_keys=True)
                saved = db.execute("SELECT plan FROM protocol WHERE id=1").fetchone()
                if saved and saved[0] != frozen:
                    raise ValueError("plan differs from the database protocol; use a new database")
                if not saved and args.command in {"import", "grade"}:
                    db.execute("INSERT INTO protocol VALUES (1, ?)", (frozen,))
                if args.command == "import":
                    import_review(db, plan, read_json(args.review))
                elif args.command == "grade":
                    grade(db, args)
                elif args.command == "inspect":
                    key = (args.provider, args.case, args.attempt)
                    row = db.execute(
                        "SELECT payload FROM reviews WHERE provider=? AND case_id=? AND attempt=?", key
                    ).fetchone()
                    if not row:
                        raise ValueError("attempt not found")
                    grades = db.execute(
                        "SELECT claim, issue, verdict, evidence FROM grades "
                        "WHERE provider=? AND case_id=? AND attempt=? ORDER BY claim", key
                    ).fetchall()
                    fields = ("claim", "issue", "verdict", "evidence")
                    print(json.dumps({"review": json.loads(row[0]), "grades": [
                        dict(zip(fields, grade_row)) for grade_row in grades
                    ]}, indent=2))
                else:
                    report(db, plan)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, sqlite3.Error) as exc:
        parser.exit(1, f"error: {exc}\n")


if __name__ == "__main__":
    main()
