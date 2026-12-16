# 中间产物与文档盘点（2026-12-14）

> 只读盘点，**未删除任何文件**。运行时网页只依赖 8 个 JSON（6 语料 + `audio_manifest.json` + `hidden_ids.json`），其余均为构建/审计过程产物。
> 关键判据：1486 条逐字决策已 100% 固化进六语料（`new` 值全部匹配、`old` 0 条）， six 大语料正文音频全部收口。

## 一、建议删除（纯过程快照，信息已固化/被否决）

| 类别 | 数量 | 大小 | 理由 |
| --- | ---: | ---: | --- |
| `pinyin_candidates.json` | 1 | 4.7M | 12-06 修正前快照，`AUDIT_PROGRESS.md` 已注明作废，候选由 `scan_pinyin_candidates.py` 可重生成 |
| `audit_by_char.json` | 1 | 5.0M | 审计中间快照，由 `audit_by_char.py` 可重建 |
| `audit_by_char_header.json` | 1 | 358K | 同上（header 版） |
| `unannotated_polyphones.json` | 1 | 3.3M | 未注音多音字扫描快照，补丁已入库；`gen_unannotated_decisions.py` 可重建 |
| `audio_pause_candidates.json` / `pause_scan.json` | 2 | 1.4M | 停顿扫描产物；剪静音方案已被"重新生成"否决（见 PENDING_REWORK），结论过期 |
| `AUDIT_*_CTX.md`（8）+ `AUDIT_HEADER_*_CTX.md` 等上下文稿 | 24 | 0.8M | 逐批审计上下文，审校稿已入库，纯过程稿 |
| `AUDIT_CHAR_*_REVIEW.md` | 33 | 0.3M | 逐字审校稿；对应 decisions 已固化进语料，可留作归档但非必需 |
| `gen_char_audit_*.py`（17 个分批脚本）+ `_stat_51_70.py` | 18 | 0.1M | 一次性分批生成器；`gen_char_audit.py` 通用版保留即可 |
| `raw_*.json`（4 个抓取快照） | 4 | 0.3M | 原始抓取数据；成品语料已生成，除非要重抓否则无用 |
| `*.log`（6 个批次日志） | 6 | 0.1M | 批次执行日志，结论已写入台账与 done 记录 |
| `audio-candidates/boundary-trim-*`（剪静音试听 20 mp3） | ~20 | 3.6M | 已否决方案（剪静音→改重新生成），整个目录未跟踪 |
| `AUDIT_*_rows*.json`、`AUDIT_一_rows*.json` | 3 | — | 「一」字专用中间工作表，已固化 |

**可删合计：约 20MB / 500+ 文件。** 决策表 `AUDIT_CHAR_*_decisions.json`（368 个）单独讨论见下。

## 需谨慎：决策表 371 个（368 正文 + 3 header）

- 1486 条决策已 100% 固化进六语料（验证：1486/1486 现值匹配，`0` 未应用）。
- `apply_char_decisions.py` 幂等：已应用值则跳过 → **删掉不影响网页、测试、音频**。
- 但 `build_rework_queue.py` 重建返工队列时依赖它；且决策表含**判断理由（why）**，是「为什么这么读」的唯一留痕。
- 建议：**不删，归档压缩**（`tar.gz` 后留一份，或从 git 历史恢复）。若追求精简，至少保留 `AUDIT_CHAR_将/骑/长/为/说/卷/只/裳/一` 等易反复复查字。

## 需要精简 / 更新的文档

| 文档 | 问题 | 建议 |
| --- | --- | --- |
| `PENDING_REWORK.md` | 严重过期：仍写「用户允许前不生成音频」「仍未生成任何音频」；实际六大语料正文音频已全部生成 | 归档或重写为"已完成"状态，或并入 `REBUILD_READY.md` |
| `AUDIO_HEALTH.md` / `audio_pause_candidates.json` | 12-05 快照，清单 330 篇/2150 文件为旧口径；现 391 篇 | 标注历史时点或删（结论已被后续校准覆盖） |
| `PAUSE_SCAN.md` / `audio_pause_candidates.json` | 剪静音方案已被用户否决（改重生成） | 可删/归档 |
| `DUPLICATES.md` | 12-02 快照，范围仅 250 篇旧口径 | 可删/归档 |
| `README.md`（data） | 2026-12-05 版，多处过时：`PENDING_REWORK` 描述、音频状态、「21 条」规则数（现 30+）、缺 `REBUILD_READY.md`/`H_REWORK_QUEUE.md` | 更新，见下 |
| `AUDIT_PROGRESS.md` | 109KB，逐批过程流水，已完成 | 归档压缩为一页结论 |
| `AUDIT_*_CTX.md`（24 个 / 0.8MB） | 逐字校对上下文快照，纯过程产物 | 可删 |
| `AUDIT_CHAR_*_REVIEW.md`（33 个） | 审校稿，结论已进决策表+语料 | 可删/归档 |
| `NOTES_*_REVIEW.md`（17） / `VERN_*_REVIEW.md`（6） / `SUMMARY_*_REVIEW.md`（3） | 审校稿，已入库 | 可归档，保留最近一批作范例 |
| `SCOPE.md` / `MVP.md` / `CONTENT_AUDIT.md` | 顶层设计/总账，仍有效 | 保留；`CONTENT_AUDIT.md` 由脚本刷新，勿手改 |

## 保留（活文件，勿动）

- 网页运行依赖（8 个）：`poems*.json`（6）+ `audio_manifest.json` + `hidden_ids.json`
- 口音频生成脚本：`generate_audio*.py`、`chunk_rule.py`、`build_rework_queue.py`、`run_*rework*.py`
- 当前决策源：`polyphones.json` / `polyphones_vernacular.json`、`junior_pinyin_rules.py` / `senior_pinyin_rules.py`、`notes_by_id.json`
- 唯一权威台账：`CONTENT_AUDIT.md`（自动生成）、`REBUILD_READY.md`、`H_REWORK_QUEUE.md`
- 回归测试：`src/test_*.py`

## 建议执行顺序

1. 更新 `data/README.md`（删过时条目，补新台账入口）。
2. 归档而非硬删：把过程产物移入 `data/archive/`，保留可追溯性；确认无误后再删 archive。
3. 硬删纯快照类：`AUDIT_*_CTX.md`、大扫描 JSON、`*.log`、`gen_char_audit_*.py`、`audio-candidates/`（未跟踪）。
4. 重跑 `src/build.py` + `src/test_audio_preflight.py` 验证无回归。
