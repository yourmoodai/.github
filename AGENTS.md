# Maintainer CI fallback

Apply this procedure while monitoring GitHub Actions across `yourmoodai`.
Follow the consuming repository's instructions and approval requirements.
For another checkout, install the `yourmoodai-ci-fallback` skill or reference
this file from the local workspace instructions. GitHub does not distribute
this file to sibling repositories.

## Detect a blocked job

- Inspect the current attempt, job ID, labels, creation time, runner assignment
  and check annotations. Distinguish waiting for dependencies, concurrency,
  approvals and billing from waiting for a runner.
- When a job has waited **more than two minutes** for a runner, offer
  the maintainer a fallback. Never activate personal capacity automatically.
  An assigned slow build needs profiling. Skip completed and superseded work.
- Keep the hosted check active. For capacity failures, retry only the affected
  job once when authorized. Avoid repeated retries, duplicate suites and paid
  workarounds. Report persistent infrastructure failures.

## Verify trust before local execution

1. Verify repository ownership and the signed-in operator's current
   `maintain` or `admin` role with GitHub. Require trusted default-branch code
   or a reviewed same-repository maintainer PR. Verify the PR author's role,
   approval on the current head, base, actual test revision and triggering
   identity. For a controller dispatch, verify the controller and its inputs.
   A dispatch on the default branch can test a different revision.
2. Inspect the diff, workflow, build hooks, dependencies and commands from
   trusted sources. Stop local execution on forks, unknown provenance, stale
   reviews, unreviewed code or uncertain inputs. A worktree is no sandbox.
3. Recheck the queue and revision before starting. Reuse matching evidence
   for the same inputs, toolchain and target. Otherwise run only the affected
   tests from a clean isolated checkout at the exact revision. Use the matching
   OS, architecture and pinned tools where possible. Reuse trusted local caches.
   For Workshop application checks follow `workshop-break-glass` and its
   stricter main-only rules.

## Opt-in personal capacity

Default to direct local evidence. Where a reviewed routing workflow and a
disposable VM harness are both installed, the maintainer may instead choose
a real GitHub job. Watch passively with `mac-ci idle` from the trusted checkout.
A watcher has no registered runner. The Savior adapter requires a current
local App approval and the trusted base's isolated macOS route.

Obtain interactive approval for that exact revision and job after the delay.
Explain that dispatching a replacement validation supersedes the active run
and may repeat other checks. Stop if the original job has started or if the
base, head, merge or review has changed. Allow one job in a fresh guest for
at most one hour from consent. Tear down on completion, failure or expiry.
Require new approval for any further job. Never register the host, share
home directories or forward signing credentials. Verify the runner assignment
and result on GitHub. If prerequisites are missing, keep the hosted job.

## Keep direct local results separate

Use direct local commands without registering a personal runner, passing
credentials to tests, signing releases, publishing artifacts, writing shared
caches or deploying. If credentials or isolation are required, stop and
identify the missing environment. Keep logs private. Report the job URL,
base and tested SHA, platform, tools, command, duration, result and any
differences from CI. Recheck the hosted result. Local evidence cannot satisfy
a required GitHub check, grant approval or authorize a merge.

## Local PR review

Assess review availability separately from test capacity. Check for a current
verdict before spending inference. When hosted review pauses or a queue delay
exceeds two minutes, explain the blocker and hosted retry, then
check the repository's trusted base for a supported local reviewer and the
controller that accepts its verdict. Verify the operator's role. A delay alone
never authorizes publishing a review.

### Savior

Follow `yourmoodai/savior`'s base `AGENTS.md`. Prefer hosted review. For an
explicit operator request naming a same-repository PR and provider, the
local reviewer can run while validation is pending. Confirm the current
base and head and use a clean checkout of the exact trusted `main` base.
Never run the reviewer from the candidate branch. Forks stay hosted.

Run `profile-router npm run review:local -- <pr> <agent>` with the requested
provider. Follow the base instructions for quota checks and authorized
fallbacks. Limit each inference attempt to ten minutes. On incomplete coverage,
timeout or stalled evidence, record elapsed time, coverage and blocker.
Change the evidence plan or use an authorized alternative before retrying.
Never restart inference on a polling interval.

The reviewer can publish a GitHub App verdict. Inspect findings and address
them before another review. Verify the App identity, approval for the exact
base and head, and controller acceptance. Recheck both revisions before
merge and reuse matching validation. A published approval leaves required
tests in force.

### Other repositories

Use only a repository's own approved integration and publication rules.
Where none is configured, offer a read-only local review of the diff and
report findings privately. Keep the existing approval process. Never copy
another repository's App credentials, submit a self-approval or synthesize
a passing status.
