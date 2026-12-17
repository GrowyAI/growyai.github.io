# AAP Teen 段原始素材统计（stage1，仅英文）

## 现状（2026-12-16）

按 v2 两轮制：**第一轮只收人工逐句读原文后抄写的完整语义单元，不翻译**。数据放 `raw/en/teen/`，`zh` 全空。

| 指标 | 数值 |
|---|---:|
| 文章数 | 45（development 7 / dating-sex 5 / fitness 6 / nutrition 10 / safety 7 / school 3 / substance-abuse 8） |
| 条目数 | 398（development 85 / dating-sex 47 / fitness 36 / nutrition 61 / safety 54 / school 29 / substance-abuse 86） |
| 中文非空 | 0 |
| en 非正文子串 | 0 |
| 重复/断号 | 0 |
| 年龄字段异常 | 0 |
| 补全补丁 | 0 |
| link_only 文章 | 1（`fitness/physical-activities-for-teens`，正文仅为活动时长清单，无家长决策要点） |
| 年龄字段 | `age_label`（原文措辞）+ `age_years`（仅原文有数字时填），无 `age_months` |
| 校验方式 | 人工逐篇读 `body_en` → 人工挑完整独立语义单元（问题/条件/结论整段、指代不悬空、列表不切裸项）→ 从原文精确抄写 → 落盘后校验 en 为正文子串、编号连续 |

## 文章级筛选

sitemap `teen` 段英文 `/Pages/` 文章去重后 82 篇 → 排除专业医疗（疫苗/治疗流程/药物生理）/政策倡导（合法化、政策声明）/性别议题（出柜、性少数健康、堕胎隐私政策）/低频（保姆、纹身穿孔、暑期工、成人过渡项目）等 → 入选 45 篇。URL 清单 `.cache/teen_urls_en.json`，正文缓存 `raw/aap/teen/`（本地核对用，不发布）。

其中 1 篇（`safety/why-parents-are-so-important-in-teen-driver-safety`）站点持续返回 401，已从清单剔除。

## 领域分布（domain）

健康 107 · 安全 103 · 心理 63 · 营养 41 · 家庭 33 · 运动 26 · 认知 13 · 睡眠 5 · 媒体 4 · 性教育 2 · 综合 1。

## 收录取舍

- 专业医疗细节不收：药物生理机制、处方药具体剂量方案、器具使用流程、性传播感染医学清单。
- 家长可判断的留：正常发育范围、何时就医信号、日常护理、安全规则（驾驶/派对/网络）、如何与孩子对话、底线设定。
- 抓取噪声（作者署名、`Article Body`、`Last Updated`、版权声明、纯视频/信息图/外链）不收。
- 可填写表单（如 `teen-driving-agreement` 的协议模板）只收开头说明段，填空表格不收。

## 编码处理

AAP 各篇撇号混用直 `'` 与弯 `’`。落盘脚本 `write_teen_item.py` 在原文**只含弯撇号**时把 items 的直撇号统一转弯；混用篇目按原文实际字符人工对齐。所有 en 均为 `body_en` 的归一化精确子串（归一化仅去软连字符/零宽字符、压缩空白）。

第二轮（单独翻译）尚未开始。全 0–18 岁阶段（Baby/Toddler/Preschool/School/Teen）stage1 抓取已全部完成。
