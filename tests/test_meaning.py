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

    def test_dictionary_ids(self):
        domains = {r["id"] for r in read_table("dictionary/categories.tsv")}
        roots = [r for r in WORDS.values() if r["id"].startswith("R")]
        self.assertEqual(len(roots), 2048)
        self.assertEqual([r["id"] for r in roots], [f"R{i:04}" for i in range(len(roots))])
        self.assertEqual(len(set(r["id"] for r in WORDS.values())), len(WORDS))
        for form, row in WORDS.items():
            self.assertIn(row["category"], domains)
            self.assertEqual(analyze(form)["ipa"], row["ipa"])
