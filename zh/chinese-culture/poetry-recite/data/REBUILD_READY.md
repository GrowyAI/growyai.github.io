# 音频重生成 · 出发前检查与清单（2026-12-10）

> 记录检查结果、已生成批次与待重生成清单。进度：小学经典、初中必背全部（含七上补做、将/骑纠正补做）已生成并替换；仅剩高中必背，见第三节。

## 一、检查结论

| 项目 | 结果 |
| --- | --- |
| 正文逐字修正落盘 | 1330 / 1330 现值一致，0 不符 |
| header 修正落盘 | 16 / 16 现值一致，0 不符 |
| 返工队列重算 | 496 段 / 180 篇（已按用户口径排除小学必背；sha `276ec263…`） |
| 队列段文件存在性 | 全部存在；清单引用音频 0 缺失 |
| 重切点合规 | 108 需重切段，切点全部落在标点后，0 落在助词后 |
| 读音抽查 | 随机 12 条，现值全部等于确认读音（含变调「一/不」、通假「亡＝无」、专名「行辈 háng」等） |
| 前端速率归一化 | `app.js` 按段取 `baseRate`：旧智宇 0.8 / 新亲和 1.0，逐段可用 |
| 音频预检 | `src/test_audio_preflight.py` 12 项全 PASS |
| 切分规则统一 | 初中/高中/小学经典走 `chunk_rule.py`；小学必背不重生成音频 |

## 二、准备动作（本轮已做）

1. `generate_audio.py` 补齐段级重生成：`--parts intro|line<N>|vern|all`（须配 `--ids`）+ `--dry-run`，空跑验证通过。
   - 小学必背实际不重生成音频，此能力仅为工具完备，不在本次队列中使用。
2. `build_rework_queue.py` 按用户 2026-12-10 口径排除小学必背（`poems.json`）：
   - 既有智宇 501003 大模型音频质量过关，大模型已自行处理多音字；拼音修正只用于 UI 显示。
3. 段数口径：`段数` 是去重后的 (id, part)；`来源命中` 是一段可能同时被多音字与重切命中，两者不可相加。

## 三、重生成清单与进度

### 本轮已完成：小学经典（2026-12-10）

- 正文 17 段 / 8 篇（亲和女声 0）已生成并替换：两件宝 1、乌鸦喝水 2、匆匆 2、少年闰土 3、母鸡 1、燕子 2、猫 3、白鹅 3。
- 其中重切段 9 段：猫 3、白鹅 2、少年闰土 2、匆匆 2。
- 解说 `vern` 重切 3 篇：乌鸦喝水 2→1、燕子 3→2、匆匆 3→2。
- 落花生 `p5上_0` 的 `intro` **未重生成**：智宇 501003 资源包已耗尽（`UnsupportedOperation.PkgExhausted`），旧音频保留；标题拼音补齐只影响 UI 显示。
- 生成前备份：`C:\Users\kelly\AppData\Local\Temp\poetry_audio_backup.bqn7rc`（75 个音频文件）。新音频 20 段 / 32 个文件全部存在且无误。

### 本轮已完成：初中必背七上（2026-12-10）

- 正文 41 段 / 15 篇（亲和女声 0 / 1.0x / 16k）已生成并替换，0 失败：
  - 次北固山下 2、小圣施威降大圣 5、穿井得一人 1、杞人忧天 5、行军九日思长安故园 1、夜上受降城闻笛 2、秋词·其一 1、十一月四日风雨大作·其二 1、闻王昌龄左迁龙标遥有此寄 1、咏雪 1、陈太丘与友期行 1、论语十二章 12、梅岭三章 4、诫子书 1、狼 3。
- 重切 5 段（小圣施威降大圣 line2 3→2；陈太丘与友期行 line0 2→1，旧 p1 已 prune）。
- 生成前备份：`C:\Users\kelly\AppData\Local\Temp\j7u_audio_backup.VnHaHP`（112 个音频文件）。新音频 51 个文件全部存在、无空文件、duration 正常。
- `index.html` 已重建，内嵌清单与 `audio_manifest.json` 完全一致（330 篇），全站缺失音频 0。

### 本轮已完成：初中必背全量 170 段（2026-12-10）

- 按用户指令「170 段都生成；无音频经典暂时保持无音频」执行：`rework_queue` 的 169 段（七下 22 / 八上 34 / 八下 40 / 九上 46 / 九下 26 / 七上 line2 1）+ 《狼》line0 补做，共 **170 段 / 90 篇**，0 失败。
- 《狼》两处「担」：line0（担中肉尽）本轮补做，line2（弛担持刀、麦场/场主）随队列重生成；line0 此前在七上批次已完成，但补注音在先、重生成在后，故强制补做。
- 音色亲和女声 0 / 1.0x / 16k；`vern` 解说段按用户确认**不动**（用户试听后确认默认读音正确，本批次 0 个 vern 段）。
- 纠错（15:31）：批次日志显示首次运行实际只生成《狼》line2——line0 被七上旧完成记录挡掉。已单独执行 `generate_audio_junior.py --ids j7上_9 --parts line0` 补做；SSML `ph="dan4"`，TTS 字幕复核「担 dan4」，line0.mp3 与 manifest 已更新。
- 生成前备份：`C:\Users\kelly\AppData\Local\Temp\junior170_audio_backup_l4epcndr`（90 篇 / 633 个音频文件 + `audio_manifest.json`）。
- 生成脚本：`data/run_junior_rework_batch.py`（按篇+段调用 `generate_audio_junior.py --ids --parts`，成功后写 `rework_done.json`）；日志 `data/junior_rework_batch.log` / `data/junior_rework_batch_stdout.log`。
- 核验：170/170 段有清单 segment、0 空文件、0 音色异常；初中补注音 32 处现值全部一致；`intro` 1 段（《浣溪沙·一曲新词酒一杯》j8上_63）已重做，标题「曲 qǔ」拼音随正文注入生效。201 个音频文件变更，`vern` 改动 0。
- `index.html` 已重建，内嵌清单与 `audio_manifest.json` 完全一致（330 篇）；`test_audio_preflight.py` 12 项全 PASS。
- 生成前队列 466 段 → 生成后 **297 段 / 67 篇**（全部为高中必背）。

### 本轮已完成：将/骑读音纠正后的初中补做（2026-12-10）

- 用户追问《木兰诗》「燕山胡骑」与「将军百战死」。根因：`骑` 在 pypinyin 中只有 `qí`，从未进候选表；「将军」整词曾误判为 `jiàng`。
- 修正口径：整词「将军」`jiāng jūn`（27 条），「大将军」及「将士/遣将/楚将」等仍 `jiàng`；古诗文名词「轻骑/胡骑/候骑/车骑/千骑/铁骑」等 14 条改 `jì`。
- 初中 **16 段 / 11 篇**强制段级重生成，0 失败；`vern` 解说段不动。清单 `data/force_junior_parts.json`，命令 `run_junior_rework_batch.py --force`。
- `run_junior_rework_batch.py` 修复旧 done 记录挡住强制补做的 bug：`--force` 只对 force 清单生效，不影响其余队列。
- TTS 字幕复核：《狼》「担」`dan4`、木兰诗「胡骑」`ji4`、「将军」`jiang1`。`j8上_53 line1` 整段过长，额外字幕复核请求被 TTS 拒绝；该段已由生成脚本按 140 字规则切分成功，不影响已落盘音频。
- 高中新增 2 段入队：`h必上_7 line17`、`h选中_50 line5`。队列 297 → **299 段 / 67 篇**。`index.html` 已重建，预检 12 项 PASS。未 commit。
- 用户又指出《木兰诗》解说分段停顿：`j7下_22 vern` 旧清单 offset 0/120/240/360/480 是固定 120 字切分，切在「她」「像飞一样」「女儿」「十二年」中间；`resplit_plan.json` 原来只收正文，没覆盖 vern，所以不在队列。已 `--parts vern` 按新规则重切 0/119/224/355/456（全部句号后），5 段全部重生成。
- 同时发现解说规则 `polyphones_vernacular.json` 的「将军→jiàng」是旧误判：TTS 字幕复核旧解说 `jiang4`，与用户口径及汉典/国语辞典 `jiāng jūn` 不符。规则已改 `jiāng`；木兰诗解说重生成后字幕复核 `jiang1`。受影响的 7 篇初中解说（咏雪、小圣施威降大圣、周亚夫军细柳、陈涉世家、白雪歌送武判官归京、渔家傲·秋思、木兰诗）已随本轮全部重做；小学必背《出塞》1 篇按用户本轮「先不生成音频」指令未动。

- 追加追问「著我旧时裳」：数据原已标 `cháng`，TTS 字幕复核 `chang2`；权威资料（南方+/百度百科/光明网）确认古诗中「裳」指下衣读 `cháng`，现代汉语复合词「衣裳」才读 `yī shang`。已强制重生成 `j7下_22 line5`，新文件 duration/size 与旧版完全一致（23070ms / 91584B），说明音频本来就按 `cháng` 合成；若仍听到 `shang`，是浏览器缓存，硬刷新即可。

### 剩余队列（299 段 / 67 篇）

| 语料 | 段数 | 篇数 | 来源命中（多音字新/旧/重切） |
| --- | ---: | ---: | --- |
| 高中必背 | 299 | 67 | 280 / 35 / 76 |
| **合计** | **299** | **67** | **280 / 35 / 76** |

- 初中经典 / 高中经典无音频（按用户 2026-12-10 口径暂不生成）；小学必背不重生成音频。

### 已提交（2026-12-10 dfc6a3e）

- 初中必背 63 篇解说按现行 `chunk_rule` 全部重做完成（62 篇批次 + 木兰诗单独），切分一致性复核 0 不符；音频预检 12 项 PASS。
- 同时入库：将/骑/大将军读音决策、旧时裳复核、重做脚本与返工台账、索引重建。提交范围仅 poetry-recite，未含 solar-terms / timeline-evidence / audio-candidates。

### 待生成清单（2026-12-10 全量切分复核后，8 段）—— 已全部生成完成 ✅

> 用户抽查观沧海/曹刿论战等通过后，于 2026-12-10 16:55 授权生成。8 段已全部生成，切分复核 0 不符、音频预检 PASS，index.html 已重建。
>
> 生成方式：小学 5 篇 + 落花生走 `run_primary_vern_rework.py`；出塞 g4上_57 原脚本 `generate_audio.py`（智宇）报 `PkgExhausted` 额度耗尽，改用临时脚本 `regen_chusai_vern.py`（免费档 G.make_client + junior.build_segment）单独重做 vern（正文不碰，段内写 voice=0/baseRate=1.0）；邹忌 line2、木兰诗 vern 走 `generate_audio_junior.py --parts`。
>
> 木兰诗生成中触发 `读音不符 卷 应 juan 实 jvan4`：`base_py()` 只归一了 üe→ve，缺 üan→van；已在 `generate_audio_junior.py` 的 `base_py` 补 `juan/jvan、quan/qvan、xuan/xvan` 归一化后重跑成功（规则本身读音 juàn 正确，仅校验器转写差异）。

> 用 `python data/<script> --ids <id> --parts <part> --dry-run` 先验证，再去掉 `--dry-run` 生成。

| 语料 | id / 篇名 | 段 | 现状 → 目标 | 原因 | 生成脚本 |
| --- | --- | --- | --- | --- | --- |
| 小学经典 | p5上_0 落花生 | vern | 切点 120 → 102（2→2 段） | 固定 120 字硬切，落在句中 | `generate_audio_primary_prose.py` |
| 小学经典 | pP_在天晴了的时候 | vern | 切点 120 → 106 | 同上 | `generate_audio_primary_prose.py` |
| 小学经典 | pP_母鸡 | vern | 切点 120 → 102 | 同上 | `generate_audio_primary_prose.py` |
| 小学经典 | pP_猫 | vern | 切点 120 → 134 | 同上 | `generate_audio_primary_prose.py` |
| 小学经典 | pP_白鹅 | vern | 切点 120 → 109 | 同上 | `generate_audio_primary_prose.py` |
| 小学必背 | g4上_57 出塞 | vern | 1 段读音「将军 jiāng」 | 解说读音规则更新；正文不重生成 | `generate_audio.py` |
| 初中必背 | j9上_96 邹忌讽齐王纳谏 | line2 | 122 字 2 段 → 1 段 | 新发现遗漏：《邹忌》line2 仍是旧的 120 字硬切（part 0/120），≤140 字应整段 | `generate_audio_junior.py` |
| 初中必背 | j7下_22 木兰诗 | vern | 2 处读音 | 解说「军书一卷卷」读 juǎn 应为 juàn、「哪只是雄/雌」读 zhǐ 应为 zhī；规则已加，音频未重生成 | `generate_audio_junior.py --ids j7下_22 --parts vern` |

- 一键脚本：`run_primary_vern_rework.py` 已覆盖上表小学 6 篇（ vern，含出塞），dry-run 通过；`j9上_96 line2`、`j7下_22 vern` 需单独执行。
- 说明：小学必背 123 篇正文音频**永不重生成**（智宇 501003 质量过关），出塞此处仅重做解说 vern 的「将军」读音。

#### 木兰诗读音核查（2026-12-10 用户提出，TTS 字幕复核）

| 位置 | 字 | 现状 | 结论 | 处理 |
| --- | --- | --- | --- | --- |
| 正文「著我旧时裳」 | 裳 | 语料标 cháng，字幕 chang2 | 正确，古诗「裳」=下衣读 cháng；「衣裳」白话复合词才读 shang | 不改 |
| 解说「军书一卷卷」 | 卷 | 字幕 juan2/juan3 | 错，名词「书卷」应 juàn | 加规则 `一卷`→`卷` juàn、`卷都有`→`卷` juàn（两个卷全覆盖）；已 TTS 复核 jvan4 |
| 解说「哪只是雄/雌」 | 只 | 字幕 zhi3 | 错，量词应 zhī | 加规则 `哪只`→`只` zhī（两处全覆盖）；已 TTS 复核 zhi1 |

- 规则写入 `data/polyphones_vernacular.json`（+3 条）。副作用检查：「烟卷都拿不住」仍读 juǎn（未误伤）、核舟记「一卷手卷」读 juàn（正确）。
- 规则只影响**后续生成**；木兰诗 vern 旧音频仍是错读，需按上表重生成后才生效。
- 前端同批改动：标题改「中小学古诗文/精选课文」与返回同行、返回主页→返回；搜索改为跨全部六个板块匹配（有搜索词时忽略年级分组，命中其它板块自动切换）。已重建 index.html，回归测试 5 项 + 音频预检 12 项 PASS（前端由用户自行测）。未 commit。

### 解说 vern 全量切分校准（2026-12-10 16:10 起）

- 用户改口径：vern 覆盖切分部分，凡有切分问题的解说都要重生成；此前「解说不重生成」不再适用。
- 扫描 260 篇已有 vern 音频：193 篇 offset 与现行 `chunk_rule` 一致，67 篇不一致；其中初中必背 63 篇（含木兰诗）、小学经典 5 篇、小学必背 1 篇（将军命中）。
- 本轮在用户 16:10 「先不生成音频」消息到达前，初中 **62 篇 / 186 旧段**已批量重生成完成（木兰诗另已单独重做），0 失败；脚本 `data/run_vern_rework_batch.py`，日志 `data/vern_rework_batch.log`。核验：63 篇命中篇目 offset 全部与现行规则一致。
- 小学经典 5 篇（在天晴了的时候、母鸡、猫、白鹅、落花生）与小学必背《出塞》1 篇**本轮未生成**，按用户新指令暂停，清单留在 `run_primary_vern_rework.py` 待执行。
- `index.html` 已重建（内嵌清单同步），`test_audio_preflight.py` 12 项 PASS。未 commit/push。

### 读音校准追加

- 「大将军」此前按部分词典标 `dà jiàng jūn`，与整词「将军」`jiāng` 不一致；用户追问后统一为 `jiāng`，`AUDIT_CHAR_将_decisions.json` 已改并落盘（鸿门宴 1 处）。「将士/遣将/楚将/使之将」仍 `jiàng`。
- 用户问《小石潭记》「心乐之」是否 `yuè`：核查为 `lè`（意动「以……为乐」），百度百科/教材注释/多份注音均标 `lè`；`yuè` 只用于音乐义。语料现值已是 `lè`，不改。

### 长段重切重点（用户记得的「断掉位置不好」）

- 规则：≤140 字整段；>140 字在第 100–140 字窗口找第一个句号后切。
- 已有音频需重切 108 段 / 53 篇 / 24,903 字；切出段最长 139 字。
- 之前最典型的「平添了｜许多生趣」（切点落助词后 ~490ms 空白）已因整段 ≤140 字而消失。

## 四、口径已定 / 待拍板

- **已定**：小学必背不重生成音频。智宇 501003 大模型音频质量过关，大模型已自行处理多音字；逐字修正只更新 UI 注音。
- **已定（用户 2026-12-10）**：解说 `vern` 音频只重做「按段切位置不佳」的段，多音字命中暂不做。
  - 小学经典 3 篇重切 vern 已随本轮重生成（乌鸦喝水 / 燕子 / 匆匆）。
  - `vern` = vernacular，即语料 `vernacular` 字段的白话讲解/总结朗读音频，在 `audio_manifest.json` 作为文章的 `vern` 段；UI 不显示其拼音。
  - dry-run 全量 363 篇将插入 174 个 phoneme，命中 45 篇；这部分暂不重生成。

## 五、生成命令模板

```bash
cd <poetry-recite>/data
# 小学经典（本轮已完成，后续备用）
python generate_audio_primary_prose.py --ids <id> --parts line<N> --dry-run
# 初中必背
python generate_audio_junior.py --ids <id> --parts line<N> --dry-run
# 高中必背
python generate_audio_senior.py --ids <id> --parts line<N> --dry-run
# 解说 vern（仅当决定重生成时；小学必背不在此列）
python generate_audio_junior.py --ids <id> --parts vern --dry-run
```
