# Preschool 重复条目清单（人工判定，2026-12-17）

通读 468 条中文后判定 16 条与同篇/跨篇其他条目表达同一决策点或同一事实，标记为重复。
标记只加 `dup_of` / `dup_reason` 字段，**原文条目不删除**；MVP 数据打包时跳过这些条目。
判定脚本：`scripts/mark_preschool_dupes.py`（清单写死，人工维护；幂等，只落盘与校验）。

| 重复条目 | 保留条目 | 判定理由 |
|---|---|---|
| `developmental-milestones-4-to-5-year-olds/9` | `developmental-milestones-3-to-4-year-olds/11` | 完全同文：里程碑说明句 |
| `developmental-milestones-4-to-5-year-olds/10` | `developmental-milestones-3-to-4-year-olds/12` | 同义：发展道路不同，不必慌张 |
| `developmental-milestones-4-to-5-year-olds/8` | `developmental-milestones-3-to-4-year-olds/10` | 同义：每个孩子发展节奏不同，难以预测时间 |
| `safety-for-your-child-5-years/8` | `safety-for-your-child-5-years/10` | 同义：骑车必须戴头盔；保留更直接的 n=10 |
| `growing-independence-tips-for-parents-of-young-children/15` | `growing-independence-tips-for-parents-of-young-children/3` | 同义：规律让孩子知道接下来会发生什么；保留含「有规律、有责任」的 n=3 |
| `feeding-and-nutrition-your-4-to-5-year-old/36` | `feeding-and-nutrition-your-4-to-5-year-old/17` | 同义：吃饭时关电视；保留含全家同桌的 n=17 |
| `feeding-and-nutrition-your-4-to-5-year-old/8` | `feeding-and-nutrition-your-4-to-5-year-old/34` | 同义：孩子自己决定盛多少；保留含小号餐具建议的 n=34 |
| `keeping-preschoolers-active/9` | `keeping-preschoolers-active/10` | 仅标题式短句「目标：每天活动 3 小时」，n=10 已完整表达 |
| `is-your-child-ready-to-read/12` | `is-your-child-ready-to-read/14` | 同义：学习热情比早早认字更重要；保留更贴合本主题的 n=14 |
| `emotional-development-in-preschoolers/49` | `talking-to-your-young-child-about-sex/39` | 同义：玩弄生殖器是正常好奇，不该责骂；保留覆盖更完整的 n=39 |
| `emotional-development-in-preschoolers/44` | `talking-to-your-young-child-about-sex/39` | 同义：对两性/身体好奇、问宝宝从哪来；n=39 已覆盖 |
| `sexual-behaviors-young-children/27` | `talking-to-your-young-child-about-sex/29` | 同义：教身体部位正确名称；保留附理由的 n=29 |
| `sexual-behaviors-young-children/29` | `talking-to-your-young-child-about-sex/29` | 同义：私密部位/泳衣遮住/未经允许不可看碰；n=29 覆盖更全 |
| `talking-to-your-young-child-about-sex/20` | `talking-to-your-young-child-about-sex/29` | 同义短句：身体部位用正确名称；n=29 更完整 |
| `talking-to-your-young-child-about-sex/43` | `emotional-development-in-preschoolers/54` | 同义：给探索划清界限；保留含具体例子的 n=54 |
| `nightmares-and-night-terrors/8` | `nightmares-and-night-terrors/9` | 概括句：做噩梦后要安慰；n=9 已给出具体做法 |

去重后：468 − 16 = 452 条（25 篇）。其中核心 255 / 辅助 197。
