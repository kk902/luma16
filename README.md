# Luma16

[中文](README.zh-CN.md) · [Specification](spec/v0.1.md) · [Dictionary](dictionary/words.tsv) · [Contribute](CONTRIBUTING.md)

**16 letters. One language. For humans and AI.**

Luma16 is an experimental open language. Try reading the first three sentences, then guess the fourth.

| Luma16 | English | 中文 |
|---|---|---|
| mi ama yu | I love you. | 我爱你。 |
| yu ama mi ka | Do you love me? | 你爱我吗？ |
| mi pa luki fali-mona | I saw a volcano. | 我看见了火山。 |
| yu pa luki fali-mona ka | ? | ? |

<details>
<summary>Check your answer</summary>

Did you see a volcano? 你看见火山了吗？

**pa** marks the past and **ka** asks a yes/no question. **fali** (fire) modifies **mona** (mountain).

</details>

## Build a sentence

Use lowercase letters `a e i o u p t k m n s l w y h f`. Start with a subject, verb and object. Add optional particles in the order below.

```text
subject  [past/future]  [negative]  [ongoing]  verb  object     [question]
yu        pa             no          tu        sula  luma-puka   ka
you       past           not         ongoing   read  textbook    ?
```

The [parallel corpus](corpus/examples.tsv) has 16 examples. The first dictionary has 40 simple forms and 8 compounds. Try combining **lesa** (learn), **tika** (teach) and **huma** (person).

## Run locally

Python 3.9+ with the standard library. Run from the repository root.

```sh
python3 luma16.py lookup tika-huma
python3 luma16.py parse "yu pa luki fali-mona ka"
python3 luma16.py encode "mi ama yu"
python3 luma16.py decode 028203080002d4
python3 -m unittest discover -s tests -v
```

## Use it in software

```python
from luma16 import parse, render

tree = parse("mi ama yu")
tree["question"] = "ka"
assert render(tree) == "mi ama yu ka"
```

The parser checks word order and dictionary membership. It accepts one canonical transitive clause. It does not translate arbitrary text or judge meaning. A cat can read a book as far as the parser is concerned.

## What we want to measure

The v0.1.0 prototype uses 16 letters so two letter codes fit in a byte. Boundaries and padding cost space. Compare a complete message with UTF-8 before claiming savings. Learning speed, listening accuracy and model token counts remain open questions. See the [experiment plan](CONTRIBUTING.md#experiments).

[MIT license](LICENSE) · Experimental vocabulary and wire format may change before 1.0.
