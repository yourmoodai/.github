from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "actions/check-commits"))
from check import validate


class CommitTests(unittest.TestCase):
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
