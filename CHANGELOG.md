# Luma16 1.0.0

[Learning studio](https://kk902.github.io/luma16/) · [Specification](https://github.com/kk902/luma16/blob/v1.0.0/spec/v1.0.md)

- Keep the 2,048 roots and 32 compounds from v0.8. Add **u** to close a quoted or embedded clause explicitly.
- Type a sentence or paste hex in the browser lab. Python and JavaScript are cross-checked against the same cases.
- Explore 176 bilingual examples, controlled past/present/future patterns, separate syntax drills and a local JSON Lines interface.
- Run optional listening, meaning and recall pilots. Results stay local. Human learnability and translation beyond controlled patterns remain open.

## Downloads / 下载说明

**offline.zip** — Extract the entire archive and open index.html. 解压整个离线包后打开 index.html。

**data.zip** — Dictionary, examples, rules, syntax drills, standard and interchange vectors. 词典、对照例句、生成规则、练习句、语言规范及互操作向量按来源分开存放。

**SHA256SUMS** — Checksums for both archives. 可用 shasum -a 256 -c SHA256SUMS 校验两个压缩包。

The source package includes the Python CLI and build tools. Run python3 -m tools.bundle to rebuild the two archives.
