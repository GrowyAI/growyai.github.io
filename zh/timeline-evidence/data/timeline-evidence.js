/* 证据层：把证据卡的结论接进 0–18 岁发展时间线（原型，未改动原站代码）。
 * 来源编号沿用 data/sources.json 的 s1–s13（由 claims-inline.js 提供）。
 * 这里不复制原文，只写独立中文转述 + 行内引用标记。
 * urgency 一律设为 1（一般）：证据强度 ≠ 发展关键期，不能混为一谈。
 */
window.TIMELINE_EVIDENCE_SKILLS = [
  { layer: "L1", skill: {
    name: "睡眠", segments: [
      { start: 4/12, end: 1, urgency: 1, evidence: "共识", source_ids: [3], checked: "已核对原文数字", desc: "4–12 个月每天睡 12–16 小时，包含小睡。[3]" },
      { start: 1, end: 2, urgency: 1, evidence: "共识", source_ids: [3], checked: "已核对原文数字", desc: "1–2 岁每天睡 11–14 小时，包含小睡。[3]" },
      { start: 3, end: 5, urgency: 1, evidence: "共识", source_ids: [3], checked: "已核对原文数字", desc: "3–5 岁每天睡 10–13 小时，包含小睡。[3]" },
      { start: 6, end: 12, urgency: 1, evidence: "共识", source_ids: [3], checked: "已核对原文数字", desc: "6–12 岁每天睡 9–12 小时。[3]" },
      { start: 13, end: 18, urgency: 1, evidence: "共识", source_ids: [3,10], checked: "已核对原文数字与建议", desc: "13–18 岁每天睡 8–10 小时；青少年需要更多睡眠，不是更少。[3][10]" }
    ]
  } },
  { layer: "L1", skill: {
    name: "营养与喂养", segments: [
      { start: 0.5, end: 1, urgency: 1, evidence: "共识", source_ids: [10], checked: "已核对原文建议", desc: "约 6 个月开始加辅食；过早加固体食物不会让宝宝睡整觉，反而可能让肚子不舒服。[10]" },
      { start: 3, end: 5, urgency: 1, evidence: "待核对", source_ids: [8], checked: "仅文章清单，具体建议待核对", desc: "花生等常见过敏原的引入时间要看孩子个体情况，不要一概推迟。[8]" }
    ]
  } },
  { layer: "L1", skill: {
    name: "健康与就医", segments: [
      { start: 0, end: 1/12, urgency: 1, evidence: "共识", source_ids: [4], checked: "已核对标题与摘要", desc: "新生儿接受维生素 K 注射，可预防可能危及生命的出血。[4]" },
      { start: 3, end: 6, urgency: 1, evidence: "共识", source_ids: [9], checked: "已核对原文清单", desc: "3、4、5 岁各有一次推荐的体检；把最想问的 3–5 个问题带上。[9]" },
      { start: 6, end: 12, urgency: 1, evidence: "共识", source_ids: [9], checked: "已核对原文清单", desc: "6 岁以后每年一次体检；带上最想问的 3–5 个问题。[9]" }
    ]
  } },
  { layer: "L1", skill: {
    name: "安全与预防", segments: [
      { start: 3, end: 5, urgency: 1, evidence: "待核对", source_ids: [6], checked: "仅标题与摘要", desc: "担心铅暴露时，先排查家中是否有老旧含铅油漆和尘土，并请儿科医生评估是否需要检测。[6]" },
      { start: 8, end: 12, urgency: 1, evidence: "待核对", source_ids: [5], checked: "仅标题与摘要", desc: "电动自行车相关伤害在上升；孩子骑行要戴合适头盔，别把电动车当普通自行车。[5]" }
    ]
  } },
  { layer: "L1", skill: {
    name: "屏幕与媒体", segments: [
      { start: 3, end: 5, urgency: 1, evidence: "共识", source_ids: [10], checked: "已核对原文建议", desc: "卧室不放电视、平板和手机；睡前至少 60 分钟关屏。[10]" }
    ]
  } },
  { layer: "L2", skill: {
    name: "感官处理", segments: [
      { start: 3, end: 5, urgency: 1, evidence: "有争议", source_ids: [2], checked: "已核对原文结论", desc: "孩子触觉和前庭觉反应敏感时（怕衣服标签扎、坐车晕车），先排查其他发育信号，别急着贴标签。[2] 感统疗法可作为综合方案的一部分，但现有研究有限且结论不一。[2]" },
      { start: 3, end: 5, urgency: 1, evidence: "有争议", source_ids: [2,12], checked: "政策已核对原文；图书仅书目信息", desc: "AAP 立场是「感统失调一般不应作为诊断」；Kranowitz 的书把感官处理差异作为理解孩子的框架，两者不是同一层级的证据。[2][12]" }
    ]
  } },
  { layer: "L3", skill: {
    name: "身体活动", segments: [
      { start: 0, end: 1/12, urgency: 1, evidence: "共识", source_ids: [13], checked: "已核对原文数字", desc: "出院回家第一天起，醒着且有大人看着时每天趴玩 2–3 次、每次 3–5 分钟；换尿布后或睡醒时做更容易坚持。[13]" },
      { start: 1/12, end: 2/12, urgency: 1, evidence: "共识", source_ids: [13], checked: "已核对原文数字", desc: "到约 7 周逐步增加到每天累计 15–30 分钟；宝宝不喜欢时先把玩具放在伸手可及处，不用硬撑。[13]" },
      { start: 1, end: 3, urgency: 1, evidence: "共识", source_ids: [11], checked: "已核对原文数字", desc: "每天至少 180 分钟身体活动，约等于醒着时每庆祝 15 分钟动一动；散步和户外自由玩耍都算。[11]" },
      { start: 3, end: 5, urgency: 1, evidence: "共识", source_ids: [1], checked: "分钟数已核对；「两类时间」为编辑性归纳", desc: "每天留出自由玩耍和大人的引导活动两类时间，3–5 岁至少 180 分钟，约等于醒着时每庆祝 15 分钟动一动。[1]" },
      { start: 6, end: 12, urgency: 1, evidence: "共识", source_ids: [1], checked: "已核对原文数字", desc: "6 岁及以上，大多数日子累计 60 分钟身体活动；每周 3 天加入强化肌肉和骨骼的活动。[1]" },
      { start: 12, end: 18, urgency: 1, evidence: "共识", source_ids: [1], checked: "已核对原文建议", desc: "青少年每天累计 60 分钟活动，每周 3 天加入强化肌肉和骨骼的活动；优先选能社交、能竞争的运动。[1]" }
    ]
  } }
];
