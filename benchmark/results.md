# AI review benchmark results

Two providers completed both code-only cases. Both repositories received the same case revisions, pull request titles and descriptions. Each provider reviewed the opening of each pull request. Four pairs completed, with zero repeats.

| Provider | Case 01 | Case 08 | Verified hits | Misses | Unexpected verified | Unsupported | Conditional |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Proofline | Caught the pagination defect | No findings | 1 | 0 | 0 | 0 | 0 |
| CodeRabbit | Caught the pagination defect | No actionable comments | 1 | 0 | 0 | 0 | 0 |

## How the claims were checked

**Case 01.** Both reviewers identified that the next page uses a strict timestamp comparison even though the sort order breaks ties by ID. The pinned replay returned `[2, 3]` where `[2, 1, 3]` was expected. The missing ID shared its timestamp with the last row on the first page. Each reviewer earned one hit for the same expected root cause.

**Case 08.** There was no expected defect for either reviewer to report. The pinned replay verified the `delivered`, `pending`, and `total` counts for empty, pending-only, and mixed fixtures. Each reviewer had zero misses and raised no actionable claims.

The benchmark compared two changes in one Python application. The equal scores describe this run and sample.

## Proofline on the submission

The separate Proofline review of [PR #1](https://github.com/yash-crypto-b/proofline-review-benchmark/pull/1) completed with one documentation warning on the original PR revision. It reported placeholder setup instructions and missing starter guide links. The PR now includes the actual benchmark source, runnable instructions, results, and guide links.

The local verification used the case replay. The live reviews used the code-only condition.
