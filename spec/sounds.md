# Sound inventory and experiments · 音系实验

The [letter table](v0.1.md) is unchanged. Listen to the [synthetic drill](../audio/syllables.wav) in row order. The IPA is authoritative. Recordings use eSpeak NG in phoneme mode with the Spanish phoneme table and the [Luma female voice](../audio/luma-female). The teaching clips sustain each vowel without a following word. Check particularly /h w j/ with human listeners before using these clips as teaching standards.

按行从左到右听合成练习音。以音标为准，音频尚未经过母语背景各异的听者校准。允许轻微送气和元音音长差异，保留音节数和辅音区别。每个词根首音节重读，词间可短停，分句间长停，相邻元音不合并。

```
 a  e  i  o  u
pa pe pi po pu
ta te ti to tu
ka ke ki ko ku
ma me mi mo mu
na ne ni no nu
sa se si so su
la le li lo lu
wa we wi wo wu
ya ye yi yo yu
ha he hi ho hu
fa fe fi fo fu
```

Run `python3 -m tools.sounds mi ta > candidates.tsv` to rank 3,600 forms by keystrokes plus penalties for repetition (6), vowel hiatus (5) and yi/wu (8). The final column measures distance to the nearest supplied form. An insertion/deletion costs 2, a substitution costs 2 or 1 within a provisional confusion group. The groups are hypotheses. Regenerate with espeakng-loader 0.2.4, numpy 1.26 and scipy 1.13. Run `python3 -m tools.audio`, `python3 -m tools.site` and `python3 -m tools.check_vowels`. The last command checks nine short windows in each sustained vowel against voice-specific F1 and F2 ranges, allowing at most one outlier per clip. The measurements do not verify consonant accuracy or human comprehension.

女声使用固定音素和低抖动设置，音节末尾逐渐减弱。五个独立元音保持口型稳定。a 不滑到 i，e 是单元音 /e/，不要念成 /ei/，i 只发 /i/。检查裸元音时覆盖首尾，检查辅音开头的音节时只分析后段。词典逐音节播放适合跟读，不能表示连读和整词重音。

| letters | vowels | syllables including bare vowels | two syllables | fixed bits per letter |
|---:|---:|---:|---:|---:|
|16|5|60|3600|4|
|20|5|80|6400|5|
|32|5|140|19600|5|

This comparison assumes every consonant combines with every vowel. Keep 16 for compatibility pending recall and listening tests.

## Index frames · 索引帧

`tools.packed.pack(indices, width)` and `unpack(bytes)` encode index lists, not text. Header is version 1 (one byte), bit width (one byte), item count (four bytes big endian). Values are MSB first, zero padded on the right. Width 6 uses the table above starting at zero, reserving 60–63. Width 11 or 12 holds root indices, independent of dictionary availability. Preserve the dictionary version separately. Keep using the 4-bit [text codec](v0.1.md) for complete clauses.

索引帧单独存音节或词根编号，不能恢复词界。计算空间时要计入六字节头和填充。三种宽度均有边界测试。
