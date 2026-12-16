"""Luma16 v0.1 reference grammar and binary codec, Python 3.9+."""
import argparse
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LETTERS = "aeiouptkmnslwyhf"
WORD = re.compile(rf"[{LETTERS}]+(?:-[{LETTERS}]+)*")
FIELDS = ("subject", "tense", "negation", "aspect", "verb", "object", "question")
NOMINAL = {"noun", "pronoun"}


def read_table(path):
    with (ROOT / path).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def load_words():
    words = {}
    for row in read_table("dictionary/words.tsv"):
        word = row["form"]
        if word in words or not WORD.fullmatch(word):
            raise ValueError(f"duplicate or invalid form: {word!r}")
        words[word] = row
    return words


WORDS = load_words()


def parse(sentence):
    """Validate a canonical clause. Each value is a surface form or None."""
    tokens = sentence.split(" ")
    for word in tokens:
        if word not in WORDS:
            raise ValueError(f"unknown word: {word!r}")
    result = dict.fromkeys(FIELDS)
    index = 0
    for slot in FIELDS:
        kinds = NOMINAL if slot in ("subject", "object") else {slot}
        if index < len(tokens) and WORDS[tokens[index]]["kind"] in kinds:
            result[slot] = tokens[index]
            index += 1
        elif slot in ("subject", "verb", "object"):
            raise ValueError(f"expected {slot} at word {index + 1}")
    if index != len(tokens):
        raise ValueError(f"unexpected word: {tokens[index]!r}")
    return result


def render(tree):
    """Serialize a validated parse without silently dropping fields."""
    if set(tree) != set(FIELDS):
        raise ValueError("invalid fields")
    sentence = " ".join(tree[key] for key in FIELDS if tree[key] is not None)
    if parse(sentence) != tree:
        raise ValueError("invalid slot values")
    return sentence


def encode(sentence):
    """Each root has a continuation bit, a 7-bit length and packed letters."""
    parse(sentence)
    data = bytearray()
    for token in sentence.split(" "):
        parts = token.split("-")
        for i, part in enumerate(parts):
            if len(part) > 127:
                raise ValueError("root too long")
            data.append(len(part) | (128 if i + 1 < len(parts) else 0))
            digits = [LETTERS.index(c) for c in part]
            if len(digits) % 2:
                digits.append(0)
            for j in range(0, len(digits), 2):
                data.append(digits[j] * 16 + digits[j + 1])
    return bytes(data)


def decode(data):
    pieces = []
    pos = 0
    while pos < len(data):
        header = data[pos]
        pos += 1
        size = header & 127
        end = pos + (size + 1) // 2
        if not size or end > len(data):
            raise ValueError("empty or truncated root")
        if size % 2 and data[end - 1] & 15:
            raise ValueError("nonzero padding")
        root = "".join(LETTERS[b >> 4] + LETTERS[b & 15] for b in data[pos:end])
        pieces.append(root[:size])
        if header & 128:
            if end == len(data):
                raise ValueError("missing compound component")
            pieces.append("-")
        elif end < len(data):
            pieces.append(" ")
        pos = end
    sentence = "".join(pieces)
    parse(sentence)
    return sentence


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=["parse", "encode", "decode", "lookup"])
    cli.add_argument("text", help="quoted clause, hexadecimal bytes or dictionary form")
    args = cli.parse_args()
    try:
        if args.action == "decode":
            print(decode(bytes.fromhex(args.text)))
        elif args.action == "encode":
            print(encode(args.text).hex())
        else:
            if args.action == "lookup":
                if args.text not in WORDS:
                    raise ValueError("unknown dictionary form")
                result = WORDS[args.text]
            else:
                result = parse(args.text)
            print(json.dumps(result, ensure_ascii=False, indent=2))
    except ValueError as error:
        cli.error(str(error))


if __name__ == "__main__":
    main()
