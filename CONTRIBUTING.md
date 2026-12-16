# Contributing · 参与贡献

Start with a small change. A useful first contribution is a sentence that tests a confusing distinction.

1. Check [the spec](spec/v1.0.md). Discuss changes to particles, the alphabet or the byte format in an issue with a concrete example and migration plan.
2. Add a unique form and two glosses to [words.tsv](dictionary/words.tsv). Keep literal tabs. Register the roots before adding a compound.
3. Add a natural example in [examples.tsv](corpus/examples.tsv). Include English and Chinese translations. Explain possible alternate readings in the pull request.
4. Run `python3 -m unittest discover -s tests -v`. For grammar changes include both accepted and rejected examples. Update both READMEs when changing the quick start.

可以从补充一条易混淆的例句开始。修改词典时用制表符分列，先登记词根，再加复合词。附上英汉译文，说明可能的歧义。修改语法或编码时，先讨论兼容性，补齐正反测试并运行上面的命令。

## Experiments

The next milestone is a reproducible comparison of 16 and 20 letters before expanding the vocabulary. Keep the meanings, sentence order and training time the same. Publish the word lists, script and aggregate results. Separate observations from predictions.

| Question | Measurement |
|---|---|
| Can people distinguish the sounds? | Report misheard word pairs by native language and listening conditions. |
| Can learners remember them? | Compare immediate and next-day recall with the same practice time. |
| How long are messages? | Count syllables, UTF-8 bytes and complete binary payloads separately. |
| How do models handle them? | Record tokenizer name and version, token counts and accuracy on held-out sentences. |

下一阶段先对照 16 和 20 个字母。控制语义、语序和练习时间，分别比较听错率、次日记忆率、音节数、字节数、模型分词和理解正确率。分享材料、脚本和汇总结果，不上传未经同意的个人录音或身份信息。

## Dictionary checklist · 词典检查

Append a unique R or C identifier. Record the domain as a two-character string, keeping leading zeros. Use the IPA returned by `tools.sounds.ipa`. For each compound add a matching row in `dictionary/relations.tsv`. Keep one row per antonym pair. When extending an inventory, update the expected counts in tests and both READMEs. Run `python3 -m tools.report` to check how many roots actually occur in examples.

保留已发布编号，分类前导零不能省略。新复合词同时登记构词关系，反义词对只填一次。改动词典规模时同步改测试和双语说明。不要把程序生成的造句测试计入人工例句。

## Versioned changes

[Full project outline](plans/PROJECT.zh-CN.md) · [LEP template](plans/LEP.md) · [Site build](lessons/README.md)

Keep published IDs stable. When editing corpus or dictionary data, regenerate the site with `python3 -m tools.site` before testing. Use the proposal template for changes to published forms, grammar, encoding or semantic packets.
