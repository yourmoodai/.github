"""Stop same-revision sibling workflows while the triggering attempt is still failed."""

import json
import os
from pathlib import Path
import re
import subprocess

FAILURES = {"failure", "timed_out", "action_required", "startup_failure"}


def cancel_siblings(event, repository, workflows, branches, prefix, lookup, runs, cancel):
    trigger = event.get("workflow_run") or {}
    head = trigger.get("head_sha", "")
    if event.get("repository", {}).get("full_name") != repository or not re.fullmatch("[0-9a-f]{40}", head):
        return

    def eligible(run):
        branch = run.get("head_branch") or ""
        kind = run.get("event")
        return (run.get("head_sha") == head and (run.get("head_repository") or {}).get("full_name") == repository
                and run.get("path") in workflows and workflows[run["path"]] == run.get("name")
                and (kind == "pull_request" or kind in ("push", "workflow_dispatch") and branch in branches
                     or kind == "workflow_dispatch" and prefix and branch.startswith(prefix)))

    def still_failed(run):
        return (eligible(run) and run["id"] == trigger["id"] and run["run_attempt"] == trigger["run_attempt"]
                and run["repository"]["full_name"] == repository and run["status"] == "completed"
                and run["conclusion"] in FAILURES)

    if not still_failed(trigger) or not still_failed(lookup(trigger["id"])):
        return
    for candidate in runs(head):
        if candidate["id"] == trigger["id"] or candidate["status"] == "completed" or not eligible(candidate):
            continue
        current = lookup(candidate["id"])
        if not eligible(current) or current["status"] == "completed":
            continue
        if not still_failed(lookup(trigger["id"])):
            return
        cancel(current["id"])


def main():
    if os.environ["GITHUB_EVENT_NAME"] != "workflow_run":
        return
    repository = os.environ["GITHUB_REPOSITORY"]
    endpoint = f"repos/{repository}/actions/runs"

    def lookup(run_id):
        return json.loads(subprocess.check_output(["gh", "api", f"{endpoint}/{int(run_id)}"]))

    def runs(head):
        pages = subprocess.check_output(["gh", "api", "--paginate", "--slurp", f"{endpoint}?head_sha={head}&per_page=100"])
        return (run for page in json.loads(pages) for run in page["workflow_runs"])

    def cancel(run_id):
        result = subprocess.run(["gh", "api", "-X", "POST", f"{endpoint}/{int(run_id)}/cancel"], capture_output=True, text=True)
        if result.returncode and "(HTTP 409)" not in result.stderr:
            raise RuntimeError(result.stderr.strip())
        print(f"cancellation requested for run {run_id}")

    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    cancel_siblings(event, repository, json.loads(os.environ["CI_WORKFLOWS"]), json.loads(os.environ["CI_BRANCHES"]),
                    os.environ["CI_DISPATCH_PREFIX"], lookup, runs, cancel)


if __name__ == "__main__":
    main()
