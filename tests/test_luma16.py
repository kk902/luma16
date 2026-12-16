import itertools
import unittest

import luma16 as lang


class LanguageTest(unittest.TestCase):
    def check_round_trip(self, text):
        self.assertEqual(lang.render(lang.parse(text)), text)
        self.assertEqual(lang.decode(lang.encode(text)), text)

    def test_dictionary(self):
        self.assertEqual(len(set(lang.LETTERS)), 16)
        used = set()
        for word, row in lang.WORDS.items():
            self.assertTrue(row["en"] and row["zh"])
            used.update(word.replace("-", ""))
            parts = word.split("-")
            for part in parts:
                self.assertIn(part, lang.WORDS)
                self.assertRegex(part, r"^(?:[ptkmnslwyhf]?[aeiou])+$")
            if len(parts) > 1:
                self.assertEqual(row["kind"], "noun")
                self.assertEqual(lang.WORDS[parts[-1]]["kind"], "noun")
                for part in parts[:-1]:
                    self.assertIn(lang.WORDS[part]["kind"], {"noun", "verb"})
            templates = {
                "noun": "mi luki {}", "pronoun": "{} ama mi",
                "verb": "mi {} yu", "question": "mi ama yu {}",
                "tense": "mi {} ama yu", "aspect": "mi {} ama yu",
                "negation": "mi {} ama yu",
                "intransitive": "mi {}", "adj": "mi li {}", "copula": "mi {} huma",
                "context": "{} tomo mi ama yu", "link": "{} mi ama yu yu ama mi",
                "owner": "mi luki {} yu tomo", "plural": "mi luki {} tomo",
                "embedded": "mi sena {} mi ama yu", "quote": "mi hepu {} mi ama yu",
                "relative": "mi luki {} la ama mi huma", "command": "{} ama mi",
                "boundary": "mi sena ke yu ama mi {} ka",
                "voice": "mi {} ama yu", "digit": "mi luki {} tomo",
                "measure": "mi luki tuli {} aku", "greeting": "{}",
            }
            text = "mi luki he la ama mi huma" if word == "la" else templates[row["kind"]].format(word)
            self.check_round_trip(text)
        self.assertEqual(used, set(lang.LETTERS))

    def test_corpus(self):
        seen = set()
        for row in lang.read_table("corpus/examples.tsv"):
            self.assertTrue(row["en"] and row["zh"])
            self.assertNotIn(row["luma"], seen)
            seen.add(row["luma"])
            self.check_round_trip(row["luma"])
        self.assertTrue(seen)

    def test_all_particle_combinations(self):
        for tense, neg, aspect, question in itertools.product(
                ("", "pa", "fu"), ("", "no"), ("", "tu"), ("", "ka")):
            words = ("mi", tense, neg, aspect, "luki", "fali-mona", question)
            self.check_round_trip(" ".join(filter(None, words)))

    def test_slots(self):
        self.assertEqual(lang.parse("yu pa no tu sula luma-puka ka"), {
            "subject": "yu", "tense": "pa", "negation": "no", "aspect": "tu",
            "verb": "sula", "object": "luma-puka", "question": "ka"})
        with self.assertRaises(ValueError):
            lang.render(dict(lang.parse("mi ama yu"), subject="ama"))

    def test_invalid(self):
        for text in ("", "mi ama", "mi  ama yu", "mi pa fu ama yu",
                     "mi tu no ama yu", "mi ama yu?", "mi ama yu ka ka",
                     "mi luki fali-tomo", "Mi ama yu", "mi du ama yu"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                lang.encode(text)

    def test_vectors(self):
        for text, vector in (("mi ama yu", "028203080002d4"),
                             ("mi pa luki fali-mona", "0282025004b47284f0b2048390")):
            self.assertEqual(lang.encode(text).hex(), vector)
            self.assertEqual(lang.decode(bytes.fromhex(vector)), text)

    def test_malformed_bytes(self):
        for data in ("", "00", "0282ff", "028203080102d4", "028203080082d4"):
            with self.subTest(data=data), self.assertRaises(ValueError):
                lang.decode(bytes.fromhex(data))
