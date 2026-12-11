"""Validate conventional commit messages and titles for YourMood repositories."""

import argparse
from pathlib import Path
import re
import subprocess
import sys


HEADER = re.compile(
    r"(?:\[[A-Z][A-Z0-9]*-[0-9]+\] )?"
    r"((?:feat|fix|refactor|chore|docs|test|ci)(?:\([a-z0-9_/-]+\))?!?: (.+))"
)
FOOTERS = ("co-authored-by", "generated-by", "assisted-by", "reviewed with claude code", "🤖")
DEPENDENCY_BUMP = re.compile(r"chore(?:\(deps(?:-dev)?\))?: bump \S.*")
UPSTREAM_REFERENCE = re.compile(r"\bhttps?://[^\s/<>()[\]]+|\b(?:[0-9a-f]{40}|[0-9a-f]{64})\b", re.IGNORECASE)


def validate(message: str) -> None:
    header, *body = message.replace("\r\n", "\n").split("\n")
    match = HEADER.fullmatch(header)
    if not match or header.endswith("."):
        raise ValueError("expected a lowercase conventional commit header without a trailing period")
    dependency_bump = DEPENDENCY_BUMP.fullmatch(match[1]) is not None
    if not dependency_bump and (len(header) > 50 or any(c.isupper() for c in match[1])):
        raise ValueError("expected a lowercase conventional commit header within 50 characters")
    for number, line in enumerate(body, 2):
        if len(line) > 72 and not (dependency_bump and UPSTREAM_REFERENCE.search(line)):
            raise ValueError(f"line {number} exceeds 72 characters")
    if any(footer in message.lower() for footer in FOOTERS):
        raise ValueError("attribution footers and signatures are not permitted")


def check_range(base: str, head: str) -> None:
    def revision(ref: str) -> str:
        return subprocess.check_output(
            ["git", "rev-parse", "--verify", "--end-of-options", ref + "^{commit}"], text=True
        ).strip()

    records = subprocess.check_output(
        ["git", "log", "--no-merges", "-z", "--format=%H%x00%B", f"{revision(base)}..{revision(head)}", "--"]
    ).split(b"\0")
    for commit, message in zip(records[::2], records[1::2]):
        try:
            validate(message.decode("utf-8", errors="replace"))
        except ValueError as error:
            raise ValueError(f"{commit.decode()}: {error}") from error


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("--range", nargs=2, metavar=("BASE", "HEAD"))
    inputs.add_argument("--edit", type=Path)
    args = parser.parse_args()
    if args.range:
        check_range(*args.range)
    else:
        validate(args.edit.read_text(encoding="utf-8") if args.edit else sys.stdin.read())


def cli() -> None:
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))


if __name__ == "__main__":
    cli()
