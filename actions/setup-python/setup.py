"""Provision the same Python interpreter and uv on each supported hosted runner."""

import hashlib
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import tarfile
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile

VERSION = "0.13.9"
ASSETS = {
    ("Darwin", "arm64"): ("aarch64-apple-darwin", "5aeca67f2283f75235de40d0bd9c0a5bbc5fce23b6d48b3bf9fa1b2db08382ca"),
    ("Linux", "x86_64"): ("x86_64-unknown-linux-gnu", "a7fbaff2b9a271d85c1bdb540941090fd1ce011797b4abeb48e4dcd39c2471d5"),
    ("Linux", "aarch64"): ("aarch64-unknown-linux-gnu", "0797542018e541a9288855df555c8077eed06f7a47d206362030480e8ecc9f3d"),
    ("Windows", "amd64"): ("x86_64-pc-windows-msvc", "edd61f7f5728a56cc62455386661860bdfc7bab65872f39b0c25bdcc1d8e1beb"),
}


def install_uv(directory: Path) -> Path:
    system = platform.system()
    target, expected = ASSETS[system, platform.machine().lower()]
    windows = system == "Windows"
    filename = "uv.exe" if windows else "uv"
    asset = f"uv-{target}." + ("zip" if windows else "tar.gz")
    with tempfile.TemporaryFile() as archive:
        with urlopen(f"https://github.com/astral-sh/uv/releases/download/{VERSION}/{asset}", timeout=60) as response:
            shutil.copyfileobj(response, archive)
        archive.seek(0)
        if hashlib.sha256(archive.read()).hexdigest() != expected:
            raise ValueError("uv checksum mismatch")
        archive.seek(0)
        with (ZipFile(archive) if windows else tarfile.open(fileobj=archive)) as bundle:
            member = bundle.open(filename) if windows else bundle.extractfile(f"uv-{target}/{filename}")
            with member, (directory / filename).open("xb") as output:
                shutil.copyfileobj(member, output)
    binary = directory / filename
    binary.chmod(0o755)
    return binary


def main() -> None:
    version = os.environ["PYTHON_VERSION"]
    if not re.fullmatch(r"3\.[0-9]+\.[0-9]+", version):
        raise ValueError("expected exact python patch version")
    tools = Path(tempfile.mkdtemp(prefix="org-python-", dir=os.environ["RUNNER_TEMP"]))
    uv = install_uv(tools)
    venv = tools / "env"
    subprocess.run([uv, "--no-config", "venv", "--managed-python", "--python", version, str(venv)], check=True)
    windows = os.name == "nt"
    binaries = venv / ("Scripts" if windows else "bin")
    python = binaries / ("python.exe" if windows else "python")
    subprocess.run([python, "-Im", "ensurepip"], check=True)
    if windows and not (binaries / "python3.exe").exists():
        shutil.copyfile(python, binaries / "python3.exe")
    with open(os.environ["GITHUB_PATH"], "a", encoding="utf-8") as paths:
        print(tools, binaries, sep="\n", file=paths)
    with open(os.environ["GITHUB_ENV"], "a", encoding="utf-8") as env:
        print(f"VIRTUAL_ENV={venv}", file=env)


if __name__ == "__main__":
    main()
