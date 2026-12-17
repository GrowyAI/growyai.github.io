# AAP School 段原始素材统计（stage1，仅英文）

## 现状（2026-12-16）

按 v2 两轮制：**第一轮只收人工逐句读原文后抄写的完整语义单元，不翻译**。数据放 `raw/en/school/`，`zh` 全空。

| 指标 | 数值 |
|---|---:|
| 文章数 | 41（development 7 / fitness 4 / nutrition 2 / puberty 9 / school 19） |
| 条目数 | 595（development 91 / fitness 27 / nutrition 27 / puberty 165 / school 285） |
| 中文非空 | 0 |
| en 非正文子串 | 0 |
| 重复/断号 | 0 |
| 补全补丁 | 0 |
| 年龄字段 | `age_label`（原文措辞）+ `age_years`（仅原文有数字时填），无 `age_months` |
| 校验方式 | 人工逐篇读 `body_en` → 人工挑完整语义单元（问题/条件/结论整段、指代不悬空、列表不切裸项）→ 从原文精确抄写 → 落盘后校验 en 为正文子串、编号连续 |

## 文章级筛选

sitemap `gradeschool` 段去重后 64 篇 → 排除专业医疗（手术/性早熟治疗/过敏急症等）/政策倡导/性别议题/保姆类 23 篇 → 入选 41 篇。URL 清单 `.cache/school_urls_en.json`，正文缓存 `raw/aap/school/`（本地核对用，不发布）。

## 年龄标签分布（Top）

`school-age` 207 · `puberty` 88 · `children` 65 · `school-age children` 46 · `middle childhood` 39 · `teens` 31 · `children & teens` 24 · `kindergarten through 12th grade` 20 · `middle-years children` 13 · `elementary schoolchildren` 10 · `6- to 9-year-olds` 9。

`age_years` 仅在原文明确给出数字时填（如 `6- to 9-year-olds`→[6,9]、`10 Years`→[10,10]），其余空数组。

## 收录取舍

- 专业医疗细节不收：生长激素治疗、精子数/前列腺生理、盆腔检查与巴氏涂片流程、性早熟病因医学清单。
- 家长可判断的留：正常发育范围、何时看儿科医生的年龄信号（如女孩 8 岁前/13 岁后无发育）、月经/剃毛/刷牙式日常护理、 bully 应对、安全提示。
- 抓取噪声（正文重复段、`Article Body`、作者署名、低质量仪器残句）不收。

第二轮（单独翻译）尚未开始。
