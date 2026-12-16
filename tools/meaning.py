"""Explicit compound analyses. Relations are read from left to right."""
import json
import sys
from luma16 import WORDS, read_table
from tools.sounds import ipa

RELATIONS = {r["form"]: r["relations"].split(",")
             for r in read_table("dictionary/relations.tsv")}
ALLOWED = set("source contents purpose agent topic material location part quality instrument patient time opposite".split())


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
    return dict(WORDS[form], ipa=ipa(form), structure=node)


if __name__ == "__main__":
    for word in sys.argv[1:] or WORDS:
        print(json.dumps(analyze(word), ensure_ascii=False))
