# v1.0 · Engineering validation / 工程验证

The [release standard](../spec/v1.0.md) includes the scope marker and cross-runtime tests. Run the commands below on the release tag for current figures. For earlier results check out the corresponding historical tag.

| Input | Count |
|---|---:|
| Parallel examples | 176 |
| Distinct R identifiers in examples | 238 |
| UTF-8 bytes across examples | 2,893 |
| Complete wire bytes across examples | 1,998 |
| Generated translation combinations, before overlap with examples | 2,424 |

The [study protocol](STUDY.md) separates blind listening, inference and immediate recall from automated tests. There are no participant results in this release. Generated syntax exercises are excluded from the corpus. Index-only byte totals exclude explicit boundaries and literals.

1.0 测试不代表真人学习效果。例句中的英汉译文仅作参考。练习句为程序生成，不计入自然语料。

## Historical v0.8 inventory check · 词典评估

Run from the repository root.

```sh
python3 -m tools.report
python3 -m tools.inventory > /tmp/luma-confusions.tsv
python3 -m tools.meaning > /tmp/luma-entries.jsonl
python3 -m unittest discover -s tests -v
```

| Metric | v0.5 | v0.8 |
|---|---:|---:|
| Registered roots | 1,024 | 2,048 |
| Compounds | 32 | 32 |
| Parallel examples | 64 | 128 |
| Roots seen in those examples | 101 | 202 |
| UTF-8 payload bytes | 1,138 | 1,990 |
| Letter codec bytes including literal frames | 801 | 1,378 |

The corpora differ. Compare sizes **within** a column. The 6-, 11- and 12-bit counters omit word boundaries and literal clauses, so they cannot serve as full text compression figures. These samples do not estimate AI token counts, classroom recall or general usage frequency.

**Allocation.** Keep R0000–R1023 and C0000–C0031 fixed. Order unseen two-syllable candidates of cost at most four by a seeded SHA-256 key. From the first 48 remaining candidates minimize, in order, same-domain confusion neighbours, all confusion neighbours, first-syllable usage and length. Break ties by pool order. The test regenerates R1024–R2047 from the domain sequence. This is a reproducible heuristic, not a pronunciation study.

**Review queue.** The inventory command lists pairs differing by a single substitution in a provisional sound group. Inspect same-domain pairs first. The JSONL export includes IPA, IDs, domain, translations, structure, opposites, corpus counts and examples. Select rows with an empty examples array for writing practice. Review meanings independently before treating glosses as definitions.

旧版条目以 v0.5.0 的整行摘要核对，含音标、类别和英汉释义。新增词根使用固定排序和近音惩罚分配，程序可重建。v0.8 的 128 条例句只覆盖 202 个词根，另有 1,846 个没有语境例句。候选近音词供人工听辨，不能把碰撞数当成误听率。两版语料不同，不能据表判断语言效率随版本提升。
