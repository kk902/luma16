# v0.9 · Pilot protocol / 小规模试测

Open the [study page](https://kk902.github.io/luma16/#study) or docs/index.html#study offline. Use headphones, the same device and a quiet room. Choose one UI language before starting. Participation is optional. No microphone or account is used. Results stay in memory until the page changes. Exporting a JSON file does not send it anywhere.

| Task | Design | Limits |
|---|---|---|
| Listening | Eight two-choice trials. A or B assigned per session. Choice order and target randomized. Clock starts after the last completed playback. | Synthesized with one voice. Set A draws on the 16-letter lexicon. Set B substitutes b/d/g/r on matched items. This tests selected contrasts only. |
| Compound comprehension | Eight four-choice trials with component hints. | Run before vocabulary exposure. No guarantee a participant has never seen a word. |
| Immediate recall | Study eight root–gloss pairs, then choose meanings from four options. | Self-paced exposure. Record study time separately. This measures recognition, not production. |

A research coordinator may collect voluntarily submitted exports, designate one first attempt per person per task and run `python3 -m tools.study path/to/*.json`. The tool checks item types, answer sets for listening, duplicate items and durations. It recomputes correct counts from choices, grouped by task, UI language and audio set. It cannot verify authorship or prevent repeat participation. Avoid committing raw exports.

在安静环境下使用同一设备，记录学习时间和是否接触过词表。听辨 A/B 组仅改变部分音位，B 组拼写不是新标准。记忆测试由参与者自行控制学习时长。点击下载才生成本地文件。仅在同意后收集并汇总首次作答，不能从界面语言推断母语。

## Open research

No human data are bundled. Before reporting comparative learning or fluency, recruit independent speakers, counterbalance items and tasks, match training time, test spoken production, and repeat after 1, 7 and 30 days. Report missing responses, absolute counts and uncertainty. Do not combine automated or repeated test sessions with participant data.

目前没有真人实测结论。跨语言表达速度、口音适应、延迟记忆、未见词自由猜义和 AI 模型成本仍需独立研究。

Listening exports identify the recording set. The scorer keeps older eSpeak results (legacy) separate from Kokoro (kokoro-sara-1) the sustained phoneme set (phones-2) and the new female voice (female-3). 录音更换前后的听辨成绩分开统计。
