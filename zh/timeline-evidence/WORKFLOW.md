# Baby 段经验沉淀与后续流程（timeline-evidence）

> **现行标准看 `PROCESS.md`（2026-12-17 定稿）**。本文件是历史沉淀与决策存档，记录旧流程、踩坑与各阶段讨论。两者冲突时以 `PROCESS.md` 为准。扩展新年龄段直接从 `PROCESS.md` 第一步开始照做。

生成时间：Baby 段（204 篇 / 7,106 条）全部完成后。
用途：给 Toddler / Preschool / School 等后续年龄段复用，减少重复摸索和返工。

---

## 零、v2 两轮制流程（2026-12-15 用户定，现行；以下第一~九节为旧流程存档）

**根因**：旧流程边收录边翻译——我按语义单元写中文，脚本却按标点句取 en，两者不是同一单位，导致 en 脱离上下文读不懂、中文信息外溢。事后查找修补不可靠（比值粗筛只抓长度异常，抓不到语义错位）。用户结论：**一次做太多做不好，拆成两轮**。

**新流程（强制，2026-12-15 再修正）**：
- **禁止用脚本做筛选/截取**：不要切句后靠 `start~end` 自动匹配，也不要事后查找修补。用户明确要求：**自己读原文，自己截取并抄写到目标文件**。
- **第一轮只收英文，不翻译**：逐篇读 `raw/aap/<stage>/<module>/<slug>.raw.json` 的 `body_en`；人工判断哪些是完整、可独立读懂、家长用得上的结论/建议；把该英文结论**原样抄写**到 `raw/en/<stage>/<module>/<slug>.raw.json`。`zh=""`。
- **收录判断当场完成**：残句、标题串、超长表格噪声、答案已经不需要原文支撑的空泛句，一律不收；不要先收录再筛。
- **第二轮单独翻译**：只看第一轮抄写好的 en 节选逐条翻，不改 en、不改边界 → 不可能错位。
- **数据隔离**：新数据放 `raw/en/`，旧的 `raw/aap/` 全部暂存不动，待后续统一删除。
- **试点**：Preschool 段用该流程重做。Baby / Toddler 暂不动。
- **已生成的 v2 文件如来自脚本切片，必须按本规则人工重写**，不能只做局部修补。
- **独立可读性判断（2026-12-15 最终规则，覆盖早前"单句完整就不补"）**：标准是**整段能否独立读懂**，不是单句有无主谓宾。条目不能为了短而切掉指代对象。以下情况必须把原文整段并入同一条（连续子串，不概括、不改写）：
  - 以 `This/That/It`、`The tests`、`In either case`、`As you do`、`If so` 等开头，**指代对象未被收录**的悬空句（如 `This is because she uses her body...`、`That means that even if your child favors foods...`、`That means that even if...`）。
  - 条件/结论被切开：`If the answer is yes...` / `If not...` 若 `the answer` 指的问句不在本条，就把问句+条件+结论合成一条。典型：ready-to-read 的 4 问 + yes + no，原 3 条合为 1 条。
  - 被切成无主语裸项的列表（如 `4 Year Olds Can:` 后 `Tell you...`/`Ask you...` 单列），把整段列表合为一条。
  - **只有成分缺失导致句子不成立**才另做补全（补 `a bike`、补 `Simon Says`），保留 `en_source` + `en_patch`。
  - 自带结论、指代对象就在句内的句子（如 `Make reading fun, not forced`）保持单条，不动。
- **禁止概括插入**：不要为了"更清楚"把原文多个句子压成短语（如把 4 个问句概括成 `questions about letters, books, writing, and story time`）——这是改写，不是补全。曾误做 16 条，已全部撤回。合并只能抄原文连续子串。
- **补全后保留双字段**：`en`（补全后）、`en_source`（原文原句，可在 `body_en` 核到）、`en_patch`（说明）。
- **v2 校验规则**：无 `en_patch` 的条目，`en` 必须是 `body_en` 子串；有 `en_patch` 的条目，`en_source` 必须是 `body_en` 子串。Preschool 25 篇 / 468 条：2 条补全，全量校验通过。
- **年龄字段规则（2026-12-16 用户定，强制）**：只有 Baby / Toddler 用 `age_months`（月龄，发育速率按月算）。Preschool 及以上家长按"几岁/几年级"理解，改用 `age_label` + `age_years`，删除 `age_months`。
  - `age_label` = 原文年龄/年级措辞，英文原样（如 `preschoolers`、`3 to 4 years`、`kindergarten`、`grades K-2`、`teens`）。优先级：条目 `en` 显式措辞 > 文章标题 > 模块默认（`preschoolers` / `school-age`）。
  - `age_years` = `[min, max]`，**仅原文明确给出数字时填**，否则 `[]`。不把推断的月龄除以 12 硬填。
  -  Baby / Toddler 旧数据保留 `age_months`，不动。Preschool 25 篇 2026-12-16 已同步迁移。

> 注意：以下第一~九节描述的是旧流程（含翻译），**已被本节取代**，仅作历史存档与踩坑参考。

---

## 一、目标锚点（别跑偏）

最终目标：**升级 `0–18 岁发展时间线`，让每一条能力/建议都有权威来源可追溯。**

- 当前阶段 = 只做**结构化原始素材**，不做卡片、不改原站点文件。
- 粒度 = **一句英文原文 = 一条记录**。字段：`en`（真实原文子串）、`zh`（中文转述）、`age_months`、`domain`、`kind`。
- 铁律 = **无法在正文逐句核到的不纳入，宁缺毋滥**。`en` 必须是 `body_en` 的精确子串。
- 铁律2 = **单条必须独立读懂**（2026-12-15 用户定）：`en` 不能是脱离上下文就读不懂的标点残句（如 `That's right`）。中文按语义单元写宽了时，`en` 必须跨句扩到覆盖中文全部信息的语义块；不允许中文信息外溢而 en 只截单句。
- 隔离 = 所有产物只在 `zh/timeline-evidence/`，`zh/timeline.html` / `zh/index.html` 零改动。

---

## 二、一轮的标准动作（照做即可）

1. **抓骨架**：`fetch_batch_sub.py`（输入 `.cache/sub_urls.json`）或 `fetch_article.py`（单篇）→ `raw/aap/<stage>/<module>/<slug>.raw.json`。
2. **导出编号句子**：`scripts/sentences.py` 切句，输出到 `.cache/sent_batches/<batch>.txt`。
3. **分块读取**：大文件（如 sleep 第一批）一次性读取会被安全层拦截，用 Read 工具的 offset/limit 分块。
4. **写紧凑标注**：`.cache/ann4/<slug>.txt`（Preschool 起用 `.cache/ann_preschool/`），格式 `n|age|domain|kind|zh[|value]`；跳过用 `#skip: 原因`；顶部可写 `#verification: full_text`。
   - **en 切片 `||start~end`（第 7 列）**：脚本先在当前句内找起止短语（里程碑长列表按领域拆条用此模式）；找不到则**自动跨句**——在全文按 n 附近窗口定位起止短语，用于把 en 扩成能独立读懂的语义块。跨句定位只做**等长引号归一化**（保留原文弯引号，避免手抄直引号匹配失败），故 en 仍是正文精确子串。
   - 中文按语义写、en 按标点切是越界根源（Toddler 3 条、Preschool 15 条同因）。写标注时就检查：中文的每个信息点在 en 里都有对应，en 脱离上下文能读懂。例：`11|48-60|TOY|FACT|没错，每天陪4岁女儿练3小时…|core||does that mean that spending 3 hours a day~…athlete? That's right`。
5. **合并**：`python scripts/annotate_compact.py <slug> <标注文件>`。写完标注**一定要跑合并**，否则 raw 仍是 0 items。
6. **校验**（每批必做）：
   - 英文摘录一致性：`en` 归一化后（NFKC、软连字符、零宽字符、中英文引号）必须在 `body_en` 中；
   - `domain` / `kind` 词表合法；
   - 中文残留英文扫描（专业缩写/品牌/口诀括注保留，其余属翻译问题）。
7. **统计**：`raw_stats.py` 或临时脚本 → 更新该阶段 `*_STATS.md`。

**节奏**：一轮 10–20 篇，merge 后立即校验，别攒到最后。

---

## 三、工具链（已稳定，直接复用）

| 脚本 | 作用 | 关键用法 |
|---|---|---|
| `fetch_article.py` | 单篇抓取 | `python fetch_article.py <url> <stage> <module> <slug>` |
| `fetch_batch_sub.py` | 批量按 URL 清单抓 | 读 `.cache/sub_urls.json` |
| `sentences.py` | 切句编号 | `from sentences import sentences`，返回句子列表 |
| `annotate_compact.py` | 紧凑标注回填 | `python annotate_compact.py <slug> <txt>` |
| `raw_stats.py` | 统计 | 按模块聚合 |

**词表**：
- domain：MOVE / HEALTH / SES / VA / MEDIA / LANG / SAFE / COG / ST / TOY / SLEEP / NUTR / MED / MISC / CLOTH
- kind：DESC / ADVICE / MILE / FACT / TOY / SAFETY / WARN
- 注意：`MILE` 是 kind，**不是** domain。

---

## 四、数据分层：哪些跟"发展时间线"关系不大

把 Baby 段 204 篇按"能否直接构成时间线条目"分三层：

| 层 | 定义 | 文章 | 条目 | 占比 |
|---|---|---:|---:|---:|
| **A 核心** | 发展事实/里程碑/能力，直接构成时间线条目 | 51 | 1,781 | 25.1% |
| **B 支撑** | 安全、警示信号、健康习惯、家长参与，可挂"提示/注意" | 49 | 1,863 | 26.2% |
| **C 弱相关** | 护理操作、家长自身、产品购买、医疗流程 | 104 | 3,462 | 48.7% |

**A 层**（要重点抓）：development 全模块、growth、behavior、newborn 里的反射/意识/行为、preemie 的矫正月龄与里程碑、辅食引入与进食能力、睡眠阶段与睡整夜、出牙与牙齿里程碑。

**B 层**（按需抓）：安全睡眠全系列、安抚哭闹、警示信号、筛查、黄疸/便便等家长高频健康问答、家长参与对发展的影响。

**C 层细分**（跟"发展"关联弱，见下）：

| C 层子类 | 文章 | 条目 | 典型内容 |
|---|---:|---:|---|
| 哺乳操作 | 42 | 1,341 | 吸奶器清洁、母乳储存、职场挤奶、堵奶、追奶、断奶 |
| 护理操作/皮肤 | 19 | 621 | 洗澡、剪指甲、脐带护理、尿布疹、胎记、防晒 |
| 早产/NICU 流程 | 15 | 544 | NICU 团队、出院检查、居家吸氧、再住院、随访 |
| 配方/奶瓶/营养补充 | 14 | 490 | 选奶粉、买奶瓶、BPA、维生素/铁剂、配方粉冲调 |
| 其他 | 14 | 466 | 穿衣、产后恢复、双胞胎喂养、样例菜单、新生儿外观 |

---

## 五、筛选原则（用户已确认，下一阶段起执行）

**"全面"的准确含义**：不遗漏 **AAP 值得家长知道的重要内容**。全面是相对于"家长需要自己做判断"这个范围而言的——在这个范围内穷尽，在范围外不留。因此"去专业医疗"和"去低频"不是对全面的背离，而是同一个标准的两次应用。产品大概率会做成育儿速查，所以家长高频的护理内容仍要收录，但只收核心。

**规则 1 — 专业医疗只留话题+原文链接，不记条目。**
判断标准：**"家长能自己做什么"留内容，"只有医生才能判断"只留链接。**

| 只留话题+链接 | 仍留内容 |
|---|---|
| preemie / NICU 全部（27 篇） | SIDS 安全睡眠（全民行为建议，非医疗操作） |
| 睡眠呼吸暂停检测、家用呼吸监护仪 | 黄疸/便便颜色（家长高频"正不正常"） |
| 新生儿筛查、脉搏血氧、NEC、居家吸氧、再住院 | 发烧/腹泻的"何时就医信号" |

反直觉提醒：安全睡眠看似医疗，实为行为建议，必须留；早产儿营养强化剂看似日常，实为专业判断，只留链接。

**规则 2 — 只收核心，用"决策点筛选法"判断。**
判断标准：家长在什么时刻会问这个？**要不要就医 / 要不要买 / 怎么做 / 正不正常**。回答不了具体决策的就是噪声。
例：哺乳 1,341 条 → 核心集中在衔乳含接、奶量判断、涨奶堵奶乳腺炎、储存解冻与职场挤奶、断奶时机、用药安全、初乳与免疫；约 10 来篇、每篇 3–5 条，**30–50 条足够**。避孕、情趣、追奶、乳头穿孔等低频话题留链接。

**实习小结（已更新）**：原始素材是"候选池"不是"成品"，但**规则明确不允许收录的内容必须完全删除**，不保留条目，也不保留"话题+链接"占位——留着占位就是对规则的妥协。2026-12-14 已按此标准清理 Baby：52 篇专业医疗/低频文章（1,729 条）连同 raw JSON 与标注缓存一并删除，raw 从 204 篇 / 7,106 条降为 152 篇 / 5,377 条。Toddler 起按新规则抓，起步即省近半工作量。

---

## 六、下一年龄段操作要点

1. **先分级再抓**：拿到 URL 清单后按 A/B/C 打标签；A 全做、B 按需、C 按上面两条规则筛——专业医疗与低频话题只留链接。
2. **别贪多**：Baby 一个阶段就 7,106 条，0–18 岁全做会非常大。分层是必要条件，不是可选项。
3. **翻译先准后顺**：逐条对齐原文，宁可生硬。中文润色统一留到卡片阶段前一轮做（**待办，到时提醒**）。
4. **每批即校验**：不要等全做完再查一致性，6 条早期错误就是攒出来的。
5. **保留 link_only**：正文只有视频/信息图/外链的，标 `link_only` 即可，不用硬凑条目。

---

## 七、踩过的坑（别再犯）

- 误改 `zh/timeline.html` / `zh/index.html` → 已还原，原型一律放 `timeline-evidence/`。
- 早期把"0–1 岁"当一个格子 → 改为条目自带 `age_months` 区间的连续时间轴，细分到 0-1 / 1-3 / 3-6 月。
- `sentences.py` 正则 `\u0001` 转义出错 → 用 `chr()` 构造哨兵；footer 切割要在压缩空白**之前**做。
- 6 条早期 `en` 不是原文子串（凭记忆填的）→ 改为正文真实子串，中文保留。
- `preemie-milestones.txt` 把 `MILE` 当 domain → 改为 `MISC`。
- 标注写完忘记 merge → 必须跑 `annotate_compact.py`。
- 大 batch 文件一次性读取被安全层拦截 → Read 分块。
- 中文混英文词（flutter、normally 等）→ 扫描修正；专业缩写保留。
- **中英不对齐**（Toddler 3 条、Preschool 15 条，同一根因）：中文按语义单元写、en 按标点单句切 → en 脱离上下文读不懂（如 `That's right`），或中文信息外溢到相邻句。修法：**en 用 `||start~end` 从正文自动切片**（禁止手抄，手抄会因零宽字符/破折号后空格/弯引号失败），跨句时用"等长引号归一化"定位；让 en 覆盖中文全部信息，而不是砍中文。校验：en 归一化后须为 `body_en` 子串；**比值粗筛**（中文字符数÷英文词数 >2.2）比旧的">1.8×且>50字"更严——旧阈值有 50 字门槛，会漏掉短句越界。注意短句（如 `Learn first aid and CPR`）比值虚高属误报，需人工判断。
- **里程碑多条共用一个 en**（Toddler 遗留，Preschool 起修正）：里程碑长列表拆成运动/精细/语言/认知/社交多条时，Toddler 让多条中文共用整段 en（中文说精细、en 却是运动开头，不可逐句核实）。Preschool 起用 `||start~end` 切片给每条配对应 en。
- **正文在第二个 rtestate-field 块**（Preschool 的 `sexual-behaviors-young-children`）：常规 `parse()` 正则取到第一个空块，导致 body_en=0。修法：抓所有 `class="ms-rtestate-field"` 块，取最长的一个。
- **紧凑标注行尾别多写 `|`**：value 字段后不加竖线，否则报 `bad value 'useful|'`。含切片的行用 `||` 分隔，结尾是 endPhrase 不是竖线。

---

## Baby / Toddler 重做方案（2026-12-16 用户确认方向，暂缓执行）

**背景**：Baby/Toddler 在标准定清楚之前完成，产物存在逐句代码切片、作者署名串、标题串、指代残句（`They are signs of...`）、`n=None`、旧译生硬等系统性问题。用户一度考虑全部放弃重抓。

**结论**：正文层复用，条目层重做。**不重新抓取正文。**

- 保留 `raw/aap/baby|toddler/**` 全部正文（152+56 篇，`body_en` 完整、0 空），**不动**。
- 废弃现有 items（5,377 + 1,149 条）与旧中文，按第零节 v2 两轮制重做第一轮：人工逐篇读 `body_en`、人工抄完整语义单元、`zh=""`。
- 收录判断、字段体系、校验规则全部对齐 Preschool/School/Teen（完整语义单元、`en` 为正文子串、编号连续、不收专业医疗/低频）。
- **年龄字段待确认**：现行规则 Baby/Toddler 用 `age_months`（月龄更精确）；上轮提议五段统一 `age_label`+`age_years`（一套逻辑通吃）。执行前由用户拍板，避免返工。
- 工作量：208 篇，约等于 4.6 个 Teen 段。

**暂缓原因**：方向未验证前不投入大工程。先用 Preschool/School/Teen 三段（干净、同标准）做速查 MVP，审查信息组织与呈现效果；确认方向后再重做 Baby/Toddler，全段统一。

---

## 八、待办

- [x] **Preschool 中文润色第二轮完成**（2026-12-17）：468 条逐条改写，更直白通顺、意思不变；第一轮译文保留在 `zh_round1` 字段 + `.cache/preschool_zh_round1/` + `.cache/preschool_raw_snapshot_round1/`，润色稿 `.cache/preschool_zh_round2/`，写回脚本 `scripts/write_preschool_zh_round2.py`。en 未改、全部为正文子串，校验通过。
- [ ] Baby 旧译润色 / School、Teen 翻译润色（如需，到卡片阶段前做）。
- [ ] Baby 条目级精简与 `core`/`useful` 评级：72 篇 `core` 逐条筛（2,390 → ~600）、80 篇 `keep` 超长篇精简，与 Toddler 对齐（卡片阶段前）。
- [x] Toddler（56 篇 / 1,149 条）、Preschool（25 篇 / 690 条）已完成。
- [x] School 段 stage1（纯英文）完成：41 篇 / 595 条，见 `raw/aap/SCHOOL_STATS.md`。第二轮翻译待做。
- [x] Teen 段 stage1（纯英文）完成：45 篇 / 398 条，见 `raw/aap/TEEN_STATS.md`。第二轮翻译待做。
- [x] **0–18 岁全阶段 stage1（英文抓取）完成**：Baby 152 篇/5,377 条 · Toddler 56 篇/1,149 条 · Preschool 25 篇/468 条 · School 41 篇/595 条 · Teen 45 篇/398 条。Preschool zh 已完成两轮翻译（468 条），School/Teen zh 空；三段 en 均为正文子串、编号连续；Baby/Toddler 为旧流程产物，待重做。
- [x] **Preschool 第一轮翻译完成**（2026-12-16）：25 篇 / 468 条全部逐条翻译，`zh` 写回 `raw/en/preschool/**`；zh 非空 468/468，en 未改且全为正文子串，无残留英文词（STI 等专业缩写保留）。见 `PRESCHOOL_STATS.md`。
- [x] **Preschool 速查 MVP 已建并迭代**（2026-12-17）：`mvp/index.html` 单页 + `mvp/data.js`（file:// 直接打开）。
  - 筛选改为下拉：领域、类型；年龄按整岁筛选（默认 4 岁，滑杆/输入 3–5 岁，步长 1；输入 3.5 归入 3 岁档，因 AAP `3-year-old` = 满 3 岁至未满 4 岁）。通用条目恒显示，标注年龄段含所选整岁才显示；可切「不限年龄」。Baby/Toddler 段将来按月龄，分别按各自数据源颗粒度做。
  - 默认只显示核心要点；辅助内容需手动开「显示辅助内容」（用户 2026-12-17 倾向：只展示对家长有意义的内容）。
  - 人工判定 16 条重复表述，raw 加 `dup_of`/`dup_reason` 不删原文，MVP 打包跳过；清单 `raw/aap/PRESCHOOL_DUPES.md`，脚本 `scripts/mark_preschool_dupes.py`。
  - post-processing 合并（2026-12-17，用户指出条目过细）：52 组 / 63 条并入相邻条目，2 条纯引导句删除，3 条补出未收录先行句；脚本 `scripts/merge_preschool_items.py`（幂等），明细 `raw/aap/PRESCHOOL_MERGE_LOG.md`。原文不删，只标记 `merged_into` / `drop_reason`。
  - 数据脚本 `scripts/build_mvp_data.py`：468 − 16 重复 − 63 合并 − 2 删除 − 232 话题合并 = 155 条 / 25 篇，核心 124 / 辅助 31，12 领域 / 7 类型。
  - 浏览器冒烟测试：0 pageerror；话题合并后默认 112 卡（3 岁 105 / 4 岁 112 / 5 岁 113）；下拉、年龄整岁、辅助切换正常。
  - 入口：2026-12-17 已在 `zh/timeline.html` 时间线页头部加「AAP 育儿要点速查（MVP）→」链接，指向 `timeline-evidence/mvp/index.html`；点击回退走 MVP 的「← 返回」history.back()。
  - School/Teen 段 zh 仍空，未纳入本轮 MVP；方向确认后再补。
- [ ] **Baby/Toddler 条目层重做**（方向确认后执行，方案见上节；正文复用不重抓）。
- [ ] 卡片制作阶段尚未开始。
- [x] 进入下一阶段前提醒中文润色：Preschool 已完成第二轮；Baby/Toddler 旧译生硬、School/Teen 尚未翻译，到时按需处理。
- [ ] 不主动 commit/push，由用户决定。
