# Study offline · 离线学习

Open [docs/index.html](../docs/index.html) in a browser after cloning. The static site needs no login, API key or external fonts. Its eight lessons use the parallel corpus. The daily multiple-choice drill saves the set of nouns answered correctly in local browser storage when available. Use the Lab to inspect the scope and serialized bytes of a new sentence or a corpus sample. The audio is synthetic.

下载项目后直接打开 docs/index.html。程序只在浏览器本地记录界面语言和答对过的名词。课程按场景组织，翻译页只匹配语料和已支持的句型。实验室提供合成音和完整例句编码。清除站点数据会重置进度。

Edit the lesson sequence in units.tsv, then run these commands from the repository root.

```sh
python3 -m tools.site
python3 -m tools.site --check
node --check docs/app.js
```

Do not edit generated data.js by hand. The publishing directory contains only static files, including a generated copy of the pronunciation drill.

[Voluntary pilot protocol](../benchmarks/STUDY.md) · [Live grammar and byte decoder](https://kk902.github.io/luma16/#lab)
