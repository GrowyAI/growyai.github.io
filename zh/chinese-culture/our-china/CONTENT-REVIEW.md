# 中文简介与英文翻译 · 内容审阅稿

状态：2026-12-17。**已落库**（`landmarks.json` 写入 `sources[]` / `facts[]` 与新简介，`build_data.py` 已重跑）。原则：不确定的、无来源的，一律不放；只放比较确定、正确的。

方案已确认：`facts[]` 作内部事实底稿，简介人工润色且不引入底稿之外信息；年代/作者等硬事实双源交叉，描述性事实单源；逐条来源内部标注、不在页面展示；顶部地点·年代行保留并修双语；页面保留「资料来源」区。

核查来源：每条 UNESCO 官方页 + 中/英文维基百科交叉。

---

## 一、核查发现（按严重度）

| # | 条目 | 问题 | 等级 |
|---|---|---|---|
| 6 | 兵马俑 | **来源链接错误**：`source_urls` 指向 `whc.unesco.org/en/list/334/`，实为巴西 Congonhas 圣所。秦始皇陵正确编号是 **441** | 严重 |
| 1 | 长城 | `era_zh`「始建于西周」无来源支持；UNESCO 只说延续至明代，英文维基说最早城墙为**公元前 7 世纪**（春秋）。西周（前 1046–前 771）偏早约三百年 | 严重 |
| 11 | 福建土楼 | `era`「主要为明清」与来源不符：UNESCO 为 13–20 世纪，英文维基为 12–20 世纪 | 中 |
| 12 | 丽江古城 | 「800 多年」与英文维基「more than 1,000 years」冲突；UNESCO 用「past 800 years」 | 中 |
| 8 | 乐山大佛 | 「古代工匠设计了排水道」两个来源均未提及 | 中 |
| 11 | 福建土楼 | 「冬暖夏凉」来源未直接支持（UNESCO 只说内部讲究舒适） | 中 |
| 12 | 丽江古城 | 「古城没有城墙」来源未提及 | 中 |
| 6 | 兵马俑 | 「每个士兵的面容都不太一样」：来源支持的是「高矮、服饰、姿态随军种与等级不同」，非「每张脸都不同」 | 中 |
| 2/3/4/6/8 | 多条 | 地点与年代在顶部 meta 与简介中重复出现 | 低 |
| 2 | 故宫 | 「成千上万间房屋」：中文维基为「九千余间」，英文为「thousands of rooms」 | 低 |

**结构性收益**：改成 `facts[]` 后，上述每一条都能对应到具体来源，可逐条复核；现在的自由文本做不到这点。

---

## 二、逐条审阅

字段格式：`key: 中文 / English [来源]`。来源：`s1` = UNESCO，`s2` = 维基。

### 1. 长城 great-wall

- facts：`period: 春秋战国起，明代大规模修筑 / First built from the Spring and Autumn period; largely rebuilt in the Ming dynasty [s1,s2]` · `function: 守卫北方边境 / Guard the northern frontier [s1]` · `material: 夯土、砖石 / Rammed earth and brick [s2]` · `feature: 烽火台与关城 / Watchtowers and fortified passes [s1]` · `status: 1987 年世界遗产 / World Heritage since 1987 [s1]`
- 简介（改后）：
  - 中：古代的城墙连成防线，用来守卫北方边境。现存的城墙多为明代所筑，沿线设有烽火台和关城。
  - 英：Walls built across the north formed a defensive line. Most of what survives today dates to the Ming dynasty, with watchtowers and fortified passes along the way.
- 变更：删「始建于西周」（无来源）；顶部承接年代，简介不再复述。

### 2. 故宫 forbidden-city

- facts：`period: 1406 年始建，1420 年落成 / Begun 1406, completed 1420 [s2]` · `commissioner: 明成祖永乐帝 / The Yongle Emperor [s1,s2]` · `function: 明清皇宫 / Imperial palace of the Ming and Qing [s1]` · `form: 九千余间房屋 / More than 9,000 rooms [s2]` · `material: 木结构 / Timber frame [s2]` · `status: 1987 年世界遗产 / World Heritage since 1987 [s1]`
- 简介（改后）：
  - 中：明清两代皇帝在这里居住和处理国事，共有九千多间房屋和层层庭院。建筑以木结构为主，是现存规模最大的宫殿建筑群。
  - 英：Emperors of the Ming and Qing dynasties lived and governed here, in more than nine thousand rooms arranged around successive courtyards. Built mainly of timber, it is the largest surviving palace complex in the world.
- 变更：删重复的「1420 年建成」；「成千上万」改「九千多间」。

### 3. 天坛 temple-of-heaven

- facts：`period: 1420 年建成 / Completed in 1420 [s1]` · `function: 祭天祈谷 / Prayers to Heaven for a good harvest [s1]` · `form: 圆形祈年殿 / Circular Hall of Prayer for Good Harvests [s1]` · `feature: 回音壁 / Echo Wall [s2]` · `status: 1998 年世界遗产 / World Heritage since 1998 [s1]`
- 简介（改后）：
  - 中：皇帝在这里祭天、祈求五谷丰登。祈年殿是圆形的，覆以蓝色琉璃瓦；园中还有著名的回音壁。
  - 英：Emperors came here to pray to Heaven for a good harvest. The round Hall of Prayer for Good Harvests is roofed in blue glazed tiles, and the site includes the famous Echo Wall.
- 变更：删重复的「15 世纪初」；删比喻「屋顶像天空」。

### 4. 颐和园 summer-palace

- facts：`period: 1750 年始建，1860 年被毁，1886 年重建 / Created 1750, destroyed 1860, rebuilt 1886 [s1]` · `function: 清代皇家园林 / Qing imperial garden [s1]` · `form: 万寿山、昆明湖、长廊、十七孔桥 / Longevity Hill, Kunming Lake, long corridor, Seventeen-Arch Bridge [s1]` · `status: 1998 年世界遗产 / World Heritage since 1998 [s1]`
- 简介（改后）：
  - 中：这座皇家园林以万寿山和昆明湖为中心，湖边有长廊和亭台楼阁。1860 年园林大部被毁，之后在原址重建。
  - 英：This imperial garden is laid out around Longevity Hill and Kunming Lake, with a long covered corridor and pavilions along the shore. Much of it was destroyed in 1860 and later rebuilt on the original site.
- 变更：删「像一幅可以走进去的山水画」；补 1860/1886（UNESCO 可查）。

### 5. 西湖 west-lake

- facts：`location: 杭州城西 / West of Hangzhou [s1]` · `period: 自唐代以来营建，9–12 世纪形成堤岛 / Shaped since the Tang; causeways and islands formed 9th–12th century [s1]` · `form: 苏堤、白堤、三岛 / Su and Bai causeways, three islands [s1]` · `feature: 文人画家灵感 / Inspired writers and artists [s1]` · `status: 2011 年世界文化景观 / World Cultural Landscape since 2011 [s1]`
- 简介（改后）：
  - 中：苏堤、白堤和小岛把湖面分成不同景致。自唐代以来，这里的山水一直是诗人和画家灵感的来源。
  - 英：Causeways and small islands divide the lake into changing views. Since the Tang dynasty, its scenery has inspired poets and painters.
- 变更：删与顶部重复的「历代不断修整」；中英内容对齐（原英文 "countless" 无对应）。

### 6. 兵马俑 terracotta-army

- facts：`period: 秦代，公元前 3 世纪 / Qin dynasty, 3rd century BCE [s1,s2]` · `discovery: 1974 年发现 / Discovered in 1974 [s2]` · `creator: 秦始皇 / Qin Shi Huang [s1,s2]` · `function: 陵墓陪葬、守卫 / Funerary guard for the mausoleum [s2]` · `form: 陶俑军阵，高矮服饰随等级变化 / Figures in formation, size and dress varying by rank [s2]` · `status: 1987 年世界遗产 / World Heritage since 1987 [s1]`
- 简介（改后）：
  - 中：这些陶俑是秦始皇陵的陪葬品，排成军阵守卫陵墓。士兵、战马和战车按军阵排列，陶俑的高矮和服饰随身份等级而不同。
  - 英：These clay figures were buried with Qin Shi Huang to guard his mausoleum. Soldiers, horses and chariots stand in formation, and their height and dress vary with rank.
- 变更：**先修正来源链接 334 → 441**；删重复的「1974 年发现」；「面容都不一样」改可查表述。

### 7. 大雁塔 giant-wild-goose-pagoda

- facts：`period: 652 年始建 / First built in 652 [s2]` · `creator: 玄奘主持 / Under the monk Xuanzang [s2]` · `function: 保存从印度带回的佛经佛像 / Store scriptures and images from India [s2]` · `form: 方形砖塔，现存七层 / Square brick pagoda, seven storeys today [s2]` · `status: 2014 年丝绸之路世界遗产 / World Heritage as part of the Silk Roads since 2014 [s1]`
- 简介（改后）：
  - 中：唐代高僧玄奘主持修建这座佛塔，用来保存他从印度带回的佛经和佛像。塔身逐层收窄，是古都长安留下的地标。
  - 英：The Tang monk Xuanzang oversaw the building of this pagoda to house the Buddhist texts and images he brought from India. Its tiers narrow as they rise, a landmark of ancient Chang'an.
- 变更：中文补「和佛像」与英文对齐。

### 8. 乐山大佛 leshan-buddha

- facts：`period: 约 713–803 年，历时约九十年 / c. 713–803, about ninety years [s2]` · `form: 高约 71 米的弥勒佛坐像 / Seated Maitreya, about 71 metres tall [s2]` · `location: 三江交汇处 / Confluence of three rivers [s1]` · `creator: 海通和尚发起 / Initiated by the monk Haitong [s2]` · `status: 1996 年世界文化与自然双遗产 / Mixed World Heritage since 1996 [s1]`
- 简介（改后）：
  - 中：这是一尊依山凿刻的弥勒佛坐像，高约 71 米，坐落在三条江交汇处。开凿工程前后持续约九十年。
  - 英：Carved into the hillside where three rivers meet, this seated Maitreya Buddha stands about 71 metres tall. The work took roughly ninety years to complete.
- 变更：删「排水道」（来源未提及）；补高度 71 米（必要事实，来源可查）。

### 9. 拙政园 humble-administrators-garden

- facts：`period: 1509 年始建 / First laid out in 1509 [s2]` · `creator: 王献臣 / Wang Xianchen [s2]` · `form: 以水为中心 / Centred on water [s2]` · `feature: 亭台、走廊、花窗 / Pavilions, corridors, carved windows [s2]` · `status: 1997 年世界遗产 / World Heritage since 1997 [s1]`
- 简介（改后）：
  - 中：明代御史王献臣辞官回乡后修建了这座园林。园中以水为中心，亭子、走廊和花窗让景色层层展开。
  - 英：The garden was laid out by the Ming official Wang Xianchen after he retired to Suzhou. Water lies at its heart, with pavilions, corridors and carved windows opening up new views.
- 变更：补建造者姓名；删「每走一步都看到新的景色」改为中性表述。

### 10. 布达拉宫 potala-palace

- facts：`period: 7 世纪始建，17 世纪重建 / Founded in the 7th century, rebuilt from the 1600s [s1,s2]` · `creator: 松赞干布 / Songtsen Gampo [s2]` · `form: 白宫与红宫 / White and Red Palaces [s1]` · `function: 达赖喇嘛冬宫 / Winter palace of the Dalai Lamas [s1]` · `status: 1994 年世界遗产 / World Heritage since 1994 [s1]`
- 简介（改后）：
  - 中：宫殿依红山而建，由白宫和红宫组成，曾是达赖喇嘛的冬宫。17 世纪的大规模重建形成了今天的规模。
  - 英：Built on Red Hill, the palace comprises the White and Red Palaces and was the winter residence of the Dalai Lamas. A major rebuilding from the 1600s gave it its present form.
- 变更：删「远看像从山顶长出来」；补「冬宫」（UNESCO 可查）。

### 11. 福建土楼 fujian-tulou

- facts：`period: 12–20 世纪 / Built between the 12th and 20th centuries [s1,s2]` · `form: 圆形或方形夯土楼 / Round or square rammed-earth houses [s1]` · `function: 家族共居、防御 / Communal living and defence [s1]` · `feature: 厚墙、高层才开外窗 / Thick walls, outer windows only above ground floor [s1]` · `status: 2008 年世界遗产 / World Heritage since 2008 [s1]`
- 简介（改后）：
  - 中：这种圆形或方形的夯土楼供整个家族共同居住，外墙厚实，只在高层开向外部的窗，兼有防御作用。
  - 英：These round or square rammed-earth houses shelter entire clans. With thick outer walls and windows opening outward only above the ground floor, they also served as fortifications.
- 变更：顶部年代改「12—20 世纪」（原「主要为明清」不符来源）；删「冬暖夏凉」；补防御细节。

### 12. 丽江古城 lijiang-old-town

- facts：`location: 云南丽江 / Lijiang, Yunnan [s1]` · `period: 约 12 世纪起 / From around the 12th century [s1]` · `creator: 纳西族 / The Naxi people [s1]` · `form: 木结构瓦屋顶民居、水系与桥梁 / Timber-framed tile-roofed houses, waterways and bridges [s1]` · `function: 茶马古道商贸集散地 / Trading centre on the Tea Horse Road [s1]` · `status: 1997 年世界遗产 / World Heritage since 1997 [s1]`
- 简介（改后）：
  - 中：纳西族在这里聚居，房屋多为木结构、瓦屋顶。古城沿街巷分布着小桥和流水，曾是茶马古道上的商贸集散地。
  - 英：A Naxi settlement of timber-framed, tile-roofed houses, the town follows lanes crossed by bridges and streams. It was a trading centre on the Ancient Tea Horse Road.
- 变更：删「没有城墙」（来源未提及）；「800 多年」待定（见下）；补商贸功能。

---

## 三、拍板结果与落库动作

用户只给大方向（不确定的 / 无来源的一律不放），细节由我定：

1. **兵马俑来源**：334 → **441** 直接修正（已核实 334 是巴西 Congonhas 圣所）。
2. **长城年代**：删「始建于西周 / 春秋战国起」，改为「现存城墙多为明代修筑」——两来源均支持，无争议。
3. **丽江年代**：删「800 多年 / 1000+ 年」的具体数字，改为「至少 800 年历史」（UNESCO 与英文维基均成立的下界）。
4. **无来源细节**：排水道、冬暖夏凉、没有城墙、「面容都不一样」、比喻类修饰语——**全部删除**。
5. **落库**：`facts[]` + `sources[]` + 新简介已写入 `landmarks.json`；`build_data.py` 校验引用并重跑；页面「资料来源」改按 `sources` 的中英标签渲染；both 模式顶部 meta 行改为中英双语显示。

## 四、第二轮润色（方法记录）

首轮按 facts 中英同步改写，句子一一镜像，读起来是翻译腔。第二轮改为：

1. **中文先写**：按 facts 用中文自然叙述，确定信息顺序与节奏；
2. **英文重述**：不看中文句子结构，用英文习惯重新表达同一组事实（改语序、改主语、合并/拆句），不对译；
3. **双向核对**：中英都只含 facts 里的内容，不互相引入新信息。

同时移除三处不在 facts 内或存疑的表述：天坛「蓝色琉璃瓦」（祈年殿乾隆时已改青色琉璃）、故宫「现存规模最大的宫殿建筑群」（绝对化表述）、大雁塔「逐层收窄 / 古都长安地标」（未挂来源），改为 facts 中可查的「方形砖塔，现存七层」。拙政园简介含「辞官回乡」，已同步补进 `creator` fact（来源 s2）。

---

## 六、Level 1 简介再定位：从「事实压缩」到「一句话记住」（2026-12-17）

**用户判断（原话要点）**：Level 1 有「知识可能是 Level 2 的」问题；目标是「给一年级孩子一句话讲 XX 是什么，让他能听懂、记得住」。举例：长江＝中国最长、世界第三、约多少公里；黄河＝中国第二、母亲河、约多少公里。「没有那些长长的名词」；「从 XX 山起源什么的，都不如说：我们用长江发电、浇灌庄稼」。项目意义：「不是直接链接维基百科读一大段……只放华人孩子需要的」。补充：「fact 留着可以，展现给用户的是大人不觉得幼稚、孩子能听懂、作为华人要知道的最重要信息」，并要求在流程上加一步做信息整合与筛选。

**诊断**：前两轮把 facts 压缩成简介，等于「维基百科缩写」——塞进发源山脉、朝代年号、摹本/馆藏、海拔小数、遗产编号等 Level 2 知识。这些适合底稿与出处，不适合 Level 1 的展示层。事实没错，但选错了信息层级。

**新增筛选标准**（写简介前先过这一关，详见 PLAYBOOK §4 步骤 4）：

1. **一句话核心**：孩子听完能复述「XX 是什么 / 最怎么样」。一两句为限。
2. **身份定位 + 一个记得住的点**：之最（最长 / 最高 / 五岳之首）、大数（九千多间房 / 六千多公里）、或孩子可感的用途（发电、灌溉、守卫、攀爬）。
3. **主动删 Level 2 术语**：发源山脉、注入海域、朝代年号、摹本、设色材质、馆藏地点、海拔小数、世界遗产年份、学术争议——全部移到 facts 底稿，不进简介。
4. **孩子可感的用途优先于抽象属性**：「我们用它发电、灌溉」优于「发源于唐古拉山、注入东海」。为此补了 3 条带来源的用途/意义 fact（长江发电灌溉、黄河文明摇篮、黄河灌溉）。
5. **大人不幼稚**：不用幼儿语、不用感叹号堆砌；陈述平实准确，但只讲最重要的那一两句。
6. **facts 底稿完整保留**：Level 2 信息不删除，仍逐条挂来源，供 Level 2 与出书取用；只是不铺到 Level 1 展示层。

**改前 / 改后样例**：

| 条目 | 改前（事实压缩） | 改后（一句话记住） |
|---|---|---|
| 长江 | 从高高的青藏高原出发，一路向东流，最后流入东海。图里是长江上游的虎跳峡。 | 中国最长、世界第三长河，六千多公里。我们用它发电，也用它灌溉田地。 |
| 黄河 | 从青藏高原出发，向东流，最后流入渤海。河水带着黄土高原的泥沙…… | 中国第二长河，五千多公里。中华文明的摇篮，俗称母亲河；河水浇灌两岸田地。 |
| 珠峰 | 2020 年中国和尼泊尔共同宣布最新高度为 8848.86 米，山峰正位于两国边界上。 | 世界最高的山峰，八千八百多米高，山顶终年积雪。 |
| 故宫 | 1420 年建成，由明成祖永乐帝主持修建……建筑以木结构为主。 | 明清两代皇帝住的地方，里面有九千多间房，一间连着一间。 |
| 女史箴图 | 传统上归于顾恺之，现存本一般认为是五到八世纪之间的摹本。绢本设色……现藏大英博物馆。 | 一幅很长的人物画，用一个个小故事讲古代宫廷女子该怎样做事。 |

**本次落库**：29 条 Level 1 简介（中英）全部重写；facts 不动，另补 3 条用途/意义 fact（长江 s1、黄河 s1，均挂 Wikipedia 并写 note）。中英仍按第二轮方法：中文先写、英文重述、双向核对只含 facts 内容。

## 七、山河 9 条「fact 手工筛选 → 定稿」流程落地（2026-12-18）

用户定新流程：我按维基全文列 5–7 条原文 fact 备选 → 我手工筛选到「孩子第一次了解该概念最该知道的部分」（一条 fact 可只取其中一个小信息点）→ 中文定稿 → 中文确认后再直白英译。本轮据此重写 9 条山河（长江、黄河、青海湖、鄱阳湖、珠峰、青藏高原、泰山、桂林山水、内蒙古草原）并新增 3 条词条。

**筛选结果要点**：
- 数字照抄维基，不加参照、不换算；用户要求青海湖 / 鄱阳湖「既说最大就给数字」，故取周长 360 多公里 / 面积 3283 平方公里。
- 长江、黄河补全「发电、灌溉、运输」等主要用途；黄河后由用户改为「含大量泥沙所以看起来是黄色」，用途句删除。
- 「摇篮」句长江、黄河成对保留；内蒙古草原改为「蒙古族文化发源地之一 + 住蒙古包、放牧牛羊」；泰山补海拔 1532.7 米。
- 鄱阳湖面积数字原文带「湖口水位 21.71 米时」条件，用户拍板正文省略条件；facts 保留完整表述。

**英文**：中文定稿后按直白日常英语逐句重述，只含中文对应事实，不额外加信息。例：「人们用长江的水发电、灌溉田地，也用它运输货物」→「People use its water to generate power, irrigate fields and carry goods.」

**未纳入本轮**：哈尔滨冰雪节、海南三亚仍为第一轮简介；用户随后拍板第一期不做，两条降为 Level 2（列表 / 搜索隐藏，详情与署名仍可访问）。
