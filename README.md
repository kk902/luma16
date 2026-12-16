# Luma16

[Download v1.0](https://github.com/kk902/luma16/releases/tag/v1.0.0) · [Live parser](https://kk902.github.io/luma16/#lab) · [Listening and recall](https://kk902.github.io/luma16/#study)

Try **yu sena ke ta ama mi u ka** in the lab. Remove **u** to move the question inside the embedded clause. Compare the question fields in the two trees.

[Open learning studio](https://kk902.github.io/luma16/) · [Offline guide](lessons/README.md) · [Project outline](plans/PROJECT.zh-CN.md) · [Evaluation](benchmarks/README.md)

**v1.0** ships a stable core, eight bilingual lessons and [controlled translation](spec/bridge.md). The browser runs locally. Translation matches examples and selected patterns. The Python interface also returns token glosses for unfamiliar grammatical sentences.

[中文](README.zh-CN.md) · [Specification](spec/v1.0.md) · [Dictionary](dictionary/words.tsv) · [Contribute](CONTRIBUTING.md)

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

The [parallel corpus](corpus/examples.tsv) has 176 examples. The dictionary contains 2,048 roots, 32 compounds and one boundary marker. Try combining **lesa** (learn), **tika** (teach) and **huma** (person).

## A first conversation

| Ask | Reply |
|---|---|
| **me yu nosa li ki** · What is your name? | **me mi nosa li @Lin** · My name is Lin. |
| **yu kama ki** · What do you want? | **mi kama tuli lita aku** · I want two litres of water. |
| **mo wani feta lofi** · When does the train arrive? | **mo #18:30 feta fu lofi** · At 18:30. |

[Pronunciation drill](spec/sounds.md) · [Compound trees](spec/meaning.md) · [Formal grammar](spec/grammar.ebnf) · [Roadmap](ROADMAP.md)

## Run locally

Python 3.9+ with the standard library. Run from the repository root.

```sh
python3 -m tools.bridge translate "我们将喝茶吗？" --lang zh
python3 -m tools.bridge translate "Will we drink tea?" --lang en
python3 -m tools.bridge meaning "mi sena ke yu ama mi"
python3 luma16.py lookup tika-huma
python3 luma16.py search 火山
python3 luma16.py parse "se yu kama aku mi fu pana aku"
python3 -m tools.meaning luma-tika-huma
python3 -m tools.report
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

The parser checks word order and dictionary membership. It handles coordination, conditions, reported speech, relative clauses, questions, commands and passive voice. It does not translate arbitrary text or judge meaning. A cat can read a book as far as the parser is concerned.

## What we want to measure

The 1.0 codec uses 16 letters so two letter codes fit in a byte. Boundaries and padding cost space. Compare a complete message with UTF-8 before claiming savings. Learning speed, listening accuracy and model token counts remain open questions. See the [experiment plan](CONTRIBUTING.md#experiments).

[MIT license](LICENSE) · [Compatibility policy](spec/v1.0.md)
