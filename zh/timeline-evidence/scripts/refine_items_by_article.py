#!/usr/bin/env python3
"""第四轮：以原始文章为单位逐篇人工语义复核（脚本只落盘+校验）。

输入清单全部人工判定：
- REFINE[stage][slug] = [(target_n, [source_n, ...]), ...]
  把相关条目/单独读不懂的条目并入 target。可并入已经做过话题合并的条目。
- DROPS[stage][slug] = {n: reason}
  删除无实质信息的条目；原文不删，只加 drop_reason。

写入规则：
- target 更新 en_parts / zh_parts，按正文顺序逐段对齐；zh 由 zh_parts 拼接。
- source 标记 round4_merged_into，原文条目保留。
- 幂等：已完成组跳过；部分完成报错。

用法：python scripts/refine_items_by_article.py [--dry-run]
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = ROOT / "raw/en"

# stage -> slug -> [(target_n, [source_n, ...]), ...]
REFINE = {
    "preschool": {
        "a-vitamin-a-day": [
            (10, [19]),              # 维生素补充剂 + 钙/强化食品
        ],
        "developmental-milestones-3-to-4-year-olds": [
            (10, [13]),              # 节奏不同 + 迟缓信号
        ],
        "growing-independence-tips-for-parents-of-young-children": [
            (4, [37]),               # 独立也要教安全 + 具体安全规则
        ],
        "how-to-share-books-with-your-preschooler": [
            (10, [11, 12, 13, 14, 15]),  # 共读时可以做的
        ],
        "is-your-child-ready-for-school": [
            (4, [8, 26]),            # 判断准备情况 + 发展领域 + 有疑问找医生
        ],
        "keeping-preschoolers-active": [
            (1, [10, 14]),           # 每天活动量 + 玩具器材与榜样
        ],
        "motor-activity-and-self-play": [
            (30, [39, 43, 48]),      # 可以在家玩的游戏
        ],
        "reducing-dietary-fat-for-preschoolers": [
            (7, [9]),                # 多脂鱼 + 反复接触新食物
        ],
        "sexual-behaviors-young-children": [
            (22, [62]),              # 何时需要专业人士 + 找儿科医生
        ],
    },
    "school": {
        "helping-your-child-develop-a-healthy-sense-of-self-esteem": [
            (1, [13]),               # 自尊定义 + 在日常生活中示范
        ],
        "how-to-understand-your-childs-temperament": [
            (4, [15, 18, 19]),       # 标签只是简写 + 可教时刻与示范
        ],
        "sports-performance-and-ability-in-school-age-children": [
            (3, [5]),                # 复杂技能 + 少见的例外
        ],
        "monitoring-what-your-child-eats": [
            (1, [5, 6]),             # 家长管什么 + 称重/不必数热量
        ],
        "common-sexual-concerns": [
            (1, [2, 3, 4]),          # 性教育误解与风险
        ],
        "physical-development-boys-what-to-expect": [
            (8, [10]),               # 阴茎大小担忧 + 包皮环切解释
        ],
        "talking-to-your-child-about-sex": [
            (2, [16]),               # 别回避 + 性教育不等于没有价值观
            (4, [5]),                # 不只说不许 + 给孩子可做的事
        ],
    },
}

# stage -> slug -> {n: drop_reason}
DROPS = {
    "preschool": {
        "developmental-milestones-3-to-4-year-olds": {
            11: "纯引导句「下面这些里程碑」，无实质信息",
        },
    },
    "school": {},
}

# stage -> slug -> {n: {"en_source": 原文精确子串, "zh": 人工补写的完整中文}}
# 用于「单独看缺主语/缺先行词」的条目：把正文里紧邻的先行句补进来。
PATCHES = {
    "preschool": {
        "emotional-development-in-preschoolers": {
            47: {
                "en_source": "At about the age of four and five, your preschooler also may begin to show an avid interest in basic sexuality, both his own and that of the opposite sex. He may ask where babies come from and about the organs involved in reproduction and elimination. He may want to know how boys’ and girls’ bodies are different. When confronted with these kinds of questions, answer in simple but correct terminology. A four-year-old, for example, doesn’t need to know the details about intercourse, but he should feel free to ask questions, knowing he’ll receive direct and accurate answers",
                "zh": "四五岁孩子可能开始对基本的两性知识产生强烈兴趣，包括自己的和异性的身体。他可能问宝宝从哪来、生殖和排泄器官是怎么回事，也可能想知道男孩和女孩的身体有什么不同。面对这类问题，用简单但准确的词回答。比如四岁孩子不必知道性行为的细节，但应该能放心提问，并且知道自己会得到直接、准确的答案。",
            },
        },
    },
    "school": {
        "how-to-understand-your-childs-temperament": {
            11: {
                "en_source": "Initial withdrawal Shows caution in risky situations. Slow to accept change. May reject people, food and new situations. Can be very shy and have separation anxiety. Introduce new things gradually. Talk about change beforehand. Let the child go at their own pace.",
                "zh": "一开始退缩：在风险情境中谨慎，接受变化慢，可能拒绝新的人、食物和情境，也可能非常害羞、有分离焦虑。做法：循序渐进地引入新事物，事先说清变化，让孩子按自己的节奏来。",
            },
            12: {
                "en_source": "Slow adaptability Less likely to be affected by negative influences. Difficulty with changes and transitions. Takes a long time to adapt and adjust. Set consistent, predictable daily routines. Prepare child for change in advance. Try multiple brief exposures.",
                "zh": "适应慢：不太容易受负面影响，但难以应对变化和过渡，适应调整需要很久。做法：建立稳定、可预期的日常作息，提前帮孩子为变化做准备，多次、短时间地接触。",
            },
            13: {
                "en_source": "Inattention & distractibility Can be soothed easily. Tends not to listen. Has more difficulty concentrating and studying. Gets off track easily. Give short, simple instructions. Address child by name, use eye contact. Repeat, clarify and review. Redirect without anger or shame. Give breaks, reminders and praise for completing tasks.",
                "zh": "注意力不集中、易分心：容易被安抚，常不听人说话，更难专心学习，容易跑题。做法：指令简短清楚，叫名字、看着他的眼睛，重复、说明和回顾；引导时不要发火或让他难堪；安排休息、给提醒，完成后表扬。",
            },
            14: {
                "en_source": "Low sensitivity threshold Highly aware of changes in surroundings and the feelings of others. May overreact to normal stimuli (light, noise, smells, textures, pain, emotional events). Reduce stimulation levels. Anticipate problems and prepare child. Respect their preferences when possible.",
                "zh": "敏感阈值低：对周围环境变化和他人感受非常敏锐，可能对普通的光线、声音、气味、触感、疼痛或情绪事件反应过度。做法：减少刺激，提前预判问题并让孩子准备，尽量尊重他们的偏好。",
            },
        },
        "back-to-school-tips": {
            6: {
                "en_source": "Make sure your child is up to date on recommended immunizations. Close contact makes it easy for contagious diseases to spread quickly. That’s why most schools require routine childhood immunizations before starting school. When everyone in a school is vaccinated, it’s harder for diseases to spread. That means fewer missed school days and more fun and learning.",
                "zh": "确保孩子按推荐完成免疫接种。密切接触让传染病很容易快速传播，所以多数学校要求入学前完成常规儿童期免疫接种。学校里人人都接种了疫苗，疾病就更难传播，孩子也能少缺课、多学习和玩耍。",
            },
        },
        "dealing-with-problems-at-school": {
            1: {
                "en_source": "At some point during your child's school years, their teacher may ask you to come to school to discuss a specific concern or issue. If this happens, schedule the meeting as soon as possible, since most problems are best dealt with early.",
                "zh": "孩子上学期间，老师可能会请你到校讨论某个具体问题。遇到这种情况，尽快安排会面——多数问题越早处理越好。",
            },
        },
        "prevent-the-summer-slide-fun-ways-to-keep-kids-reading-and-learning-over-school-break": {
            7: {
                "en_source": "Pair books with travel. If your family is heading to another part of the country or world this summer, look for books that feature your destination. Kid-friendly travel guides and scavenger hunts can add fun to your trip.",
                "zh": "把书和旅行结合起来。如果全家今年夏天要去国内或国外别的地方，就找以目的地为主题的书。适合孩子的旅行指南和寻宝游戏，能给旅程增添乐趣。",
            },
        },
        "school-discipline": {
            1: {
                "en_source": "Most schools have a policy about discipline, and in many cases it is available in writing, often published in the school handbook. Although both students and parents tend to think of discipline as a form of punishment, it actually means to teach in a correct way and has a highly desirable purpose: providing an orderly, safe environment to promote learning.",
                "zh": "多数学校都有纪律政策，很多情况下是书面形式，常刊载在学校手册里。学生和家长常把纪律当成惩罚，但它其实意味着用正确的方式教导，目的很可取：提供有序、安全的环境来促进学习。",
            },
        },
    },
}


def load():
    docs, index = {}, {}
    for stage in REFINE:
        for p in sorted((SRC_ROOT / stage).glob("**/*.raw.json")):
            d = json.loads(p.read_text(encoding="utf-8"))
            docs[(stage, d["slug"])] = (p, d)
            for it in d["items"]:
                index[(stage, d["slug"], it["n"])] = it
    return docs, index


def norm(s):
    return re.sub(r"\s+", " ", str(s).replace("\u00ad", "").replace("\u200b", "")).strip()


def parts_of(it):
    en = it.get("en_parts") or [(it.get("en_source") or it["en"])]
    zh = it.get("zh_parts") or [it["zh"]]
    return en, zh


def main():
    dry = "--dry-run" in sys.argv
    docs, index = load()
    issues = []

    for stage, articles in REFINE.items():
        for slug, groups in articles.items():
            if (stage, slug) not in docs:
                issues.append(f"missing article {stage}/{slug}")
                continue
            body = norm(docs[(stage, slug)][1]["body_en"])
            used = set()
            for tn, src_ns in groups:
                key = (stage, slug, tn)
                if key not in index:
                    issues.append(f"missing target {stage}/{slug}/{tn}")
                    continue
                target = index[key]
                members = [target]
                for n in src_ns:
                    k = (stage, slug, n)
                    if k not in index:
                        issues.append(f"missing source {stage}/{slug}/{n}")
                        continue
                    it = index[k]
                    if n == tn:
                        issues.append(f"self source {stage}/{slug}/{n}")
                    if n in used:
                        issues.append(f"source reused {stage}/{slug}/{n}")
                    used.add(n)
                    merged_here = it.get("round4_merged_into") == f"{stage}/{slug}/{tn}"
                    if (it.get("round4_merged_into") and not merged_here) or it.get("drop_reason"):
                        issues.append(f"source excluded {stage}/{slug}/{n}")
                    members.append(it)
                done = bool(target.get("refine_from")) and all(
                    index[(stage, slug, n)].get("round4_merged_into") == f"{stage}/{slug}/{tn}"
                    for n in src_ns
                )
                if done:
                    if dry:
                        print(f"DONE {stage}/{slug}/{tn} <- {src_ns}")
                    continue
                if target.get("refine_from"):
                    issues.append(f"partial refine at {stage}/{slug}/{tn}")
                for it in members:
                    en, zh = parts_of(it)
                    if len(en) != len(zh):
                        issues.append(f"parts mismatch {stage}/{slug}/{it['n']}")
                    for s in en:
                        if norm(s) not in body:
                            issues.append(f"en not in body {stage}/{slug}/{it['n']}")
                    for s in zh:
                        if not str(s).strip():
                            issues.append(f"empty zh part {stage}/{slug}/{it['n']}")

    for stage, articles in DROPS.items():
        for slug, nums in articles.items():
            for n, reason in nums.items():
                key = (stage, slug, n)
                if key not in index:
                    issues.append(f"missing drop {stage}/{slug}/{n}")
                    continue
                it = index[key]
                if it.get("round4_merged_into"):
                    issues.append(f"drop already merged {stage}/{slug}/{n}")
                if not reason.strip():
                    issues.append(f"empty drop reason {stage}/{slug}/{n}")

    for stage, articles in PATCHES.items():
        for slug, nums in articles.items():
            if (stage, slug) not in docs:
                issues.append(f"missing patch article {stage}/{slug}")
                continue
            body = norm(docs[(stage, slug)][1]["body_en"])
            for n, patch in nums.items():
                key = (stage, slug, n)
                if key not in index:
                    issues.append(f"missing patch {stage}/{slug}/{n}")
                    continue
                if index[key].get("patch_note"):
                    continue
                if norm(patch["en_source"]) not in body:
                    issues.append(f"patch en not in body {stage}/{slug}/{n}")
                if not patch["zh"].strip():
                    issues.append(f"patch empty zh {stage}/{slug}/{n}")

    print("issues:", len(issues))
    for x in issues[:80]:
        print("  ", x)
    if dry or issues:
        return

    changed = set()
    n_patches = 0
    for stage, articles in PATCHES.items():
        for slug, nums in articles.items():
            for n, patch in nums.items():
                it = index[(stage, slug, n)]
                if it.get("patch_note"):
                    continue
                it["zh_pre_patch"] = it["zh"]
                it["en"] = patch["en_source"]
                it["en_source"] = patch["en_source"]
                it["en_parts"] = [patch["en_source"]]
                it["zh"] = patch["zh"]
                it["zh_parts"] = [patch["zh"]]
                it["patch_note"] = "逐篇语义复核：补全正文先行句，中文人工补写"
                changed.add((stage, slug))
                n_patches += 1

    n_groups = n_sources = 0
    for stage, articles in REFINE.items():
        for slug, groups in articles.items():
            body = norm(docs[(stage, slug)][1]["body_en"])
            for tn, src_ns in groups:
                target = index[(stage, slug, tn)]
                if target.get("refine_from"):
                    continue
                members = [target] + [index[(stage, slug, n)] for n in src_ns]
                pairs = []
                for it in members:
                    en, zh = parts_of(it)
                    pairs.extend(zip(en, zh))
                pairs.sort(key=lambda p: body.find(norm(p[0])))
                seen = set()
                for en, _ in pairs:
                    k = norm(en)
                    if k in seen:
                        issues.append(f"duplicate part {stage}/{slug}/{tn}: {k[:60]}")
                    seen.add(k)
                if issues:
                    print("issues:", len(issues))
                    for x in issues[:80]:
                        print("  ", x)
                    return
                target["en_parts"] = [p[0] for p in pairs]
                target["zh_parts"] = [p[1] for p in pairs]
                target["zh"] = "\n\n".join(p[1] for p in pairs)
                target["en"] = pairs[0][0]
                target["en_source"] = ""
                target["zh_pre_refine"] = [it["zh"] for it in members]
                target["refine_from"] = [f"{stage}/{slug}/{it['n']}" for it in members]
                target["refine_note"] = "逐篇语义复核：合并相关条目，保留每段原文可核"
                if any(it.get("value") == "核心" for it in members):
                    target["value"] = "核心"
                for it in members[1:]:
                    it["round4_merged_into"] = f"{stage}/{slug}/{tn}"
                changed.add((stage, slug))
                n_groups += 1
                n_sources += len(src_ns)

    for stage, articles in DROPS.items():
        for slug, nums in articles.items():
            for n, reason in nums.items():
                it = index[(stage, slug, n)]
                if it.get("drop_reason"):
                    continue
                it["drop_reason"] = f"逐篇语义复核：{reason}"
                changed.add((stage, slug))

    for stage, slug in sorted(changed):
        p, d = docs[(stage, slug)]
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("written", p.relative_to(ROOT))
    print(f"OK {n_patches} patches / {n_groups} groups / {n_sources} sources / {len(changed)} files")


if __name__ == "__main__":
    main()
