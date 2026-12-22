# AAP 证据库标准流程（SOP）

> 本文件是**现行标准**，供扩展到其他年龄段时照做。
> `WORKFLOW.md` 为历史沉淀与踩坑存档（旧流程 + 决策过程），遇冲突以本文件为准。
> 最后更新：2026-12-20（新增第四轮逐篇语义复核；Preschool 155 → 137 条，School 249 → 236 条）。

---

## 0. 铁律（任何阶段、任何一步都不可破）

| # | 规则 |
|---|---|
| 1 | **所有产物只在 `zh/timeline-evidence/`**。原站 `zh/timeline.html`、`zh/index.html` 不主动改；入口链接是 2026-12-17 用户明确要求后加的，除此之外零改动。 |
| 2 | **不用脚本做筛选、切句、翻译判断**。脚本只负责落盘、校验、搬运。所有"收哪些 / 怎么合 / 怎么译"由人工读原文后决定。 |
| 3 | **正文可核**：每条英文必须是 `body_en` 的精确子串（归一化软连字符 `\u00ad`、零宽字符 `\u200b` 后）。核不到就不收。 |
| 4 | **单条独立可读**：条目不能脱离上下文看不懂。指代悬空、条件被切开、无主语裸项列表 → 必须把原文先行句/整段并入同一条，不概括、不改写。 |
| 5 | **原文不删**：去重、合并只加标记字段（`dup_of` / `merged_into` / `drop_reason` / `topic_merged_into` / `round4_merged_into`），原始条目与字段全部保留。 |
| 6 | **每轮留快照**：进入有损/重组步骤前 `cp -r` 一份 `.cache/` 快照；脚本幂等，可重跑不重复写。 |
| 7 | **不自动 commit/push**，由用户决定。提交只纳入本人改动。 |
| 8 | **本地研究用途**：英文仅本地核对，不发布；产品侧用"事实转述 + 来源链接 + 章节定位"。 |

---

## 1. 全流程总览（一条流水线，九步）

```
raw/aap/<stage>/         抓正文（英文原文，只核对用）
        ↓ ① 人工逐篇读、人工抄
raw/en/<stage>/          ② 第一轮：只收英文完整语义单元，zh=""
        ↓ ③ 人工逐条翻译
   zh 填入                ④ 翻译写回（脚本只落盘+校验）
        ↓ ⑤ 人工润色
   zh_round1 + zh         ⑥ 第二轮润色写回（原译保留）
        ↓ ⑦ 人工判定三轮重组
   dup / merged / topic
        ↓ ⑧ 人工逐篇语义复核
   refine / patch / drop  ⑨ 打包 mvp/data.js → 页面
```

**关键：②③ 分两轮做**。根因：边收边译时，中文按语义单元写、英文按句子切，两者不是同一单位，导致 en 脱离上下文读不懂、中文信息外溢。拆两轮后不可能错位。

**重组三轮顺序不可颠倒**（先去重 → 再合残句 → 最后按话题聚合），每轮独立清单、独立脚本、独立快照。

**第八步逐篇语义复核不可省**：话题合并后仍会出现「单独看一条莫名其妙」的情况。必须以**原始文章为单位**逐篇重读有效条目，人工决定：合并相关条目、补全悬空指代/条件、删除无实质信息条目。脚本只落盘与校验。

---

## 2. 目录与文件约定

```
zh/timeline-evidence/
├── raw/
│   ├── aap/<stage>/<module>/<slug>.raw.json   抓来的正文（保留，不动）
│   ├── en/<stage>/<module>/<slug>.raw.json    现行数据（收英文→两轮翻译→三轮重组）
│   └── aap/<STAGE>_STATS.md                   该段统计
├── .cache/                                    快照 + 人工中间稿（.gitignore，不提交）
│   ├── <stage>_urls_en.json                   抓取 URL 清单
│   ├── <stage>_zh/<module>/<slug>.json        第一轮翻译稿 [{n, zh}]
│   ├── <stage>_zh_round2/...                  第二轮润色稿
│   ├── <stage>_raw_snapshot_round1/           润色前 raw 快照
│   ├── <stage>_raw_snapshot_pre_merge/        残句合并前快照
│   └── <stage>_raw_snapshot_pre_topics/       话题合并前快照
├── scripts/                                   落盘/校验/搬运脚本（无语义判断）
├── mvp/index.html + mvp/data.js               速查页面 + 打包数据
├── PRESCHOOL_DUPES.md / _MERGE_LOG.md         人工判定清单（页面可查）
└── PROCESS.md（本文件） / WORKFLOW.md（存档）
```

`<stage>` = `baby` / `toddler` / `preschool` / `school` / `teen`。
`<module>` 按来源文章分类，如 `development` / `nutrition` / `school`。

---

## 3. 字段规范（item）

| 字段 | 含义 | 来源步骤 |
|---|---|---|
| `n` | 条目编号（篇内唯一，允许跳空） | ② 收录 |
| `domain` | 领域（中文，如 `运动`/`安全`/`社交情绪`） | ② |
| `kind` | 类型（中文，如 `行动建议`/`里程碑`/`事实澄清`） | ② |
| `value` | `核心` / `辅助`（家长有无判断价值） | ② |
| `en` | 英文节选，正文精确子串；话题合并后 = 第一段 | ② / ⑧ |
| `en_source` | 补全前的原文原句（有 `en_patch` 时填） | ② |
| `en_patch` | 成分补全说明（如补 `a bike`） | ② |
| `zh` | 中文译文；润色后为最终版；话题合并后按段 `\n\n` 拼接 | ④ / ⑥ / ⑧ |
| `zh_round1` | 第一轮译文（永久保留） | ⑥ |
| `age_label` | 原文年龄/年级措辞（英文原样） | ② |
| `age_years` | `[min,max]`，仅原文明确数字时填，否则 `[]` | ② |
| `age_months` | **仅 Baby/Toddler 用**（月龄） | ② |
| `dup_of` / `dup_reason` | 重复条目指向保留条目 + 理由 | ⑦-a |
| `merged_into` / `merged_from` / `zh_pre_merge` | 残句合并标记 + 原中文备份 | ⑦-b |
| `drop_reason` | 纯引导句删除理由 | ⑦-b |
| `en_parts` / `zh_parts` / `zh_pre_topic` / `topic_from` / `topic_note` | 话题合并：逐段对齐的英文/中文 + 原译备份 + 成员 + 说明 | ⑦-c |
| `round4_merged_into` / `refine_from` / `refine_note` / `zh_pre_refine` | 逐篇语义复核：并入目标 + 成员 + 说明 + 原译备份 | ⑧ |
| `patch_note` / `zh_pre_patch` | 逐篇语义复核：补全正文先行句 + 原译备份 | ⑧ |

文章字段：`slug` / `url` / `module` / `body_en` / `verification` / `verified_by` / `items`。

**年龄字段**：Preschool 及以上用 `age_label` + `age_years`，无 `age_months`；Baby/Toddler 用 `age_months`。见 §6。

---

## 4. 逐步操作（扩展新年龄段照做）

### ① 抓正文
- 从 sitemap 取 URL 清单，存 `.cache/<stage>_urls_en.json`（按 module 分组）。
- 用 `scripts/fetch_batch_<stage>.py` 抓（参考 `fetch_batch_teen.py`）。
- **合规**：仅 sitemap 中精确文章页；排除 `/Search/`、`/Lists/`、`/_layouts/`、`/Paginas/`、`default.aspx`；普通浏览器 UA；每请求间隔 1.5s；只本地研究。
- 正文解析复用 `fetch_article.py::parse()`；若正文落在第二个 `ms-rtestate-field` 块（如 `sexual-behaviors-young-children`），取最长块。
- 输出 `raw/aap/<stage>/<module>/<slug>.raw.json`，`items: []`。
- **先分级再抓**：按 A 核心 / B 支撑 / C 弱相关打标。专业医疗（早产/NICU、筛查、家用监护等只有医生能判断的）与低频话题 **完全删除**，不留条目也不留"话题+链接"占位。判据："家长能自己做什么"留内容，"只有医生能判断"删。安全睡眠、黄疸/便便、何时就医信号属家长判断，保留。

### ② 第一轮：人工收英文（不翻译）
- 逐篇读 `body_en`，人工判断完整、可独立读懂、家长用得上的结论/建议。
- **原样抄写**英文到 `raw/en/<stage>/<module>/<slug>.raw.json`，`zh=""`。脚本不参与。
- 当场判断：残句、标题串、署名串、超长表格噪声、空泛句不收。
- 指代悬空 / 条件被切开 / 裸项列表 → 抄整段原文为一条（连续子串）。
- 成分缺失（如 `rides` 缺宾语）才补全，留 `en_source` + `en_patch`。
- 字段按 §3 填；年龄按 §6。
- 校验：`en`（或 `en_source`）为 `body_en` 子串；编号唯一；domain/kind 词表合法。
- 统计写入 `raw/aap/<STAGE>_STATS.md`。

### ③–④ 翻译 + 写回
- 中间稿 `.cache/<stage>_zh/<module>/<slug>.json` = `[{"n":1,"zh":"..."}]`。
- 逐条对着已收录 `en` 翻，**不改 en、不改边界**。准确优先，宁可生硬。
- `scripts/write_preschool_zh.py <module> <slug>`（扩展时改路径或加 stage 参数）：校验编号覆盖、译文非空、en 未改且仍为子串，写回 `zh`。

### ⑤–⑥ 润色 + 写回
- 先备份：`.cache/<stage>_zh_round1/` 与 `.cache/<stage>_raw_snapshot_round1/`。
- 逐条改写，让语言更直白、通顺、精简；**事实与意思不变**，en 与边界不动。
- 中间稿 `.cache/<stage>_zh_round2/<module>/<slug>.json`。
- `scripts/write_preschool_zh_round2.py <module> <slug>`：原 `zh` 存入 `zh_round1`（幂等），写回润色版 `zh`。
- 校验：zh 无空、无繁体（zhconv）、无意外英文残留（AAP/CPR/STI/OK、Simon Says 等游戏名保留）、en 与快照逐字一致。

### ⑦ 人工三轮重组（顺序固定）

**a. 去重** — `scripts/mark_preschool_dupes.py`
- 通读全部条目，人工判定语义/表述重复（如"骑车戴头盔"出现在两篇）。
- 清单写进脚本 `DUPES`，加 `dup_of`/`dup_reason`，原文不删。
- 输出清单 `<STAGE>_DUPES.md`。

**b. 残句合并** — 快照 → `scripts/merge_preschool_items.py --dry-run` → 应用
- 判定标准：单条**单独读不懂**（如「好在你现在就能做些事……」哪些事？「不过提醒一句：这些活动……」需接上一条）。
- 清单 `MERGES`（并入相邻条目）、`DROPS`（纯引导句删除）、`PATCHES`（补出未收录的先行句）。
- 目标加 `merged_from`/`zh_pre_merge`，源加 `merged_into`；`en` 取覆盖全组的正文连续子串；第一轮译文不动。
- `--dry-run` 先验 locator 在正文、编号存在、无重复占用，再落盘。

**c. 话题合并** — 快照 → `scripts/merge_preschool_topics.py --dry-run` → 应用
- 判定标准：讲**同一话题/观点但散落正文多处**的条目（如"不记分+竞争无益"、"在家多动的多个建议"、屏幕时间散在 4 处、过早专项化的 8 条风险）。
- 清单 `TOPICS = {slug: [(target_n, [source_n, ...])]}`；组最早条目为目标。
- 同话题段落在正文可能不相邻 → **不要求单一连续子串**：目标加 `en_parts`/`zh_parts`，按正文位置排序逐段对齐，每段 en 都是正文精确子串；`zh` 用 `\n\n` 拼接，页面逐行换行显示，不把不相邻句子拼成一段。
- zh 复用第二轮译文，不改写、不发明；`zh_round1`/`zh_pre_topic` 保留；源加 `topic_merged_into`。
- 幂等：重跑识别已完成组并跳过。

### ⑧ 人工逐篇语义复核（第四轮，以原始文章为单位）

- 快照 `.cache/snapshot_pre_refine/` → `scripts/refine_items_by_article.py --dry-run` → 应用。
- **必须逐篇读**：按 `raw/en/<stage>/` 一篇文章一篇文章看当前有效条目，不跨篇批量扫。
- 三类人工清单：
  - `REFINE`：合并相关条目；可并入已做过话题合并的目标。目标更新 `en_parts`/`zh_parts`，按正文顺序逐段对齐；源加 `round4_merged_into`。
  - `PATCHES`：单独看缺主语/缺先行词/条件被切开时，把正文里紧邻的先行句补进 `en_source`；中文由人工补写（不是机器翻译），保留 `zh_pre_patch`。
  - `DROPS`：纯引导句、无实质信息条目，加 `drop_reason`，原文不删。
- 判定口径：**这一条单独拿出去，家长能看懂它在说什么、能据此做判断吗？** 不能就合并、补全或删除。
- 幂等：重跑识别已完成组并跳过；`--dry-run` 0 issues 才落盘。

### ⑨ 打包 + 页面
- `scripts/build_mvp_data.py` 只搬运：跳过 `dup_of`/`merged_into`/`topic_merged_into`/`round4_merged_into`/`drop_reason` 的条目，输出 `mvp/data.js`（`window.MVP_DATA`，file:// 友好，不用 fetch）。
- 页面 `mvp/index.html`：领域/类型下拉筛选、年龄滑杆+数字框、中文/年龄表述/原文搜索、默认只显示核心、英文折叠、「← 返回」用 `history.back()`。
- **年龄筛选**：整数岁（AAP 的 3-year-old = 满 3 至未满 4 岁，3.5 归 3 岁档）；通用条目恒显示；Baby/Toddler 按月龄，按各自数据源粒度做。
- 浏览器冒烟测试：0 pageerror、卡片数、筛选/搜索/折叠/返回正常。

---

## 5. 校验清单（每批必跑，不全通过不进下一步）

- [ ] `en` / `en_source` / `en_parts` 每段归一化后都是 `body_en` 子串
- [ ] `en` 未被翻译/重组步骤改动（与上一快照逐字比对）
- [ ] `zh` 无空；`zh_round1` 与上一快照一致；无繁体、无意外英文残留
- [ ] 编号覆盖完整、无重复 n；词表 domain/kind 合法
- [ ] 三轮重组 + 第四轮逐篇复核的清单目标/源编号都存在、无重复占用；`--dry-run` 0 issues
- [ ] 所有脚本重跑幂等（第二遍不重复写、不报错）
- [ ] 第四轮 `PATCHES` 的 `en_source` 是正文精确子串，补写中文无事实外溢
- [ ] `mvp/data.js` 唯一 id、url 合法、meta 计数与 raw 一致
- [ ] 浏览器 0 pageerror，筛选/搜索/折叠/返回正常
- [ ] 文档同步：`<STAGE>_STATS.md`、`*_DUPES.md`、`*_MERGE_LOG.md`、本文件待办

**通用子串校验口径**：
```python
body = re.sub(r"\s+", " ", body_en.replace("\u00ad","").replace("\u200b","")).strip()
key  = re.sub(r"\s+", " ", (en_source or en).replace("\u00ad","").replace("\u200b","")).strip()
assert key in body
```

---

## 6. 年龄段差异（扩展前先看）

| 段 | 年龄字段 | 筛选粒度 | 状态 |
|---|---|---|---|
| Baby | `age_months`（月龄） | 月龄 | 152 篇 / 5,377 旧条目；标准定之前的旧数据，**冻结**，待按现行标准重做条目层（正文复用不重抓） |
| Toddler | `age_months` | 月龄 | 56 篇 / 1,149 旧条目；同上，冻结 |
| **Preschool** | `age_label` + `age_years` | 整岁 3/4/5 | **现行标准样板**；25 篇 / 468 → 137 条（核心 116 / 辅助 21），两轮中文 + 三轮重组 + 逐篇复核 + MVP 完成 |
| **School** | `age_label` + `age_years`（按文章主题给默认区间） | 整岁 5–18 + K–G5 年级快捷 | 41 篇 / 595 → 236 条（核心 209 / 辅助 27），两轮中文 + 三轮重组 + 逐篇复核 + 年龄缺省 + MVP 完成 |
| Teen | `age_label` + `age_years` | 年级 | 45 篇 / 398 条，英文 stage1 完成，**zh 空**，未做翻译与重组 |

**扩展建议顺序**：先 Teen（已有英文 stage1，只需接 ③–⑨），再 Baby/Toddler（需按现行标准重做条目层 ②–⑨）。

**脚本现状**：`build_mvp_data.py` 已支持 Preschool + School 两段；`write_*` / `mark_*` / `merge_*` 仍是每段一份、路径硬编码（School 版从 Preschool 复制并改 `SRC`）。扩展 Teen 时优先给脚本加 `--stage` 参数（避免脚本 proliferation）；或复制替换 `SRC`，文件头注明 stage。**脚本仍只做落盘+校验，语义清单人工维护**。School 额外用 `set_school_age_defaults.py` 逐篇人工给年龄缺省。

---

## 7. 常见坑（完整版见 WORKFLOW.md 第七节）

- 中文按语义写、en 按标点切 → 错位。用"整段能否独立读懂"判断，不追求单句短。
- 用比值粗筛（中文字符数/英文词数 > 2.2）判断越界只是粗筛，短句误报需人工复核。
- 弯/直撇号、弯/直引号、软连字符 `\u00ad`、零宽字符 `\u200b`、标题后换行/句号 → 失配。统一归一化后匹配。
- 里程碑长列表拆多条时，每条 en 要对应切片，勿让多条中文共用一段 en。
- 文章正文可能在第二个 `ms-rtestate-field` 块，取最长的一个。
- URL 清单混入西语 `Paginas`、`default.aspx`、401 文章、仅链接页 → 剔除。
- 紧凑标注行尾别多写 `|`；含切片的行用 `||` 分隔。
- 第二轮润色别把专业缩写（STI/CPR/AAP）或游戏名当残留英文改掉。

---

## 8. 当前待办

- [x] School：③–⑨ 完成（中文两轮 + 去重/残句/话题合并 + 逐篇复核 + 年龄缺省 + MVP 纳入）
- [ ] Teen：③–⑨（中文两轮 + 三轮重组 + 逐篇复核 + 纳入 MVP）
- [ ] Baby/Toddler：②–⑨ 按现行标准重做条目层（正文复用）
- [ ] 卡片制作阶段（尚未开始）
- [ ] 不主动 commit/push，由用户决定
