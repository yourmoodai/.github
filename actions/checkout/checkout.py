"""Check out the caller's exact Git revision without persisting its credential."""

import base64
import os
from pathlib import Path
import re
import subprocess


def checkout(workspace: Path, origin: str, revision: str, depth: str, token: str) -> None:
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("checkout requires a full commit sha")
    if not re.fullmatch(r"0|[1-9][0-9]*", depth):
        raise ValueError("invalid checkout depth")
    if any(workspace.iterdir()):
        raise ValueError("checkout requires an empty workspace")
    env = dict(os.environ)
    env.pop("CHECKOUT_TOKEN", None)
    env["GIT_TERMINAL_PROMPT"] = "0"
    git = ["git", "-C", str(workspace)]
    subprocess.run([*git, "init", "--quiet"], env=env, check=True)
    subprocess.run([*git, "remote", "add", "origin", origin], env=env, check=True)
    fetch_env = env.copy()
    if token:
        auth = base64.b64encode(f"x-access-token:{token}".encode()).decode()
        fetch_env.update(
            GIT_CONFIG_COUNT="1",
            GIT_CONFIG_KEY_0=f"http.{origin}.extraHeader",
            GIT_CONFIG_VALUE_0=f"AUTHORIZATION: Basic {auth}",
        )
    options = ["--depth", depth] if depth != "0" else []
    refs = [revision]
    if depth == "0":
        refs.extend(["+refs/heads/*:refs/remotes/origin/*", "+refs/tags/*:refs/tags/*"])
    subprocess.run([*git, "fetch", "--no-tags", *options, "origin", *refs], env=fetch_env, check=True)
    fetched = subprocess.check_output([*git, "rev-parse", "FETCH_HEAD^{commit}"], env=env, text=True)
    if fetched.strip() != revision:
        raise ValueError("fetched revision changed")
    subprocess.run([*git, "checkout", "--quiet", "--detach", revision], env=env, check=True)


if __name__ == "__main__":
    checkout(
        Path(os.environ["GITHUB_WORKSPACE"]),
        f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}.git",
        os.environ["CHECKOUT_REVISION"],
        os.environ["CHECKOUT_DEPTH"],
        os.environ["CHECKOUT_TOKEN"],
    )
