# SVG skill 对比实验

用用户分享的 flat-illustration-svg skill 流程，生成「饺子」场景，与模型三轮结果对比。

## skill 三步流程

1. **内容描述** → `dumplings/01_description.md`：元素清单、弯月形结构特征、色板、布局、可检查事实
2. **准确绘制** → `dumplings/02_draft.svg`：512×512 透明背景，单个饺子 def + use 复用
3. **美观微调** → `dumplings/03_final.svg`：褶纹加粗、颜色微调、五个饺子角度略有差异

## 自查

- 渲染草稿后亲自查看，发现「弯月感不足、内弧太平」，回改草稿
- 最终版在白底 (`final-white.png`) 和深底 (`final-dark.png`) 各渲染一次，透明背景下形状清晰
- 逐条对照描述：5 个弯月形饺子、凸面 6 道捏褶、凹面光滑、在盘中 —— 一致

## 对比结论

见 `compare-dumplings.html`。模型三轮都没画出标准饺子，SVG skill 结构准确。代价是形态偏图案化，不是照片级立体。

## 环境说明

渲染用 Edge 无头模式（Chrome 在当前环境截图不落盘，cairosvg 缺 cairo 库）。
