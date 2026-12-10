"""Restore the exact archive produced by an earlier job in this workflow run."""

import hashlib
import json
import ntpath
import os
from pathlib import Path, PureWindowsPath
import re
import shutil
import subprocess
import tempfile
from zipfile import ZipFile


def reserved_name(part: str) -> bool:
    if hasattr(ntpath, "isreserved"):
        return ntpath.isreserved(part)
    return PureWindowsPath(part).is_reserved()


def extract(archive: Path, directory: Path, digest: str) -> None:
    if not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ValueError("missing producer digest")
    checksum = hashlib.sha256()
    with archive.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):  # 1 MiB
            checksum.update(chunk)
    if checksum.hexdigest() != digest:
        raise ValueError("artifact digest mismatch")
    with ZipFile(archive) as bundle:
        for item in bundle.infolist():
            name = item.filename.rstrip("/")
            if ("\\" in name or PureWindowsPath(name).drive or
                    any(part in ("", ".", "..") or ":" in part or part.endswith((" ", "."))
                        or reserved_name(part) for part in name.split("/"))):
                raise ValueError("invalid artifact member")
            path = directory / name
            if item.is_dir():
                path.mkdir(parents=True, exist_ok=True)
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                with bundle.open(item) as source, path.open("xb") as output:
                    shutil.copyfileobj(source, output)


def restore(workspace: Path, path: str, repository: str, run: str, artifact: str, digest: str) -> None:
    if not all(re.fullmatch(r"[1-9][0-9]*", value) for value in (run, artifact)):
        raise ValueError("invalid artifact or workflow run id")
    destination = (workspace / path).resolve()
    if not destination.is_relative_to(workspace) or destination == workspace:
        raise ValueError("artifact destination must be inside the workspace")
    if destination.exists() and (not destination.is_dir() or any(destination.iterdir())):
        raise ValueError("artifact destination must be empty")
    api = ["gh", "api", f"repos/{repository}/actions/artifacts/{artifact}"]
    metadata = json.loads(subprocess.check_output(api))
    if (str(metadata["id"]) != artifact or str(metadata["workflow_run"]["id"]) != run
            or metadata["expired"] or metadata["digest"] != "sha256:" + digest):
        raise ValueError("artifact does not match producer")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        archive = Path(temp) / "archive.zip"
        extracted = Path(temp) / "files"
        extracted.mkdir()
        with archive.open("xb") as output:
            subprocess.run([*api[:-1], api[-1] + "/zip"], stdout=output, check=True)
        extract(archive, extracted, digest)
        if destination.exists():
            destination.rmdir()
        extracted.rename(destination)


if __name__ == "__main__":
    restore(Path(os.environ["GITHUB_WORKSPACE"]).resolve(), os.environ["ARTIFACT_PATH"],
            os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_RUN_ID"],
            os.environ["ARTIFACT_ID"], os.environ["ARTIFACT_DIGEST"])
