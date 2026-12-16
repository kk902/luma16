"""Offline Luma16 interchange. Run python3 -m tools.bridge --help."""
import argparse
import json
from functools import lru_cache
from itertools import product

from luma16 import WORDS, parse, read_table, render
from tools.meaning import RELATIONS, ALLOWED
from tools.sounds import split

BY_ID = {row["id"]: w for w, row in WORDS.items()}
LANGS = ("luma", "zh", "en")


def tokens(text):
    parse(text)
    return [{"form": w, "id": WORDS[w]["id"],
             "roots": [WORDS[r]["id"] for r in w.split("-")],
             "syllables": [split(r) for r in w.split("-")]}
            if w in WORDS else {"literal": w} for w in text.split()]


def _map_tree(node, mapping):
    if isinstance(node, dict):
        return {key: _map_tree(value, mapping) for key, value in node.items()}
    if isinstance(node, list):
        return [_map_tree(value, mapping) for value in node]
    if node is None or (isinstance(node, str) and node.startswith(("@", "#"))):
        return node
    if not isinstance(node, str) or node not in mapping:
        raise ValueError("unknown token or ID")
    return mapping[node]


def meaning(text):
    tree = parse(text)
    return {"schema": "luma16/1", "tree": _map_tree(tree, {w: r["id"] for w, r in WORDS.items()})}


def restore(packet):
    if not isinstance(packet, dict) or set(packet) != {"schema", "tree"} or packet["schema"] != "luma16/1":
        raise ValueError("invalid semantic packet")
    return render(_map_tree(packet["tree"], BY_ID))


def compose(modifier, relation, head):
    if relation not in ALLOWED or WORDS.get(modifier, {}).get("kind") not in ("noun", "verb"):
        raise ValueError("expected a noun/verb modifier and a known relation")
    if "-" in modifier or WORDS.get(head, {}).get("kind") != "noun":
        raise ValueError("expected a single root and a noun head")
    form = modifier + "-" + head
    edges = [relation] + RELATIONS.get(head, [])
    if form in WORDS and edges != RELATIONS[form]:
        raise ValueError("relation conflicts with registered meaning")
    return dict(form=form, relations=edges, registered=form in WORDS,
                entry=WORDS.get(form))


# Closed verb/object sets prevent arbitrary cross-products such as drinking a door.
FRAMES = {
    "inu": "aku kafe luwe", "eta": "pomi hafi nami", "leha": "pomi puka kafe luwe hafi",
    "kama": "aku kafe luwe pomi puka hafi", "sula": "puka nuta-puka luma-puka",
    "tama": "yupu puka", "mehi": "yupu puka", "lesa": "luma",
    "sami": "mi yu", "nifa": "mi yu", "ama": "mi yu", "yuya": "kafe luwe pomi",
}
ARTICLES = {"pomi": "an apple", "puka": "the book", "luma": "a language",
            "nuta-puka": "the dictionary", "luma-puka": "the language textbook",
            "yupu": "the door", "mi": "me"}
SUBJECTS = {"mi": "I", "yu": "you", "pi": "we", "si": "they"}


def patterns():
    for (v, objects), (s, subject), future, negative, question in product(
            FRAMES.items(), SUBJECTS.items(), (False, True), (False, True), (False, True)):
        for obj in objects.split():
            if s == obj:
                continue
            luma = " ".join(filter(None, [s, future and "fu", negative and "no", v,
                                           obj, question and "ka"]))
            aux = "will" if future else "do" if negative or question else ""
            prefix = [aux, subject] if question else [subject, aux]
            en = " ".join(filter(None, prefix + [negative and "not", WORDS[v]["en"],
                                                   ARTICLES.get(obj, WORDS[obj]["en"])]))
            zh = (WORDS[s]["zh"] + ("将" if future else "") + ("不" if negative else "")
                  + WORDS[v]["zh"] + WORDS[obj]["zh"] + ("吗？" if question else "。"))
            yield dict(luma=luma, en=en[0].upper() + en[1:] + ("?" if question else "."), zh=zh)


def normalized(value, lang):
    if lang == "luma":
        return value
    return value.strip().casefold().rstrip(".!?。！？")


@lru_cache(maxsize=3)
def index(lang):
    if lang not in LANGS:
        raise ValueError("unsupported language")
    result = {}
    for source, rows in [("corpus", read_table("corpus/examples.tsv")), ("rule", patterns())]:
        for row in rows:
            key = normalized(row[lang], lang)
            result.setdefault(key, {}).setdefault(row["luma"], dict(row, source=source))
    return result


def translate(text, lang="luma"):
    hits = index(lang).get(normalized(text, lang), {})
    if len(hits) > 1:
        return dict(source="ambiguous", options=list(hits.values()))
    if hits:
        return dict(next(iter(hits.values())))
    if lang != "luma":
        raise ValueError("outside the supported corpus and controlled patterns")
    parse(text)
    return dict(source="gloss", luma=text, tokens=[
        {k: WORDS[w][k] for k in ("form", "en", "zh")} if w in WORDS else {"literal": w}
        for w in text.split()])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("translate", "tokens", "meaning", "restore", "compose"))
    cli.add_argument("text")
    cli.add_argument("--lang", choices=LANGS, default="luma")
    args = cli.parse_args()
    try:
        if args.action == "translate":
            result = translate(args.text, args.lang)
        elif args.action == "restore":
            result = restore(json.loads(args.text))
        elif args.action == "compose":
            parts = args.text.split()
            if len(parts) != 3:
                raise ValueError("use 'modifier relation head'")
            result = compose(*parts)
        else:
            result = (meaning if args.action == "meaning" else tokens)(args.text)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except ValueError as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
