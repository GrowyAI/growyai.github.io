# 我们的中国 · 双语点读

中国代表性建筑 / 文化遗址与绘画名作，中英双语简介，图片与逐图署名。当前两个分类：建筑 12 条、绘画 17 条。

> **要加条目或加分类？先读 [`PLAYBOOK.md`](PLAYBOOK.md)** —— 记录了每个细节背后的要求与流程，以及扩展 SOP 与验收清单。
>
> **要做成书 / 定章目录？读 [`CLASSIFICATION.md`](CLASSIFICATION.md)** —— 目录用「山河 / 建筑 / 绘画 / 工艺」四类，依据课标与教材的内容落点（官方载体形式退为出处标注），含候选条目池与待确认项。

## 运行

双击 `index.html` 即可（数据为 inline JS，不需要本地服务器）。
如需 HTTP 预览：`python -m http.server` 后访问 `/zh/chinese-culture/our-china/`。

## 重建数据

```
python build_data.py
```

`data/landmarks.json` 是唯一事实源；不要手改生成的 `data/landmarks-inline.js`。

每条含身份字段（名称 / 地点 / 年代）、`sources[]`（来源定义）与 `facts[]`（内部事实底稿，`{ key, zh, en, source_ids, note? }`）。简介由 facts 派生、不引入新信息；来源逐条内部标注，页面只显示条目级「资料来源」。原则：不确定的、无来源的，一律不放。

## 交互

- 搜索框上方的分类 tab（建筑 / 绘画）切换内容，切换时停止朗读。
- 顶部「中文 / EN / 双语」单一开关：同时决定界面文案与详情内容；卡片固定显示中英双名。
- 卡片进详情；详情里朝代 / 地点行的中英文分行显示，每行各带一个 🔊，简介旁也有 🔊，点一下用浏览器自带朗读读对应语言的内容。
- 无逐字点读、无高亮、无语速控件、无 MP3；不支持 `SpeechSynthesis` 的浏览器会隐藏 🔊。
- 图片为本地 WebP，原图只留外链；本地图片缺失时降级为文字 + Commons 链接。
  - **卡片**统一用 4:3 横向缩略图、从画面中心裁剪（含立轴），画面整体适度提亮以提升可读性（自适应 gamma：越暗提得越多，亮图不提）。
  - **详情页**用完整画面大图（`image.full`）：超宽卷（宽高比 ≥ 1.5）在 4:3 横向窗口里滚动、超高立轴（≤ 0.75）在 3:4 竖向窗口里滚动，均带滑动提示；中等比例按 contain 完整显示。图片左右贴住卡片边缘（负 margin 抵消卡片 padding），卡片与屏幕的边距保留；署名行仍缩进。
- 完整署名见 `attribution.html`。

## 商用就绪（为将来出书准备）

每张图的 `image.rights` 记录商用授权证据：`status`（`clear` / `attribution` / `review`）、`basis`（具体依据，如 `PD-old-100-expired` / `CC BY-SA 4.0`）、`commercial_ok`、`attribution_required`、`share_alike`、`verified_on`、`note`。

- `clear`（21 条）：CC0 / 作者逝世逾百年的公有领域古画 / PD-self，可商用、无需署名。
- `attribution`（7 条）：CC BY / CC BY-SA，可商用但**必须署名**；SA 类用于整书还可能触发「相同方式共享」约束，若不想被约束宜替换图。
- `review`（1 条，齐白石墨虾图）：中国公版但 Commons 标注美国仍有版权主张，付费出版 / 跨境前须复核或换图。

每次 `python build_data.py` 会自动刷新 `data/commercial-rights.csv`（当前 **28/29 可商用**）——要出书时按此表筛选即可。署名页 `attribution.html` 对非 clear 条目显示商用标记。授权依据以 Commons 原图页为准，核验日 2026-12-17。

## 许可

页面代码沿用仓库 CC BY-NC 4.0；图片按 Commons 文件各自许可单独标注，不并入站点许可。
