# 我们的中国 · 双语点读

中国代表性文化符号，中英双语简介，图片与逐图署名。这是 **Level 1**（孩子认知骨架）：页面展示山河 9 条 + 建筑 12 条 + 绘画 9 条 = 30 条；数据源另存 10 件作为 Level 2（8 件美术史名作 + 哈尔滨冰雪节、海南三亚；不进列表 / 搜索，按链接仍可打开详情）。山河 11 条配图均为 Commons 高清原图并附授权证据，详见 [`CLASSIFICATION.md`](CLASSIFICATION.md)。

> **要加条目或加分类？先读 [`PLAYBOOK.md`](PLAYBOOK.md)** —— 记录了每个细节背后的要求与流程，以及扩展 SOP 与验收清单。
>
> **要做成书 / 定章目录 / 决定留哪些？读 [`CLASSIFICATION.md`](CLASSIFICATION.md)** —— 目录用「山河 / 建筑 / 绘画 / 工艺」四类，依据课标与教材的内容落点（官方载体形式退为出处标注）；含 Level 1 / Level 2 分层原则、绘画精简理由、认知原型池与待确认项。

## 运行

双击 `index.html` 即可（数据为 inline JS，不需要本地服务器）。
如需 HTTP 预览：`python -m http.server` 后访问 `/zh/chinese-culture/our-china/`。

## 重建数据

```
python build_data.py
```

`data/landmarks.json` 是唯一事实源；不要手改生成的 `data/landmarks-inline.js`。

每条含身份字段（名称 / 地点 / 年代）、`level`（`1` = 页面展示的 Level 1 核心，`2` = 仅存数据、不进列表 / 搜索的 Level 2）、`sources[]`（来源定义）与 `facts[]`（内部事实底稿，`{ key, zh, en, source_ids, note? }`）。`facts[]` 完整保留所有可核验事实（含 Level 2 的发源 / 馆藏 / 年代细节）；`intro_zh`/`intro_en` 是面向孩子的展示层——**一两句、身份定位 + 一个记得住的点**，只取筛选后的最重要信息，不引入 facts 之外的内容。筛选标准见 `CONTENT-REVIEW.md` §6、流程见 `PLAYBOOK.md` §4 步骤 4。来源逐条内部标注，页面只显示条目级「资料来源」。原则：不确定的、无来源的，一律不放。

Level 2 条目仍出现在署名页与 `commercial-rights.csv`（授权义务与将来复用不受影响），按 `#/landmark/<id>` 仍可打开详情，只是首页列表与搜索不显示。

## 交互

- 搜索框上方的分类 tab（山河 / 建筑 / 绘画，顺序见 `app.js` 的 `CATEGORY_ORDER`）切换内容，切换时停止朗读。
- 顶部「中文 / EN / 双语」单一开关：同时决定界面文案与详情内容；卡片固定显示中英双名。
- 卡片进详情；详情里朝代 / 地点行的中英文分行显示，每行各带一个 🔊，简介旁也有 🔊，点一下用浏览器自带朗读读对应语言的内容。
- 无逐字点读、无高亮、无语速控件、无 MP3；不支持 `SpeechSynthesis` 的浏览器会隐藏 🔊。
- 图片为本地 WebP，原图只留外链；本地图片缺失时降级为文字 + Commons 链接。
  - **卡片**统一用 4:3 横向缩略图、从画面中心裁剪（含立轴），画面整体适度提亮以提升可读性（自适应 gamma：越暗提得越多，亮图不提）。
  - **详情页**用完整画面大图（`image.full`）：仅当宽高比 >2.0 的超宽卷在横向窗口滚动、<0.5 的超高立轴在 3:4 竖向窗口滚动，均带滑动提示；其余比例按 contain 完整显示、不滑动。图片左右贴住卡片边缘（负 margin 抵消卡片 padding），卡片与屏幕的边距保留；署名行仍缩进。
- 完整署名见 `attribution.html`。

## 商用就绪（为将来出书准备）

每张图的 `image.rights` 记录商用授权证据：`status`（`clear` / `attribution` / `review`）、`basis`（具体依据，如 `PD-old-100-expired` / `CC BY-SA 4.0`）、`commercial_ok`、`attribution_required`、`share_alike`、`verified_on`、`note`。

- `clear`（23 条）：CC0 / 作者逝世逾百年的公有领域古画 / PD-self，可商用、无需署名。
- `attribution`（16 条）：CC BY / CC BY-SA，可商用但**必须署名**；SA 类用于整书还可能触发「相同方式共享」约束，若不想被约束宜替换图。
- `review`（1 条）：齐白石墨虾图（中国公版但 Commons 标注美国仍有版权主张），付费出版 / 跨境前须复核或换图。

每次 `python build_data.py` 会自动刷新 `data/commercial-rights.csv`（当前 **39/40 可商用**，含 `level` 列可区分两档）——要出书时按此表筛选即可。署名页 `attribution.html` 列出全部 40 条并对非 clear 条目显示商用标记。授权依据以 Commons 原图页为准，核验日为 2026-12-17 / 12-18。

## 许可

页面代码沿用仓库 CC BY-NC 4.0；图片按 Commons 文件各自许可单独标注，不并入站点许可。
