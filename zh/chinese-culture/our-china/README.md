# 我们的中国 · 建筑双语点读（MVP）

12 处中国代表性建筑 / 文化遗址，中英双语简介，图片与逐图署名。

> **要加条目或加分类？先读 [`PLAYBOOK.md`](PLAYBOOK.md)** —— 记录了每个细节背后的要求与流程，以及扩展 SOP 与验收清单。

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

- 顶部「中文 / EN / 双语」单一开关：同时决定界面文案与详情内容；卡片固定显示中英双名。
- 卡片进详情；详情里每个简介旁有 🔊，点一下用浏览器自带朗读读「名称 + 简介」。
- 无逐字点读、无高亮、无语速控件、无 MP3；不支持 `SpeechSynthesis` 的浏览器会隐藏 🔊。
- 图片为本地 WebP 缩略图，原图只留外链；本地图片缺失时降级为文字 + Commons 链接。
- 完整署名见 `attribution.html`。

## 许可

页面代码沿用仓库 CC BY-NC 4.0；图片按 Commons 文件各自许可单独标注，不并入站点许可。
