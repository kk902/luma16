import unittest
from tools.meaning import WORDS, RELATIONS, analyze, read_table


class MeaningTest(unittest.TestCase):
    def test_relations(self):
        self.assertEqual(len(read_table("dictionary/categories.tsv")), 32)
        self.assertEqual(set(RELATIONS), {w for w in WORDS if "-" in w})
        for form in WORDS:
            self.assertTrue(analyze(form)["ipa"])
        self.assertEqual(analyze("luma-tika-huma")["structure"]["head"]["relation"], "agent")
        with self.assertRaises(ValueError):
            analyze("fali-tomo")
