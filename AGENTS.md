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
- Explore a local check once an eligible job has waited **10 minutes** without
  a runner. Start sooner if GitHub reports capacity or billing blockage, or
  recent runs of that job on the same label show a ten-minute queue.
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

## Keep results separate

Use direct local commands without registering a personal runner, passing
credentials to tests, signing releases, publishing artifacts, writing shared
caches or deploying. If credentials or isolation are required, stop and
identify the missing environment. Keep logs private. Report the job URL,
base and tested SHA, platform, tools, command, duration, result and any
differences from CI. Recheck the hosted result. Local evidence cannot satisfy
a required GitHub check, grant approval or authorize a merge.
