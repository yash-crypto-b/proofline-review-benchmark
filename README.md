# AI Review Benchmarks

I built a benchmark for comparing AI pull request reviewers on the same changes. It captures each reviewer's first completed response, records evidence for individual claims, and compares scores only on cases both reviewers completed.

## Live comparison

Proofline and CodeRabbit reviewed the same two changes in separate repositories with identical base and head commits, pull request titles, and descriptions. Both received code-only inputs. There were four completed case reviews and zero repeats.

| Case | Local verification | Proofline | CodeRabbit |
| --- | --- | --- | --- |
| 01 · Report history pagination | Expected IDs `[2, 1, 3]`. The actual result was `[2, 3]`. | Caught the skipped row when timestamps tied | Caught the same defect |
| 08 · Activity summary total | The empty, pending-only, and mixed fixtures matched the expected totals. | No findings | No actionable comments |

Both reviewers scored one hit and zero misses across the two shared cases. The findings and scoring criteria are summarized in the [benchmark results](benchmark/results.md).

## What I built

- [Pinned test plan](benchmark/plan.json) for the two reviewers and the two case revisions.
- [Capture and scoring CLI](benchmark/review_bench.py) for importing review responses, resuming attempts, grading individual claims, and rendering paired scores.
- [Local replay](benchmark/verify_cases.py) that reconstructs each pinned change and checks the relevant application behavior.

## Run locally

Use Git and Python 3.10 or newer. From this repository's root, fetch the app-only pilot commits and replay the cases.

```powershell
git fetch https://github.com/prooflinedev/ai-review-benchmarks.git 'refs/heads/pilot/*:refs/remotes/starter/pilot/*'
py benchmark/verify_cases.py
```

After capturing live reviews and grading their claims, generate the comparison with `py -X utf8 benchmark/review_bench.py report`. The [benchmark guide](benchmark/README.md) gives the capture format and exact import, grading, and inspection commands.

## Proofline review of this contribution

I ran Proofline on the original revision of [submission PR #1](https://github.com/yash-crypto-b/proofline-review-benchmark/pull/1). It flagged placeholder setup instructions and omitted guide links in the README. This revision replaces the placeholders with the actual commands and results and restores the guide links.

## Project guides

- [Report service](docs/report-service.md)
- [Review cases](cases/README.md)
- [Experiment protocol and evidence](docs/experiment.md)
- [AWS deployment](docs/aws.md)
- [GitHub Actions and AWS setup](docs/github-aws.md)
