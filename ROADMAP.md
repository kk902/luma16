# Roadmap · 开发路线

[项目总纲与验收指标](plans/PROJECT.zh-CN.md) · [LEP template](plans/LEP.md)

| Stage | Deliverable | Status |
|---|---|---|
| 0.1 | Original seven-slot clauses and letter codec | released |
| 0.2 | Candidate enumeration, phonetic cost, synthetic audio, index frames | implemented |
| 0.3 | Domain register and explicit compound trees | implemented |
| 0.4 | 256 starter roots with IDs and IPA | implemented |
| 0.5 | 1,024 roots, clause grammar, parallel examples, diagnostics | experimental |
| 0.6 | [Controlled translation, scoped IDs and tokenization](spec/bridge.md) | implemented |
| 0.7 | [Eight lessons and a searchable learning site](lessons/README.md) | implemented |
| 0.8 | [2,048-root inventory and diagnostics](benchmarks/README.md) | experimental |
| 0.9 | [Listening, compound and recall trials](benchmarks/STUDY.md) | pilot tools released, human study open |
| 1.0 | [Freeze core identifiers, grammar and interoperability rules](spec/v1.0.md) | stable core |

## Open research after 1.0

1. Collect blinded listening data for confusable pairs and compare 16 vs 20 letters with identical concept sets. The current distance penalties are provisional.
2. Review the glosses with independent speakers. Add natural examples for roots missing from the parallel corpus and distinguish argument roles.
3. Test unseen compounds and report guesses before showing the glossary. Review remaining ambiguities after introducing the optional **u** boundary.
4. Publish aggregate results and revise the [experiment plan](CONTRIBUTING.md#experiments). No time-to-fluency or token savings claim follows from the current tests.

下一步先做听辨与学习实验、补全自然例句、审校词义和从句作用域。候选打分、合成音频和测试集通过情况都不能证明学习速度或现实交流覆盖率。
