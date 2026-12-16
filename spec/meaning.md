# Concept model · 语义结构

[32 domains](../dictionary/categories.tsv) classify meanings independently of sound. A spelling is a lookup key in a versioned dictionary. Keep different senses separate when ambiguity matters. A new compound needs a head noun, an explicit relation for each modifier and a gloss. If the same form suggests two meanings, add a distinguishing root or write a phrase.

同一领域的词不必读得相似。复合词以最右侧名词为中心，按从右向左的顺序组合。关系表中每一个标签对应其左侧起算的同位置词根。未登记组合不自动推断。比如 **puka-tomo** 约定为图书馆，书店应另加销售含义的词根。

| relation | modifier describes |
|---|---|
| source / contents | origin or characteristic output / what is held |
| purpose / agent | intended use / action performed by head |
| topic / material | subject matter / substance |
| location / time | place / time |
| part / quality | component / property |
| instrument / patient | tool used / entity affected |
| opposite | concept reversed |

Run `python3 -m tools.meaning luma-tika-huma`. The outer topic is **luma**. The inner agent relation links **tika** to **huma**. Omit arguments to export the complete dictionary as UTF-8 JSON Lines. These labels represent published interpretations, not an automatic semantic classifier.
