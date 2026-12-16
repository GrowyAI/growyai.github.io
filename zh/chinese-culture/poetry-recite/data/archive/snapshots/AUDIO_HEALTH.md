# 音频体检报告（A5 + B2）

生成时间：2026-12-05（清单 generated 字段：2026-12-02）

脚本：`data/scan_audio_health.py`。本报告只读，不修改音频或数据。

## 总览

- 清单篇目：330；音频文件（清单引用）：2150；磁盘文件：2150。
- 缺失文件：0；时长偏差 >150ms：407；清单外文件：0。
- 异常静音候选：2992（句中 ≥400ms，句首 ≥700ms，句尾 ≥700ms）。

其中句中 2761 条，非标点后的字间停顿 1814 条（阈值 400ms）。

**关键结论**：全库未发现词中异常停顿；此前《赠汪伦》「潭—水」与《晓出净慈寺》「竟—后」经后处理后已无同类残留。

## A/B 试听样本

5 处最长句中停顿的对照片段在工作区 `audio-candidates/`：`*_before.mp3` 原音，`*_after250.mp3` 压到 250ms。未改动任何原音频。

| 篇目 | 句 | 原停顿 | 位置 |
| --- | ---: | ---: | --- |
| `g5上_81` 古人谈读书 | 2 | 1109 ms | 「口到。心不在此」 |
| `g5上_77` 少年中国说(节选) | 1 | 1108 ms | 「少年。少年智」 |
| `j9上_89` 岳阳楼记 | 1 | 1034 ms | 「巴陵郡。越明年」 |
| `g6上_106` 曹冲称象 | 1 | 940 ms | 「之智。时孙权」 |
| `g5上_81` 古人谈读书 | 2 | 934 ms | 「最急。心既到矣」 |

## 文件与时长

### 时长偏差

| 文件 | 清单 ms | 实际 ms |
| --- | ---: | ---: |
| `audio/j7下_24/vern.mp3` | 24880 | 24696 |
| `audio/j7下_24/line0.mp3` | 23360 | 23112 |
| `audio/j7下_25/vern.mp3` | 25070 | 24912 |
| `audio/j7下_25/vern_p1.mp3` | 21110 | 20952 |
| `audio/j7下_25/line1.mp3` | 14660 | 14472 |
| `audio/j9上_89/vern.mp3` | 24710 | 24552 |
| `audio/j9上_89/vern_p1.mp3` | 25220 | 25020 |
| `audio/j9上_89/vern_p3.mp3` | 25040 | 24840 |
| `audio/j9上_89/line4.mp3` | 24000 | 23796 |
| `audio/p5上_0/vern.mp3` | 25330 | 25128 |
| `audio/j7上_0/vern.mp3` | 25800 | 25632 |
| `audio/j7上_1/vern.mp3` | 24030 | 23868 |
| `audio/j8上_40/vern.mp3` | 25220 | 25056 |
| `audio/j8上_40/vern_p1.mp3` | 25380 | 25164 |
| `audio/j7上_4/vern.mp3` | 23460 | 23292 |
| `audio/j7上_4/line0.mp3` | 20100 | 19872 |
| `audio/j7上_5/vern.mp3` | 24110 | 23940 |
| `audio/j7上_5/line0.mp3` | 27860 | 27540 |
| `audio/j7上_8/vern.mp3` | 25470 | 25308 |
| `audio/j7上_9/vern.mp3` | 24900 | 24732 |
| `audio/j7上_9/vern_p1.mp3` | 24280 | 24120 |
| `audio/j7上_9/vern_p2.mp3` | 25280 | 25092 |
| `audio/j7上_9/line3.mp3` | 21490 | 21312 |
| `audio/j7上_11/line0.mp3` | 24010 | 23796 |
| `audio/j7上_12/vern.mp3` | 23310 | 23148 |
| `audio/j7上_12/vern_p1.mp3` | 22860 | 22680 |
| `audio/j7下_21/vern.mp3` | 25020 | 24840 |
| `audio/j7下_21/line0.mp3` | 27740 | 27432 |
| `audio/j7下_23/vern.mp3` | 24670 | 24516 |
| `audio/j7下_23/vern_p1.mp3` | 23520 | 23364 |
| `audio/j7下_23/line1.mp3` | 26160 | 25848 |
| `audio/j7下_27/vern.mp3` | 24670 | 24516 |
| `audio/j7下_31/vern_p1.mp3` | 26060 | 25848 |
| `audio/j7下_31/vern_p3.mp3` | 23530 | 23364 |
| `audio/j7下_31/line1.mp3` | 25300 | 25092 |
| `audio/j7下_31/line1_p1.mp3` | 23830 | 23652 |
| `audio/j8上_41/vern.mp3` | 25430 | 25272 |
| `audio/j8上_41/line0.mp3` | 19600 | 19404 |
| `audio/j8上_42/vern.mp3` | 25310 | 25128 |
| `audio/j8上_42/line0.mp3` | 22320 | 22140 |
| `audio/j8上_43/vern_p1.mp3` | 26160 | 25956 |
| `audio/j8上_43/line2.mp3` | 24950 | 24732 |
| `audio/j8上_45/vern.mp3` | 21680 | 21528 |
| `audio/j8上_49/vern.mp3` | 24720 | 24552 |
| `audio/j8上_49/line0.mp3` | 24310 | 24156 |
| `audio/j8上_52/vern.mp3` | 23450 | 23292 |
| `audio/j8上_52/vern_p1.mp3` | 23470 | 23292 |
| `audio/j8上_52/vern_p2.mp3` | 24350 | 24192 |
| `audio/j8上_52/vern_p3.mp3` | 24900 | 24696 |
| `audio/j8上_52/line1.mp3` | 25970 | 25740 |

## 停顿候选（按长度排序，前 80 条）

说明：句中停顿多为 TTS 模型韵律；前端不自动剪辑。需人工试听后再决定是否做 A/B 后处理。

| 篇目 | 句 | 类型 | 毫秒 | 文件 | 上下文 |
| --- | ---: | --- | ---: | --- | --- |
| g5上_77 | 1 | trailing | 1220 | `audio/g5上_77/line0.mp3` | 球，则国雄于地球。 |
| g1上_4 | 2 | trailing | 1173 | `audio/g1上_4/line1.mp3` | 中餐，粒粒皆辛苦。 |
| g3上_39 | 1 | trailing | 1137 | `audio/g3上_39/line0.mp3` | ，千里江陵一日还。 |
| g6下_111 | 5 | trailing | 1129 | `audio/g6下_111/line4.mp3` | 水间，脉脉不得语。 |
| g4上_55 | 1 | trailing | 1120 | `audio/g4上_55/line0.mp3` | 李。”取之，信然。 |
| g1下_14 | 2 | trailing | 1111 | `audio/g1下_14/line1.mp3` | ，不及汪伦送我情。 |
| g5上_81 | 2 | 。心 | 1109 | `audio/g5上_81/line1.mp3` | 心到、眼到、口到。心不在此，则眼不看 |
| g5上_83 | 3 | trailing | 1109 | `audio/g5上_83/line2.mp3` | 草心，报得三春晖。 |
| g5上_77 | 1 | 。少 | 1108 | `audio/g5上_77/line0.mp3` | 人，而全在我少年。少年智则国智，少年 |
| g6下_116 | 1 | trailing | 1105 | `audio/g6下_116/line0.mp3` | 若与？曰：非然也。 |
| g1下_13 | 1 | trailing | 1104 | `audio/g1下_13/line0.mp3` | 童子，言师采药去。 |
| g2上_16 | 2 | trailing | 1103 | `audio/g2上_16/line1.mp3` | 里目，更上一层楼。 |
| g4下_69 | 1 | trailing | 1079 | `audio/g4下_69/line0.mp3` | 白感其意，还卒业。 |
| g2上_20 | 2 | trailing | 1078 | `audio/g2上_20/line1.mp3` | 是雪，为有暗香来。 |
| g6下_117 | 1 | trailing | 1048 | `audio/g6下_117/line0.mp3` | 中葵，朝露待日晞。 |
| g1下_7 | 1 | trailing | 1047 | `audio/g1下_7/line0.mp3` | 月光，疑是地上霜。 |
| g6下_113 | 2 | trailing | 1042 | `audio/g6下_113/line1.mp3` | 络脑，快走踏清秋。 |
| g3上_40 | 2 | trailing | 1041 | `audio/g3上_40/line1.mp3` | ，闻歌始觉有人来。 |
| g5上_76 | 1 | trailing | 1040 | `audio/g5上_76/line0.mp3` | ，万马齐喑究可哀。 |
| g6下_124 | 1 | trailing | 1040 | `audio/g6下_124/line0.mp3` | 处，唤取归来同住。 |
| g6下_111 | 4 | trailing | 1032 | `audio/g6下_111/line3.mp3` | 且浅，相去复几许。 |
| g5上_78 | 4 | trailing | 1031 | `audio/g5上_78/line3.mp3` | 芳歇，王孙自可留。 |
| g6下_118 | 2 | trailing | 1023 | `audio/g6下_118/line1.mp3` | 我来思，雨雪霏霏。 |
| g4上_57 | 1 | trailing | 1022 | `audio/g4上_57/line0.mp3` | ，万里长征人未还。 |
| g3下_44 | 1 | trailing | 1016 | `audio/g3下_44/line0.mp3` | 得，而身为宋国笑。 |
| g4下_66 | 1 | trailing | 1016 | `audio/g4下_66/line0.mp3` | 飞高，单于夜遁逃。 |
| g2上_20 | 1 | trailing | 1013 | `audio/g2上_20/line0.mp3` | 枝梅，凌寒独自开。 |
| g5下_92 | 1 | trailing | 1007 | `audio/g5下_92/line0.mp3` | 矛，不可同世而立。 |
| g1下_13 | 2 | trailing | 1002 | `audio/g1下_13/line1.mp3` | 山中，云深不知处。 |
| g4上_60 | 2 | trailing | 1000 | `audio/g4上_60/line1.mp3` | ，碧海青天夜夜心。 |
| g1下_7 | 2 | trailing | 997 | `audio/g1下_7/line1.mp3` | 明月，低头思故乡。 |
| g1下_9 | 6 | trailing | 994 | `audio/g1下_9/line5.mp3` | 幼不学，老何为。 |
| g6上_108 | 2 | trailing | 988 | `audio/g6上_108/line1.mp3` | ，西出阳关无故人。 |
| g4下_65 | 2 | trailing | 982 | `audio/g4下_65/line1.mp3` | ，一片冰心在玉壶。 |
| g2下_29 | 2 | trailing | 979 | `audio/g2下_29/line1.mp3` | 叶舟，出没风波里。 |
| g4上_53 | 2 | trailing | 973 | `audio/g4上_53/line1.mp3` | ，雪却输梅一段香。 |
| g3上_36 | 1 | trailing | 971 | `audio/g3上_36/line0.mp3` | 之，水迸，儿得活。 |
| g6下_114 | 2 | trailing | 971 | `audio/g6下_114/line1.mp3` | ，要留清白在人间。 |
| g6下_120 | 2 | trailing | 967 | `audio/g6下_120/line1.mp3` | ，明月何时照我还。 |
| g1上_4 | 1 | trailing | 966 | `audio/g1上_4/line0.mp3` | 当午，汗滴禾下土。 |
| g1下_11 | 1 | trailing | 966 | `audio/g1下_11/line0.mp3` | ，树阴照水爱晴柔。 |
| g6下_121 | 1 | trailing | 966 | `audio/g6下_121/line0.mp3` | ，小扣柴扉久不开。 |
| g3下_47 | 2 | trailing | 963 | `audio/g3下_47/line1.mp3` | ，遍插茱萸少一人。 |
| g3下_50 | 2 | trailing | 962 | `audio/g3下_50/line1.mp3` | ，不知转入此中来。 |
| g5下_96 | 2 | trailing | 962 | `audio/g5下_96/line1.mp3` | ，唯见长江天际流。 |
| g6上_104 | 2 | trailing | 961 | `audio/g6上_104/line1.mp3` | ，两山排闼送青来。 |
| g6下_118 | 3 | trailing | 950 | `audio/g6下_118/line2.mp3` | 道迟迟，载渴载饥。 |
| g2上_17 | 2 | trailing | 949 | `audio/g2上_17/line1.mp3` | ，疑是银河落九天。 |
| g5下_90 | 2 | trailing | 949 | `audio/g5下_90/line1.mp3` | ，南望王师又一年。 |
| p5上_0 | 2 | trailing | 949 | `audio/p5上_0/line1.mp3` | 的茅亭里过这个节。 |
| g5上_83 | 1 | trailing | 946 | `audio/g5上_83/line0.mp3` | 中线，游子身上衣。 |
| g6下_118 | 1 | trailing | 944 | `audio/g6下_118/line0.mp3` | 我往矣，杨柳依依。 |
| g6上_106 | 1 | 。时 | 940 | `audio/g6上_106/line0.mp3` | 及，有若成人之智。时孙权曾致巨象，太 |
| g4上_61 | 2 | trailing | 939 | `audio/g4上_61/line1.mp3` | ，天下谁人不识君。 |
| g6下_112 | 2 | trailing | 938 | `audio/g6下_112/line1.mp3` | ，不知秋思落谁家。 |
| g4上_56 | 1 | trailing | 937 | `audio/g4上_56/line0.mp3` | ，欲饮琵琶马上催。 |
| g1下_12 | 2 | trailing | 936 | `audio/g1下_12/line1.mp3` | 雨声，花落知多少。 |
| g5上_81 | 2 | 。心 | 934 | `audio/g5上_81/line1.mp3` | 到之中，心到最急。心既到矣，眼口岂不 |
| g3下_45 | 1 | trailing | 932 | `audio/g3下_45/line0.mp3` | ，春风送暖入屠苏。 |
| g5上_74 | 1 | trailing | 932 | `audio/g5上_74/line0.mp3` | ，但悲不见九州同。 |
| g5下_89 | 2 | trailing | 932 | `audio/g5下_89/line1.mp3` | ，不破楼兰终不还。 |
| g5上_80 | 2 | trailing | 929 | `audio/g5上_80/line1.mp3` | ，绝胜烟柳满皇都。 |
| g6下_121 | 2 | trailing | 929 | `audio/g6下_121/line1.mp3` | ，一枝红杏出墙来。 |
| g4上_54 | 1 | 。女 | 926 | `audio/g4上_54/line0.mp3` | 之少女，名曰女娃。女娃游于东海，溺而 |
| g6下_117 | 5 | trailing | 925 | `audio/g6下_117/line4.mp3` | 努力，老大徒伤悲！ |
| g5上_84 | 2 | trailing | 924 | `audio/g5上_84/line1.mp3` | ，斜风细雨不须归。 |
| g2下_28 | 1 | trailing | 923 | `audio/g2下_28/line0.mp3` | 粒粟，秋收万颗子。 |
| g4上_52 | 2 | trailing | 922 | `audio/g4上_52/line1.mp3` | ，只缘身在此山中。 |
| g4上_59 | 1 | trailing | 921 | `audio/g4上_59/line0.mp3` | ，菊残犹有傲霜枝。 |
| g4下_73 | 1 | trailing | 918 | `audio/g4下_73/line0.mp3` | 飞尽，孤云独去闲。 |
| g5上_83 | 2 | trailing | 917 | `audio/g5上_83/line1.mp3` | 密缝，意恐迟迟归。 |
| g6上_108 | 1 | trailing | 914 | `audio/g6上_108/line0.mp3` | ，客舍青青柳色新。 |
| g1下_10 | 2 | trailing | 912 | `audio/g1下_10/line1.mp3` | 踪迹，浮萍一道开。 |
| g3上_32 | 1 | trailing | 912 | `audio/g3上_32/line0.mp3` | ，江上秋风动客情。 |
| g5下_91 | 1 | trailing | 912 | `audio/g5下_91/line0.mp3` | ，初闻涕泪满衣裳。 |
| p5上_0 | 15 | 。花 | 911 | `audio/p5上_0/line14.mp3` | 我们谈到深夜才散。花生做的食品都吃完 |
| g2上_22 | 1 | trailing | 907 | `audio/g2上_22/line0.mp3` | 百尺，手可摘星辰。 |
| g1上_2 | 1 | trailing | 902 | `audio/g1上_2/line0.mp3` | ，鹅，曲项向天歌。 |
| g1上_5 | 1 | trailing | 901 | `audio/g1上_5/line0.mp3` | 识月，呼作白玉盘。 |
| g3下_42 | 1 | trailing | 901 | `audio/g3下_42/line0.mp3` | ，春江水暖鸭先知。 |

完整候选 JSON：`data/audio_pause_candidates.json`（2992 条）。
