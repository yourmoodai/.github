import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "actions/check-commits"))
from check import validate


class CommitTests(unittest.TestCase):
    def test_savior_dependency_updates(self):
        fixtures = Path(__file__).parent / "fixtures/dependency_updates.json"
        for update in json.loads(fixtures.read_text()):
            with self.subTest(pr=update["pr"]):
                validate(update["title"])
                validate("\n".join(update["lines"]))

    def test_dependency_references(self):
        for prefix in ("chore", "chore(deps)", "chore(deps-dev)"):
            with self.subTest(prefix=prefix):
                validate(f"{prefix}: bump Org/Package from v1 to ReleaseCandidate\n\n"
                         + "Pinned at " + "a" * 40 + " in the upstream repository.")

    def test_bump_exceptions_are_limited(self):
        prose = "x" * 73
        for message in ("bump " + prose, "chore(build): bump " + prose,
                        "fix: bump " + prose, "chore: bumped " + prose,
                        "chore: bump Org/Package.", "chore: bump tool\n\n" + prose,
                        "chore: bump tool\n\n" + "a" * 73,
                        "fix: update tool\n\nhttps://example.org/" + prose,
                        "chore: bump tool\n\nGenerated-by: https://example.org/" + prose):
            with self.subTest(message=message), self.assertRaises(ValueError):
                validate(message)

    def test_conventional_messages(self):
        for message in ("feat: local replacement", "fix(parser): retain offsets",
                        "[PROJ-1] feat!: change transport\n\nBREAKING CHANGE: update adapter"):
            validate(message)

    def test_invalid_messages(self):
        for message in ("initial", "feat: Uppercase", "fix: trailing.", "fix(BAD): scope",
                        "[proj-1] fix: ticket", "fix: ", "fix: ok\n\nCo-authored-by: robot",
                        "fix: ok\n\nGenerated-By: tool", "fix: 🤖", "fix: " + "x"*46,
                        "feat: ok\n\n" + "x"*73):
            with self.subTest(message=message), self.assertRaises(ValueError):
                validate(message)
