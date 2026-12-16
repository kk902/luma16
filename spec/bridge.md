# v1.0 · Language tools / 程序接口

Run at repository root with Python 3.9+. No network or API key is required.

```sh
python3 -m tools.bridge translate "我们将喝茶吗？" --lang zh
python3 -m tools.bridge translate "Will we drink tea?" --lang en
python3 -m tools.bridge translate "pi fu inu luwe ka"
python3 -m tools.bridge tokens "mi luki fali-mona"
python3 -m tools.bridge meaning "se yu kama aku mi fu pana aku"
python3 -m tools.bridge compose "puka contents tomo"
```

**Translation.** The three columns are Luma16, English and Chinese. Parallel examples have priority for the same source and Luma form. Controlled templates combine subjects, selected verb/object pairs, past or future tense, negation and questions. Matching a template is not evidence of fluency. Multiple Luma readings return options. Other valid Luma sentences return token glosses. Unsupported Chinese or English raises ValueError.

**翻译范围。** corpus 来自对照语料，rule 是受控模板，ambiguous 返回多个候选，gloss 只列出逐词含义。Luma16 输入保留大小写、空格和字面量。英汉输入忽略末尾常见标点，问句由词序或“吗”等标记区分。任意自由文本不在支持范围内。

```python
from tools.bridge import meaning, restore, compose
packet = meaning("mi sena ke yu ama mi")
assert restore(packet) == "mi sena ke yu ama mi"
proposal = compose("pomi", "contents", "tomo")
assert not proposal["registered"]
```

**Interchange.** Schema luma16/1 keeps the parser's exact scope and replaces words by versioned IDs. This lexical tree keeps voice and syntactic roles. It does not infer intent. Preserve the release tag with exported packets. The tokenizer returns root IDs and syllables rather than model-specific token counts. Compound proposals are local, never modify the dictionary and are rejected by the parser until registered.

**程序交换。** 使用相同词表版本才能还原。每个分句的时态、否定、语态和疑问各自保留。结构树不判断事实真伪或指代对象。新增复合词仅生成候选，不能覆盖已有释义。
