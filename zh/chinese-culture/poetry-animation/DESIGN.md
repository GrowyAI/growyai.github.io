# 动画解诗歌 · 整体设计

> 目录：`zh/chinese-culture/poetry-animation/`
> 状态：方案已确认，2026-12-16 开工。
> 上级栏目：`zh/chinese-culture/`（与 `poetry-recite/`、`solar-terms/` 平级）

---

## 1. 定位

- **一句话**：24首零基础诗歌启蒙：读到哪，画面就演到哪。
- 用户：学前儿童第一次认识古诗；家长陪看。
- 卖点：零基础、无音乐、无复杂内容；画面跟着朗读走。
- 不做：识字考核、拼音教学、跟读评分、打卡记录、自动连播。
- 与 `poetry-recite/` 的关系：这里是学前入口；那边是中小学朗读识字。这里不重复文本数据，只在需要讲解音频时引用那边的文件。

---

## 2. 核心决策

| 项目 | 决策 | 理由 |
|---|---|---|
| 视频版本 | **只用无字幕视频，24 个** | 有字幕版只是整诗贴屏，信息冗余；无字幕版体积仅 15MB（比 48 个版本少一半） |
| 诗句显示 | HTML 叠层 + 逐句高亮 | 用 ASR 时间轴驱动；文本清晰可控，可后续扩展拼音/样式 |
| 朗读音频 | 视频自带原声 | 动画与朗读本就同步 |
| 讲解音频 | **直接引用** `../poetry-recite/audio/<id>/vern.mp3` | 同一 repo、同一子目录，不复制，零冗余 |
| 片头 | 讲解模式下跳过片头 2.68–5.96s | 片头是标题/作者朗读，讲解音频里没有对应内容 |
| 水印 | 所有视频右上角烧录 `Growy 陪伴与新生` | 保护自有动画与配音；右上角避免干扰底部诗句 |

---

## 3. 水印规格

- 文字：`Growy 陪伴与新生`（英文与中文之间一个半角空格）
- 位置：右上角，`x = w - tw - 18 : y = 18`
- 字体：`C:/Windows/Fonts/msyh.ttc`（微软雅黑），22px
- 样式：白色 **100%** 不透明 + 黑底 **25%** 不透明，`boxborderw=5`
- 压制方式：从**原始无字幕视频**一次性压制，不在已压缩视频上二次编码
- 编码：H.264 main / yuv420p / 720×960 / CRF 27 / AAC 64k / faststart

---

## 4. 两种播放模式

### 模式 A · 朗读（默认）
- 视频：`videos/<诗名>.mp4`，原声，从 0s 播放
- 诗句 HTML 叠层在画面下部，读到哪句哪句高亮
- 高亮时间来自 `data.js` 的 `lines[].start/end`
- 无高亮时（片头标题/作者段）所有行保持低亮

### 模式 B · 跟讲解看一遍
- 同一个视频，`muted = true`，从 `introEnd` 起播
- 同时播放 `../poetry-recite/audio/<id>/vern.mp3`
- `video.playbackRate = (videoDuration - introEnd) / vernDuration`
- 诗句叠层隐藏，减少干扰
- 实现细节：设 `currentTime` 后等 `seeked` 事件，再设 `playbackRate` 并同时 `video.play()` / `audio.play()`

---

## 5. 数据与文件

```
poetry-animation/
  DESIGN.md
  index.html
  style.css
  app.js
  data.js                 # window.POEMS，24 条
  videos/*.mp4            # 24 首，带水印
  posters/*.jpg           # 24 张
  data/transcripts.json   # ASR 备用数据（含行级时间），不直接被页面加载
```

`data.js` 单条字段：
```js
{
  id: "g1上_2",
  title: "咏鹅",
  dynasty: "唐",
  author: "骆宾王",
  duration: 15.116,
  introEnd: 4.08,
  vernDuration: 12.77,
  playbackRate: 0.86,
  video: "videos/咏鹅.mp4",
  poster: "posters/咏鹅.jpg",
  vern: "../poetry-recite/audio/g1上_2/vern.mp3",
  lines: [
    { text: "鹅，鹅，鹅，曲项向天歌。", start: 4.08, end: 8.53 },
    { text: "白毛浮绿水，红掌拨清波。", start: 9.35, end: 14.54 }
  ]
}
```

- id 映射以 `video-poem-id-map.json` 为准：绝句=g2下_25、古朗月行=g1上_5、悯农=g1上_4。
- 52 行诗句全部可在 ASR 文本中对齐；显示文本取原诗，不取 ASR，避免识别错字。
- 行级时间精度约 ±0.3–0.5s（ASR 为短语级），对学前启蒙足够。

---

## 6. 页面结构

- 列表：24 张卡片（poster、标题、朝代作者、时长），不分组、不搜索，按《动画解诗歌列表.md》顺序。
- 播放页：hash 路由（`#咏鹅`），返回按钮回列表。
- 播放页元素：视频容器、标题/作者、模式 A/B 按钮、上一首/下一首。
- 首页入口：`zh/index.html` →「一起学中国文化」新增 `动画解诗歌`。

---

## 7. 开发分期

- **P0（进行中）**：行级时间轴与 `data.js`；24 个带水印视频 + 24 张 poster。
- **P1（进行中）**：列表页、播放页、模式 A/B、首页入口。
- **P2（后续）**：逐字高亮、拼音开关、6 组连播合集（同样带水印）、全屏按钮。

---

## 8. 验收标准

1. 24 首卡片可点开，视频与 poster 全部存在。
2. 模式 A：诗句随朗读逐句高亮，无错位到下一句。
3. 模式 B：视频静音、从片头后起播、讲解音频与画面同步起止；切换时无残留声音。
4. 水印每帧可见于右上角，文字为 `Growy 陪伴与新生`，不遮挡诗句叠层。
5. 所有资源走 repo 相对路径；讲解音频不复制。
6. 页面为纯静态，双击 `index.html` 或通过本地 HTTP 服务均可运行。

---

## 9. 变更记录

- 2026-12-16：方案从「有字/无字双视频」改为「单无字幕视频 + HTML 逐句高亮」；水印由右下改右上，文字加空格，白色 100% / 黑底 25%。
- 2026-12-16 播放页精简：顶部品牌区在详情页显示「诗名 / 朝代·作者」，列表页显示栏目名与标语；删第二个返回、播放浮层按钮、说明文字；控制按钮一排「‹ / 读诗歌 / 读解说 / ›」，圆形箭头复用全站 `.term-nav`（Arial + 底部 3px 留白，同 solar-terms），‹ 排第一位且首篇往前循环到末篇。字幕改为白底 50% 不渐变、单行高度、常驻底部、当前句黑字；片头朗读标题+朝代作者期间显示「朝代 · 作者」一行，至首句开始前切换。字体用霞鹜文楷（OFL 可商用），子集化后存 `fonts/`，授权文件 `fonts/OFL.txt`。点画面可暂停/继续（读诗歌模式）。
- 2026-12-16 播放页再微调：片头字幕改为「《诗名》朝代 · 作者」；字幕字号 20–26px（原 16–22px）；标题与朝代作者同行显示。控制按钮改三栏布局——‹ 靠左、读诗歌/读解说居中、› 靠右，按钮字号 14→16px。删除播放状态提示文字行。返回按钮：详情页回本栏目列表（`index.html`，清 hash），列表页回上一级 `zh/index.html`（`../../index.html`）；原 `../index.html` 指向不存在的 `chinese-culture/index.html` 导致白屏，已修复。字体子集重新生成以包含《》、》、·。
- 2026-12-16 第五轮：① 读解说片头跳过失效修复——根因是静态服务不支持 HTTP Range，`video.seekable=[0,0]` 导致 `currentTime` 被重置为 0；改为 fetch 视频转 Blob URL（带缓存）后 seek，并让视频 seek 完成后再与音频同时起播。GitHub Pages 支持 Range 本不受影响，此修复兼容任意静态服务。② 列表卡片文字区收紧对齐节气风格：标题 17px/700、作者朝代 13px、padding `6px 8px 0`。③ zh 首页中国文化三个入口重排为：动画解诗歌 → 中英双语学24节气 → 中小学必背古诗文/经典课文。
- 2026-12-16 第六轮：① 播放页黑边修复——4 首源片为 1080×1446（古朗月行/对韵歌/敕勒歌/江南），压缩后 718×960，3:4 容器 `object-fit: contain` 会在左右各露 1px 黑底；改为 `object-fit: cover`，让圆角框裁掉这层细边，24 首画面统一填满。② 对韵歌海报一度误改为第 5 秒取帧，第七轮已撤销。
- 2026-12-16 第七轮（卡片排版统一）：① 对韵歌海报恢复末帧四格山水图（`ffmpeg -sseof -0.15 -frames:v 1`，这是作者特地指定的取景，非特例错误）。② 卡片下移根因——`.card` 为 `<button>`，浏览器默认垂直居中，对韵歌缺作者行矮一截就被下推约 8.5px；改 `display:flex; flex-direction:column; align-items:stretch` 让图片统一贴顶。③ "padding 虚大"根因——`.card-body` 是 `<span>`(inline) 内嵌块级子元素产生匿名行盒，撑高约 36px；改 `display:block` 后卡片高 196.6→160.6px。空作者用 `\u00a0` 占位保持等高。④ 卡片标题统一单行：`.card-title` 加 `white-space:nowrap; overflow:hidden; text-overflow:ellipsis`，放不下末尾截断加省略号（如「晓出净慈寺送林子…」），手机/桌面视口均验证文字区等高、图片贴顶。
- 2026-12-16 第八轮（黑边根源修复）：此前 4 首源片为 1080×1446（非严格 3:4），压缩后 718×960，靠 CSS `object-fit:cover` 裁掉容器左右 1px 黑边属治标。本轮改为从源片根治：加 `crop=1080:1440:0:3`（上下各裁 3px）后再按原参数（scale=-2:960 / CRF27 / 同款右上角水印）重压 古朗月行、对韵歌、敕勒歌、江南，输出统一为 720×960。海报按各自规则重抽（对韵歌末帧四格图，其余第 5 秒）。视频 `object-fit` 改回 `contain`（比例已严格匹配，不裁不补、内容完整）。时长字段未变，introEnd/playbackRate 继续有效。实测 4 首 videoWidth=720/videoHeight=960、容器 360×480、四周黑边 0/0/0/0。卡片缩略图的 cover 不变。
- 2026-12-17 第十二轮（江南换源）：用户重制江南视频（来源标注由「两汉·汉乐府」改为「汉乐府」）并要求压缩版也统一 720×960。① 重新压缩 4 个视频到压缩版目录（江南有/无字幕、17-20 合集有/无字幕），均加 `crop=1080:1440:0:3` 去黑边 → 720×960。② repo `videos/江南.mp4` 用压缩版无字幕 + 右上角同款水印重压替换，海报重抽；实测 720×960、23.08s、无 404。③ 文案去「两汉」：源 `poems.json` 已由另一 chat改为 `dynasty=""`，我的 `texts.js` 本就不含 dynasty，仅 `data.js` 江南 dynasty 由「两汉」改「」。④ 时间轴：新视频时长 22.967→23.08s（编码差异，静音点/诗句边界未变），duration 23.08、introEnd 4.229、playbackRate 0.964（=(23.08−4.229)/19.565）；transcripts.json 江南同步（含片头文本去「两汉」）。两种模式验证通过。
- 2026-12-16 第十一轮（平板布局 + 文案）：① 平板（761–1024px）播放页改左右布局——视频在左（跨两行），右列上方四个按钮、紧贴其下方是原文与解说面板，解决此前右上大片空白、面板横跨底部的问题。实现用 `#detailView` 网格 + `.detail{display:contents}` 让子元素参与外层网格，不改 DOM，桌面/手机布局不受影响。② 面板折叠条「诗词原文与解说」→「原文与解说」、小标题「诗词原文」→「原文」（播放页 2 处）。
- 2026-12-16 第九轮（原文与解说）：播放页底部新增可折叠面板「原文与解说」，默认收起，展开显示「原文」「解说」两段。字号对齐 poetry-recite 解说面板实测值（折叠条 15px / 正文 15px、行高 1.45 / 小标题 14px），非页面重点但不再比参考页面更小。数据从 `poetry-recite/data/poems.json` 按 id 抽取 24 首的 `lines` 与 `vernacular`，生成 `data/texts.js`（`window.POEM_TEXTS`），不复制音频、不改 poetry-recite。样式参考其 `.explain-panel` 折叠交互但字号调小。词语注释属进阶内容、不符合零基础定位，本轮不做（后期可考虑跳转到对应模块）。切篇自动收起。桌面/手机视口验证通过、无横向溢出。
- 2026-12-19 文案补字：品牌副标题「24首零基诗歌启蒙」→「24首零基础诗歌启蒙」（漏「础」字）。index.html 静态文案、app.js 运行时覆盖文案、DESIGN.md 文档三处同步修正。浏览器验证显示正确、无残留旧文案。
- 2026-12-18 用户整体润色英译（采用新版）：用户提供自行润色的 texts.js，21/24 首英译有改动。检查结论：结构完好（24 首齐、lines/中文解说未动、仅英译变化）；19 首为改进（用词更准 yellow orioles/with a hoe/cold mountains/apricot blossoms、更口语 strolls/sad and gloomy、加有益注释 a yurt/桃符/清明祭祖、咏柳末句更简洁）。2 处斟酌经用户确认原样采用：悯农末句 `But who realizes that every single grain... took this much hard work?`（用户认为反问比之前的陈述更高明、更贴近原意）、画末句扩展 `The poet is describing a painting, so everything looks real, but nothing really moves or changes.`（用户认为补充了中文解说没解释清楚的内容，是改善）。4 首浏览器验证通过、无 404。
- 2026-12-18 第十七轮（面板默认展开）：「原文与解说」面板改为默认展开（手机在底部、平板/桌面在右列占空间更舒服）。HTML `textPanel` 初始加 `open`、toggle `aria-expanded=true`；`renderTexts` 移除切篇收起逻辑（切篇保持展开、内容原地替换）；保留折叠按钮供手动收起。三视口验证：默认展开、切篇保持、手动折叠均正常、无横向溢出。
- 2026-12-18 英译微调（咏柳末句）：「二月春风似剪刀」的「二月」为农历、非阳历 February，去掉以免误导，只说 spring breeze。末句按用户意见改为设问+推断 `I wonder who made these delicate little leaves. It must be the spring breeze, acting like a pair of scissors to cut them out.`（them 指代复数 leaves）。浏览器验证通过。
- 2026-12-18 英译同类复查（咏柳/小池）：仿悯农「谁知」直译反问的意译处理，复查 24 首找同类生硬处。咏柳 `Who cut out these delicate little leaves?`→`I wonder who cut out these delicate little leaves.`（疑问改陈述、更自然）；小池蜻蜓 `is already standing on it`→`has already landed on it`（"立"译 landed 更地道）。其余 22 首「疑是/遥知/知多少/应怜」等已是意译、无直译反问。浏览器验证通过。
- 2026-12-18 英译微调（悯农）：「谁知」原直译 `But who thinks about this?` 改为意译 `But people don't often think about this.`（后句 Every single grain… comes from hard work 已表达「辛苦种出来的」）。用词简单口语、意思忠于诗句。浏览器验证通过。
- 2026-12-18 第十六轮（首页卡片封面与留白）：① 封面 `.card img` aspect-ratio 4/3→1/1，减少横版裁切、画面更完整。② 对照二十四节气首页卡片（`.song-term span` 底部 6px），`.card-body` padding 由 `6px 8px 0` 改为 `6px 8px 6px`，朝代作者到卡片底边留白 1px→7px（不再贴边）。仅 CSS 改动，桌面/手机两视口验证通过、无横向溢出。
- 2026-12-18 第十五轮（标题严谨）：对照 poetry-recite 源数据标题——悯农→「悯农（其二）」（源「悯农二首·其二」）、古朗月行→「古朗月行（节选）」（源「古朗月行(节选)」）。data.js title 改后列表/详情/片头字幕/路由同步；video/poster 文件名独立未改；transcripts.json 两首 key 同步改名。其余 22 首与源一致。浏览器验证通过。
- 2026-12-18 第十四轮二校（儿童用词）：确认银河=Milky Way（望庐山）、黄河=Yellow River（登鹳雀楼），未把专有名词降为普通 river。游园不值 tapped→knocked（保留 gently）。逐首个词简化：悯农 loosening/weeding→digging/pulling weeds、your bowl→your plate、grown through→comes from；晓出 vivid→bright；画 近听句改为 up close the water makes no sound at all；画鸡 all snowy white→white as snow；望庐山 plunges→pours；清明 tavern→wine shop、deep among→hidden among；古朗月行 fairies' dwelling→fairy world。7+1 首浏览器验证通过。
- 2026-12-18 第十四轮校验（英译校对）：对照诗句、不看中文解说逐首复核 24 首英译。重点①去诗句没有的加词——咏鹅 big white→white、画鸡 big rooster→rooster、对韵歌 big trees/little birds→trees/birds、望庐山 great river→river、江南 Little fish→The fish；②美式表达微调——赠汪伦删重复的 deep-pool 句式、画鸡 squawk carelessly→rarely makes a sound、望庐山 as if three thousand feet long→as if it were…、清明 heavy-hearted and low→heavy-hearted、村居 brush the ground→sweep the bank（拂堤）、游园不值 knocked…and knocked→tapped gently…but no one opened。共修 9 首，意思仍忠于诗句。
- 2026-12-18 第十四轮（解说英文翻译）：为 24 首白话解说逐句配日常直白英文。数据 `data/texts.js` 每首新增 `vernacularEn`（人工逐首直译，非逐字机翻）。面板「原文与解说」在「解说」段下方加「Explanation」段（`id=textVernEn`），复用 `.text-section`、字号 15px 与中文一致、颜色用 `--muted` 略浅以降视觉权重。切篇自动收起、内容随诗词更新。全部 24 首覆盖校验通过、无 404、桌面视口验证通过。
- 2026-12-17 第十三轮（视频放大）：手机端播放体验优化。① `.video-wrap` 圆角由 `--radius`(18px) 直接改为 12px（仅视频框，卡片/面板圆角不变）。② 手机（≤760px）播放页 `.detail-view` 左右 padding 20→10px（边距减半），并移除 `.video-wrap` 的 `max-width:420px` 上限，让视频占满可用宽度；列表页 padding 不变（媒体查询内只覆盖 `.detail-view`）。实测 390px 视口视频 350→370px、430px 视口→410px；平板/桌面视频尺寸不变（360px，仅圆角缩小）。四视口无横向溢出、字幕与按钮正常。
