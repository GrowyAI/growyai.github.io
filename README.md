# 🌱 Growy

> **陪你和孩子共同成长**

在美国的华人家庭，如何找到不同文化下养育的平衡点，在快乐中学习和传承中国文化？我们一起探索。

Growy 是一套开放的育儿辅助工具集，涵盖儿童发展时间线、边玩边学、核心知识点速查、中国文化学习、周计划等，所有内容均可从统一首页直达。英文站面向英语家长，提供研究数据支持的育儿参考与中国文化启蒙。

> **仓库边界**：本公开仓库只放线上运行所需的文件。工作文档、构建脚本、样例、商品资料一律放私有仓库 `growy-workspace`；不要在此新增 `.md`、`.py`、`.csv`、`samples/`、`image-samples/` 或开发工具页。

## 🧰 现有工具

| 工具 | 说明 | 直达链接 |
|------|------|----------|
| 📊 儿童发展时间线 | 直观呈现 0–18 岁不同阶段真正值得投入精力的 3–5 个重点，帮你在信息不过载的情况下，把时间用在“这个年龄最重要的事”上。 | [timeline.html](zh/timeline.html) |
| 🎮 边玩边学 | 安静、轻松的小游戏，让孩子在玩耍中练习单词、数字、计算…… | [games/index.html](zh/games/index.html) |
| 💬 和 Growy 聊聊 | 当真实的育儿纠结发生时，Growy 根据你的家庭情况和孩子特点，提供信息与思路，陪你一起把问题想清楚。 | [growyai.lovable.app](https://growyai.lovable.app) |
| 📋 「重要/不紧急」周计划 | 帮忙碌的你把那些容易被挤掉、却真正重要的事，先放进这一周的时间里。不打卡，不监督，只是一份对自己的承诺。 | [priority.html](zh/priority.html) |
| ✏️ 父母“资格考试” | 0–18 岁育儿知识闯关，看看你能得多少分？ | [parent-exam/index.html](zh/parent-exam/index.html) |
| 💡 Growy 如何帮你 | 了解 Growy「辅助而不替代」的理念、它如何帮你缓解迷茫和焦虑，以及背后一位家长的个人故事。 | [about.html](zh/about.html) |

**每个年龄段该学什么？**（基于官方资料，快速筛选和查询孩子各阶段的核心知识范围）

- [美国 PreK-G8 核心知识点](zh/core-knowledge/index.html)
- [中国幼儿园 / 小学 / 初中课程标准](zh/china-curriculum/index.html)
- [中美课程标准，有什么区别？](zh/curriculum-compare/data/index.html)

**一起学中国文化**（华人孩子最值得了解的中国文化）

- [动画解诗歌](zh/chinese-culture/poetry-animation/index.html)
- [中英双语学24节气](zh/chinese-culture/solar-terms/index.html)
- [我们的中国 · 建筑](zh/chinese-culture/our-china/index.html)
- [中小学必背古诗文/经典课文](zh/chinese-culture/poetry-recite/index.html)

> 所有工具都可以从项目首页 `index.html` 快速访问，无需登录，即刻使用。英文站见 `en/index.html`。

## 🚀 快速开始

本项目为纯静态前端页面，无需安装依赖或构建。

1. 克隆仓库

        git clone https://github.com/GrowyAI/growyai.github.io.git

2. 用任意现代浏览器直接打开 `index.html` 即可。

如果只想在线体验，无需下载，直接访问首页对应的 GitHub Pages 或本地启动静态服务器均可。

## 🛠️ 技术栈

- HTML5 / CSS3
- 原生 JavaScript
- 每个页面均可独立运行，轻量、快速。

## 📊 内容数据源（字 / 词 / 短语 / 句）

`zh/games/` 下的字词数据以私有仓库 `growy-workspace/research/` 为**唯一数据源**，本仓库内的数据文件是快照。

- AI 助手改动字词前先读该仓库的 `AGENTS.md`（唯一数据源、三条硬规则、来源代码表）。
- 来源 / 许可查 `PROVENANCE.md`；优先级与破例规则查 `RULES.md`；近期改动查 `CHANGELOG.md`。
- 原子组（十二生肖、数字 1–10 等）必须整组保留，不按频率删字。
- **不要在本仓库直接改字词数据**：改私有仓库 → 重新生成视图。

## 📄 许可证

本项目整体采用 [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)（知识共享署名-非商业性使用）许可。  
你可以自由分享、改编内容，但需注明出处且不可用于商业目的。

例外：`zh/core-knowledge/` 中的知识点数据、中文翻译与派生表格来自 Core Knowledge® Foundation 的 CC BY-NC-SA 4.0 材料，属于改编作品，采用更严格的 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)，详见该目录的 [LICENSE-CONTENT](zh/core-knowledge/LICENSE-CONTENT) 与 [版权说明](zh/core-knowledge/attribution.html)。该目录中的程序代码仍沿用仓库整体许可。

## 📬 联系与反馈

Growy 还在持续生长中，你的任何想法都非常珍贵：

- 𝕏 Twitter/X：[Growy Learning](https://x.com/GrowyLearning)
- Substack：[Growy Learning Substack](https://substack.com/@growylearning)
- YouTube：[Growy Learning](https://www.youtube.com/@Growy-Learning)
- 代码仓库：[GitHub](https://github.com/GrowyAI)
- 微信公众号：[查看介绍](https://mp.weixin.qq.com/s/ftYUVkcBBGB3yZLWohW-uw)
- 反馈表单：[提出建议](https://forms.gle/apsWM1rhMNpKjVCe6)

---

© 2025–2026 Growy. All rights reserved.