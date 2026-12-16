# Luma16

[在线学习站](https://kk902.github.io/luma16/) · [全部项目大纲](plans/PROJECT.zh-CN.md) · [版本路线图](ROADMAP.md) · [实测结果](benchmarks/README.md)

**v0.8** 提供 8 节双语课程、词典、跟读和练习。[翻译工具](spec/bridge.md)支持对照语料和受控句型。其他合规句子可用 Python 查看逐词释义。网站也可以[离线使用](lessons/README.md)。

[English](README.md) · [双语规范](spec/v0.8.md) · [词典](dictionary/words.tsv) · [参与贡献](CONTRIBUTING.md)

**16 个字母，一门供人和 AI 使用的实验性开放语言。**

看完前三句，试着猜猜第四句。

| Luma16 | 中文 |
|---|---|
| mi ama yu | 我爱你。 |
| yu ama mi ka | 你爱我吗？ |
| mi pa luki fali-mona | 我看见了火山。 |
| yu pa luki fali-mona ka | ？ |

<details>
<summary>查看答案</summary>

你看见火山了吗？**pa** 表示过去，句尾的 **ka** 表示疑问。**fali**（火）修饰 **mona**（山）。

</details>

## 用一句话掌握语序

先写主语、动词、宾语。方括号中的成分可以省略，顺序固定。

```text
主语  [过去/将来]  [否定]  [进行]  动词   宾语       [疑问]
yu    pa           no      tu      sula   luma-puka  ka
你    当时         没有    正在    读     语言教材    吗
```

新词的中心在右边。学会 **lesa**（学习）、**tika**（教）、**huma**（人），就能看懂 **lesa-huma**（学习者）和 **tika-huma**（老师）。

v0.8 收录 2,048 个基础词根、32 个复合词和 [128 条英汉对照例句](corpus/examples.tsv)。普通词使用词典拼写，词间一个空格，句末不加标点。专名用 @，数值用 #。

## 试着开口

| 问 | 答 |
|---|---|
| **me yu nosa li ki** · 你叫什么名字？ | **me mi nosa li @Lin** · 我的名字是林。 |
| **yu kama ki** · 你想要什么？ | **mi kama tuli lita aku** · 我想要两升水。 |
| **mo wani feta lofi** · 火车什么时候到？ | **mo #18:30 feta fu lofi** · 十八点半到。 |

[发音练习](spec/sounds.md) · [构词分析](spec/meaning.md) · [形式语法](spec/grammar.ebnf) · [路线图](ROADMAP.md)

## 本地运行

在仓库根目录执行，需要 Python 3.9 或更高版本，无需安装依赖。依次演示查词、解析、编码、解码和测试。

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

程序会把句子解析成 JSON 字段，保留原词，方便其他程序读取。它检查词汇和语序，支持条件、因果、被动、祈使、引语和嵌套从句，无法判断语义是否合理或自动翻译自由文本。

## 为什么先试 16 个字母

每个字母能用 4 位表示。词界和补位仍有开销，要比较整句才知道能省多少空间。学习速度、听辨准确率和模型消耗的 token 数都需要单独测试。欢迎按[实验计划](CONTRIBUTING.md#experiments)提交结果。

v0.8.0 为实验版本，词表和编码可能调整。仓库采用 [MIT 许可证](LICENSE)。
