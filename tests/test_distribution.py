import json
import tempfile
import unittest
from zipfile import ZipFile
from pathlib import Path

from luma16 import WORDS, __version__
from tools.batch import stream
from tools.bundle import bundle


class DistributionTest(unittest.TestCase):
    def test_independent_requests(self):
        replies = list(map(json.loads, stream([
            '{"op":"encode","id":"test","text":"mi ama yu"}', '[]', '{',
            '{"op":"translate","lang":[],"text":"hi"}',
            '{"op":"translate","lang":"en","text":"Will we drink tea?"}'])))
        self.assertEqual(replies[0]["result"], "028203080002d4")
        self.assertEqual(replies[0]["id"], "test")
        self.assertTrue(all("error" in row for row in replies[1:4]))
        self.assertEqual(replies[4]["result"]["luma"], "pi fu inu luwe ka")

    def test_packages(self):
        with tempfile.TemporaryDirectory() as folder:
            bundle(folder)
            for kind in ("data", "offline"):
                with ZipFile(Path(folder) / f"luma16-{__version__}-{kind}.zip") as archive:
                    self.assertIsNone(archive.testzip())
                    if kind == "data":
                        self.assertEqual(len(archive.read("lexicon.jsonl").splitlines()), len(WORDS))
                    else:
                        self.assertIn("index.html", archive.namelist())
                        self.assertIn("drill/fofi.wav", archive.namelist())
