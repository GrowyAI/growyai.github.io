# AAP Baby 段（0–12 月）根级文章原始素材统计

统计范围：`raw/aap/baby/` 下 50 篇 HealthyChildren.org 根级文章（含 1 篇仅链接列表页）。仅本地核对素材，不发布、不导入卡片。
（发展/里程碑子组的细分统计见 `BABY_DEV_STATS.md`。）

## 总量

- 文章：50 篇
  - 49 篇 `verification: full_text`（正文抓取 + 逐句核对）
  - 1 篇 `link_only`（`habits-0-2y`，正文仅为延伸阅读链接，跳过标注）
- 条目：**1,853 条**（一句原文 = 一条记录，含英文原文 + 中文翻译 + 月龄区间 + 领域 + 类型）
- 去重后独立英文句：1,813 条（40 条跨文章重复）
- 原文一致性校验：1,853/1,853 条英文摘录均可在对应正文 `body_en` 中找到（标点、引号、软连字符归一化后）
- 字段合法性校验：1,853/1,853 条 `domain` / `kind` 均在既定词表内
- 中文翻译抽查：44 处含拉丁字母，均为应保留的术语（CHD/CCHD/AABR/OAE 等医学缩写、Beyfortus/Abrysvo 等药名、mamamama 等拟声、书名与术语对照），无残留未译英文词

## 按板块（文件夹）

| 板块 | 条数 |
|---|---:|
| development（发展/里程碑/运动/认知/语言/情绪） | 759 |
| newborn（新生儿外观/反射/筛查/黄疸/排便） | 449 |
| behavior（气质/安抚/按摩/联结/依恋物） | 219 |
| family（父亲参与/第四孕期/祖辈/新手父母） | 176 |
| health（黄疸/便色/RSV） | 129 |
| growth（体格外观/头型） | 100 |
| policy（首个 1000 天政策声明） | 21 |

## 按领域（domain）

| 领域 | 条数 | 占比 |
|---|---:|---:|
| 社交情绪 | 430 | 23.2% |
| 健康 | 369 | 19.9% |
| 就医 | 233 | 12.6% |
| 运动 | 202 | 10.9% |
| 语言 | 152 | 8.2% |
| 视觉与听觉 | 118 | 6.4% |
| 认知 | 90 | 4.9% |
| 安全 | 64 | 3.5% |
| 进食与营养 | 58 | 3.1% |
| 嗅觉与触觉 | 48 | 2.6% |
| 玩具与活动 | 41 | 2.2% |
| 睡眠 | 30 | 1.6% |
| 屏幕与媒体 | 7 | 0.4% |
| 服饰 | 6 | 0.3% |
| 综合 | 5 | 0.3% |

## 按类型（kind）

| 类型 | 条数 | 占比 |
|---|---:|---:|
| 发展描述 | 794 | 42.8% |
| 行动建议 | 485 | 26.2% |
| 里程碑 | 341 | 18.4% |
| 事实澄清 | 98 | 5.3% |
| 警示信号 | 76 | 4.1% |
| 安全提示 | 42 | 2.3% |
| 玩具建议 | 17 | 0.9% |

## 按月龄覆盖（一条记录可跨多个区段）

| 月龄 | 覆盖条数 |
|---|---:|
| 0–1 月 | 1,133 |
| 1–3 月 | 584 |
| 3–6 月 | 509 |
| 6–12 月 | 743 |
| 12–18 月 | 160 |
| 18–24 月 | 80 |

说明：一条结论按其 `age_months` 区间计入所有重叠月龄段，故各段之和大于条目总数。Baby 段素材本身主要覆盖 0–12 月，12–24 月的覆盖来自少数跨段条目（如 RSV、安抚哭闹、里程碑延续）。

## 篇目（按条数）

| 文章 slug | 板块 | 条数 |
|---|---|---:|
| newborn-looks | newborn | 83 |
| emotional-8-12m | development | 74 |
| common-conditions | newborn | 71 |
| movement-8-12m | development | 67 |
| welcome-parenting | family | 67 |
| cognitive-8-12m | development | 59 |
| massage | behavior | 53 |
| movement-0-3m | development | 52 |
| bonding | behavior | 51 |
| rsv | health | 50 |
| active-baby | behavior | 49 |
| milestones-7m | development | 49 |
| emotional-0-3m | development | 48 |
| language-8-12m | development | 48 |
| jaundice | health | 48 |
| hearing-screen | newborn | 48 |
| milestones-3m | development | 47 |
| eye-color | newborn | 47 |
| first-bowel | newborn | 45 |
| appearance-0-1m | growth | 43 |
| temperament | behavior | 41 |
| fourth-trimester | family | 41 |
| pulse-ox | newborn | 40 |
| emotional-4-7m | development | 39 |
| reflexes | newborn | 37 |
| how-infants-learn | development | 36 |
| hands-talking | development | 32 |
| movement-4-7m | development | 32 |
| fathers | family | 32 |
| screening-tests | newborn | 30 |
| smarter-baby | development | 29 |
| language-4-7m | development | 28 |
| newborn-behavior | newborn | 27 |
| transitional-objects | behavior | 25 |
| grandparents-8-12m | family | 25 |
| vision | development | 23 |
| early-literacy | development | 22 |
| hearing-sounds | development | 22 |
| babys-head | growth | 22 |
| appearance-8-12m | growth | 21 |
| consciousness | newborn | 21 |
| first-1000-days | policy | 21 |
| cognitive-4-7m | development | 18 |
| crawling-styles | development | 17 |
| milestones-1m | development | 17 |
| poop-colors | health | 16 |
| pooping-numbers | health | 15 |
| appearance-1-3m | growth | 14 |
| grandparents-newborn | family | 11 |
| habits-0-2y | health | 0（link_only） |

## 备注

- 部分原文含拼写/标点错误（如 `refocustheir`、`Let the sit`、`th'll`、`ll this activity`）。为忠实于原文，`en` 字段保留原样，并在文件的 `verified_by` 中注明；中文翻译按语义翻译。
- 页脚免责声明、作者 bio、延伸阅读链接未录入条目。
- RSV 文章的数字与日期（孕期 32–36 周接种、分娩前至少 14 天、保护至少 5 个月、有效率最高 90%、降低住院风险 57%、流行季 10 月至次年 3 月等）逐条保留原文口径。
- 有个别 AAP 原文疑似笔误（如 first-1000-days 文章的纯母乳喂养时长表述），忠实记录未臆改。
- 工具脚本：`scripts/fetch_article.py`（抓取）、`scripts/sentences.py`（句子编号）、`scripts/annotate.py`（标注合并）、`scripts/raw_stats.py`（统计，覆盖所有 raw 文件）。

## 下一步

Baby 段根级文章已全部完成。剩余 Baby 段的 **9 个子模块**（bathing-skin-care / breastfeeding / crying-colic / diapers-clothing / feeding-nutrition / formula-feeding / preemie / sleep / teething-tooth-care）共约 154 篇文章尚未抓取标注，按「一轮一小部分」节奏另行推进。
