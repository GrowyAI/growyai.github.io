# School 三轮 post-processing 记录

> 清单由人工读原文后判定；脚本只落盘与校验。原条目不删除，只加标记字段。

## 1. 去重（4 条）

| 标记条目 | 指向 | 理由 |
|---|---|---|
| `checklist-for-the-first-day-of-school/2` | `back-to-school-back-to-the-doctor/6` | 入学疫苗要求重复 |
| `checklist-for-the-first-day-of-school/3` | `back-to-school-tips/6` | 群体接种防传播重复 |
| `concerns-girls-have-about-puberty/2` | `physical-development-girls-what-to-expect/2` | 女孩乳房发育重复 |
| `safety-for-your-child-6-years/5` | `safety-for-your-child-8-years/6` | 同系列安全建议重复 |

清单在 `scripts/mark_school_dupes.py`。

## 2. 残句合并（10 组 / 11 条）

单独读不懂的条目并入相邻条目；标记 `merged_into` / `merged_from` / `zh_pre_merge`。清单在 `scripts/merge_school_items.py`，涉及 temperament、food choices、masturbation、girls puberty、recess、digital books、back-to-school tips、reinforce learning。

## 3. 话题合并（155 组 / 331 条）

按话题/观点合并散落正文多处的条目。目标条目保留 `en_parts` / `zh_parts`，按正文顺序逐段对齐；中文逐行显示，不拼接原文里不相邻的句子。

| 模块 | 并入条目 | 典型话题 |
|---|---:|---|
| development | 27 | 自尊来源、气质维度、害羞原因、自尊低的表现 |
| fitness | 15 | 视觉成熟、别重输赢、练习的作用与限度 |
| nutrition | 15 | 纤维/蛋白/脂肪/糖/盐、家长管什么孩子管多少 |
| puberty | 102 | 遗精/勃起/月经/剃毛、正常范围、谈性时机与安全底线 |
| school | 172 | 共读习惯、纸质书与电子书、校车与过马路、霸凌三方、作息与作业、家长会、课间休息 |

清单在 `scripts/merge_school_topics.py`。dry-run 与 apply 均 0 issues。

## 4. 年龄缺省

41 篇逐篇人工给默认区间，脚本只把区间展开成整岁列表并写 `age_source: article-default`。清单在 `scripts/set_school_age_defaults.py`；详见 `SCHOOL_STATS.md`。
