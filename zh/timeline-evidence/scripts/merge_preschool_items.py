#!/usr/bin/env python3
"""Preschool post-processing：人工判定后合并「单独读不懂」的相邻条目。

规则：
- 只处理人工列出的 MERGES / DROPS / PATCHES；脚本不做语义判断、不自动切句。
- target 为组内最早的条目，sources 合并进 target；原文条目不删除，只加 merged_into / merged_reason。
- target.en 取覆盖全组的正文连续子串；target.zh 默认按顺序拼接原 zh，必要时用 zh_override 改写。
- 第一轮译文 zh_round1 不动；原 zh 备份到 zh_pre_merge。
DROP 条目只加 drop_reason，不删除。
用法：python scripts/merge_preschool_items.py [--dry-run]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "raw/en/preschool"

# (slug, target_n) -> [source_n, ...]
MERGES = {
    ("cognitive-development-in-preschool-children", 1): [2, 3],
    ("cognitive-development-in-preschool-children", 6): [7],
    ("cognitive-development-in-preschool-children", 16): [19],
    ("cognitive-development-in-preschool-children", 22): [23],
    ("cognitive-development-in-preschool-children", 24): [25, 26],
    ("cognitive-development-in-preschool-children", 28): [29],
    ("cognitive-development-in-preschool-children", 31): [32, 34],
    ("cognitive-development-in-preschool-children", 37): [39, 40],
    ("developmental-milestones-3-to-4-year-olds", 1): [2, 3],
    ("developmental-milestones-4-to-5-year-olds", 1): [2],
    ("developmental-milestones-4-to-5-year-olds", 11): [12],
    ("emotional-development-in-preschoolers", 1): [5],
    ("emotional-development-in-preschoolers", 13): [16],
    ("emotional-development-in-preschoolers", 21): [24],
    ("emotional-development-in-preschoolers", 39): [41],
    ("growing-independence-tips-for-parents-of-young-children", 11): [12],
    ("growing-independence-tips-for-parents-of-young-children", 24): [26],
    ("growing-independence-tips-for-parents-of-young-children", 43): [44, 46],
    ("growing-independence-tips-for-parents-of-young-children", 48): [50],
    ("hand-and-finger-skills-of-your-preschooler", 9): [10],
    ("hand-and-finger-skills-of-your-preschooler", 17): [18],
    ("hand-and-finger-skills-of-your-preschooler", 22): [23],
    ("hand-and-finger-skills-of-your-preschooler", 26): [27],
    ("hand-and-finger-skills-of-your-preschooler", 29): [30],
    ("is-your-child-ready-for-school", 13): [14],
    ("is-your-child-ready-for-school", 19): [20, 21],
    ("is-your-child-ready-to-read", 22): [24],
    ("movement-milestones-in-preschoolers", 2): [5],
    ("movement-milestones-in-preschoolers", 7): [8],
    ("movement-milestones-in-preschoolers", 9): [10, 11],
    ("movement-milestones-in-preschoolers", 23): [24],
    ("movement-milestones-in-preschoolers", 26): [27],
    ("movement-milestones-in-preschoolers", 33): [34],
    ("nightmares-and-night-terrors", 25): [27],
    ("sexual-behaviors-young-children", 26): [28, 32],
    ("social-development-in-preschoolers", 5): [7, 8],
    ("social-development-in-preschoolers", 13): [15],
    ("social-development-in-preschoolers", 30): [32],
    ("talking-to-your-young-child-about-sex", 29): [34],
    ("talking-to-your-young-child-about-sex", 53): [57],
    ("eating-out-without-reservations", 84): [85],
    ("feeding-and-nutrition-your-4-to-5-year-old", 7): [10],
    ("feeding-and-nutrition-your-4-to-5-year-old", 14): [15],
    ("feeding-and-nutrition-your-4-to-5-year-old", 42): [44],
    ("keeping-preschoolers-active", 10): [11],
    ("keeping-preschoolers-active", 14): [16],
    ("reducing-dietary-fat-for-preschoolers", 1): [2],
    ("reducing-dietary-fat-for-preschoolers", 4): [5],
    ("reducing-dietary-fat-for-preschoolers", 7): [8],
    ("reducing-dietary-fat-for-preschoolers", 21): [22],
    ("sports-goals-and-applications-preschoolers", 13): [14, 16],
    ("sports-goals-and-applications-preschoolers", 22): [24],
}

# 纯引导句，删掉（原文保留在 body_en，条目加 drop_reason）
DROPS = {
    ("keeping-preschoolers-active", 6): "纯引导句「好在你现在就能做些事」，具体内容在后续条目，单独读不懂",
    ("motor-activity-and-self-play", 10): "纯引导句「下面这些活动」，后续逐条列游戏",
}

# 指代对象在未收录的正文里：把 en 扩到含先行句，zh 补出先行信息
PATCHES = {
    ("safety-for-your-child-5-years", 35): {
        "en_before": "Car crashes are the greatest danger to your child's life and health.",
        "zh": "车祸是孩子生命和健康最大的危险。坐车时，每次都必须正确使用儿童安全座椅、增高座椅和安全带。",
        "reason": "原 en 的 these injuries 指前一句车祸，单独读不懂；扩到先行句并补中文",
    },
    ("sports-goals-and-applications-preschoolers", 20): {
        "en_before": "We have all seen Olympic moments showing the rise of sports stars who started their sport at age 3. But that does not mean they started training substantially or competing heavily at 3 years of age.",
        "zh": "看到 3 岁就开始某项运动的奥运明星，别误以为他们那时就接受了高强度训练或比赛。后来成为奥运选手的人，原因远不止「起步早」。美国奥委会的研究显示，大多数奥运选手都明确指出：他们有父母支持、没被施压，是因为热爱这项运动、玩得开心才坚持下来。",
        "reason": "原 en 的 those youth 指前一句奥运明星，单独读不懂；扩到先行句并补中文",
    },
    ("talking-to-your-young-child-about-sex", 70): {
        "en_before": "Using teachable moments Everyday events will give you plenty of chances to teach your child about topics related to sex. These are called teachable moments.",
        "zh": "日常琐事里有很多机会聊与性有关的话题，这就是「可教时刻」。比如，洗澡时聊身体部位，效果比吃饭时聊好得多。",
        "reason": "原 en 的 For example 指未收录的「可教时刻」小标题，单独读不懂；扩到先行句并补中文",
    },
}

# 合并后中文需改写（消除悬空代词/连接词）的条目
ZH_OVERRIDES = {
    ("developmental-milestones-4-to-5-year-olds", 11):
        "但孩子如果出现下面这些可能发育迟缓的迹象，要告诉儿科医生：表现得非常胆小或恐惧；非常有攻击性；离开父母就大闹；容易分心，任何活动都无法专注超过五分钟；对和其他孩子玩几乎没兴趣；一般不回应别人，或只是敷衍回应；游戏中很少用幻想或模仿；大部分时间显得不开心或难过；不参加各种活动；回避其他孩子和成人，或显得冷漠；不表达丰富的情绪；吃饭、睡觉或如厕有困难；分不清幻想和现实；显得异常被动；听不懂带介词的两步指令（如「把杯子放在桌上」「把球弄到沙发底下」）；说不出自己的全名；说话不会正确用复数或过去时；不谈自己的日常活动和经历；搭不起六到八块积木的塔；握蜡笔时显得不自在；脱衣服有困难；不会自己洗手、擦干。",
    ("growing-independence-tips-for-parents-of-young-children", 43):
        "帮孩子成为好朋友：四到六岁的孩子正在学做朋友是怎么回事。他们会有玩得开心的时候，也会有吵架、受伤的时候。这时候要引导孩子自己去解决问题。",
    ("growing-independence-tips-for-parents-of-young-children", 48):
        "帮孩子理解另一个小朋友的想法：「我想苏西也想轮流玩。」教他这样做：保持冷静；不打、不抢、不推；用话说出来——「你这么跟我说话我会难过」「你不跟我玩我很难过」「你抢我的球我很生气」。然后站在旁边看着，让他们自己解决。这样他们就慢慢学会有信心、有办法，诚实、冷静、有礼貌地跟别人沟通。",
    ("hand-and-finger-skills-of-your-preschooler", 26):
        "这个年龄，他最喜欢的活动可能有：一手扶纸、一手拿笔写字画画；描摹、临摹星星、菱形这类图案；玩纸牌和桌游；用画笔和手指画画；捏黏土；用安全剪刀剪贴；用很多积木搭复杂结构。再加上这些活动做得成功，他的自尊心也会增强。",
    ("movement-milestones-in-preschoolers", 9):
        "三岁孩子可能和两岁时一样好动，但这个年龄他大概更喜欢有组织的游戏。他不再漫无目的地跑、从一项活动换到另一项，而可能一次玩三轮车或在沙坑里玩很久；也可能喜欢捉人、接球，或和其他孩子一起玩球。",
    ("sports-goals-and-applications-preschoolers", 13):
        "适合孩子的基础地面活动有：走、跑、游泳，入门舞蹈和体操中的翻滚，基础足球、基础武术和滑冰。另外，走路、跑步和游泳还能培养一生安全所需的基本技能，为以后的运动打下扎实基础。不过提醒一句：这些活动虽然可以很早开始，并不代表就该在很小的时候拼命练。",
}


def load():
    docs = {}
    index = {}
    for p in sorted(SRC.glob("**/*.raw.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        docs[d["slug"]] = (p, d)
        for it in d["items"]:
            index[(d["slug"], it["n"])] = it
    return docs, index


def loc(it):
    return it.get("en_source") or it["en"]


def main():
    dry = "--dry-run" in sys.argv
    docs, index = load()
    issues = []

    for key, src_ns in MERGES.items():
        slug, tn = key
        if (slug, tn) not in index:
            issues.append(f"missing target {slug}/{tn}")
            continue
        target = index[(slug, tn)]
        group = [target]
        for n in src_ns:
            k = (slug, n)
            if k not in index:
                issues.append(f"missing source {slug}/{n}")
                continue
            group.append(index[k])
        # 合并 span：从第一条 en 起点到最后一条 en 终点
        body = docs[slug][1]["body_en"]
        starts = [body.find(loc(it)) for it in group]
        if any(s < 0 for s in starts):
            issues.append(f"en locator not in body for {slug}/{tn}: {starts}")
            continue
        first = min(starts)
        last = max(body.find(loc(it)) + len(loc(it)) for it in group)
        span = body[first:last]
        for it in group:
            if loc(it) not in span:
                issues.append(f"span misses {slug}/{it['n']}")
        if dry:
            print(f"SPAN {slug}/{tn}<-{src_ns} len={len(span)}")
            print('  ', span[:160].replace('\n', ' '))

    for key, spec in PATCHES.items():
        slug, n = key
        if key not in index:
            issues.append(f"missing patch item {slug}/{n}")
            continue
        body = docs[slug][1]["body_en"]
        before = spec["en_before"]
        if before not in body:
            issues.append(f"patch antecedent not in body {slug}/{n}")
            continue
        if dry:
            print(f"PATCH {slug}/{n} antecedent found, len={len(before)}")

    for key in DROPS:
        if key not in index:
            issues.append(f"missing drop item {key}")

    print("issues:", len(issues))
    for x in issues[:80]:
        print("  ", x)
    if dry or issues:
        return

    changed = set()
    for key, src_ns in MERGES.items():
        slug, tn = key
        target = index[key]
        done = all(index[(slug, n)].get("merged_into") == f"{slug}/{tn}" for n in src_ns)
        if target.get("merged_from") and done:
            continue
        if target.get("merged_from") or done:
            raise SystemExit(f"partial merge state at {slug}/{tn}")
        group = [target] + [index[(slug, n)] for n in src_ns]
        body = docs[slug][1]["body_en"]
        starts = [body.find(loc(it)) for it in group]
        first = min(starts)
        last = max(body.find(loc(it)) + len(loc(it)) for it in group)
        target["en"] = body[first:last]
        target["en_source"] = ""
        target["en_patch"] = "post-processing 合并相邻语义单元，en 为正文连续子串"
        target["zh"] = ZH_OVERRIDES.get(key, "".join(it["zh"] for it in group))
        target["zh_pre_merge"] = [it["zh"] for it in group]
        target["merged_from"] = [f"{slug}/{it['n']}" for it in group[1:]]
        if any(it.get("value") == "核心" for it in group):
            target["value"] = "核心"
        for it in group[1:]:
            it["merged_into"] = f"{slug}/{tn}"
            it["merged_reason"] = "单独读不懂，已合并进同篇相邻条目"
        changed.add(slug)

    for key, spec in PATCHES.items():
        slug, n = key
        it = index[key]
        if it.get("en_patch") == spec["reason"]:
            continue
        body = docs[slug][1]["body_en"]
        before = spec["en_before"]
        s = body.find(before)
        e = body.find(loc(it), s) + len(loc(it))
        it["en"] = body[s:e]
        it["en_source"] = ""
        it["en_patch"] = spec["reason"]
        it["zh"] = spec["zh"]
        changed.add(slug)

    for (slug, n), reason in DROPS.items():
        it = index[(slug, n)]
        if it.get("drop_reason"):
            continue
        it["drop_reason"] = reason
        changed.add(slug)

    for slug in sorted(changed):
        p, d = docs[slug]
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("written", p.relative_to(ROOT))
    print(f"OK {len(MERGES)} merges / {len(DROPS)} drops / {len(PATCHES)} patches / {len(changed)} files")


if __name__ == "__main__":
    main()
