# 「我们的中国」建筑双语点读 · 调研与 MVP 计划

状态：2026-12-17 完成调研与计划；同日按用户确认收紧范围：**点读（逐字/词点击朗读）、语速控件、预生成 MP3 不在 MVP；浏览器自带朗读在 MVP**。同日完成 MVP 实现：12 条数据、本地 WebP 缩略图、列表 / 详情 / 单一语言开关 / 搜索 / 🔊 朗读 / 署名页 / 中文站入口。随后按 UI 精简要求调整卡片与返回按钮，并把「界面语言 + 内容模式」两个开关合并为「中文 / EN / 双语」单一开关。未改 `BACKLOG.md`。

---

## 1. 结论

技术侧确认「几乎纯复用」，可行。MVP 建议：

- 先做**中国古代建筑 / 文化遗址 12 条**，不做艺术作品、不做英文站入口、不做小挑战。
- 复用 `solar-terms` 的**单页壳、卡片列表**；语言与内容显示合并为一个三档开关，不移植点读、朗读队列、高亮、语速 UI 与 MP3 链路。
- 数据用 JSON 作唯一事实源，页面读由脚本生成的 inline JS（与 `ui-data.js` 同思路），保证双击 `index.html` 也能跑。
- 图片：Commons 明确许可的候选先逐张复核，缩略图本地 WebP，原图只留外链，配 `attribution.html`。
- 语音：MVP 接浏览器自带朗读（`SpeechSynthesis`），照 games 的轻量做法——按语言整段读名称 + 简介；不做逐字点读、不做字级高亮、不做语速控件、不生成 MP3。

真正的卡点仍是**逐图版权**和**双语简介事实准确性**，不是代码。

---

## 2. 调研发现

### 2.1 现有链路可复用程度

| 能力 | 现成实现 | 本轮状态 |
|---|---|---|
| 卡片 / 列表 | `solar-terms/app.js` 首页 24 卡 | 复用：改数据源，保留 hash 路由与卡片结构 |
| 语言 / 内容显示 | 单一三档开关：中文 / EN / 双语 | 合并原「界面语言」与「内容模式」，消除语义重复；卡片固定双名，详情按档位渲染 |
| 生成脚本 | `build_ui_data.py` | 仿写 `build_data.py`，JSON → inline JS |
| 版权页 | `core-knowledge/attribution.html` | 仿写逐文件署名表 |
| 点读 / 高亮 / 朗读队列 / 语速 UI / MP3 | `solar-terms` 全套音频链路 | **不在 MVP**；改用 games 式浏览器 `SpeechSynthesis`，整段读，无高亮、无语速控件 |
| 浏览器朗读 | `zh/games/words` `speakCurrentWord()`、`sort` `say()`、`math-click` `Audio.speak()` | **MVP 复用**：feature detect → `cancel()` → `SpeechSynthesisUtterance` → 按 `zh-CN`/`en-US` 选 voice → `speak()` |

入口位置：`zh/index.html` 现有「中国文化」子菜单（约 374–376 行）加一行即可。`en/index.html` 目前没有中国文化板块，MVP 不动。

### 2.2 图片版权事实

- Commons 的二次使用规则：逐文件确认许可；署名要给**原作者**而非上传者；许可要求链接要给出；改动需声明；Commons 不保证许可信息正确。热链可用但不推荐。
- 建筑本体古老 ≠ 照片可自由用。现代摄影作品各有 CC0 / PD / CC BY / CC BY-SA 等许可，必须逐张记录。
- CC0 / PD：最省心，商用也基本无障碍，仍建议自愿署名。
- CC BY：允许商用，必须署名 + 许可链接 + 标明改动。
- CC BY-SA：允许商用，署名 + 许可链接 + 改动声明 + 衍生品同许可。缩略图 / 转 WebP 属技术性改动，署名页写「已缩放并转为 WebP」即可。
- 仓库整体为 CC BY-NC 4.0；图片按**各自许可**单独标注，不把图片并入站点 NC 许可。若以后上 Etsy，优先只保留 CC0 / PD 条目。

### 2.3 与 backlog 假设的一处差异

`BACKLOG.md` §4.7 写「类比 Core Knowledge 的插图处理方式（公开图片 + 链接 + 缩略图）」。实测：

- `zh/core-knowledge/` 的 272 张图是 Commons **热链 500px 缩略图**，只选 PD / CC0，没有本地缩略图（见其 README 与 `attribution.html`）。
- 节气模块的本地图是 Gemini 生成的插画，不适合本模块（本模块必须展示真实建筑）。

因此本模块采用「本地 WebP 缩略图 + Commons 原图外链 + 逐图署名」，比 Core Knowledge 多一步本地化，但离线可用、链接失效仍有图。

### 2.4 缩略图策略再评估：本地还是热链

结论：**本地缩略图仍是最优解，但不照搬 Core Knowledge 的理由，而是因为这 12 张图是内容主体。**

| 方案 | 优点 | 缺点 | 判断 |
|---|---|---|---|
| 纯热链（Core Knowledge 做法） | repo 零增量；无下载 / 转码步骤 | 依赖 Commons 可用性与文件命名；中国大陆网络下 Commons 直链常慢或失败；`file://` 离线无图；文件被改名 / 删除即坏图；Commons 官方「可热链但不推荐」 | 否 |
| 本地 WebP 缩略图 + 原图外链 | 12 张约 <1MB；Cloudflare Pages 直出快；离线可用；不受 Commons 波动影响；许可义务不变 | 一次性下载 + 转码；需维护 `verified_on` | **推荐** |
| 本地原图 | 完全可控 | 12 张原图多为 3–28MB，合计几十 MB；静态站过重 | 否 |

补充判断：

- Core Knowledge 热链能接受，是因为 272 张全为 PD / CC0、只是速查器的辅助视觉；它已有 `onerror` 降级：图挂了就隐藏并显示「图片暂时无法加载 · Commons 原图 ↗」。但那只是兜底，主图缺失仍是内容缺失。
- 本模块只有 12 张，且图片就是内容主体（看的就是建筑本身），不能接受「图挂了只剩文字」。
- 许可层面两者无差异：热链也要署名，本地复制同样要署名 + 许可链接 + 改动声明。本地化**不增加**版权义务。
- 推荐实现：本地 WebP 作 `src`；`original_url` / `page_url` 留在外链字段；本地文件意外缺失时，`onerror` 降级为文字 + Commons 链接（可抄 `zh/core-knowledge/index.html` 约 920–940 行的同款逻辑）。

---

## 3. MVP 范围

**做**

- 12 条中国古代建筑 / 文化遗址，单类别起步。
- 卡片列表 + 详情：图、中英名称、中英简介。
- 单一语言开关：中文 / EN / 双语（同时决定界面文案与详情内容）。
- 名称搜索（轻量，非必需但成本极低）。
- 本地缩略图 + 原图外链 + `attribution.html`。
- 浏览器自带朗读：中文 / 英文各一个 🔊，整段读名称 + 简介。
- `zh/index.html` 挂入口。

**不做**

- 逐字 / 词点读、字级高亮、朗读队列、语速档位、预生成 MP3、腾讯云凭证。
- 艺术作品类、Etsy 素材包、英文站入口。
- 小挑战 / 测验、错题本、拼音。
- 原图入 repo、AI 生成建筑图、百度图片 / 商业图库抓图。
- 改 `BACKLOG.md`、自动提交。

语音口径：MVP 就有朗读按钮，但只做 games 式「点一下读一段」；不做 solar-terms 那套听读体系。

---

## 4. 目录与数据

建议目录：`zh/chinese-culture/our-china/`

```
MVP.md                     本计划
README.md                  运行与重建说明（下一轮）
index.html                 单页入口
app.js / style.css         交互与样式
data/landmarks.json        唯一事实源，12 条
data/landmarks-inline.js   由 build_data.py 生成，页面直接引用
build_data.py              JSON -> inline JS
images/<id>.webp           本地缩略图，640px 宽，q80
attribution.html           逐图署名与许可
```

数据字段（在 backlog 草案上补齐版权字段，不含音频）：

```json
{
  "id": "great-wall",
  "order": 1,
  "category": "architecture",
  "name_zh": "万里长城",
  "name_en": "The Great Wall",
  "location_zh": "中国北方",
  "location_en": "Northern China",
  "era_zh": "现存城墙多为明代修筑",
  "era_en": "Most surviving walls date to the Ming dynasty",
  "intro_zh": "两到三句，孩子能懂。",
  "intro_en": "Two or three short sentences.",
  "sources": [
    { "id": "s1", "label_zh": "UNESCO 世界遗产中心", "label_en": "UNESCO World Heritage", "url": "https://whc.unesco.org/en/list/438/", "accessed_on": "2026-12-17" }
  ],
  "facts": [
    { "key": "period", "zh": "…", "en": "…", "source_ids": ["s1"] }
  ],
  "image": {
    "thumb": "images/great-wall.webp",
    "alt_zh": "长城",
    "alt_en": "The Great Wall",
    "commons_file": "Great Wall of China July 2006.JPG",
    "author": "Velatrix",
    "license": "CC0",
    "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
    "page_url": "https://commons.wikimedia.org/wiki/File:Great_Wall_of_China_July_2006.JPG",
    "original_url": "https://upload.wikimedia.org/...",
    "verified_on": "2026-12-17",
    "modified": "已缩放并转为 WebP"
  }
}
```

不手改 `landmarks-inline.js`；每次改 JSON 后跑 `python build_data.py`。

---

## 5. 交互与浏览器朗读（MVP）

- 卡片：缩略图 + 固定中英双名；点卡片进详情。不含位置 / 简介 / 朗读按钮。
- 详情：大图 + 简介；中文 / EN / 双语三档分别显示中文 / 英文 / 两者，标题同档位。
- 每个简介旁一个 🔊：中文档只有中文按钮，EN 档只有英文按钮，双语档两个都有。点击读「该语言名称 + 简介」，一次一段。
- 图片点击：新标签打开 Commons 文件页；卡片下显示「作者 / 许可 / 来源」短署名，完整表在 `attribution.html`。

### 朗读实现（照 games 的轻量做法）

参考 `zh/games/words/index.html`（约 723–740 行）、`zh/games/sort/index.html`（约 834–875 行）、`zh/games/math-click/index.html`（约 311–340 行）：

```js
function speak(text, lang) {
  if (!window.speechSynthesis || !window.SpeechSynthesisUtterance) return;
  window.speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(String(text));
  u.lang = lang === 'en' ? 'en-US' : 'zh-CN';
  const voice = pickVoice(lang); // getVoices() 按 lang 前缀匹配并缓存；voiceschanged 时刷新
  if (voice) u.voice = voice;
  window.speechSynthesis.speak(u);
}
```

- 语速：不给用户控件；用浏览器默认（若要贴近 games，内部固定 `rate=0.85`，仍不暴露 UI）。
- 按钮 `.speaking` 态由 `onend` / `onerror` 清除；切换条目或离开详情时 `cancel()` 并复位。
- 不支持 `SpeechSynthesis` 的浏览器隐藏 🔊 或置灰提示，不影响其他功能。
- 明确不做：逐字 / 词点读、字级高亮、朗读队列、语速档位、音频文件、TTS 凭证。

---

## 6. 图片工作流与候选清单

流程：

1. 打开 Commons 文件页，人工确认当前许可、作者、可商用性；记录核验日期。
2. 用 Commons API 取 640px 缩略图，转 WebP，存 `images/<id>.webp`。
3. 回填 `image` 字段；跑 `build_data.py` 与署名页生成。
4. 拒收：许可不清、NC-only、来源不明、百度图片 / 商业图库、现代建筑主体。

候选表（本轮调研所得，未下载、未二次核验；落地前逐张打开链接复核）：

| # | 条目 | Commons 文件 | 许可 | 作者 |
|---|---|---|---|---|
| 1 | 万里长城 | `Great Wall of China July 2006.JPG` | CC0 | Velatrix |
| 2 | 故宫 | `The Forbidden City - View from Coal Hill.jpg` | CC BY-SA 3.0 | Pixelflake |
| 3 | 天坛 | `Beijing - Hall of Prayer for Good Harvests at the Temple of Heaven.jpg` | CC BY-SA 4.0 | Marek Śliwecki |
| 4 | 颐和园 | `Longevity Hill of the Summer Palace.jpg` | CC BY 2.0 | xiquinhosilva |
| 5 | 西湖 | `West Lake.JPG` | Public domain | Nat Krause |
| 6 | 秦始皇陵兵马俑 | `Terracotta Army - Pit 1 20240806 04.jpg` | CC0 | 沈澄心 |
| 7 | 大雁塔 | `Giant Wild Goose Pagoda 20240806 14.jpg` | CC0 | 沈澄心 |
| 8 | 乐山大佛 | `Leshan giant Buddha.jpg` | CC0 | Jan Kranendonk |
| 9 | 拙政园 | `The Humble Administrator's Garden, Suzhou, China (37825378061).jpg` | CC BY 2.0 | Ray in Manila |
| 10 | 布达拉宫 | `Potala.jpg` | CC BY 2.5 | Ondřej Žváček |
| 11 | 福建土楼 | `Tulou from Fujian - Aug 2022.jpg` | CC BY-SA 4.0 | HGShg |
| 12 | 丽江古城 | `Lijiang Old Town.jpg` | CC BY 2.0 | ChiralJon |

备选：大足石刻 `Dazu Rock Carvings (China) (33238216845).jpg`，CC BY-SA 2.0，Dr. Hans-Günter Wagner。故宫另有 CC0 老照片 `0964.a.1036.tif`，但可读性差，仅作兜底。

艺术类备选路线：The Met 的 Open Access 藏品图为 CC0，允许商用、不强制署名（见其 Open Access FAQ）。若下一轮改做「艺术作品」，优先走该路线，而不是故宫 / 博物馆非开放图。

---

## 7. 内容与事实核查

简介不写死骨架，由 `facts[]` 派生：可读的连贯段落，但不引入底稿之外的新信息。`facts[]` 是内部核对清单（不在页面展示），每条 `{ key, zh, en, source_ids, note? }`；`key` 取自受控词表 `period / creator / commissioner / function / material / form / feature / status / discovery / location`，可随分类扩展。`sources[]` 提供 `{ id, label_zh, label_en, url, accessed_on }`，facts 按 id 引用，页面「资料来源」区按此渲染。

核实规则：硬事实（年代 / 作者 / 身份）双源交叉，描述性事实单源即可；来源冲突时取两来源均成立的下界或交集，并把分歧写进 `note`（不进页面）。无来源、不确定的内容一律不写。

**总原则：不确定的、无来源的，一律不放；只放比较确定、正确的。**

来源优先级：UNESCO 世界遗产页 > 官方博物馆 / 景区页 > Commons 文件描述。

发布前检查：

- 每条 `facts[].source_ids` 都能在 `sources[]` 中找到；无悬空引用
- 中英事实一致（`facts` 逐条对齐，无单语多出信息）
- 英文短句、非逐字直译、无生僻词
- 无「最大 / 唯一 / 最早」等绝对化表述，除非来源明确写出
- 无比喻、无未挂来源的细节性修饰语

---

## 8. 实施顺序（已完成）

1. 定稿 12 条选目 + 每条来源链接。
2. 逐张复核图片许可，下载并转 WebP，生成署名数据。
3. 写 `landmarks.json`、跑 `build_data.py`。
4. 写 12 条中英简介并交叉核对。
5. 仿 `solar-terms` 写 `index.html` / `app.js` / `style.css` / `attribution.html`（列表 / 详情 / 切换 / 搜索 + games 式 🔊 朗读）。
6. 加 `zh/index.html` 入口，本地 `python -m http.server` 回归。
7. 人工验收后报告改动；不提交，等用户指令。

---

## 9. 验收标准

- 12 张卡片在 `file://` 直接打开也能显示（inline JS + 本地 WebP）。
- 单一语言开关三档可用且刷新后保持；名称搜索可用。
- 中文 / 英文简介各有 🔊，点击可整段朗读；页面**不出现**语速控件 / 字级高亮 / 音频文件。
- 不支持 `SpeechSynthesis` 时按钮降级隐藏或置灰，页面其余功能正常。
- 每张图在卡片和 `attribution.html` 都有作者 / 许可 / 来源链接；许可页可达。
- 12 条 JSON 字段齐全，`order` 唯一，`sources` / `facts` 非空且引用合法。
- 只改模块目录 + `zh/index.html` 一行；不改 `BACKLOG.md`；不 commit。

---

## 10. 风险与待确认

| 事项 | 风险 | 处理 |
|---|---|---|
| 图片许可 | 最大卡点；Commons 信息也可能有误 | 逐张复核 + 记录日期 + 署名页；有疑就换图 |
| 简介事实 | 年代 / 地点写错会教错孩子 | 每条留来源，发布前中英对读 |
| 商用边界 | 站点 CC BY-NC；未来 Etsy 更严 | 先保留 CC0/PD 优先；商用前重审 |
| 语音边界 | 容易把「双语点读」做成 solar-terms 式听读体系 | MVP 只放 🔊 整段读；无点读 / 高亮 / 语速 / MP3 |
| 范围蔓延 | 容易想一次做「全部中国代表」 | 锁死 12 条建筑，艺术另开一轮 |

需你拍板一点（不拍板则按默认值执行）：

1. 起步类别：默认**建筑 12 条**；若想先做艺术，改走 The Met CC0 路线。

已定方案：

- 缩略图：本地 WebP（约 <1MB），原图只留外链；理由见 §2.4。
- 语音：MVP 接浏览器自带朗读，照 games 做法，中英各一段；无点读 / 高亮 / 语速控件。

---

## 11. 后续想法与待决策（未实施）

- **语言切换重复（已解决）**：原「界面语言」与「内容模式」两个开关已合并为「中文 / EN / 双语」单一开关；旧 localStorage 键自动迁移到 `ourChinaLang`。代价：不再支持「中文界面 + 只看英文内容」这类交叉组合。
- **地图模式（2026-12-17 可行性调研：不建议直接做交互地图）**
  - 法规：`地图管理条例` 第 15 条要求向社会公开的地图送审（简单景区图 / 街区图等除外），第 16 条由登载者送审，第 21–22 条审核通过才有审图号并须显著标注；第 7 / 16 条要求编制单位有测绘资质并提交证书；第 49 条对应送审未送审可罚 10 万元以下。第 31 条：地图著作权另依著作权法。
  - 官方口径：自然资源部标准地图免费浏览 / 下载，**直接使用须标审图号**；「对地图内容编辑（包括放大、缩小和裁切）改动的，公开使用前需要送自然资源主管部门审核」；自助制图生成的地图同样须送审（2025-08-19 官方答复重申）。加标记属于编辑改动。
  - 底图安全：OSM / Google / Mapbox / ArcGIS 等国际底图在国内属典型「问题地图」（台湾、南海诸岛、钓鱼岛、藏南、阿克赛钦表示错误），不可用。
  - 路线对比：① 区域 / 省份索引（无地图图形）：零审核、成本最低，可回答「在哪里」到大区 / 省级，**推荐先做**；② 标准地图原图 + 审图号 + 侧边文字列表（不在图上标点）：合规最稳但交互弱；③ 天地图 / 高德 / 百度 / 腾讯 JS API：底图带审图号，需申请 key、域名白名单、复核服务条款并核对新增标注，可作后续真地图路线；④ 自绘 SVG / OSM + 标记：需测绘资质 + 送审 + 国界画法风险，**否决**。
  - 排版方案（非地图）：只用经纬度决定卡片在画布上的相对位置，不画国界 / 省界 / 海岸线 / 经纬网格，仅展示地名与简介入口。本质是布局，不是地图，不纳入上述合规讨论。
  - 若未来上 Etsy / 商用，②③ 需重新复核条款与授权，结论不自动沿用。

---

## 12. 参考链接

- 《地图管理条例》（国务院令 664 号）：https://www.gov.cn/zhengce/2015-12/14/content_5023591.htm
- 自然资源部标准地图服务系统（免费下载、审图号、编辑须送审）：https://bzdt.ch.mnr.gov.cn/
- 自然资源部 2025-08-19 官方答复（编辑标准地图须重新审核）：https://gi.mnr.gov.cn/202508/t20250819_2897593.html
- Commons 二次使用规则：https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia/zh
- The Met Open Access FAQ：https://metmuseum.org/policies/frequently-asked-questions-image-and-data-resources
- The Met Terms（OA = CC0）：https://www.metmuseum.org/policies/terms-and-conditions
- UNESCO 长城：https://whc.unesco.org/en/list/438/
- 本仓库 `zh/chinese-culture/solar-terms/README.md`、`DECISIONS.md`（仅参考页面壳与内容模式，不参考音频链路）
- 本仓库 `zh/games/words/index.html`、`zh/games/sort/index.html`、`zh/games/math-click/index.html`（浏览器朗读参考）
- 本仓库 `zh/core-knowledge/README.md`、`attribution.html`、`data/image-pilot.json`
