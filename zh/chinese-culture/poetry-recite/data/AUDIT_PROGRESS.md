# 多音字逐字穷举校对 · 结论（2026-12-14 收口）

> 逐批流水（1478 行）已归档至 `archive/AUDIT_PROGRESS.md`，本页只保留方法与最终结论。最新权威状态见 `REBUILD_READY.md`。

## 方法

- 逐字穷举范围：六大语料的正文 `lines[].text` + 标题/朝代/作者 header。
- 候选来源：`pypinyin` 全量比对 + 未注音多音字补漏 + 用户试听反馈。
- 精确定位键：`(id, li, i, ch, old)`；幂等应用 `apply_char_decisions.py`，`new` 匹配跳过、`old` 不符整文件报错。
- TTS 用 `<phoneme alphabet="py" ph="...">` 强制注音，字幕 `Subtitles.Text/Phoneme` 复核实际读音。

## 结论

- **决策总量**：约 1490 条逐字决策（`AUDIT_CHAR_*` 1489 + `AUDIT_HEADER_*` 3），100% 固化进六语料；决策表已归档 `archive/decisions/`，3 个读取脚本（`apply_char_decisions.py` / `apply_header_decisions.py` / `build_rework_queue.py` / `scan_vern_audio_rules.py`）已兼容归档路径。
- **专项处置**（均有决策留痕并已落盘）：
  - 「将」整词 `jiāng jūn`（将军/大将军）48 条；「将士/楚将/遣将/使之将」仍 `jiàng`。
  - 古诗文名词「轻骑/胡骑/候骑/车骑/千骑/铁骑」14 条 `jì`（pypinyin 单音表漏此读音）。
  - 「旧时裳」`cháng`（古诗衣裙义）；白话「衣裳」仍 `shang`。
  - 《小石潭记》「心乐之」`lè`（意动「以……为乐」），不改。
  - Header：汉乐府 `yuè`、出塞 `sài`、鹿柴 `zhài`、清平乐 `yuè`、曾几 `Zēng Jī`、查慎行 `zhā` 等。
- **读音校验归一化**：TTS 字幕把 ü 写作 v（yue→yve、juan→jvan、quan→qvan、xuan→xvan），`base_py()` 已归一，避免误报。
- **音频联动**：所有错读段已段级重生成（小学必背正文按旧智宇音色已过关不重做）；切分按 `chunk_rule.py` 重排；详见 `REBUILD_READY.md`。

## 遗留

- 解说/总结（363 篇）未逐字注音，只靠少量锚点规则 + TTS 默认读音（用户 2026-12-09 确认暂缓，大白话容错高）。
