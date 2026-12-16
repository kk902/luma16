import unittest
from tools import bridge as b


class BridgeTest(unittest.TestCase):
    def test_scope(self):
        for row in b.read_table("corpus/examples.tsv"):
            text = row["luma"]
            self.assertEqual(b.restore(b.meaning(text)), text)
            self.assertEqual(b.translate(text)["source"], "corpus")
        self.assertEqual(b.tokens("mi luki fali-mona")[-1]["roots"], ["R0022", "R0023"])
        self.assertEqual(b.tokens("mi li @Lin")[-1], {"literal": "@Lin"})
        with self.assertRaises(ValueError):
            b.restore({"schema": "luma16/1", "tree": {"verb": "R9999"}})

    def test_rules(self):
        for row in b.patterns():
            b.parse(row["luma"])
            for lang in b.LANGS:
                result = b.translate(row[lang], lang)
                self.assertIn(row["luma"], [r["luma"] for r in result.get("options", [result])])
        self.assertEqual(b.translate("Will we drink tea?", "en")["luma"], "pi fu inu luwe ka")
        self.assertEqual(b.translate("我们将喝茶吗？", "zh")["source"], "rule")
        self.assertEqual(b.translate("mi luki yupu")["source"], "gloss")
        with self.assertRaises(ValueError):
            b.translate("an unknown idiom", "en")

    def test_composition(self):
        self.assertTrue(b.compose("puka", "contents", "tomo")["registered"])
        self.assertFalse(b.compose("pomi", "contents", "tomo")["registered"])
        with self.assertRaises(ValueError):
            b.compose("puka", "purpose", "tomo")
