# 二十四节气中英双语结构化数据 / 24 Solar Terms Bilingual Dataset

第一步成果：把微信公众号「陪伴与新生」的 24 篇节气文章中英介绍整理为结构化数据，供后续交互式学习网页使用。

## 文件

- `solar-terms.json` — 全部 24 个节气，按传统顺序（立春 → 大寒）排列。**唯一事实源**。
- `terms/<slug>.json` — 每个节气一份，字段相同，便于按需加载 / 单篇调试。
- `sources/<slug>.md` — 从原文抽取的中英对照文本，保留原始措辞，供校对与溯源。
- `index.html` / `app.js` / `style.css` — 交互式学习网页（第一期），直接打开 `index.html` 即可。
- `ui-data.js` — 由 `build_ui_data.py` 从 `solar-terms.json` 派生的界面数据：emoji、拼音、搜索关键词、完整单元中英对照，以及小挑战用的 `short` 精简短答案。
- `build_ui_data.py` — 重新生成 `ui-data.js` 的脚本；`python build_ui_data.py` 即可。
- `REQUIREMENTS.md` / `DECISIONS.md` — 需求稿 v0.7 与已确认的 6 项决策。

## 数据来源

- 入口文章：https://mp.weixin.qq.com/s/MuSrZJ9ky_A5ve5IR7VCsw （立冬）
- 其余 23 篇由入口文章内嵌链接取得，作者公众号：陪伴与新生。
- 每份 JSON 的 `source_url` 记录了对应原文地址，`published` 是原文发布日期（YYYY-MM-DD）。

微信对频繁访问有验证拦截，抓取时部分链接需更换查询参数重试；最终 24 篇正文全部取得，没有用外部资料补写。

## 字段说明

```json
{
  "id": "lichun",
  "order": 1,
  "name_zh": "立春",
  "name_en": "Beginning of Spring",
  "season": "spring",
  "title": "立春 Beginning of Spring | 与孩子一起中英双语学节气",
  "source_url": "https://mp.weixin.qq.com/s?...",
  "published": "2026-02-04",
  "vocabulary": [
    { "zh": "立春", "en": "Beginning of Spring" },
    { "zh": "东风", "en": "east wind" },
    { "zh": "春饼", "en": "spring pancake" }
  ],
  "intro": { "zh": "...", "en": "..." },
  "why_name": { "zh": "...", "en": "..." },
  "three_pentads": [
    {
      "order": 1,
      "name_zh": "东风解冻",
      "desc_zh": "...",
      "name_en": "East wind melts the ice",
      "desc_en": "..."
    }
  ],
  "customs": [
    { "name_zh": "迎春", "desc_zh": "...", "name_en": "Welcome Spring", "desc_en": "..." }
  ],
  "closing": { "zh": "...", "en": "..." },
  "note": { "zh": "（本文撰写过程中借助了AI查询资料……）", "en": null }
}
```

- `order`：1–24，按立春为第 1 个的传统顺序；四季各 6 个。
- `season`：`spring` / `summer` / `autumn` / `winter`。
- `vocabulary`：每节气 6 条重点词汇，第 1 条固定为节气名称本身，其余 5 条为手选的常见/重要词汇（避免「蛰虫」这类现代少用的词）；每条含 `zh` / `en`，英文紧跟中文显示。
- `three_pentads`：固定 3 条，“三候”；`name_zh` 去掉了“一候/二候/三候”前缀，但保留原文中的拼音标注（如「蛰（zhé）虫始振」）。
- `customs`：2–4 条不等，视原文篇幅而定。
- `note`：作者文末的 AI 辅助说明，英文原文未提供，故 `en` 为 `null`。数据保留以便溯源，页面不展示（原文链接里已有声明）。
- `appendix`：仅 `bailu.json` 有，对应原文末尾的「五行对应季节和颜色」附录。
- 中文里的弯引号、英文原文中的语法/措辞（包括个别不完整句）均按原文保留，未做润色或纠错。

## 校验

`terms/` 下 24 份 JSON 均通过校验：JSON 可解析、`order` 覆盖 1–24 且无重复、四季各 6 个、每份恰好 3 候且中英字段齐全、`intro` / `why_name` / `closing` 中英均非空。

## 交互式网页（第一期已实现）

本地预览：

```bash
cd zh/chinese-culture/solar-terms
python -m http.server 8000
# 打开 http://localhost:8000/
```

- 首页：整栏「二十四节气是什么？」介绍卡，上方横排春夏秋冬各一张代表插图（惊蛰·桃花 / 夏至·蝉 / 寒露·金黄菊花 / 小雪·枝头薄雪），下方中英标题，无短文案，点击进 `#/about`；首页不再放长段文字或节气歌。24 张节气图片卡片、中英文关键词搜索（含正文检索）、季节筛选。秋分代表图用「放风筝」（40.png），避免与春分「竖蛋」重复；`build_ui_data.py` 用 `REPRESENTATIVE_IMAGE` 覆盖 P1。
- 介绍页 `#/about`：概述 / Overview、由来 / Where They Come From、划分 / How They Are Divided 三段中英对照常驻展开；底部「二十四节气歌」四行，每行三行左对齐：汉字（字间空格，18px）/ 拼音（音节间空格，16px）/ 6 个圆角矩形卡片（固定 6 列：上方 4:3 节气代表图，下方仅中文名），**不附英文译词、无说明文案**（无权威英译），兼作全年总览。
- 详情页两个 tab：「学一学 / Learn」与「小挑战 / Challenge」。
- 学一学：四种显示模式（中英对照 / 仅中文 / 仅英文 / 词汇表）、单元点读、全文朗读（播放预生成 MP3，按单元高亮，可暂停 / 重头播放 / 调语速）；正文按「开篇 → 为什么叫「X」 → X的三候（每候5天） → X的习俗 → 结语」分组，分组标题用当前界面语言并带节气名（英文首字母大写），只有三候保留「一候 / 二候 / 三候」徽章，各组与结语前有浅灰细线；词汇表按「中文 / 英文」两行显示，每行一个朗读按钮，点击依次播放中文和英文 MP3。
- 小挑战：每节气 3 道题（名称释义单选 + 三候/习俗多选），4 选项、提交后反馈、计分与再试一次。选项用精简短答案：名称释义是手写的直接原因（如「春天开始了。」），尽量不含节气名里的汉字（季节字除外），且四个选项只从同一季节抽取；候/习俗只用名称。
- 对照粒度按作者意图：**完整单元对照，单元内部不切句**（见 `DECISIONS.md` 第 2 项）。
- 详情页顶部节气卡左右复用全站圆形 `‹ / ›` 按钮，可快速切换上一个/下一个节气，并保留当前 tab。
- 季节色：春绿、夏红、秋棕、冬蓝；内容页英文用同色系更深、更低饱和、更接近灰黑的颜色；浅色标签/边框不变。

朗读已改为播放预生成 MP3：中文智宇、英文 WeJames，不再使用浏览器系统语音。音频缺失时按钮禁用并提示。首页入口已从 `zh/index.html` 的「双语节气」链接进入本页面。

## 预生成语音包（已接入页面）

用腾讯云 TTS 按 `poetry-recite/data/generate_audio.py` 的思路生成，脚本为 `generate_audio.py`：

- 中文 `501003 智宇`、英文 `501008 WeJames`，均为大模型音色，24kHz MP3，语速 `-1`（0.8×）。
- 24 个节气 × 每个单元中英双语音频 + 6 条词汇中英双语音频 + 每节气中/英整篇朗读，共 965 个 MP3。
- 朗读文本只在 TTS 输入中做三类处理，**页面文字和 JSON 数据一律不变**：
  - 破折号分隔符替换为句号（中文 `—— / — → 。`，英文 `– / — → . `，下一字母大写）；单词内部连字符不变。
  - 中文括号拼音（如「蛰（zhé）虫始振」）会被 TTS 把汉字和拼音各读一遍。朗读时删掉括号，生僻字按注音换成同音常见字（`ZH_READ_AS` / `ZH_POLYPHONE`，如「雉（zhì）→至」「见（xiàn）→现」），保证只读一遍且读音以拼音为准。
  - 英文里的拼音转写（如 `(Lí)`、`Cí Ba`、`Nian Gao`）会被 WeJames 按英文拼读读坏。朗读时替换为文中已有的英文释义（见 `EN_SPEECH_FIX`），例如 `eating pears (Lí)` → `eating pears`。
  - 但引号内、后面跟 `means / meant / in` 的拼音是「某个汉字的意思」，换成对应汉字（见 `EN_PINYIN_HANZI`），让英文音色读汉字而非逐个念拼音字母。例如 `"zhi" means ...` → `"至" means ...`；本地已生效 14 处：`"Li" → "立"`、`"Jing" → "惊"`、`"Xia" → "夏"`、`"Shǔ" → "暑"`、`"Chu" → "处"`、`"He" → "禾"`、`"Deng" → "登"`、`"xiu" → "羞"`、`"Hua" → "花"`、`"Dong" → "冬"` 等。英文词（`Clear` / `Grain` / `Major`）不替换。
- `audio_manifest.json` / `audio-manifest.js`：文件路径、时长、原文与朗读文本；`audio/index.html`：可试听的预览页。
- `index.html` 引入 `audio-manifest.js`；`app.js` 用单个隐藏 `<audio>` 顺序播放各片段，按单元高亮，并保留暂停 / 重头播放 / 语速控制。语速是叠加在已生成 0.8× 音频上的倍率，界面显示「慢 / 中 / 快」= `0.9× / 1.1× / 1.4×`，默认中档 `1.1×`；旧存档值（0.9 / 1 / 1.1）自动归一到中档或对应档位。
- **待复核（换默认语速后必看）：** 现有 965 个 MP3 是中文智宇、英文 WeJames 统一 `Speed=-1`（脚本按 0.8× 计）生成，播放档位叠加后实际约 `0.72× / 0.88× / 1.12×`。若将来改用默认 `Speed=0` 重新生成，中英文基准语速都变快，需重新试听并调整播放档位；用户倾向中英文可分别设「慢 / 中 / 快」，不必共用一组倍率。当前先不动音频和 UI。
- 重新生成：`python generate_audio.py`；只重做某几个节气：`python generate_audio.py --ids lichun,yushui`；覆盖已有文件加 `--force`。凭证取自环境变量或用户级 Windows 环境变量。
- 音频没有字级时间戳（生成时 `EnableSubtitle=False`），MP3 无法按字替换；修文案只能整段重合成。改过朗读文本后需 `python generate_audio.py --ids <受影响的节气> --force` 才会覆盖旧文件；整篇 MP3 由各单元片段拼接，会一起更新。

## 第二期（未做）

图片 / 图片生成 API、跨节气综合测验与错题本、逐字点读与拼音。句子级人工对齐按作者写作意图不做。
