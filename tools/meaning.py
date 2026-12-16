"""Explicit compound analyses. Relations are read from left to right."""
import json
import sys
from luma16 import WORDS, read_table
from tools.sounds import ipa

RELATIONS = {r["form"]: r["relations"].split(",")
             for r in read_table("dictionary/relations.tsv")}
ALLOWED = set("source contents purpose agent topic material location part quality instrument patient time opposite".split())


OPPOSITES = {}
for pair in read_table("dictionary/opposites.tsv"):
    a, b = pair["a"], pair["b"]
    if a == b or a in OPPOSITES or b in OPPOSITES or WORDS[a]["kind"] != WORDS[b]["kind"]:
        raise ValueError("invalid opposite pair")
    OPPOSITES.update({a: b, b: a})

EXAMPLES = {word: [] for word in WORDS}
for row in read_table("corpus/examples.tsv"):
    for token in row["luma"].split():
        if token in WORDS:
            for item in {token, *token.split("-")}:
                EXAMPLES[item].append(row["luma"])


def analyze(form):
    if form not in WORDS:
        raise ValueError("unregistered form")
    parts = form.split("-")
    edges = RELATIONS.get(form, [])
    if len(edges) != len(parts)-1 or not set(edges) <= ALLOWED:
        raise ValueError("invalid relations for " + form)
    node = {"head": parts[-1]}
    for modifier, relation in reversed(list(zip(parts, edges))):
        node = {"modifier": modifier, "relation": relation, "head": node}
    return dict(WORDS[form], ipa=ipa(form), structure=node,
                opposite=OPPOSITES.get(form), examples=list(dict.fromkeys(EXAMPLES[form])),
                corpus_count=len(EXAMPLES[form]))


if __name__ == "__main__":
    for word in sys.argv[1:] or WORDS:
        print(json.dumps(analyze(word), ensure_ascii=False))
