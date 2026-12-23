# 🌱 Growy

> **用科学与 AI 辅助你的育儿之路 —— 你陪孩子共同成长，我们陪你同行。**

Growy 是一套开放的育儿辅助工具集，帮助父母在信息爆炸的时代，把精力真正花在“最重要的事”上。  
目前包含时间线探索、益智游戏、AI 育儿咨询、优先级规划等多个轻量工具，所有内容均可从统一首页直达。

> **仓库边界**：本公开仓库只放线上运行所需的文件。工作文档、构建脚本、样例、商品资料一律放私有仓库 `growy-workspace`；不要在此新增 `.md`、`.py`、`.csv`、`samples/`、`image-samples/` 或开发工具页。

## 🧰 现有工具

| 工具 | 说明 | 直达链接 |
|------|------|----------|
| 📊 儿童发展时间线 | 直观呈现 0–18 岁不同年龄真正值得投入的核心能力，帮你在信息不过载的情况下，抓住“这个年龄最重要的事”。 | [timeline.html](zh/timeline.html) |
| 🎮 边玩边学小游戏 | 安静、轻松的小游戏，让孩子在玩耍中练习单词、数字、计算…… | [games/index.html](zh/games/index.html) |
| 🤖 AI 育儿伙伴 | 当你面对真实的育儿纠结时，Growy 结合你的家庭情况和孩子特点，提供信息与思路，陪你一起把问题想清楚。 | [growyai.lovable.app](https://growyai.lovable.app) |
| 📋 每周优先级规划 | 帮忙碌的你，把那些容易被挤掉却真正重要的事，先放进这一周的时间里。不打卡，不监督，只是一份对自己的承诺。 | [priority.html](zh/priority.html) |
| 💡 Growy 理念与故事 | 了解 Growy“辅助而不替代”的初心、它如何帮你缓解迷茫与焦虑，以及背后一位家长的个人故事。 | [about.html](zh/about.html) |
| 📚 美国核心知识点速查 | 按学前 / K–8、年级、学科和主题查找 Core Knowledge 核心知识点，中英对照、筛选搜索与大纲。 | [core-knowledge/index.html](zh/core-knowledge/index.html) |

> 所有工具都可以从项目首页 `index.html` 快速访问，无需登录，即刻使用。

## 🚀 快速开始

本项目为纯静态前端页面，无需安装依赖或构建。

1. 克隆仓库

        git clone https://github.com/GrowyAI/growy.git

2. 用任意现代浏览器直接打开 `index.html` 即可。

如果只想在线体验，无需下载，直接访问首页对应的 GitHub Pages 或本地启动静态服务器均可。

## 🛠️ 技术栈

- HTML5 / CSS3
- 原生 JavaScript
- 每个页面均可独立运行，轻量、快速。

## 📊 内容数据源（字 / 词 / 短语 / 句）

`zh/games/` 下的字词数据以私有仓库 `growy-workspace/priority/` 为**唯一数据源**，本仓库内的数据文件是快照。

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

- 𝕏 Twitter/X：[GrowyAI](https://x.com/GrowyAI)
- Substack：[GrowyAI Substack](https://growyai.substack.com)
- 代码仓库：[GitHub](https://github.com/GrowyAI)
- 微信公众号：[查看介绍](https://mp.weixin.qq.com/s/ftYUVkcBBGB3yZLWohW-uw)
- 反馈表单：[提出建议](https://forms.gle/apsWM1rhMNpKjVCe6)

---

© 2025 GrowyAI. All rights reserved.