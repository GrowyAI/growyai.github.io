# 过程产物归档（2026-12-14）

> 本目录保存已完成语料/音频校准后的历史过程产物，供追溯「为何这么读、为何这么切」。**不是运行时依赖**，网页与音频脚本不读这里（决策表脚本已兼容归档路径，见下）。

## 结构

| 子目录/文件 | 内容 | 数量 |
|---|---|---|
| `decisions/` | 逐字校对决策表 `AUDIT_CHAR_*_decisions.json`（368）、`AUDIT_HEADER_*_decisions.json`（3）。1492 条决策已 100% 固化进六语料 | 371 |
| `reviews/` | 逐字/注释/讲解/总结审校稿 `AUDIT_CHAR_*_REVIEW.md`、`NOTES_*`、`VERN_*`、`SUMMARY_*`（已入库） | 55 |
| `snapshots/` | 历史只读报告（`AUDIO_HEALTH.md`、`PAUSE_SCAN.md`、`DUPLICATES.md`、`PINYIN_AUDIT.md`）+ 抓取原始数据 `raw_*.json`（build 脚本依赖，保留） | 8 |
| `AUDIT_PROGRESS.md` | 逐字穷举校对完整逐批流水（112K / 1478 行）；精简结论版在 `data/AUDIT_PROGRESS.md` | 1 |

## 未归档、留在 `data/` 的活文件

- `AUDIT_CHAR_UNANNOTATED_REVIEW.md`（`gen_unannotated_decisions.py` 引用）
- `NOTES_PILOT_REVIEW.md`（`apply_notes.py` 默认输入）
- `VERN_MULTIPHONE_REVIEW.md`、`VERN_AUDIO_PINYIN_REVIEW.md`（解说注音规则活稿）

## 脚本兼容

决策表移入 `archive/decisions/` 后，以下脚本的 glob 已改为「原位 + 归档」双路径，重跑不受影响：

- `apply_char_decisions.py`、`apply_header_decisions.py`、`build_rework_queue.py`、`scan_vern_audio_rules.py`

## 恢复

需要追溯时直接从本目录取用；git 中删除的原路径文件也可用 `git checkout <commit> -- <path>` 恢复（本轮归档/删除**未 commit**，改动仍在工作区）。
