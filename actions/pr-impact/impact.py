"""Classify every changed path, including both sides of a rename."""

from fnmatch import fnmatchcase
import json
import os
from pathlib import Path
import re
import subprocess


def suite_for(paths: list[str], policy: dict) -> str:
    default = policy["default"]
    suites = policy["suites"]
    if not all(isinstance(name, str) and re.fullmatch("[a-z][a-z0-9-]*", name)
               for name in [default, "none", *suites]) or "none" in suites:
        raise ValueError("invalid suite configuration")
    for patterns in [policy["neutral"], *suites.values()]:
        if not isinstance(patterns, list) or not all(isinstance(pattern, str) and pattern for pattern in patterns):
            raise ValueError("invalid path patterns")
    if not paths or len(paths) >= 3000:
        return default
    required = set()
    for path in paths:
        if any(fnmatchcase(path, pattern) for pattern in policy["neutral"]):
            continue
        matches = {name for name, patterns in suites.items() if any(fnmatchcase(path, pattern) for pattern in patterns)}
        if len(matches) != 1:
            return default
        required.update(matches)
    if len(required) > 1:
        return default
    return next(iter(required), "none")


def changed_paths(base: str, revision: str) -> list[str]:
    if not all(re.fullmatch("[a-f0-9]{40}", sha) for sha in (base, revision)):
        raise ValueError("exact commit shas required")
    diff = subprocess.check_output(["git", "diff", "--no-renames", "--name-only", "-z", base, revision, "--"])
    return [os.fsdecode(path) for path in diff.split(b"\0") if path]


if __name__ == "__main__":
    policy = json.loads(Path(os.environ["IMPACT_POLICY"]).read_text())
    suite = suite_for(changed_paths(os.environ["IMPACT_BASE"], os.environ["IMPACT_REVISION"]), policy)
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as stream:
        print(f"suite={suite}", file=stream)
