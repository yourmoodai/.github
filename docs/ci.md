# Organization CI rollout

**Proposal.** Publish shared CI jobs from the existing `yourmoodai/.github` repository. A consumer keeps a short workflow for its events, permissions, required check name, and concurrency group. It calls a reusable workflow at a full commit SHA. Use Python for shared commands. Keep a short shell step inline when extracting it would add another interface. Use Node for web development. GitHub’s pinned upload action is also permitted for workflow artifact transport.

## What to publish

| Interface | Organization owns | Consumer owns |
| --- | --- | --- |
| `pr.yml` | Checkout of the requested revision, toolchain setup, routing to selected jobs, reporting, and stale-run handling | Default branch, paths that affect its binaries, and the commands that verify its software |
| `release.yml` | Build ordering, isolated target jobs, digest-bound transfer of release outputs, and the handoff to protected publication | Version, target list, packaging, signing contracts, and release environment |
| Code review | Keep the existing `yourmoodai/code-review-action` workflow as the direct review interface | Model and budget policy, approval requirements, and the status accepted by branch protection |
| Cache | Keep the existing `yourmoodai/artifact-store-action` repository as the owner of cache behavior | Namespaces, lockfile keys, permitted writers, and verification of restored inputs |

Savior currently has 28 workflows and four local composite actions. The audit of its pinned dependencies also followed two organization review workflows. Across that graph, 19 distinct action revisions declare a Node runtime. The artifact store has a Go implementation and a Node action entry point. Moving its YAML or calling it through a composite still launches Node. Convert its entry point to invoke the verified Go binary directly and preserve separate restore and save operations. Keep cache eviction and prefix fallback out of the release artifact handoff, which requires the exact artifact and digest for the producing run.

Move apt-source repair into the Linux setup step. Fold model caching into shared restore/save steps while Savior owns its model manifest. Convert release-build and installed-qualification into shared jobs that call Savior's native build and installed tests. Keep the synthetic proxy rehearsal, Claude compatibility fixtures, and Windows signing checks with Savior. Other consumers supply their own tests through the same jobs.

A consumer calls the proposed job with a full, reviewed commit SHA. This is the read-only PR test job. The protected review and readiness jobs have their own permission boundaries.

```yaml
on: pull_request
permissions:
  contents: read
jobs:
  verify:
    uses: yourmoodai/.github/.github/workflows/pr.yml@<full-commit-sha>
    with:
      revision: ${{ github.sha }}
```

Bootstrap checkout with runner Git and verify the fetched commit matches the requested SHA. Fetch shared Python helpers at their own pinned organization revision. Resolve tools, actions and paths from the correct checkout even when the consumer contains a same-named file. Use explicit lists of supported runners, suites and release targets at the workflow boundary.

## First consumer and cutover

1. **Publish read-only preflight first.** Give `pr.yml` a fixed Python check entry point in the consumer. Run that code in an unprivileged job with read-only checkout and no credentials retained. A separate trusted job reads the diff and selects the job set. Keep approval, status writes, OIDC and signing in trusted jobs that never execute proposed code.
2. **Run a bounded rehearsal.** On a Savior test revision, compare existing and shared results once. A docs-only change must skip binaries, a native change must test the latest qualified client across its affected platforms, and an unrecognized change must receive the conservative suite. Deliver the review result independently of native build capacity. Compare check names and conclusions on success, refusal, failure, cancellation and a superseded revision.
3. **Move the required callers.** Pin the tested workflow SHA in Savior and retain its required readiness status. Group main builds by repository, workflow and branch with cancellation enabled. Send two quick main updates and verify the older build is cancelled. Use separate concurrency groups for publication so cancellation cannot interrupt a signing or upload transaction. Roll back by reverting the caller pin.
4. **Promote release jobs.** Build the Rust core before channel packaging. Validate the plugin and standalone artifacts independently against the same core revision. Rehearse cache miss, corrupt artifact, expired credentials, platform signing and install before enabling publication. Require explicit named secrets, minimal permissions and the consumer's protected environment.
5. **Adopt a second consumer.** Use `artifact-store-action` to prove that a Go repository can reuse PR validation without installing Savior, Python model dependencies, or a Rust toolchain. Publish the verified caller example in the organization repository. Update consumers through normal pin-bump PRs.

## Acceptance

Run the migrated non-web jobs on Linux, macOS and Windows with Node, npm, npx and Bun unavailable to repository commands. Recursively inspect reusable workflows and action manifests at their exact pins for JavaScript runners and direct Node invocations. Include checkout, cache, setup, review, artifact transport, and cloud authentication. Allowlist the pinned GitHub upload action for transport. The receiving job verifies both its producer’s SHA-256 and its immutable artifact ID before extraction. Run a separate web-job check for intentional browser dependencies.

Publish a consumer-facing release only after both repositories have exercised the same workflow revision. Record the caller run URLs, selected jobs, cancellations, produced artifact digests and rollback result. The first two reusable workflows form the initial API. Add another action only when a second consumer needs the same independently versioned behavior.

Reusable workflow entry points live directly under `.github/workflows/` and declare `workflow_call`. Callers reference them at job level. [GitHub reusable workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows)

The existing organization components expose their current contracts in their repositories. [Code review](https://github.com/yourmoodai/code-review-action) · [Artifact store](https://github.com/yourmoodai/artifact-store-action)

## Dedicated fleet qualification

Use `mac-ci run .github macos-15` or `mac-ci run .github ubuntu-24.04-arm`
from a trusted organization checkout after the controller reports a healthy
dedicated host. The controller prepares an isolated guest before dispatch.
It validates the run, creates one repository-scoped registration and checks
the runner ID and job conclusion. The job needs no hosted bootstrap.

Consumers with the same preflight command can expose a manual `fleet.yml`
on trusted `main` with the same inputs, calling the shared workflow at an
approved full revision. Do not inherit secrets. Use native architecture and
keep normal required checks. A direct web dispatch without a controller will
wait for an unavailable label. Cancel that run and use the controller instead.

Qualify both platforms with a disposable test image before adopting this
interface in other repositories. Record queue, boot and test durations and
confirm removal of the runner and guest. Leave private production builds,
release signing and external contributions on their existing paths.
