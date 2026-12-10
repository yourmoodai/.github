"""Older candidate trees use an adapter from the pinned control commit."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "actions/consumer-entrypoint"))
from locate import locate


class EntrypointTest(unittest.TestCase):
    def test_historical_checkout_keeps_its_product_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            repo = root / "repo"
            subprocess.run(["git", "init", "-q", str(repo)], check=True)

            def git(*args: str) -> str:
                return subprocess.check_output(["git", "-C", repo, "-c", "user.name=test", "-c",
                    "user.email=test@example.com", "-c", "commit.gpgsign=false", *args], text=True).strip()

            product = repo / "catalog"
            product.write_text("old")
            git("add", ".")
            git("commit", "-qm", "base")
            old = git("rev-parse", "HEAD")
            (repo / "bin").mkdir()
            (repo / "bin/ci.py").write_text("from pathlib import Path\nprint(Path('catalog').read_text())\n")
            product.write_text("new")
            git("add", ".")
            git("commit", "-qm", "adapter")
            control = git("rev-parse", "HEAD")
            self.assertEqual(locate(repo, root, repo.as_uri(), control, ""), repo / "bin/ci.py")
            git("checkout", "-q", "--detach", old)
            script = locate(repo, root, repo.as_uri(), control, "")
            self.assertEqual(subprocess.check_output([sys.executable, script], cwd=repo, text=True).strip(), "old")
            self.assertEqual(git("status", "--porcelain"), "")
