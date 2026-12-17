# Preschool 语义单元合并清单（2026-12-15）

用户定标准：**条目要整段独立读懂，不能为了短切掉指代对象**。以 `This/That/It`、`The tests`、`In either case` 等开头却指代未收录前文的悬空句、被切成裸项的列表、切开的"问题+条件+结论"，合并为一条原文连续子串。

合并只从 `body_en` 精确抄写起止之间的连续原文，不概括、不改写、不新增词。483 → 468 条（-15）。

## 合并明细

| 篇 | 保留 n | 删除 n | 合并后 en（首…尾） | 原因 |
|---|---|---|---|---|
| movement-milestones-in-preschoolers | 13 | — | Your preschooler may seem to be in constant motion… / …that she still can't describe through language | `This is because` 的 This 指前文，补入 |
| how-to-share-books-with-your-preschooler | 6 | 7,8,9 | 4 Year Olds Can: Tell you which books… / …in their own words | 列表被切成 4 条裸项，合为整段 |
| hand-and-finger-skills-of-your-preschooler | 5 | — | You'll notice that now they can move each of her fingers… / …fingers on the other | `This means` 指前文，补入 |
| hand-and-finger-skills-of-your-preschooler | 9 | — | Because their spatial awareness is better developed… / …spilling only occasionally | `This increased sensitivity and control` 指前文，补入 |
| hand-and-finger-skills-of-your-preschooler | 14 | 15 | At first, they'll play randomly with craft materials… / …moving and using their hands | `This change in approach` 指前文，合为整段 |
| is-your-child-ready-for-school | 11 | 12 | So-called "readiness tests" tend to look mostly… / …do just fine in school | `The tests` 指前句，合为整段 |
| social-development-in-preschoolers | 5 | 6 | Making friends Now they'll actually play… / …exactly as they do | `In the process` 指前句，合为整段 |
| social-development-in-preschoolers | 11 | 12 | Sharing & taking turns There's more good news… / …when playing with friends | `As this happens` 指前句，合为整段 |
| your-preschoolers-physical-appearance-and-growth | 3 | 4 | In some children, gains in height occur… / …as their muscles develop | `But this doesn't mean` 的 this 指前句，合为整段 |
| your-preschoolers-physical-appearance-and-growth | 9 | 10 | If her weight seems to be rising faster… / …discuss this with your pediatrician | `In either case` 指前两种情况，合为整段 |
| emotional-development-in-preschoolers | 36 | 37 | Some parents forbid their children to play with store-bought toy guns… / …what it is to kill or die | `This is no evidence` 的 This 指前句，合为整段 |
| is-your-child-ready-to-read | 5 | 1,6 | Is your child interested in learning the names of letters?… / …needed to begin formal reading | 4 问 + yes 结论 + no 结论，原 3 条合为 1 条 |
| a-vitamin-a-day | 16 | — | Many vitamins can be stored in the body. This means… / …vitamins too thin | `This means` 指前句，补入 |
| a-vitamin-a-day | 21 | 22 | And finally, many foods these days are fortified. That means… / …added them in for you | `That means` 指前句，合为整段 |
| sample-one-day-menu-for-a-preschooler | 1 | 2 | During the preschool years, your child should be eating… / …whole grain cereals and bread | `This includes` 指前句，合为整段 |
| sports-goals-and-applications-preschoolers | 24 | — | However, some children decide (or their parents decide for them)… / …premature sports specialization | `This practice` 指前文，补入 |
| feeding-and-nutrition-your-4-to-5-year-old | 44 | 45 | You can also teach other table manners… / …much more important to model them | `these rules` / `model them` 指前文，合为整段 |

## 校验结果

- 25 篇 / 468 条
- en（或 en_source）非 `body_en` 子串：0
- 重复 n：0
- 保留补丁：2（rides 补 a bike；It → Simon Says）
- 第二轮翻译：尚未开始

---

## 第二轮合并（post-processing，2026-12-17）

用户指出条目过细，部分条目单独读不懂。人工通读后做 52 组显式合并（63 条并入相邻条目）、2 条纯引导句删除、3 条补出未收录先行句。脚本 `scripts/merge_preschool_items.py`（幂等，只落盘+校验）。原文条目不删，只标记。

| 篇 | 目标 n | 并入 n |
|---|---:|---|
| cognitive-development-in-preschool-children | 1 | 2, 3 |
| cognitive-development-in-preschool-children | 6 | 7 |
| cognitive-development-in-preschool-children | 16 | 19 |
| cognitive-development-in-preschool-children | 22 | 23 |
| cognitive-development-in-preschool-children | 24 | 25, 26 |
| cognitive-development-in-preschool-children | 28 | 29 |
| cognitive-development-in-preschool-children | 31 | 32, 34 |
| cognitive-development-in-preschool-children | 37 | 39, 40 |
| developmental-milestones-3-to-4-year-olds | 1 | 2, 3 |
| developmental-milestones-4-to-5-year-olds | 1 | 2 |
| developmental-milestones-4-to-5-year-olds | 11 | 12 |
| emotional-development-in-preschoolers | 1 | 5 |
| emotional-development-in-preschoolers | 13 | 16 |
| emotional-development-in-preschoolers | 21 | 24 |
| emotional-development-in-preschoolers | 39 | 41 |
| growing-independence-tips-for-parents-of-young-children | 11 | 12 |
| growing-independence-tips-for-parents-of-young-children | 24 | 26 |
| growing-independence-tips-for-parents-of-young-children | 43 | 44, 46 |
| growing-independence-tips-for-parents-of-young-children | 48 | 50 |
| hand-and-finger-skills-of-your-preschooler | 9 | 10 |
| hand-and-finger-skills-of-your-preschooler | 17 | 18 |
| hand-and-finger-skills-of-your-preschooler | 22 | 23 |
| hand-and-finger-skills-of-your-preschooler | 26 | 27 |
| hand-and-finger-skills-of-your-preschooler | 29 | 30 |
| is-your-child-ready-for-school | 13 | 14 |
| is-your-child-ready-for-school | 19 | 20, 21 |
| is-your-child-ready-to-read | 22 | 24 |
| movement-milestones-in-preschoolers | 2 | 5 |
| movement-milestones-in-preschoolers | 7 | 8 |
| movement-milestones-in-preschoolers | 9 | 10, 11 |
| movement-milestones-in-preschoolers | 23 | 24 |
| movement-milestones-in-preschoolers | 26 | 27 |
| movement-milestones-in-preschoolers | 33 | 34 |
| nightmares-and-night-terrors | 25 | 27 |
| sexual-behaviors-young-children | 26 | 28, 32 |
| social-development-in-preschoolers | 5 | 7, 8 |
| social-development-in-preschoolers | 13 | 15 |
| social-development-in-preschoolers | 30 | 32 |
| talking-to-your-young-child-about-sex | 29 | 34 |
| talking-to-your-young-child-about-sex | 53 | 57 |
| eating-out-without-reservations | 84 | 85 |
| feeding-and-nutrition-your-4-to-5-year-old | 7 | 10 |
| feeding-and-nutrition-your-4-to-5-year-old | 14 | 15 |
| feeding-and-nutrition-your-4-to-5-year-old | 42 | 44 |
| keeping-preschoolers-active | 10 | 11 |
| keeping-preschoolers-active | 14 | 16 |
| reducing-dietary-fat-for-preschoolers | 1 | 2 |
| reducing-dietary-fat-for-preschoolers | 4 | 5 |
| reducing-dietary-fat-for-preschoolers | 7 | 8 |
| reducing-dietary-fat-for-preschoolers | 21 | 22 |
| sports-goals-and-applications-preschoolers | 13 | 14, 16 |
| sports-goals-and-applications-preschoolers | 22 | 24 |

删除（纯引导句）：

- `keeping-preschoolers-active/6` — 纯引导句「好在你现在就能做些事」，具体内容在后续条目，单独读不懂
- `motor-activity-and-self-play/10` — 纯引导句「下面这些活动」，后续逐条列游戏

补出先行句（en 扩到正文连续子串，zh 补译）：

- `safety-for-your-child-5-years/35` — 原 en 的 these injuries 指前一句车祸，单独读不懂；扩到先行句并补中文
- `sports-goals-and-applications-preschoolers/20` — 原 en 的 those youth 指前一句奥运明星，单独读不懂；扩到先行句并补中文
- `talking-to-your-young-child-about-sex/70` — 原 en 的 For example 指未收录的「可教时刻」小标题，单独读不懂；扩到先行句并补中文

净变化：468 − 16（重复）− 63（并入）− 2（删除）= **387 条**（核心 239 / 辅助 148）。

---

## 第三轮合并：话题级（post-processing，2026-12-17）

用户指出按残句合并仍不够，要求按话题/观点聚合（如「不记分 + 竞争无益」「在家多动的多个建议」）。
人工通读后定 106 个话题组，23 篇，232 条并入目标条目。脚本 `scripts/merge_preschool_topics.py`（幂等，人工清单，不改 en/zh 内容）。

目标条目新增 `en_parts` / `zh_parts`，按正文顺序逐段对齐：每段 en 是正文精确子串（归一化软连字符口径），每段 zh 直接复用第二轮译文，不改写、不发明。原文不相邻的句子不拼成一段，页面里中英各自逐行换行（行高 en 1.3 / zh 1.4）。

| 篇 | 话题组 |
|---|---:|
| cognitive-development-in-preschool-children | 4 |
| developmental-milestones-3-to-4-year-olds | 1 |
| emotional-development-in-preschoolers | 5 |
| growing-independence-tips-for-parents-of-young-children | 6 |
| hand-and-finger-skills-of-your-preschooler | 6 |
| is-your-child-ready-for-school | 6 |
| is-your-child-ready-to-read | 4 |
| movement-milestones-in-preschoolers | 5 |
| nightmares-and-night-terrors | 5 |
| preventing-preschool-expulsions-aap-policy-explained | 6 |
| safety-for-your-child-5-years | 6 |
| sexual-behaviors-young-children | 7 |
| social-development-in-preschoolers | 5 |
| talking-to-your-young-child-about-sex | 5 |
| your-preschoolers-physical-appearance-and-growth | 2 |
| a-vitamin-a-day | 2 |
| eating-out-without-reservations | 5 |
| feeding-and-nutrition-your-4-to-5-year-old | 7 |
| motor-activity-and-self-play | 3 |
| reducing-dietary-fat-for-preschoolers | 6 |
| sample-one-day-menu-for-a-preschooler | 1 |
| keeping-preschoolers-active | 5 |
| sports-goals-and-applications-preschoolers | 4 |

有效池：387 − 232 = **155 条**（核心 124 / 辅助 31）。校验：106 组 en/zh 逐段数一致、所有 en 段为正文子串、`zh_round1` 未改、无空译；浏览器 0 报错。
