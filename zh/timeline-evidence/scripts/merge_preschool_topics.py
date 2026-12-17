#!/usr/bin/env python3
"""Preschool 话题级合并（第三轮 post-processing，人工判定）。

与 merge_preschool_items.py 的区别：
- 上一轮合并「单独读不懂的相邻残句」；本轮合并「讲同一话题/观点但散落在正文多处的条目」。
- 同话题段落在正文里可能不相邻，因此不再要求单一连续英文子串：
  target 新增 en_parts / zh_parts，按正文顺序逐段对齐，每段 en 都是 body_en 的精确子串。
  页面展示时中英文各自逐段换行；不把原文里不相邻的句子拼成一段。

规则：
- 只处理人工列出的 TOPICS；脚本不判断语义、不切句、不翻译。
- zh_parts 直接复用各成员条目的现有 zh（第二轮译文），不改写、不发明。
- target 为组内最早条目；sources 标记 topic_merged_into，原文条目不删除。
- zh_round1 / zh_pre_topic 保留；幂等。
用法：python scripts/merge_preschool_topics.py [--dry-run]
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "raw/en/preschool"

# slug -> [(target_n, [source_n, ...]), ...]
# 每组为一个话题；组内所有条目（含 target）合并为一条，段落按正文顺序排列。
TOPICS = {
    # ---------------- development ----------------
    "cognitive-development-in-preschool-children": [
        (1, [5, 6, 8, 37]),        # 孩子爱问为什么 / 怎么答 / 大问题
        (10, [15, 16]),            # 推理与时间概念的发展
        (22, [24, 36]),            # 基础概念：知道即可，别急着教
        (28, [31, 35]),            # 丰富学习机会：动物园/博物馆/兴趣/书
    ],
    "developmental-milestones-3-to-4-year-olds": [
        (10, [12]),                # 节奏不同，里程碑只是大致参考
    ],
    "emotional-development-in-preschoolers": [
        (1, [6, 13]),              # 幻想帮孩子体会情绪 / 可加入但别主导
        (10, [12]),                # 别贬低恐惧、别开威胁玩笑
        (21, [27, 30, 31]),        # 给选择但把稳方向、给安全感
        (32, [34, 36]),            # 四岁：区分现实、暴力想象游戏正常
        (47, [54]),                # 性话题：简短准确、讲清社交界限
    ],
    "growing-independence-tips-for-parents-of-young-children": [
        (2, [22, 23, 24]),         # 多聊多听，问感受
        (3, [14]),                 # 规律作息
        (11, [13]),                # 设界限与合理后果
        (29, [31, 32, 33, 36]),    # 分配责任、鼓励自理、夸努力
        (37, [38, 39, 40, 41]),    # 安全规则：疑问先问、不许有秘密、私密部位、走散
        (43, [48]),                # 交朋友 / 帮孩子理解同伴
    ],
    "hand-and-finger-skills-of-your-preschooler": [
        (1, [3]),                  # 小肌肉控制发展
        (5, [6]),                  # 手指分开控制、描画
        (9, [14]),                 # 空间感、先想后做
        (16, [17]),                # 练手部能力的活动与工具
        (19, [21, 22]),            # 四五岁：自理与画画更专注
        (26, [28, 29]),            # 活动清单 / 别强推方向
    ],
    "is-your-child-ready-for-school": [
        (1, [2, 3]),               # 入学准备不只是学业
        (4, [5, 6, 7]),            # 判断时机：看发展、问医生和老师、信直觉
        (8, [9, 10]),              # 三项技能领域
        (11, [13, 19]),            # 测试与标签的局限
        (15, [22, 23, 24, 25]),    # 家长角色
        (16, [17, 18]),            # 屏幕不能替代真实互动
    ],
    "is-your-child-ready-to-read": [
        (5, [9]),                  # 准备好阅读的标志 / 别逼
        (10, [11]),                # 早认字无长期优势
        (14, [16, 17, 18]),        # 保护热情、按节奏、别训练
        (19, [20, 22]),            # 读喜欢的书、参与进来
    ],
    "movement-milestones-in-preschoolers": [
        (1, [2, 7]),               # 三岁动作发展
        (9, [13, 14, 16]),         # 好动是学习与表达
        (17, [19, 20, 22, 23]),    # 看护：家里可放松，危险场所必须护着
        (25, [26]),                # 四五岁协调性
        (29, [30, 31, 32, 33]),    # 过马路、水边安全
    ],
    "nightmares-and-night-terrors": [
        (4, [5, 7]),               # 噩梦是什么
        (9, [15]),                 # 噩梦时怎么办
        (17, [20, 21, 22]),        # 夜惊是什么
        (25, [28, 29]),            # 夜惊怎么办
        (30, [33]),                # 梦游梦话
    ],
    "preventing-preschool-expulsions-aap-policy-explained": [
        (1, [6, 10, 44]),          # 背景与政策立场
        (11, [30]),                # 孩子不是故意的
        (14, [17, 23]),            # 开除的规模、偏见与长期后果
        (31, [34, 37]),            # 心理/发育/逆境是根因
        (39, [53]),                # 学校应支持而非惩罚
        (46, [47, 49, 50, 51]),    # 具体做法
    ],
    "safety-for-your-child-5-years": [
        (1, [4]),                  # 意外伤害是最大威胁
        (10, [12, 14]),            # 骑车安全
        (18, [20]),                # 街道安全
        (28, [30]),                # 消防安全
        (35, [36, 37]),            # 乘车安全
        (40, [42]),                # 枪支安全
    ],
    "sexual-behaviors-young-children": [
        (5, [9, 12, 14, 17]),      # 常见正常探索
        (13, [18, 21]),            # 引导与注意力转移
        (22, [24]),                # 何时需要专业帮助
        (26, [34, 36]),            # 身体自主权
        (38, [40, 42, 44, 47, 49]),# OK/不OK 触碰规则
        (50, [52, 53]),            # 媒体性内容
        (55, [57, 59]),            # 谈话时机与应对
    ],
    "social-development-in-preschoolers": [
        (2, [5, 9]),               # 交朋友
        (11, [13, 17]),            # 分享轮流
        (18, [19, 20, 23]),        # 用说话解决
        (24, [28, 30]),            # 平静处理冲突、制止打人
        (33, [34, 35, 36]),        # 换位思考与道歉
    ],
    "talking-to-your-young-child-about-sex": [
        (3, [5]),                  # 准备好回答
        (10, [12, 14, 18, 21, 24]),# 怎么答：不笑、镇定、简短、诚实、确认
        (29, [37, 45]),            # 身体界限与尊重
        (53, [61, 63]),            # 价值观：自愿、性别、避孕
        (70, [73, 77]),            # 可教时刻
    ],
    "your-preschoolers-physical-appearance-and-growth": [
        (1, [3, 5]),               # 体格变化与生长速度
        (6, [7, 8]),               # 别比较、记生长曲线
    ],

    # ---------------- nutrition ----------------
    "a-vitamin-a-day": [
        (10, [13, 14, 16]),        # 大多数孩子不需补充剂
        (19, [21]),                # 钙的来源与强化食品
    ],
    "eating-out-without-reservations": [
        (6, [10, 11]),             # 外出就餐是练社交技能
        (20, [21, 26, 32, 36]),    # 提前准备、带小物件、等位
        (23, [63, 69, 70, 84]),    # 新食物与健康选择、别光盘
        (45, [48, 50, 58]),        # 桌面安全：蜡烛、刀、饮料
        (59, [60, 61]),            # 规则与后果
    ],
    "feeding-and-nutrition-your-4-to-5-year-old": [
        (2, [3, 4, 5, 6]),         # 家长提供、孩子决定；健康食物
        (7, [12, 13, 14, 16, 17]), # 不逼光盘、固定时间、关电视
        (20, [21, 23, 24, 26]),    # 限制加工食品与含糖饮料
        (28, [29, 30]),            # 果汁限量
        (32, [33, 34]),            # 份量
        (38, [39]),                # 广告与媒体宵禁
        (41, [42, 47]),            # 餐桌礼仪
    ],
    "motor-activity-and-self-play": [
        (4, [5, 6, 7]),            # 便宜玩具、你是最好的玩具
        (30, [31]),                # 西蒙说
        (53, [54, 55]),            # 顺着自然方式、别有压力
    ],
    "reducing-dietary-fat-for-preschoolers": [
        (1, [3, 4]),               # 不必低脂、看整体
        (7, [17]),                 # 健康脂肪
        (11, [13]),                # 避开反式脂肪
        (14, [15]),                # 均衡配餐
        (21, [23, 24]),            # 下午点心
        (25, [26]),                # 家长榜样
    ],
    "sample-one-day-menu-for-a-preschooler": [
        (1, [3]),                  # 一日菜单原则
    ],
    "keeping-preschoolers-active": [
        (1, [2]),                 # 全家养成好动习惯 + 4/5 岁习惯影响未来
        (10, [12, 13]),           # 每天 3 小时 / 在家多动 / 有机会就动 / 练协调
        (14, [17, 18]),           # 器械玩具 + 家长示范 + 家庭活动动起来
        (21, [22]),               # 户外 + 亲近自然的好处
        (24, [25, 28, 29]),       # 屏幕时间散在 4 处
    ],
    "sports-goals-and-applications-preschoolers": [
        (1, [2, 3, 6]),           # 自由玩耍为主 / 组织活动要短 / 换位置 / 目标是开心
        (4, [5]),                 # 不记分 + 竞争无益
        (8, [9, 12, 20, 21]),     # 能力未到 / 无长期优势 / 技能需成熟 / 奥运明星 / 不施压可早开始
        (22, [25, 27, 32, 34, 35, 36, 37]),  # 过早专项化的 8 条风险
    ],
}


def load():
    docs, index = {}, {}
    for p in sorted(SRC.glob("**/*.raw.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        docs[d["slug"]] = (p, d)
        for it in d["items"]:
            index[(d["slug"], it["n"])] = it
    return docs, index


def loc(it):
    # 与既有校验口径一致：去掉软连字符与零宽字符
    return (it.get("en_source") or it["en"]).replace("\u00ad", "").replace("\u200b", "")


def main():
    dry = "--dry-run" in sys.argv
    docs, index = load()
    issues = []

    for slug, groups in TOPICS.items():
        if slug not in docs:
            issues.append(f"missing article {slug}")
            continue
        body = docs[slug][1]["body_en"].replace("\u00ad", "").replace("\u200b", "")
        used = set()
        for tn, src_ns in groups:
            key = (slug, tn)
            if key not in index:
                issues.append(f"missing target {slug}/{tn}")
                continue
            target = index[key]
            members = [target]
            for n in src_ns:
                k = (slug, n)
                if k not in index:
                    issues.append(f"missing source {slug}/{n}")
                    continue
                it = index[k]
                if it.get("dup_of") or it.get("merged_into") or it.get("drop_reason"):
                    issues.append(f"source excluded {slug}/{n}")
                if n in used:
                    issues.append(f"source reused {slug}/{n}")
                used.add(n)
                members.append(it)
            done = bool(target.get("topic_from")) and all(
                index[(slug, n)].get("topic_merged_into") == f"{slug}/{tn}" for n in src_ns
            )
            if done:
                if dry:
                    print(f"DONE {slug}/{tn} <- {src_ns}")
                continue
            if target.get("topic_from"):
                issues.append(f"partial merge at {slug}/{tn}")
            for it in members[1:]:
                if it.get("topic_merged_into"):
                    issues.append(f"source already merged {slug}/{it['n']}")
            for it in members:
                if loc(it) not in body:
                    issues.append(f"locator not in body {slug}/{it['n']}")
                if not it.get("zh", "").strip():
                    issues.append(f"empty zh {slug}/{it['n']}")
            if dry:
                print(f"TOPIC {slug}/{tn} <- {src_ns} parts={len(members)}")

    print("issues:", len(issues))
    for x in issues[:80]:
        print("  ", x)
    if dry or issues:
        return

    changed = set()
    for slug, groups in TOPICS.items():
        body = docs[slug][1]["body_en"].replace("\u00ad", "").replace("\u200b", "")
        for tn, src_ns in groups:
            key = (slug, tn)
            target = index[key]
            if target.get("topic_from"):
                continue
            members = [index[key]] + [index[(slug, n)] for n in src_ns]
            ordered = sorted(members, key=lambda it: body.find(loc(it)))
            parts_en = [loc(it) for it in ordered]
            parts_zh = [it["zh"] for it in ordered]
            target["en_parts"] = parts_en
            target["zh_parts"] = parts_zh
            target["zh"] = "\n\n".join(parts_zh)
            target["en"] = parts_en[0]
            target["en_source"] = ""
            target["zh_pre_topic"] = [it["zh"] for it in members]
            target["topic_from"] = [f"{slug}/{it['n']}" for it in members]
            target["topic_note"] = "话题级合并：中英按正文顺序逐段换行，不拼接原文不相邻句子"
            if any(it.get("value") == "核心" for it in members):
                target["value"] = "核心"
            for it in members[1:]:
                it["topic_merged_into"] = f"{slug}/{tn}"
            changed.add(slug)

    for slug in sorted(changed):
        p, d = docs[slug]
        p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("written", p.relative_to(ROOT))
    n_groups = sum(len(gs) for gs in TOPICS.values())
    n_items = sum(1 + len(srcs) for gs in TOPICS.values() for _, srcs in gs)
    print(f"OK {n_groups} topic groups / {n_items} items / {len(changed)} files")


if __name__ == "__main__":
    main()
