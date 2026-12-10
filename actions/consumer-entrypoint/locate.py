"""Locate a consumer's CI adapter while keeping all product inputs in the tested checkout."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "checkout"))
from checkout import checkout


def entrypoint(repository: Path) -> Path | None:
    path = "bin/ci.py"
    entry = subprocess.check_output(["git", "-C", repository, "ls-tree", "HEAD", "--", path])
    if not entry:
        return None
    adapter = repository / path
    if entry.split()[:2] not in ([b"100644", b"blob"], [b"100755", b"blob"]) or adapter.resolve() != adapter:
        raise ValueError("unsupported consumer adapter")
    return adapter


def locate(workspace: Path, temporary: Path, origin: str, revision: str, token: str) -> Path:
    adapter = entrypoint(workspace)
    if adapter:
        return adapter
    fallback = Path(tempfile.mkdtemp(prefix="ci-adapter-", dir=temporary))
    checkout(fallback, origin, revision, "1", token)
    adapter = entrypoint(fallback)
    if adapter is None:
        raise ValueError("missing consumer adapter at fallback revision")
    return adapter


if __name__ == "__main__":
    repo_url = f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}.git"
    script = locate(Path.cwd().resolve(), Path(os.environ["RUNNER_TEMP"]).resolve(), repo_url,
                    os.environ["ADAPTER_REVISION"], os.environ.pop("CHECKOUT_TOKEN"))
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        print(f"path={script}", file=output)
