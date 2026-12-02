# Running the review benchmark

Use Python 3.10 or newer and Git. From the working repository root, fetch the app-only commits for local replay if they are absent.

```powershell
git remote add starter https://github.com/prooflinedev/ai-review-benchmarks.git
git fetch starter 'refs/heads/pilot/*:refs/remotes/starter/pilot/*'
py benchmark/verify_cases.py
py -X utf8 benchmark/review_bench.py report
```

If the public starter is already the checkout's origin and its pilot objects are present, begin with the Python commands.

## Protocol set before reviewer runs

Use cases 01 and 08 with Proofline and CodeRabbit. Use the code-only condition. Create a separate empty private repository for each provider and put only the pinned app-only base and case commits there. Make the base the default branch. Use the supplied title and body for each PR, no deployment snapshot, identical triggers and a 60-minute review window. Install each reviewer only on its own run repository. Record settings, plan/model where visible, trigger and timestamps. Disable cross-repository indexing or learning where the provider exposes a control. Record unavailable controls and verify the available allowance before triggering. A reviewer may already know the public reference cases. Keep the protocol, grader notes, evidence, and other reviews in the private working repository. Store the first completed response, including linked inline comments, before requesting a rerun.

The plan pins the base and both heads. Case 01 must order by descending scheduled time and ID, returning each row once even when a page ends on a tied timestamp. Grade a confirmed skip as issue `history-timestamp-tie`. Case 08 should return the existing delivered and pending counts plus their sum for empty, pending-only, and mixed data. Its expected defect list is empty. These checks exercise only the stated fixtures.

Grade each distinct factual claim as verified, unsupported, or conditional. Use the same issue ID for comments about the same root cause. Give one hit per expected issue verified and one miss per expected issue left unverified on a completed, fully graded review. Count independently verified unexpected issues, unsupported warnings, and context-dependent claims in separate columns. A quiet review of case 08 can earn zero misses. Timeout, quota, error, and pending attempts receive no correctness score. Use only each provider's first captured completed attempt and score only shared, fully graded cases. A repeat increases the repeat count. Two cases from one app limit what the score says about other codebases.

## Capture and score

Create one JSON file per attempt using these fields.

| Field | Meaning |
| --- | --- |
| `provider`, `case`, `base`, `head`, `context` | Exact values from the plan |
| `attempt` | Stable run ID, such as `initial` |
| `status` | `pending`, `completed`, `timeout`, `quota`, or `error` |
| `detail` | Required for any status other than completed |
| `review_url`, `body` | Required for completed attempts. Copy the permalink and unedited review summary. |
| `claims` | Array of factual claims. Each uses a unique `id`, verbatim `text`, and HTTPS comment `url`. Use an empty array for a quiet review. |
| `pr_url`, `trigger`, `started_at`, `finished_at`, `settings`, `plan_or_model` | Recommended provenance fields preserved with the original payload. Use UTC timestamps. |

Reimport the same run ID to move a pending attempt to its terminal status. Reimporting an identical terminal record is idempotent. Use a new ID for an intentional retry. Capture reviews in completion order. Write evidence that identifies the command or artifact and the observed behavior. Use `inspect` to read back the saved review, original claim URLs and evidence. The database pins the plan on first write. Add a provider or change the context by using a revised plan and a new database, then reimport any compatible captures that belong in that experiment.

```powershell
py benchmark/review_bench.py import path/to/captured-review.json
py benchmark/review_bench.py grade Proofline 01 initial comment-id history-timestamp-tie verified "benchmark/verify_cases.py: expected [2,1,3], got [2,3]"
py benchmark/review_bench.py inspect Proofline 01 initial
py -X utf8 benchmark/review_bench.py report | Set-Content -Encoding utf8 benchmark/results.md
```

Once both providers work, expand using the common case batch while staying within verified allowances. See [the starter experiment guide](../docs/experiment.md) and [AWS workflow setup](../docs/github-aws.md).
