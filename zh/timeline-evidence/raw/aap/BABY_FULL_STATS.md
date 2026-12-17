# AAP Baby 段原始素材统计（全量 · 清理前快照）

生成时间：本轮 Baby 段全部完成后。

> **状态说明（2026-12-14）**：本文件记录的是**清理前**全量快照（204 篇 / 7,106 条），保留作历史参考，**不代表当前状态**。按 Toddler 标准严格清理后，52 篇专业医疗/低频文章（1,729 条）已完全删除；当前 `raw/aap/baby/` 为 **152 篇 / 5,377 条**。详见 `screening/BABY_SCREEN_REPORT.md`。

范围（历史）：`raw/aap/baby/` 下所有文章，包括根级文章与 9 个子模块。
数据粒度：**一句英文原文 = 一条记录**；每条含 `en`（真实原文子串）、`zh`（中文转述）、`age_months`、`domain`、`kind`。

## 总量

| 指标 | 数值 |
|---|---|
| 文章数（raw.json） | 204 |
| 条目数 | 7,106 |
| 去重英文句数 | 7,038 |
| `full_text` 文章 | 199 |
| `link_only` 文章 | 5 |
| `raw_only` 文章 | 0 |
| 英文摘录一致性校验 | 204 文件 / 0 条不一致 |

5 篇 `link_only`：breastfeeding 2 篇、feeding-nutrition 2 篇、health 1 篇（正文仅为视频/信息图/外链提示，无实质可记录文字）。

## 按模块

| 模块 | 文章 | 条目 | verification |
|---|---:|---:|---|
| bathing-skin-care | 10 | 399 | 10 full_text |
| behavior | 5 | 219 | 5 full_text |
| breastfeeding | 45 | 1,417 | 43 full_text + 2 link_only |
| crying-colic | 5 | 267 | 5 full_text |
| development | 20 | 759 | 20 full_text |
| diapers-clothing | 11 | 300 | 11 full_text |
| family | 5 | 176 | 5 full_text |
| feeding-nutrition | 20 | 629 | 18 full_text + 2 link_only |
| formula-feeding | 9 | 286 | 9 full_text |
| growth | 4 | 100 | 4 full_text |
| health | 5 | 129 | 4 full_text + 1 link_only |
| newborn | 10 | 449 | 10 full_text |
| policy | 1 | 21 | 1 full_text |
| preemie | 27 | 955 | 27 full_text |
| sleep | 20 | 724 | 20 full_text |
| teething-tooth-care | 7 | 276 | 7 full_text |
| **合计** | **204** | **7,106** | **199 full_text + 5 link_only** |

注：`behavior / family / growth / health / newborn / policy` 属 Baby 根级按主题再分的子目录；`development` 含早前 600 条批次及 development 子模块。

## 按领域（domain）

| 领域 | 条目 | 占比 |
|---|---:|---:|
| 健康 | 2,989 | 42.1% |
| 进食与营养 | 1,067 | 15.0% |
| 社交情绪 | 988 | 13.9% |
| 安全 | 503 | 7.1% |
| 就医 | 455 | 6.4% |
| 睡眠 | 321 | 4.5% |
| 运动 | 245 | 3.4% |
| 语言 | 154 | 2.2% |
| 视觉与听觉 | 121 | 1.7% |
| 认知 | 97 | 1.4% |
| 玩具与活动 | 64 | 0.9% |
| 嗅觉与触觉 | 49 | 0.7% |
| 综合 | 30 | 0.4% |
| 服饰 | 16 | 0.2% |
| 屏幕与媒体 | 7 | 0.1% |

## 按类型（kind）

| 类型 | 条目 | 占比 |
|---|---:|---:|
| 行动建议 | 2,851 | 40.1% |
| 发展描述 | 2,197 | 30.9% |
| 事实澄清 | 1,004 | 14.1% |
| 警示信号 | 546 | 7.7% |
| 里程碑 | 357 | 5.0% |
| 安全提示 | 123 | 1.7% |
| 玩具建议 | 28 | 0.4% |

## 月龄分布（Top 25 区间）

| age_months | 条目 |
|---|---:|
| 0-1 | 1,619 |
| 0-12 | 1,589 |
| 0-24 | 1,077 |
| 0-6 | 443 |
| 6-12 | 282 |
| 8-12 | 171 |
| 0-3 | 169 |
| 6-24 | 164 |
| 0-2 | 133 |
| 6-36 | 128 |
| 12-36 | 101 |
| 4-7 | 87 |
| 0-4 | 85 |
| 0-36 | 84 |
| 0-216 | 77 |
| 9-12 | 55 |
| 0-37 | 50 |
| 4-12 | 47 |
| 2-16 | 44 |
| 2-3 | 40 |
| 4-24 | 39 |
| 1-3 | 35 |
| 1-18 | 31 |
| 12-24 | 26 |
| 0-72 | 26 |

覆盖月龄：0 – 252（含延伸到学龄期的条目）。婴儿期（0-12 月）条目密集，符合 Baby 段定位。

## 校验状态

- 英文摘录一致性：全部 7,106 条 `en` 均可在对应 `body_en` 中找到（做 NFKC、软连字符、零宽字符、中英文引号归一化后比较）。本轮修复了 6 条早期批次的摘录偏差。
- domain / kind 词表：全部合法。
- 中文残留英文：专业缩写（SIDS、AAP、CPSC、NICU、REM 等）、口诀括注（ABCD：alone/back/crib/don't smoke）、品牌名（Dock-a-Tot 等）保留；这类属于术语，不是翻译遗漏。
- 中文翻译润色：**延后待办**。当前阶段优先准确度，进入卡片制作阶段前统一做一轮。

## 说明

- 原始数据不改动既有站点文件（`zh/timeline.html`、`zh/index.html` 等），全部工作仅在 `zh/timeline-evidence/`。
- 未主动 commit/push。
