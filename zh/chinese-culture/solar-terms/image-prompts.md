> **已废弃**：最终采用 Gemini 四宫格流程，见 `image-samples/GEMINI-WORKFLOW.md`。本文件的英文复杂 prompt 仅供历史记录，不再使用。

# 节气配图 Prompt 设计（历史）

## 正确流程

第一轮翻车的原因：我把「简单场景词」直接丢给图像 API，跳过了中间一步。

```
原文 → 物品准确描述 → prompt → API
```

图像模型不认识中国特有物品：春饼被画成美式 pancake，春卷勉强凑合。所以 prompt 不能只写「spring pancakes and spring rolls」，必须先把物品换成**模型熟悉的视觉描述**。

## 风格（无首选，两种胜出）

| 风格 | 第一轮表现 |
|---|---|
| 极简平涂插画 | 最干净，主体清晰，无文字 |
| 扁平淡彩 | 胜出，但第一轮有黑边、元素偏多，prompt 里已加背景与 `no text` 约束 |

水墨淡彩出现乱码汉字、极简线描出现误读，本轮不采用。

## 物品准确描述

关键原则：
1. **不用中国专有食物名，用模型见过的通用视觉概念**。
2. **食物要写容器和摆放位置**：`on a small plate on a simple table` / `in a small bowl on a simple table`。只写食物名容易飘在空白背景上，模型也更容易画错。
3. **春联是文字例外**：对联的灵魂就是对仗文字，`empty surface` / `no text` 不符合常识，必须写出真实联句。

例：
- 春饼卷鲜蔬（不常见，模型画不对）→ **完全去掉**，只留春卷：`several golden crispy deep-fried spring rolls, cylindrical rolled pastry, on a simple table`
- 青团 → `round green glutinous rice cakes, smooth and glossy, on a small plate on a simple table`
- 烧仙草 → `a bowl of dark brown jelly dessert cubes on a simple table`（描述到位，但模型容易把仙草画成普通布丁，**高风险**）
- 五色饭 → `a bowl of white rice mixed with colorful grains on a simple table`（五色难画准，模型容易画成彩色糖果，**高风险**）
- 春联 → `a pair of red paper spring couplet scrolls lying flat on a simple table, black Chinese calligraphy written on them, the upper scroll reads "天增岁月人增寿" and the lower scroll reads "春满乾坤福满门", antithetical couplet`

春联选句说明：用最常见的七言对仗联「天增岁月人增寿 / 春满乾坤福满门」，上下联对仗工整。**横批是标配**（三要素之一），配「万事如意」；倒福是独立年俗元素，不属于春联本体。详见 `image-samples/batch-01/chunlian-01-research.md`。春联不依赖模型写字，改用笔画轮廓烘焙 SVG 路径（见下）。

69 条意象的完整准确描述见 `image-prompts.json` 的 `subject_accurate` 字段；春联一条有 `text_required: true`。

## Prompt 模板

```
# 极简平涂
Minimalist flat vector illustration of {subject_accurate}, clean solid colors, warm off-white background, no text.

# 扁平淡彩
Flat pastel illustration of {subject_accurate}, soft muted colors, warm off-white background, no text.
```

`image-prompts.json` 已为 69 条意象预生成 `prompt_flat` 和 `prompt_pastel` 两个字段，可直接给批量脚本用。

## 青团复测样例

`generate_accuracy_samples.py` 直接读 `image-prompts.json` 里的 prompt 出图，测的就是生产用 prompt。

```
# 极简平涂 · 青团
Minimalist flat vector illustration of round green glutinous rice cakes, smooth and glossy, on a small plate on a simple table, clean solid colors, warm off-white background, no text.

# 扁平淡彩 · 青团
Flat pastel illustration of round green glutinous rice cakes, smooth and glossy, on a small plate on a simple table, soft muted colors, warm off-white background, no text.
```

## 复测结果

- 极简平涂 · 青团：通过。绿色圆形糯米团子、小盘、桌面都在，无文字无异物。证明「通用视觉描述 + 容器 + 桌面」这条路有效。
- 扁平淡彩 · 青团：重试后通过。四个绿色团子、浅盘、干净无文字无异物，观感比平涂更柔和。
- 手写 SVG · 青团：`accuracy/qingtu.svg`。100% 可控、零网络请求，但高光和形状偏几何，观感不如模型淡彩版。三方案并排见 `accuracy/compare.html`。
- 春联：模型版未出图。改用 SVG：`accuracy/chunlian.svg`，文字为真实汉字，不用模型写字。

## 渲染方案分工

| 类型 | 方案 | 例子 |
|---|---|---|
| 规则几何、需文字 | SVG | 春联、青团、饺子、汤圆、鸡蛋、风筝、折扇 |
| 有机自然形态 | 模型 | 麦穗、蝉、萤火虫、露珠、彩虹、飞雁、菊花 |
| 高风险食物 | 单独测后再定 | 烧仙草、五色饭 |

春联必须 SVG：模型写中文必然乱码。已有 `zh/games/trace` 的 APL 授权笔画数据（39 字，缺春联 12 字）可作为文字来源。

## 扁平淡彩多场景实测（8 张）

脚本 `generate_pastel_batch.py`，直接读 `image-prompts.json` 的 `prompt_pastel`，结果在 `image-samples/pastel/`。

| 场景 | 类型 | 结果 |
|---|---|---|
| 春卷 | 几何食物 | 通过。圆柱卷状、金黄色，明显是春卷不是 pancake |
| 饺子 | 几何食物 | **翻车**。`a plate of dumplings` 画成小笼包/包子，半月褶饺子没画出来 |
| 桃花 | 花卉 | 通过。粉色花瓣、花蕊、枝条，准确且好看 |
| 蝉 | 动物 | 通过。透明长翅、大眼、停在树枝上，不是甲虫 |
| 萤火虫 | 复杂自然 | 通过。枯草丛中多个黄绿光点，意境准确 |
| 五色饭 | 高风险食物 | **翻车**。白米饭撒彩色糖豆，不像五色糯米饭 |
| 烧仙草 | 高风险食物 | **翻车**。画成巧克力方块，不像仙草冻 |
| 风筝 | 几何非食物 | 通过。菱形带长尾，风格偏蜡笔但主体准确 |

结论：扁平淡彩对**自然场景和几何主体**稳定；对**中文特有食物**即使写了通用视觉描述仍会翻车。饺子和两个高风险食物需要改描述重测，或改用 SVG。

## 用户严格标准复盘：prompt 问题 vs 模型问题

用户按逐像素精度审阅第一轮 8 张，全部不通过。复盘结论：**5 个是 prompt 问题，3 个是模型硬伤；但用户标准本身超出模型可控范围**。

### prompt 问题（我漏写或写错，可修）

| 场景 | 根因 |
|---|---|
| 春卷 | 只写了 `on a simple table`，根本没写盘子；也没写大小一致 |
| 风筝 | 描述里压根没有线 |
| 蝉 | 写的是 `tree branch`（树枝），用户要的是树干 |
| 萤火虫 | `a pile of dry grass` 的 pile 导致画成一丛，应该是 `a field of` |
| 饺子 | `a plate of dumplings` 太笼统，模型默认调出小笼包 |

### 模型硬伤（prompt 已尽力）

| 场景 | 根因 |
|---|---|
| 烧仙草 | `dark brown jelly dessert cubes` 已是通用视觉描述，模型仍画成巧克力——没有仙草冻概念 |
| 五色饭 | `white rice mixed with colorful grains` 已描述，画成糖豆——没有染色糯米概念 |
| 桃花 | prompt 写了 `Flat pastel`，模型仍画得写实、树枝倒长——风格遵循和细节不可控 |

### 关键判断

用户标准细到「树枝倒着长」「蝉颜色不对」「春卷大小一致」，属于逐像素可控细节。图像模型每次生成都有随机性，prompt 再完美也保证不了。prompt 修复能救回一部分，但长期符合标准的只有 SVG。

## 第二轮：prompt 修正后重测 6 张

脚本 `generate_pastel_v2.py`，结果在 `image-samples/pastel-v2/`。修正：春卷加盘子+uniform size；饺子改 half-moon + crimped edges；桃花/整体加 `simple stylized flat shapes, minimal realistic detail`；蝉改 trunk + dark brown；萤火虫改 `a field of`；风筝加 flying string。

| 场景 | 结果 |
|---|---|
| 春卷 | 部分改善。盘子有了，但大小仍不一致（透视+长度参差） |
| 饺子 | 部分改善。变成带褶饺子，但褶纹偏包子式放射褶，非半月饺侧边褶 |
| 桃花 | **通过**。扁平化生效，树枝方向自然，无倒长 |
| 蝉 | 部分改善。树干和深褐色对了，但翅膀变黄不透明，姿态像趴着 |
| 萤火虫 | 部分改善。满地枯草达成，但草偏金黄像稻田，萤火虫画成实体飞虫非光点 |
| 风筝 | 基本达标。菱形+线有了，但尾巴和线合并，无长尾装饰 |

结论：prompt 修正能让「大结构」对，但「细节精度」仍不稳定。再次印证 SVG 是长期方向。

## 极简平涂第二轮（prompt 修正后）

脚本 `generate_flat_v2.py`，结果在 `image-samples/flat-v2/`。用修正后的同一份 prompt，只换 `prompt_flat`。

| 场景 | 结果 |
|---|---|
| 青团 | 通过（基准，第一轮已过） |
| 桃花 | **通过**。扁平色块漂亮，树枝方向自然，花蕊结构对，无倒长 |
| 春卷 | 部分达标。盘子和大小一致达成，但颜色偏橙黄、断面螺旋纹是脑补 |
| 饺子 | **翻车**。画成圆饼/馅饼，褶纹是放射装饰点，完全不是半月饺 |
| 蝉 | **翻车**。树干和深褐对了，但蝉倒挂着，姿态不自然 |
| 萤火虫 | 不达标。满地草有了，但草偏金黄像稻田，光点极弱 |
| 风筝 | 不达标。菱形+长线有了，但线尾巴合并，没有尾巴 |

结论：极简平涂比淡彩略稳（桃花通过），但食物和动物细节仍不可控。

## SVG skill 对比实验

用户分享 `flat-illustration-svg` skill，按「描述 → 绘制 → 渲染自查 → 美观微调」三步做饺子，与模型三轮对比。结果在 `image-samples/svg-skill/`：

- 模型三轮（淡彩 v1 小笼包、淡彩 v2 包子褶、极简平涂 v2 圆饼馅饼）全翻车
- SVG skill 的 `03_final.svg` 结构准确：弯月轮廓、凸面 6 道捏褶、凹面光滑、5 个在盘中
- 代价：形态偏图案化（像贝壳/拱门），不是照片级立体

对比页 `image-samples/svg-skill/compare-dumplings.html`。说明见同目录 `README.md`。

渲染环境：Edge 无头模式可用；Chrome 截图不落盘；cairosvg 缺 cairo 库不可用。

## 简单 prompt 效果实验（三只冒热气饺子）

用户给出一段精细 prompt：先写结构特征再出 SVG，纯色块、不描边、低饱和、512 透明背景。结果在 `image-samples/prompt-test/dumplings-steam/`，对比页 `compare.html`。

迭代 4 次均未达标：
1. 饺子皮与盘内色太近，主体被吞，只剩褶片浮在盘上
2. 弯月路径画反，开口朝上
3. 褶子坐标与弧错位，成散落菱形
4. 明度差拉开后，饺子变成立在盘后缘的"山丘"，不是躺在盘里的弯月

**判断**：prompt 本身清晰，差距在 SVG 造型执行。同样物体描述，skill 三步流程（展开结构特征到几何语言 → 绘制 → 渲染自查 → 美观微调）产出的 `svg-skill/dumplings/03_final.svg` 结构准确。skill 的价值在于强制把描述细化成可检查的结构事实，并在渲染后逐条核对。

## 第一批结果（2026-12-05）

- **春联**：用户指出漏了横批和倒福的核查。补查资料后确认：春联三要素 = 上联+下联+横批，横批是标配；倒福是独立年俗元素且大门正贴，不属于春联本体。核查记录见 `image-samples/batch-01/chunlian-01-research.md`。重画加横批「万事如意」，横批左起→上联左、下联右。定版 `chunlian-v4.png`。
- **麦穗**：SVG 胜出。文生图形态饱满但麦穗间秆断开、留白少；SVG 简洁、三支有高低差异。
- **白露茶**：文生图主体好（带把手、光影）但背景有两条米色竖条；SVG v1 太几何。v3 参考文生图主体重画——蓝灰渐变杯身 + 把手 + 淡黄茶汤只在杯口 + 左侧高光 + 干净背景，胜出。

**流程教训**：skill 第一步（查资料）不可跳过。此前春联只画两条长条就是因为没查构成公文。每条 A 层意象必须先写 `NN-research.md` 核查完整构成与事实，再动笔。

### 定版固定目录

`image-samples/final/` 是定版图唯一入口：

- `chunlian.svg` / `wheat-ears.svg` / `bailu-tea.svg`：源 SVG
- `chunlian.png` / `wheat-ears.png` / `bailu-tea.png`：1024 × 1024 渲染大图
- `index.html`：大图预览页（单列铺满，不用缩略图）
- `ARPHICPL.TXT` / `chunlian-strokes.json`：春联笔画数据及许可

定版规格：**主体撑满画布，四周只留极少边距（春联约 3%，麦穗约 4%，茶杯贴合）**，方便后续排版。

### 第一批微调（同日）

- **春联字体版权**：原用 `KaiTi/STKaiti/SimSun`。STKaiti（华文楷体）明确「商用须授权」，KaiTi/SimSun 有跨平台版权争议，全部弃用。改用现成的开源矢量笔画 `hanzi-writer-data` 的 `strokes` 轮廓（APL，上一轮已做合规：`ARPHICPL.TXT` + 修改声明），由 `build_chunlian_svg.py` 抓 12 字烘焙成 SVG path，同色描边轻量加粗（描边从 60 降到 18 单位）。`chunlian-strokes.json` 与 `ARPHICPL.TXT` 同目录存放。定版 14 字完整、无溢出。
- **麦穗**：6 对麦粒（原 4 对）、下方颗粒大于上方；麦秆改为一条圆滑大弧线（用户指出不要多次拐弯）；主体撑满画布。
- **白露茶**：把手改纯色填充（无描边）；向杯身内移约一个把手粗细；两端都接杯身；杯底加蓝色扁椭圆圆柱底座；收紧 viewBox 让主体撑满、投影不再被裁。

## 分层方案（当前待拍板）

三轮模型和多次 SVG 实测结论：
- 模型：自然/几何类可辨认，中式食物和动物细节不可控，逐像素标准达不到
- SVG：结构 100% 可控，**配色是关键变量**——水饺结构一直正确，暖黄+深褐褶被误判成包子；换灰白米皮+浅褶后立即达标（`prompt-test/dumplings-steam/recolor.svg`）
- 用户认知纠正：弯月形不是饺子，正确是鼓胀半圆（底弧光滑、顶弧捏褶、中间厚）

分层见 `image-tiers.md`：A 层 12 条走 SVG、B 层 51 条模型淡彩、C 层 6 条剔除。已拍板，`image-prompts.json` 已加 `tier` 字段（63 条）。B 层用户要求每条双路对比：文生图一遍 + 代码 SVG 一遍，挑好的。

## 批量生成策略

一次 API 只画一张，不用四宫格 prompt。四宫格在同一 prompt 里画多场景，容易串场、元素混格、单格翻车整张废，且无法单独重生成。批量效率由脚本顺序请求解决，展示层用 HTML 排四宫格。

## 下一步

- 按 AB 分层、小批量继续：每条 B 层意象文生图 + SVG 双路，用户挑
- 烧仙草、五色饭属 C 层已剔除
- 全部过关后再写批量脚本全量生成

本轮未 commit。
