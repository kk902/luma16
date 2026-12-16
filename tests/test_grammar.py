import unittest
from luma16 import parse, render, encode, decode
from tools.meaning import analyze
from tools.report import report


class GrammarTest(unittest.TestCase):
    def test_scope(self):
        tree = parse("se yu kama aku mi fu pana aku")
        self.assertEqual(tree["left"]["object"], "aku")
        self.assertEqual(tree["right"]["tense"], "fu")
        tree = parse("mi sena ke ta ama yu ka")
        self.assertEqual(tree["object"]["clause"]["question"], "ka")
        self.assertIsNone(tree["question"])
        self.assertEqual(parse("puka wa kutu ta")["voice"], "wa")
        self.assertEqual(parse("mi luki tuli lita aku")["object"]["quantity"], ["tuli"])
        self.assertEqual(parse("we li tese ipi so")["standard"], "so")

    def test_malformed(self):
        for text in ("se mi ama yu", "pe pa ama mi", "pe ama yu ka",
                     "mi wa wote", "mi fi tu ama yu", "mi kama mu tuli puka",
                     "mi luki he mi ama yu huma", "he la ama la huma li pofa",
                     "mi sena la", "mi li #2025-02-29", "mi li #24:00",
                     "mi li @", "mi li #USD", "mi li #1.2.3", "ke " * 257):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse(text)

    def test_extended_frames(self):
        for text in ("mi li @小林", "#1e3 emi #1000", "mi li #2024-02-29",
                     "mi luki uni su pomi", "lo halo falo", "mi li #50%"):
            self.assertEqual(render(parse(text)), text)
            self.assertEqual(decode(encode(text)), text)
        for data in (b"\x00\x05mi ama yu", b"\x00\x05\xff", b"\x00\x06"):
            with self.assertRaises(ValueError):
                decode(data)

    def test_metadata(self):
        self.assertEqual(analyze("pofa")["opposite"], "kowa")
        self.assertIn("mi ama yu", analyze("ama")["examples"])
        self.assertEqual(report()["roots"], 1024)
        self.assertEqual(report()["compounds"], 32)
