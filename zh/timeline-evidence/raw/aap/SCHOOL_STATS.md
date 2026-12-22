# AAP School 段素材统计（v2 完成）

> 现行流程看 `PROCESS.md`；本文件只记录 School 段结果与人工判定口径。

## 现状（2026-12-20）

按 v2 两轮制：第一轮人工收完整英文语义单元，第二轮只看已收录 `en` 逐条翻译；之后做去重、残句合并、话题级合并、逐篇语义复核。数据放 `raw/en/school/`。

| 指标 | 数值 |
|---|---:|
| 文章数 | 41（development 7 / fitness 4 / nutrition 2 / puberty 9 / school 19） |
| 原始条目 | 595 |
| 中文第一轮 / 第二轮 | 595 / 595（每条保留 `zh_round1`） |
| 去重标记 | 4 条 |
| 残句合并 | 10 组 / 11 条 |
| 话题合并 | 155 组 / 331 条（`en_parts` / `zh_parts`） |
| 逐篇语义复核 | 8 组 / 13 条并入 + 9 条正文先行句补全 |
| 有效条目 | 236（核心 209 / 辅助 27） |
| en / en_parts 非正文子串 | 0 |
| 空中文 | 0 |
| 年龄缺省 | 41 篇全部人工给定默认区间，写为 `age_source: article-default` |

## 文章级筛选（保留）

sitemap `gradeschool` 段去重后 64 篇 → 排除专业医疗（手术/性早熟治疗/过敏急症等）/政策倡导/性别议题/保姆类 23 篇 → 入选 41 篇。URL 清单 `.cache/school_urls_en.json`，正文缓存 `raw/aap/school/`（本地核对用，不发布）。

## 年龄口径

- 不用 `age_months`。`age_label` 保留 AAP 原文措辞；`age_years` 是展开后的整岁列表，供页面筛选。
- 默认区间按**文章主题人工判定**，写在 `scripts/set_school_age_defaults.py` 的 `RANGES`：
  - 一般 school-age / elementary：6–12；含 K 或返校准备：5–12。
  - `children & teens`、recess 政策：6–18 / 5–18；性教育：12–18。
  - 青春期按主题：女孩 8–18，男孩 9–18；`common-sexual-concerns` 10–18；`masturbation` 6–18。
  - 原文明确数字沿用：6 岁 / 8 岁 / 10 岁 / 6–9 岁。
- K≈5–6、G1≈6–7、G2≈7–8、G3≈8–9、G4≈9–10、G5≈10–11；School/Teen 分界取 12 岁（G6 起归 Teen，尚未开始）。
- MVP 选年级时把年龄设到对应起点；文章默认区间覆盖该年龄即命中。

## 收录取舍（保留）

- 专业医疗细节不收：生长激素治疗、精子数/前列腺生理、盆腔检查与巴氏涂片流程、性早熟病因医学清单。
- 家长可判断的留：正常发育范围、何时看儿科医生的年龄信号（如女孩 8 岁前/13 岁后无发育）、月经/剃毛/刷牙式日常护理、霸凌应对、安全提示。
- 抓取噪声（正文重复段、`Article Body`、作者署名、低质量仪器残句）不收。

## 逐篇语义复核（2026-12-20）

按 41 篇原始文章逐篇重读有效条目，合并 8 组 / 13 条（如自尊示范、气质标签与示范、复杂技能例外、家长管什么/孩子管多少、性教育误解、阴茎大小担忧、谈性价值观与可做的事）；补全 9 条正文先行句（气质四种特质、返校疫苗、老师约谈、暑期旅行阅读、纪律含义）。脚本 `scripts/refine_items_by_article.py`，清单在脚本内 `REFINE`/`PATCHES`/`DROPS`；dry-run/apply 均 0 issues。当前有效池 **236 条**（核心 209 / 辅助 27）。

## 产物

- `scripts/write_school_zh.py` / `write_school_zh_round2.py`：两轮中文写回。
- `scripts/mark_school_dupes.py`：4 条重复清单。
- `scripts/merge_school_items.py`：10 组残句合并。
- `scripts/merge_school_topics.py`：155 组话题合并。
- `scripts/set_school_age_defaults.py`：41 篇年龄缺省。
- `scripts/refine_items_by_article.py`：第四轮逐篇语义复核（Preschool + School 共用）。
- `mvp/data.js`：Preschool 137 + School 236 = 373 条，`stage` 字段区分。
- `mvp/index.html`：阶段切换、年级快捷选择、整岁筛选、核心/辅助开关、英文折叠。

## 校验

`en` / `en_parts` 统一去掉软连字符与零宽字符后均为 `body_en` 精确子串；`zh_round1` 全覆盖；无空译。MVP 用本地 Chrome 以 `file://` 打开，Preschool 与 `?stage=School&grade=G3` 均正常渲染，控制台无输出。
