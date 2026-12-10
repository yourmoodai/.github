import hashlib
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

spec = spec_from_file_location("download", Path(__file__).resolve().parents[1] / "actions/download-artifact/download.py")
download = module_from_spec(spec)
spec.loader.exec_module(download)


class ArtifactTest(unittest.TestCase):
    def test_producer_digest_precedes_extraction(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            archive = root / "archive.zip"
            with ZipFile(archive, "w") as bundle:
                bundle.writestr("files/receipt.txt", "qualified")
            destination = root / "out"
            with self.assertRaisesRegex(ValueError, "digest mismatch"):
                download.extract(archive, destination, "0" * 64)
            self.assertFalse(destination.exists())
            download.extract(archive, destination, hashlib.sha256(archive.read_bytes()).hexdigest())
            self.assertEqual((destination / "files/receipt.txt").read_text(), "qualified")
