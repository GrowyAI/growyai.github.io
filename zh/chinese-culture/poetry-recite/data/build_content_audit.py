"""生成逐篇内容状态台账 data/CONTENT_AUDIT.md。

只读取六个成品语料库、音频清单和已知核对证据，不修改语料。
新增核对结果时，更新本文件顶部的 EVIDENCE / 状态函数后重跑即可。
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))

CORPORA = [
    ("小学必背古诗文", "poems.json", "诗词/古文"),
    ("小学经典课文", "poems_primary_prose.json", "白话课文"),
    ("初中必背古诗文", "poems_junior.json", "诗词/古文"),
    ("初中经典课文", "poems_junior_prose.json", "白话课文"),
    ("高中必背古诗文", "poems_senior.json", "诗词/古文"),
    ("高中经典课文", "poems_senior_prose.json", "白话课文"),
]

# 逐篇原文核对证据：id -> (状态, 说明)
# 未列出的篇目按语料库默认值处理。
EVIDENCE = {
    "p5上_0": ("已核·PDF+转录", "统编五上课文 PDF + 教习网/无忧考网转录交叉核对"),
    "pP_燕子": ("已核·PDF", "统编三下整册 PDF 文字层，首末句锚点裁剪"),
    "pP_少年闰土": ("已核·PDF", "统编六上整册 PDF 文字层，首末句锚点裁剪"),
    "pP_匆匆": ("已核·16源", "16 个来源逐点比对 11 处异文（2026-12-03）"),
    "jP_社戏": ("已核·PDF", "统编八下整册 PDF 文字层，首末句锚点裁剪"),
    "jP_大自然的语言": ("已核·PDF", "统编八下整册 PDF 文字层，首末句锚点裁剪"),
    "jP_中国人失掉自信力了吗": ("已核·PDF", "统编九上整册 PDF 文字层，首末句锚点裁剪"),
    "jP_故乡": ("已核·PDF", "统编九上整册 PDF 文字层，首末句锚点裁剪"),
    "jP_我的叔叔于勒": ("已核·PDF", "统编九上整册 PDF 文字层，首末句锚点裁剪"),
    "hP_阿Q正传节选": ("已核·PDF", "统编选必下整册 PDF 文字层，首末句锚点裁剪"),
    "hP_茶馆节选": ("已核·PDF", "统编选必下整册 PDF 文字层，剧本台词分段特殊处理"),
}

# 2026-12-03 对 62 项待判定条目的逐条处理结论；优先于 text_verification.json 的自动判定。
# 教材 PDF 近似匹配项以本地统编教材为准，缺本地教材项以权威外部来源/通行本为准。
EVIDENCE.update({
    # 教材 PDF 近似匹配，逐字核对后可显示（10 项）
    "j9上_94": ("已核·教材PDF", "统编九上 PDF 全文逐字一致；误判来自相邻课文与课后习题"),
    "h必下_21": ("已核·教材PDF", "统编必修下 PDF 核对一致；騞、軱为字体缺字"),
    "h必下_25": ("已核·教材PDF", "统编必修下 PDF 核对一致；駃騠为字体缺字"),
    "h选上_36": ("已核·教材PDF", "统编选必上 PDF 核对一致；章末出处括注属教材体例"),
    "h选上_40": ("已核·教材PDF", "统编选必上 PDF 核对一致；絖为字体缺字"),
    "h选下_55": ("已核·教材PDF", "统编选必下 PDF 核对一致；鞿、纕为字体缺字"),
    "h选下_57": ("已核·教材PDF", "统编选必下 PDF 核对一致；巉为字体缺字"),
    "h选下_60": ("已核·教材PDF", "统编选必下 PDF 核对一致；误判来自《望海潮》单元导语"),
    "h选下_66": ("已核·教材PDF", "统编选必下 PDF 核对一致；误判来自单元导语插页"),
    "h选中_50": ("已核·教材PDF", "统编选必中 PDF 核对一致；摐为字体缺字"),
    # 教材 PDF 近似匹配，按教材修正（9 项）
    "j9上_97": ("已核·教材PDF修正", "统编九上节选止于「杀之以应陈涉」，删去史记后附褚先生曰/过秦论等"),
    "h必上_3": ("已核·教材PDF修正", "「契阔谈讌」从教材用字"),
    "h必下_23": ("已核·教材PDF修正", "「沛公不胜杯杓」从教材用字"),
    "h必下_24": ("已核·教材PDF修正", "提防/掌着/枷纽/嘱咐/甚么等从教材用字"),
    "h必下_26": ("已核·教材PDF修正", "「甚幸，甚幸」从教材用字"),
    "h必下_27": ("已核·教材PDF修正", "覆算/趁/所往/衿袖及教材删句已同步"),
    "h选上_37": ("已核·教材PDF修正", "统编选必上节选止于「壹是皆以修身为本」"),
    "h选中_46": ("已核·教材PDF修正", "删易曰一段；「世俗之温蠖」「服鸟赋」从教材"),
    "h选中_47": ("已核·教材PDF修正", "删南越/宛王/朝鲜句；「嗟乎」从教材"),
    # 九下无本地教材来源，外部统编来源核对（15 项）
    "j9下_112": ("已核·外部统编", "央广网统编九下第9课全文逐字核对"),
    "j9下_113": ("已核·外部统编", "央广网统编九下第10课全文逐字核对"),
    "j9下_114": ("已核·外部修正", "武汉教育云/南阳市教育局课文页核对，清理标点空格"),
    "j9下_115": ("已核·外部统编", "统编九下第12课「词四首」全文核对"),
    "j9下_116": ("已核·外部统编", "统编九下第12课「词四首」全文核对"),
    "j9下_117": ("已核·外部统编", "统编九下第12课「词四首」全文核对"),
    "j9下_118": ("已核·外部修正", "央广网第12课等核对，删两处顿号"),
    "j9下_119": ("已核·外部修正", "多个九下必背汇编核对，「故作此词」去半角括号"),
    "j9下_120": ("已核·外部统编", "统编九下第12课课外古诗词诵读全文核对"),
    "j9下_121": ("已核·外部统编", "统编九下第12课课外古诗词诵读全文核对"),
    "j9下_122": ("已核·外部统编", "统编九下第12课课外古诗词诵读全文核对"),
    "j9下_123": ("已核·外部统编", "统编九下第12课课外古诗词诵读全文核对"),
    "j9下_124": ("已核·外部统编", "统编九下第12课课外古诗词诵读全文核对"),
    "j9下_125": ("已核·外部统编", "统编九下第12课课外古诗词诵读全文核对"),
    "j9下_126": ("已核·外部统编", "统编九下第12课课外古诗词诵读全文核对"),
    # 高中旧选修：非现行统编教材，按通行本显示（26 项）或修正（1 项）
    "h选修_71": ("已核·通行本", "旧人教版选修篇目；人民网/权威古诗文全文一致，非统编教材确认"),
    "h选修_72": ("已核·通行本", "旧人教版选修篇目；权威古诗文全文一致，非统编教材确认"),
    "h选修_73": ("已核·通行本", "旧人教版选修篇目；权威古诗文全文一致，非统编教材确认"),
    "h选修_74": ("已核·通行本", "旧人教版选修篇目；权威古诗文全文一致，非统编教材确认"),
    "h选修_75": ("已核·通行本", "旧人教版选修篇目；《李白集校注》系统与当前一致"),
    "h选修_76": ("已核·通行本", "旧人教版选修篇目；新华网全文一致"),
    "h选修_77": ("已核·通行本", "旧人教版选修篇目；古文岛/政府网站全文一致"),
    "h选修_78": ("已核·通行本", "旧人教版选修篇目；权威古诗文全文一致"),
    "h选修_79": ("已核·通行本", "旧人教版选修篇目；叶嘉莹讲稿等全文一致"),
    "h选修_80": ("已核·通行本", "旧人教版选修篇目；人教版选修必背页全文一致"),
    "h选修_81": ("已核·通行本", "旧人教版选修篇目；人教版选修必背页全文一致"),
    "h选修_82": ("已核·通行本", "旧人教版选修篇目；通行本全文一致"),
    "h选修_83": ("已核·通行本", "旧人教版选修篇目；古文岛主文一致"),
    "h选修_84": ("已核·通行本", "旧人教版选修篇目；高中必背古诗词页全文一致"),
    "h选修_85": ("已核·通行本", "旧人教版选修篇目；末句「子魂魄兮为鬼雄」从古文岛通行本"),
    "h选修_86": ("已核·通行本", "旧人教版选修篇目；权威古诗文全文一致"),
    "h选修_87": ("已核·通行本", "旧人教版选修篇目；《花间集》系统作「新帖绣罗襦」"),
    "h选修_88": ("已核·通行本", "旧人教版选修篇目；古文岛全文一致"),
    "h选修_89": ("已核·通行本", "旧人教版选修篇目；《入蜀记》通行本一致"),
    "h选修_90": ("已核·通行本", "旧人教版选修篇目；《史记·项羽本纪》节录一致"),
    "h选修_91": ("已核·通行本", "旧人教版选修篇目；古文岛全文一致"),
    "h选修_92": ("已核·通行本", "旧人教版选修篇目；教材常用通行本一致"),
    "h选修_93": ("已核·通行本", "旧人教版选修篇目；《古文观止》系统一致"),
    "h选修_95": ("已核·通行本", "旧人教版选修篇目；古文岛/《琅嬛文集》一致"),
    "h选修_96": ("已核·通行本", "旧人教版选修篇目；人教选修篇目全文一致"),
    "h选修_97": ("已核·通行本", "旧人教版选修篇目；古文岛全文一致"),
    "h选修_98": ("已核·通行本修正", "旧人教版选修篇目；「天之降大任于是人也」从权威通行本"),
    "h选修_94": ("已隐藏·待核", "百度百科系文本有引号损坏，与《望溪先生全集》底本数字/虚词冲突；暂不显示"),
})

DEFAULT_EVIDENCE = {
    "poems.json": ("专项复核", "古文岛统编栏目；2026-12-02 元数据/拼音/解说专项复核，未逐字对教材"),
    "poems_primary_prose.json": ("待核·仓库text", "hantang/yuwen docs 分支 text/*.md 统编版转录"),
    "poems_junior.json": ("待核·古文岛", "古文岛统编栏目；37 处易错读音已人工校正，正文未逐篇对教材"),
    "poems_junior_prose.json": ("待核·仓库text", "hantang/yuwen docs 分支 text/*.md 统编版转录"),
    "poems_senior.json": ("待核·古文岛", "古文岛栏目 + 课标必背 72 篇篇目交叉核对，正文未逐篇对教材"),
    "poems_senior_prose.json": ("待核·仓库text", "hantang/yuwen docs 分支 text/*.md 统编版转录"),
}

PINYIN_NOTE = {
    "poems.json": "全字拼音，专项复核",
    "poems_junior.json": "结构完整，37 处读音人工校正",
    "poems_senior.json": "结构完整，待抽检",
    "poems_primary_prose.json": "重点拼音，待抽检",
    "poems_junior_prose.json": "重点拼音，待抽检",
    "poems_senior_prose.json": "重点拼音，待抽检",
}


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)


def draft_ids():
    text = open(os.path.join(HERE, "JUNIOR_NOTES_DRAFT.md"), encoding="utf-8").read()
    return set(re.findall(r"（([jgahp][^（）]*?_\d+)）", text))


def esc(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def note_count(item):
    notes = item.get("notes")
    return len(notes) if isinstance(notes, dict) else 0


def py_count(item):
    return sum(1 for line in item.get("lines", []) for p in line.get("pinyin", []) if p)


def char_count(item):
    return sum(len(line.get("text", "")) for line in item.get("lines", []))


def vernacular(item):
    v = item.get("vernacular")
    if isinstance(v, str):
        return len(v.strip())
    return sum(len(str(x).strip()) for x in (v or {}).values()) if isinstance(v, dict) else 0


def audio_state(item_id, pieces):
    piece = pieces.get(item_id)
    if not piece:
        return "无"
    return "正文+解说" if "vern" in piece else "正文"


def next_action(text_status, notes_status, vern_status, audio_status, genre):
    if text_status.startswith("已隐藏"):
        return "保持隐藏"
    if text_status.startswith("待核"):
        return "①核原文"
    if notes_status.startswith("空") or notes_status == "草案":
        return "②补注释"
    if vern_status.startswith("待"):
        return "③补概要" if genre == "白话课文" else "③补讲解"
    if audio_status == "无":
        return "④补音频"
    return "已闭环"


def main():
    pieces = load("audio_manifest.json")["pieces"]
    drafts = draft_ids()
    vpath = os.path.join(HERE, "text_verification.json")
    verification = load("text_verification.json") if os.path.exists(vpath) else {}
    hpath = os.path.join(HERE, "hidden_ids.json")
    hidden = set(load("hidden_ids.json")) if os.path.exists(hpath) else set()
    rows_by_corpus = []
    summary = []

    for label, filename, genre in CORPORA:
        items = load(filename)
        rows = []
        for item in items:
            iid = item["id"]
            if iid in hidden:
                if iid.startswith("h选修_") and iid != "h选修_94":
                    text_status, evidence = "已隐藏·旧选修", "旧人教版选修/通行本，非现行统编必背；2026-12-04 用户确认隐藏，数据保留"
                else:
                    text_status, evidence = "已隐藏·待核", "外部来源冲突或文本损坏，暂不显示；见 hidden_ids.json"
            elif iid in EVIDENCE:
                text_status, evidence = EVIDENCE[iid]
            else:
                v = verification.get(iid, {})
                if v.get("status") == "verified":
                    text_status = "已核·教材" + ("PDF" if v.get("method") == "pdf" else "text")
                    evidence = "%s %s 全文逐字匹配（规范化后）" % (v.get("volume", ""), v.get("source", ""))
                elif v.get("status") == "diff":
                    text_status = "待核·文本差异"
                    evidence = "与 %s %s 最长连续匹配 %s/%s（%.0f%%），需人工判定" % (
                        v.get("volume", ""), v.get("source", ""), v.get("run", 0),
                        v.get("length", 0), 100 * v.get("ratio", 0))
                elif filename == "poems.json":
                    # 小学古诗文原先已做专项复核，未匹配到教材 text 的仍维持该状态
                    text_status, evidence = DEFAULT_EVIDENCE[filename]
                else:
                    text_status = "待核·无本地来源"
                    evidence = ("本地教材 text/PDF 文字层未见全文；" + DEFAULT_EVIDENCE[filename][1])
            n = note_count(item)
            notes_status = ("全(%d)" % n) if n else ("草案" if iid in drafts else "空")
            pc = py_count(item)
            mode = item.get("pinyinMode") or "full"
            py_status = ("全(%d)" if mode == "full" else "重(%d)") % pc
            vl = vernacular(item)
            vern_status = ("已解说(%d字)" % vl) if vl else "待讲解" if genre == "诗词/古文" else "待概要"
            audio_status = audio_state(iid, pieces)
            action = next_action(text_status, notes_status, vern_status, audio_status, genre)
            rows.append({
                "id": iid, "title": item.get("title", ""), "stage": item.get("stage", ""),
                "chars": char_count(item), "text": text_status, "evidence": evidence,
                "notes": notes_status, "py": py_status, "vern": vern_status,
                "audio": audio_status, "action": action,
            })
        rows_by_corpus.append((label, filename, genre, rows))
        summary.append({
            "label": label, "total": len(rows),
            "verified": sum(1 for r in rows if r["text"].startswith("已核")),
            "diff": sum(1 for r in rows if r["text"] == "待核·文本差异"),
            "special": sum(1 for r in rows if r["text"] == "专项复核"),
            "notes": sum(1 for r in rows if r["notes"].startswith("全")),
            "drafts": sum(1 for r in rows if r["notes"] == "草案"),
            "vern": sum(1 for r in rows if r["vern"].startswith("已")),
            "audio": sum(1 for r in rows if r["audio"] != "无"),
            "next": sum(1 for r in rows if r["action"] == "①核原文"),
        })

    out = []
    out.append("# 内容状态台账（逐篇）\n")
    out.append("生成脚本：`data/build_content_audit.py`（只读语料，重跑即刷新本文件）；"
               "原文核对结果来自 `data/verify_text_against_textbook.py` 生成的 `text_verification.json`。\n")
    out.append("相关盘点：`data/TEXTBOOK_INVENTORY.md`（教材篇目与文本可得性）、"
               "`data/archive/snapshots/AUDIO_HEALTH.md`（历史音频体检快照）、`SCOPE.md` §3（汇总进度）。\n")
    out.append("## 状态口径\n")
    out.append("- **已核·教材text / 教材PDF / PDF**：规范化后的全文是统编版教材 text 层或整册 PDF 12pt 正文层的连续子串，"
               "逐字一致。「已核·PDF / 已核·16源 / 已核·PDF+转录」为逐篇人工核对的证据。\n")
    out.append("- **专项复核**：2026-12-02 对小学古诗文的元数据/拼音/解说做过专项复核，**不等于逐字对教材**；"
               "未匹配到本地教材 text 的篇目仍保留此状态。\n")
    out.append("- **待核·文本差异 / 无本地来源**：前者与教材正文有较长连续匹配但不一致，需人工判定（可能是 PDF 缺字，"
               "也可能是语料库版本差异）；后者在本地教材 `text` / 整册 PDF 文字层中未找到全文，不据 OCR 猜测。\n")
    out.append("- **已核·外部统编 / 已核·通行本**：本地无对应教材时，以权威外部来源核对；「通行本」专指旧人教版选修篇目，"
               "不是现行统编教材确认。2026-12-03 已处理 62 项待判定条目：修正 13 项、隐藏 1 项、其余按核对结果显示。\n")
    out.append("- **已隐藏·待核 / 已隐藏·旧选修**：列入 `data/hidden_ids.json`，数据保留但页面不显示、不参与循环。"
               "「待核」指来源冲突或文本损坏，待确认后再从清单中移除；「旧选修」指旧人教版选修/通行本、非现行统编必背，"
               "2026-12-04 用户确认「高中·必背古诗文」页面只保留 70 篇统编必背，故将 `h选修_71`~`h选修_98` 共 28 篇全部隐藏。\n")
    nb = load("notes_by_id.json") if os.path.exists(os.path.join(HERE, "notes_by_id.json")) else {}
    out.append("- **注释**：全(n)=已入库 n 条；草案=有草稿未入库；空=尚未开始。"
               "审校稿逐批见 `data/NOTES_*_REVIEW.md`（试点、七上至九下、高中必修上/下、选择性必修上等）。"
               "中央清单 `data/notes_by_id.json` 累计 %d 篇 / %d 条，其中初中必背 126 篇 / 1518 条已全部收口；"
               "原初中 5 篇草案见 `data/JUNIOR_NOTES_DRAFT.md`。\n"
               % (len(nb), sum(len(v) for v in nb.values())))
    out.append("- **拼音**：全(n)=全字拼音 n 个；重(n)=重点拼音 n 个。六个语料的拼音结构都已完整，"
               "待抽检的含义是读音准确性尚未逐篇核对，不表示缺字段。\n")
    out.append("- **音频**：正文=只有朗读；正文+解说=另含解说音频；无=仍走浏览器语音。\n")
    out.append("- **下一步**：①核原文 → ②补注释 → ③补讲解/概要 → ④补音频，按依赖顺序推进；"
               "「专项复核」按当前阶段视为已闭环，除非后续决定对小学古诗文再逐字对教材。\n")

    out.append("## 汇总\n")
    out.append("| 语料库 | 篇数 | 原文已核 | 专项复核 | 待核差异 | 注释已入库 | 注释草案 | 讲解已写 | 已有音频 | 待核原文 |")
    out.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for s in summary:
        out.append("| {label} | {total} | {verified} | {special} | {diff} | {notes} | {drafts} | {vern} | {audio} | {next} |".format(**s))
    total = sum(s["total"] for s in summary)
    out.append("| **合计** | **%d** | **%d** | **%d** | **%d** | **%d** | **%d** | **%d** | **%d** | **%d** |" % (
        total, sum(s["verified"] for s in summary), sum(s["special"] for s in summary),
        sum(s["diff"] for s in summary), sum(s["notes"] for s in summary),
        sum(s["drafts"] for s in summary), sum(s["vern"] for s in summary),
        sum(s["audio"] for s in summary), sum(s["next"] for s in summary)))
    out.append("")

    actions = [r["action"] for _, _, _, rows in rows_by_corpus for r in rows]
    out.append("**下一步队列**（按当前状态自动归并）：①核原文 %d 篇 → ②补注释或审草案 %d 篇 → "
               "③补讲解/概要 %d 篇 → ④补音频 %d 篇；已闭环 %d 篇。\n" % (
                   actions.count("①核原文"), actions.count("②补注释"),
                   actions.count("③补讲解") + actions.count("③补概要"),
                   actions.count("④补音频"), actions.count("已闭环")))
    out.append("队列只统计**已解除前置依赖**的篇目；②③会在①完成后逐步增长，不代表总量只有这些。\n")

    for label, filename, genre, rows in rows_by_corpus:
        out.append("## %s（%s，%d 篇）\n" % (label, filename, len(rows)))
        out.append("体裁口径：%s。拼音现状：%s。\n" % (genre, PINYIN_NOTE[filename]))
        out.append("| ID | 篇名 | 册次 | 字数 | 原文核对 | 注释 | 拼音 | 讲解/概要 | 音频 | 下一步 |")
        out.append("|---|---|---|---:|---|---|---|---|---|---|")
        for r in rows:
            out.append("| {id} | {title} | {stage} | {chars} | {text} | {notes} | {py} | {vern} | {audio} | {action} |".format(
                **{k: esc(v) for k, v in r.items()}))
        out.append("")

    out.append("## 待判定清单\n")
    unresolved = [(iid, v) for iid, v in sorted(verification.items())
                  if iid not in EVIDENCE and iid not in hidden
                  and v.get("corpus") != "poems.json"
                  and v.get("status") in ("diff", "unmatched")]
    if unresolved:
        for iid, v in unresolved:
            out.append("- `%s` %s：%s %s" % (
                iid, v.get("title", ""), v.get("status"), v.get("reason", "")))
    else:
        out.append("无。原 62 项待判定条目已于 2026-12-03 全部处理：13 项按权威来源修正、1 项隐藏、"
                   "其余按核对结果显示；自动脚本的残留 unmatched/diff 只表示「未做全文连续子串匹配」，"
                   "已由逐篇表与证据节的人工结论闭环。\n")
    out.append("")
    if hidden:
        out.append("### 当前隐藏\n")
        for iid in sorted(hidden):
            out.append("- `%s` %s：见 hidden_ids.json 与下方证据说明" % (
                iid, EVIDENCE.get(iid, ("", ""))[0]))
        out.append("")

    out.append("## 已核对篇目的证据\n")
    for iid, (status, evidence) in sorted(EVIDENCE.items()):
        out.append("- `%s` %s：%s" % (iid, status, evidence))
    out.append("")

    path = os.path.join(HERE, "CONTENT_AUDIT.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print("wrote", path, "rows", total)


if __name__ == "__main__":
    main()
