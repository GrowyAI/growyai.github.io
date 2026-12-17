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
