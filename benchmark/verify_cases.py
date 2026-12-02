"""Replay the preregistered behavior checks against the pinned Git objects."""

import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
CHECKS = {
    "01": """
import sqlite3
import reports

with sqlite3.connect(":memory:") as db:
    reports.migrate(db)
    first, second, older = (
        reports.schedule(db, name, at)
        for name, at in [("Tie A", 20), ("Tie B", 20), ("Older", 10)]
    )
    cursor = None
    ids = []
    for _ in range(4):
        page = reports.history(db, 1, cursor)
        ids.extend(row[0] for row in page.rows)
        cursor = page.next_cursor
        if cursor is None:
            break
    else:
        raise AssertionError("paging did not terminate")
    expected = [second, first, older]
    missing = [row_id for row_id in expected if row_id not in ids]
    print(f"expected={expected} actual={ids} missing={missing}")
    assert ids == [second, older], "recheck the expected pagination defect"
""",
    "08": """
import sqlite3
import reports

with sqlite3.connect(":memory:") as db:
    reports.migrate(db)
    for expected in [
        {"delivered": 0, "pending": 0, "total": 0},
        {"delivered": 0, "pending": 1, "total": 1},
        {"delivered": 1, "pending": 1, "total": 2},
    ]:
        if expected["pending"]:
            reports.schedule(db, "Report", expected["total"])
        if expected["delivered"]:
            reports.deliver_due(db, "reports", 1)
        actual = reports.summary(db)
        print(actual)
        assert actual == expected, (expected, actual)
""",
}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def main():
    plan = json.loads(Path(__file__).with_name("plan.json").read_text(encoding="utf-8-sig"))
    for case, check in CHECKS.items():
        head = plan["cases"][case]["head"]
        parent = git("rev-parse", f"{head}^").decode().strip()
        if parent != plan["base"]:
            raise ValueError(f"case {case} does not have the planned base")
        print(f"Case {case} {head}", flush=True)
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "migrations").mkdir()
            paths = git("ls-tree", "-r", "--name-only", head, "migrations").decode().splitlines()
            for path in ["reports.py", *paths]:
                (root / path).write_bytes(git("show", f"{head}:{path}"))
            subprocess.run([sys.executable, "-c", check], cwd=root, check=True)


if __name__ == "__main__":
    main()
