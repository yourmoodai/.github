"""Verification performed when the organization CI repository calls its own workflows."""

import argparse
import os
from pathlib import Path
import subprocess
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workflow", choices=("pr", "release"))
    parser.add_argument("suite", choices=("preflight", "gate", "core", "installed"))
    args = parser.parse_args()
    if (args.workflow, args.suite) == ("release", "core"):
        Path("receipt.txt").write_text(os.environ["GITHUB_SHA"])
        return 0
    if (args.workflow, args.suite) == ("release", "installed"):
        if Path("received/receipt.txt").read_text() != os.environ["GITHUB_SHA"]:
            raise SystemExit("release receipt mismatch")
        if sys.version_info[:3] != (3, 12, 16):
            raise SystemExit("python version mismatch")
        return 0
    if (args.workflow, args.suite) not in {("pr", "preflight"), ("release", "gate")}:
        parser.error("unsupported check")
    workflow_dir = Path(".github/workflows")
    if not all((workflow_dir / name).is_file() for name in ("pr.yml", "release.yml")):
        raise SystemExit("shared workflow missing")
    return subprocess.call([sys.executable, "-m", "unittest", "discover", "-s", "tests"])


if __name__ == "__main__":
    sys.exit(main())
