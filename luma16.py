"""Luma16 v1.0 reference grammar and binary codec, Python 3.9+."""
import argparse
import csv
import json
import re
from pathlib import Path

from grammar import Parser, flatten

__version__ = "1.0.0"
ROOT = Path(__file__).resolve().parent
LETTERS = "aeiouptkmnslwyhf"
WORD = re.compile(rf"[{LETTERS}]+(?:-[{LETTERS}]+)*")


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
    return Parser(sentence, WORDS).parse()


def render(tree):
    sentence = " ".join(flatten(tree))
    if parse(sentence) != tree:
        raise ValueError("noncanonical syntax tree")
    return sentence


def encode(sentence):
    """Each root has a continuation bit, a 7-bit length and packed letters."""
    parse(sentence)
    if "@" in sentence or "#" in sentence:
        return b"\x00\x05" + sentence.encode("utf-8")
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
    if data.startswith(b"\x00\x05"):
        sentence = data[2:].decode("utf-8")
        if encode(sentence) != data:
            raise ValueError("noncanonical literal frame")
        return sentence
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
    cli.add_argument("--version", action="version", version=__version__)
    cli.add_argument("action", choices=["parse", "encode", "decode", "lookup", "search"])
    cli.add_argument("text", help="quoted clause, hexadecimal bytes or dictionary form")
    args = cli.parse_args()
    try:
        if args.action == "decode":
            print(decode(bytes.fromhex(args.text)))
        elif args.action == "encode":
            print(encode(args.text).hex())
        else:
            if args.action == "search":
                q = args.text.casefold()
                result = [row for row in WORDS.values() if any(
                    q in row[key].casefold() for key in ("form", "en", "zh", "id"))]
            elif args.action == "lookup":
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
