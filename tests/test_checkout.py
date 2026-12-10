import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest

source = Path(__file__).resolve().parents[1] / "actions/checkout/checkout.py"
spec = importlib.util.spec_from_file_location("checkout", source)
checkout = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checkout)


class CheckoutTest(unittest.TestCase):
    def test_exact_revision_and_history(self):
        origin = str(source.parents[2])
        sha = subprocess.check_output(["git", "-C", origin, "rev-parse", "HEAD"], text=True).strip()
        for depth in ("1", "0"):
            with self.subTest(depth=depth), tempfile.TemporaryDirectory() as temp:
                target = Path(temp)
                checkout.checkout(target, Path(origin).as_uri(), sha, depth, "synthetic")
                git = ["git", "-C", temp]
                self.assertEqual(subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip(), sha)
                self.assertEqual((target / ".git/shallow").exists(), depth == "1")
                if depth == "0":
                    branch = subprocess.check_output(["git", "-C", origin, "branch", "--show-current"], text=True).strip()
                    if branch:
                        subprocess.run([*git, "show-ref", "--verify", f"refs/remotes/origin/{branch}"], check=True)
                self.assertNotIn("extraheader", (target / ".git/config").read_text().lower())
                with self.assertRaisesRegex(ValueError, "empty workspace"):
                    checkout.checkout(target, origin, sha, depth, "")

    def test_rejects_ref_names_before_initialization(self):
        with tempfile.TemporaryDirectory() as temp, self.assertRaisesRegex(ValueError, "full commit sha"):
            checkout.checkout(Path(temp), "", "main", "1", "")
