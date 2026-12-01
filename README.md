# AI Review Benchmarks

This project evaluates how well AI pull request reviewers identify actionable issues in a Python report service. It compares their first reviews on the same code changes and traces each scored finding back to the original comment and the evidence used to assess it.

## What I built

<!-- Replace each bracketed field with work you completed. Remove any item you did not implement. -->

| Contribution | Where to find it |
| --- | --- |
| Benchmark runner | [Entry point and how it runs a reviewer against a case] |
| Provider integrations | [Providers you integrated and what you implemented for each] |
| Review capture and run recovery | [Where first responses and run status are stored, and how a run resumes] |
| Scoring and reporting | [Rubric, scoring code or manual process, and report location] |
| CI and AWS verification | [What you configured or ran and where the evidence is saved] |

## How to run it

The challenge supplies a Python report service and eight review cases. The benchmark’s setup and run commands are below.

| Task | Command or instructions |
| --- | --- |
| Set up the environment | [Exact setup commands, prerequisites, and required environment variable names] |
| Run one provider on one case | [Exact command used] |
| Run the evaluation batch | [Exact command and batch configuration] |
| Resume an interrupted run | [Exact command and how completed pairs are handled] |
| Generate or inspect the report | [Exact command or output path] |
| Add a reviewer | [Integration file or interface, settings to register, and validation command] |

## Evaluation protocol

- **Inputs and review window.** [List the evaluated cases, pinned revisions or PR links, provider settings, review window, and deployment context available to reviewers.]
- **Isolation.** [Explain what each reviewer could see and how grader notes, earlier reviews, and other providers’ comments were kept out of its inputs. Identify any cases used for tuning.]
- **Scoring.** [Link the rubric and say when it was finalized. Explain how it treats actionable findings, false positives, findings that depend on deployment context, and duplicate comments.]
- **Evidence.** [Show how to trace a score to its raw review and the revision reviewed.]

## Review coverage and results

**Distinct providers with a completed review:** [count]  
**Distinct cases reviewed:** [count]  
**Completed provider–case pairs:** [count]  
**Repeat runs:** [count]

| Provider | Case 1 | Case 2 | Case 3 | Case 4 | Case 5 | Case 6 | Case 7 | Case 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [Provider] | [Status] | [Status] | [Status] | [Status] | [Status] | [Status] | [Status] | [Status] |

Use **Completed**, **Quota stop**, **Error**, or **Unattempted** for each pair. A completed review can contain zero findings. Link completed cells to the saved first review where available.

[Summarize the results on cases the compared providers both completed. Name those cases, report the scoring denominator, and explain any gap in coverage that affects the comparison.]

### One finding, from review to score

| Evidence | What to record |
| --- | --- |
| Change | [Case, PR, and exact commit] |
| Original review | [Link to the comment and summarize its claim] |
| Verification | [What you checked, what you observed, and where the evidence came from] |
| Score | [Verdict and the rubric rule that supports it] |

## CI and AWS verification

| Step | Evidence |
| --- | --- |
| Pull request and commit | [PR link and commit SHA] |
| CI checks | [Workflow run for that commit] |
| Deployment | [Deployment run and revision deployed] |
| Verified invocation | [Invocation receipt and what you checked in the returned report] |
| Teardown | [Stack deletion evidence, if available] |

[Identify which facts came from the live deployment and which came from the supplied case snapshot.]

## Limitation

[Describe one limitation you observed and explain how it could change the result. For example, quota stops may leave only a small set of shared cases for a provider comparison.]
