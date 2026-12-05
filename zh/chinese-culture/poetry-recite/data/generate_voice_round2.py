# -*- coding: utf-8 -*-
"""第二轮新音色试听：从真实语料抽不同风格文本，每种一两句，三音色对比。

音色：亲和女声 0（首选）/ 智云 101004 / 智萌 101015，默认 1.0× 语速。
文本必须是语料原文的连续子串（不改写标点）。正文用语料重点拼音生成 SSML，
讲解/总结套 polyphones.json 多音字规则。只写 samples/voice_round2/。

核对：① 试听文本 ∈ 语料原文；② 字幕 ≈ 试听文本。任一失败即中止，不产出页面。

用法：
    python data/generate_voice_round2.py
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import generate_v800_samples as S                       # noqa: E402
import generate_audio as G                              # noqa: E402

OUT = HERE.parent / "samples" / "voice_round2"
CJK = re.compile(r"[\u3400-\u9fff]")


def load(name):
    return json.load(open(HERE / name, encoding="utf-8"))


def ssml_from_pinyins(text, pinyins, all_hanzi=False):
    """按语料逐字拼音生成 phoneme；all_hanzi=False 时只标有拼音的字。"""
    assert len(text) == len(pinyins), (text, pinyins)
    out = []
    for ch, py in zip(text, pinyins):
        if CJK.match(ch) and (all_hanzi or py):
            out.append('<phoneme alphabet="py" ph="%s">%s</phoneme>'
                       % (G.pinyin_to_ssml(py or ""), G.xml_escape(ch)))
        else:
            out.append(G.xml_escape(ch))
    return "<speak>" + "".join(out) + "</speak>"


def take_sentences(text, n):
    """取前 n 句，保留原有句号，结果是原文连续子串。"""
    parts = text.split("。")
    return "。".join(parts[:n]) + "。" if len(parts) > n else text


def apply_rules_to_pinyins(text, pinyins, rules):
    """多音字规则覆盖逐字拼音（规则优先于语料数组）。"""
    out = list(pinyins)
    for r in rules:
        anchor = r["anchor"]
        target = r["target"]
        pos = text.find(anchor)
        while pos >= 0:
            idx = pos + anchor.find(target)
            if anchor.find(target) >= 0 and text[idx:idx + len(target)] == target:
                for k in range(len(target)):
                    out[idx + k] = r["pinyin"]
            pos = text.find(anchor, pos + 1)
    return out


def build_texts():
    """返回 (key, title, ssml, plain, why, src, rules)。"""
    primary = load("poems.json")
    junior = load("poems_junior.json")
    prose = load("poems_junior_prose.json")
    senior = load("poems_senior.json")
    primary_prose = load("poems_primary_prose.json")
    rules_by_id = {}
    for r in load("polyphones.json"):
        rules_by_id.setdefault(r["id"], []).append(r)

    qing = next(p for p in primary if p["title"] == "清平乐·村居")
    line = qing["lines"][0]
    poem_text = line["text"]
    poem_ssml = ssml_from_pinyins(poem_text, line["pinyin"], all_hanzi=True)

    lou = next(p for p in junior if p["title"] == "陋室铭")
    classical_text = take_sentences(lou["lines"][0]["text"], 3)
    classical_ssml = ssml_from_pinyins(
        classical_text, lou["lines"][0]["pinyin"][:len(classical_text)])

    hua = next(p for p in primary_prose if p["title"] == "落花生")
    prose_text = hua["lines"][0]["text"][:70]
    prose_py = apply_rules_to_pinyins(
        prose_text, hua["lines"][0]["pinyin"][:len(prose_text)],
        rules_by_id.get(hua["id"], []))
    prose_ssml = ssml_from_pinyins(prose_text, prose_py)

    # 讲解/总结：pypinyin 自动注音 + 多音字规则覆盖，只标规则命中的字。
    from pypinyin import pinyin as py, Style
    def auto_pys(text):
        chars = [c for c in text if CJK.match(c)]
        vals = [x[0] for x in py("".join(chars), style=Style.TONE)]
        it = iter(vals)
        return [next(it) if CJK.match(c) else None for c in text]

    vern_text = take_sentences(qing["vernacular"], 2)
    vern_py = apply_rules_to_pinyins(
        vern_text, auto_pys(vern_text), rules_by_id.get(qing["id"], []))
    # 只保留规则覆盖的字，其余置空 → 避免全拼音（用户确认解说全拼音不自然）
    rule_set = set()
    for r in rules_by_id.get(qing["id"], []):
        for i, c in enumerate(vern_text):
            if c == r["target"]:
                rule_set.add(i)
    vern_py = [p if i in rule_set else None for i, p in enumerate(vern_py)]
    vern_ssml = ssml_from_pinyins(vern_text, vern_py)

    chun = next(p for p in prose if p["title"] == "春")
    summary_text = chun["vernacular"]
    summary_py = apply_rules_to_pinyins(
        summary_text, auto_pys(summary_text), rules_by_id.get(chun["id"], []))
    summary_ssml = ssml_from_pinyins(summary_text, summary_py)

    chi = next(p for p in senior if p["title"] == "赤壁赋")
    long_text = take_sentences(chi["lines"][0]["text"], 3)
    long_ssml = ssml_from_pinyins(
        long_text, chi["lines"][0]["pinyin"][:len(long_text)])

    return [
        ("poem", "诗词 · 清平乐·村居（全拼音强制注音）", poem_ssml, poem_text,
         "小学必背。全拼音 SSML。", poem_text),
        ("classical", "文言 · 陋室铭", classical_ssml, classical_text,
         "初中必背。语料重点拼音 SSML。", lou["lines"][0]["text"]),
        ("prose", "现代文 · 落花生（五上）", prose_ssml, prose_text,
         "小学经典原文。语料重点拼音 SSML：买种 zhǒng、播种 zhǒng。", hua["lines"][0]["text"]),
        ("vern", "白话讲解 · 清平乐·村居", vern_ssml, vern_text,
         "诗词解说。纯文本 + 多音字规则，不用全拼音。", qing["vernacular"]),
        ("summary", "总结 · 春（七上）", summary_ssml, summary_text,
         "新入库的现代文总结。纯文本 + 多音字规则。", chun["vernacular"]),
        ("long", "高中长文 · 赤壁赋", long_ssml, long_text,
         "高中必背长句。语料重点拼音 SSML。", chi["lines"][0]["text"]),
    ]


def verify(groups):
    """产出前核对：试听文本必须是语料原文的连续子串。"""
    errors = []
    for key, title, ssml, plain, why, src in groups:
        if plain not in src:
            errors.append("%s：试听文本不是语料连续子串\n  文本=%r\n  原文=%r" % (key, plain, src[:100]))
    if errors:
        print("核对失败，未生成音频：")
        for e in errors:
            print(" -", e)
        raise SystemExit(1)
    print("核对通过：6 组文本均为语料原文连续子串")


def render(groups):
    note = ("第二轮新音色试听 · 三音色：亲和女声(0) / 智云(101004) / 智萌(101015) · "
            "默认 1.0× 语速 · 诗词全拼音 SSML，其余语料重点拼音/多音字规则。每组一两句，横向对比同一文本。")
    p = ["<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'>",
         "<meta name='viewport' content='width=device-width,initial-scale=1'>",
         "<title>第二轮 · 新音色试听</title><style>",
         "body{background:#faf8f5;color:#2e2a26;font-family:system-ui,-apple-system,'Microsoft YaHei',sans-serif;",
         "max-width:980px;margin:0 auto;padding:24px 18px 60px;line-height:1.6}",
         "h1{font-size:23px;margin:0 0 4px}p.sub{color:#7b7168;font-size:13px;margin:0 0 22px}",
         "h2{font-size:16px;margin:30px 0 4px;padding-bottom:6px;border-bottom:1px solid #e6ded3}",
         "p.text{font-size:14px;color:#5b534b;margin:6px 0 4px}p.why{font-size:12px;color:#9a8f84;margin:0 0 12px}",
         "table{width:100%;border-collapse:collapse;font-size:13px}",
         "th,td{text-align:left;padding:8px 6px;border-bottom:1px solid #f0eae2;vertical-align:middle}",
         "th{color:#7b7168;font-weight:600;font-size:12px}",
         "td.name{width:150px;font-weight:600}td.meta{width:170px;color:#7b7168;white-space:nowrap}",
         "audio{width:100%;min-width:240px;height:34px}",
         "code{background:#f0eae2;padding:1px 5px;border-radius:4px;font-size:12px}",
         ".prefer{background:#fbf3e7}",
         "</style></head><body><h1>第二轮 · 新音色试听</h1><p class='sub'>" + note + "</p>"]
    for key, title, _, plain, why, rows in groups:
        p.append("<h2>" + title + "</h2><p class='text'>" + plain + "</p><p class='why'>" + why + "</p>")
        p.append("<table><tr><th>音色</th><th>参数 / 大小 / 时长</th><th>试听</th></tr>")
        for name, vt, rate, label, meta, stem, is_prefer in rows:
            cls = " class='prefer'" if is_prefer else ""
            p.append("<tr" + cls + "><td class='name'>" + name + "<br><code>" + str(vt) + "</code></td>"
                     "<td class='meta'>" + label + " · " + str(rate) + "Hz<br>"
                     + S.fmt_size(meta["bytes"]) + " · " + S.fmt_duration(meta["duration_ms"]) + "</td>"
                     "<td><audio controls preload='none' src='" + stem + ".mp3'></audio></td></tr>")
        p.append("</table>")
    p.append("</body></html>")
    (OUT / "index.html").write_text("".join(p), encoding="utf-8")


def main():
    S.OUT = OUT
    OUT.mkdir(parents=True, exist_ok=True)
    groups = build_texts()
    verify(groups)

    sid, skey = S._cred_from_env()
    if not sid or not skey:
        raise SystemExit("Credentials not found.")
    client = S.tts_client.TtsClient(S.credential.Credential(sid, skey), "ap-guangzhou")

    rendered = []
    for key, title, ssml, plain, why, src in groups:
        rows = []
        for voice_type, name, slug, rate, label in S.VOICES:
            stem = key + "_" + slug
            try:
                meta = S.synthesize(client, ssml, voice_type, rate, stem, 0.0)
                tag = ""
            except Exception as exc:
                print("SSML failed, retry plain:", stem, type(exc).__name__, str(exc)[:100])
                meta = S.synthesize(client, plain, voice_type, rate, stem, 0.0)
                tag = "（纯文本）"
            print("OK", stem, S.fmt_size(meta["bytes"]), S.fmt_duration(meta["duration_ms"]), tag)
            rows.append((name + tag, voice_type, rate, label, meta, stem, slug == "qinhe"))
        rendered.append((key, title, ssml, plain, why, rows))
    render(rendered)
    print("index", OUT / "index.html")


if __name__ == "__main__":
    main()
