#!/usr/bin/env python3
"""School 话题级合并（第三轮 post-processing，人工判定）。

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
SRC = ROOT / "raw/en/school"

# slug -> [(target_n, [source_n, ...]), ...]
# 每组为一个话题；组内所有条目（含 target）合并为一条，段落按正文顺序排列。
TOPICS = {
    # ---------------- development ----------------
    "helping-your-child-develop-a-healthy-sense-of-self-esteem": [
        (2, [3]),            # 安全感+归属感
        (6, [7]),            # 信任+责任
        (14, [15]),          # 家庭自尊
    ],
    "how-to-understand-your-childs-temperament": [
        (1, [2, 3]),         # 气质定义：天生为主、后天微调
        (4, [5]),            # 了解气质的好处
        (6, [7, 8]),         # 三个气质维度定义
        (9, [10]),           # 活动量高的表现与应对
        (15, [16]),          # 标签是简写、行为部分是天生的
    ],
    "shyness-in-children": [
        (5, [6, 7]),         # 想交朋友却受排斥的原因
        (8, [9, 10, 11]),    # 被拒绝/被忽视/真的喜欢独处
        (12, [13]),          # 缺乏社交技巧、家长示范
    ],
    "signs-of-low-self-esteem": [
        (2, [3, 4, 5, 6, 7, 8]),   # 自尊低的各类表现
        (9, [10, 11]),       # 多陪伴、共同活动
        (12, [13]),          # 尊重倾听、家庭共餐
        (22, [23, 24]),      # 持续支持、接纳
    ],
    # ---------------- fitness ----------------
    "hand-eye-coordination-in-school-age-children": [
        (1, [2, 3]),             # 视觉成熟与判断球
        (4, [5, 6]),             # 别急着练、耐心等待
    ],
    "sports-goals-and-applications-gradeschoolers": [
        (1, [2, 3]),             # 别重输赢、重个人进步
        (4, [5, 6]),             # 推荐运动、接触多种、T球调整
        (7, [8, 9]),             # 受伤风险随年龄体重
    ],
    "sports-performance-and-ability-in-school-age-children": [
        (1, [2]),                # 注意力短、教学拆短
        (3, [4, 6]),             # 复杂技能需成熟
        (7, [8, 9]),             # 练习的作用与限度
    ],
    # ---------------- nutrition ----------------
    "making-healthy-food-choices": [
        (2, [3]),                # 纤维
        (4, [5, 6]),             # 蛋白质来源（含红肉适量）
        (8, [9, 10, 11]),        # 脂肪
        (12, [13]),              # 糖
        (14, [16, 17]),          # 盐（n14已含n15）
    ],
    "monitoring-what-your-child-eats": [
        (1, [2, 3, 4]),          # 家长管吃什么、孩子管多少
        (7, [8, 9, 10]),         # 热量需求
    ],
    # ---------------- puberty ----------------
    "concerns-boys-have-about-puberty": [
        (2, [3]),                # 遗精
        (4, [5, 6]),             # 自发勃起
        (7, [8]),                # 乳房肿胀
        (10, [11]),              # 隐私
        (12, [13]),              # 身体形象、别取笑
    ],
    "concerns-girls-have-about-puberty": [
        (1, [3]),                # 乳房一侧先发育
        (4, [5, 6]),             # 准备第一次月经
    ],
    "masturbation": [
        (1, [2, 3, 4, 5]),       # 定义与年龄变化
        (6, [7, 8]),             # 正常化、教育机会、过度
        (9, [10, 11]),           # 私密、不贴标签
    ],
    "physical-development-boys-what-to-expect": [
        (1, [2, 3]),             # 时间表与最初标志
        (4, [5, 6, 7]),          # 体毛体型与生长突增
        (8, [9]),                # 阴茎大小担忧
        (11, [12, 13]),          # 小突起
        (14, [15, 16]),          # 遗精/自慰/勃起的开导
        (18, [19, 20, 21]),      # 乳房发育
    ],
    "physical-development-girls-what-to-expect": [
        (1, [2, 3, 4]),          # 开始年龄与乳房不对称
        (6, [7, 8, 9, 10, 11]),  # 剃毛
        (14, [15, 16, 17, 18, 19, 20, 21]),  # 第一次月经
        (22, [23]),              # 生长突增
        (25, [26]),              # 早/晚就医时机
        (27, [28, 29]),          # 体重增加
        (30, [31, 32, 33, 34, 35, 36]),  # 谈月经与青春期
    ],
    "physical-development-of-school-age-children": [
        (1, [2, 3, 4, 5, 8, 9, 10]),  # 生长模式
        (6, [7]),                # 遗传与就医
        (11, [12, 13, 14, 15, 16]),   # 营养
        (17, [18]),              # 运动
        (20, [21, 22, 23]),      # 女孩青春期
        (24, [25, 26, 27]),      # 男孩青春期
        (28, [29]),              # 解释与宽慰
    ],
    "physical-development-whats-normal-whats-not": [
        (1, [2, 9, 10]),         # 正常范围差异
        (3, [4, 5, 6, 7, 8]),    # 生长速度
        (11, [12]),              # 激素与第二性征
    ],
    "talking-to-your-child-about-sex": [
        (2, [3]),                # 早点谈、经常谈
        (6, [7]),                # 准确信息、破除迷思
        (9, [10, 11]),           # 赋予力量、积极期待、值得等待
        (12, [13, 14]),          # 利用媒体、不评判、角色扮演
        (17, [18, 19, 20, 21, 22, 23]),  # 多听少问、不审问
        (24, [25]),              # 青春期用来练习
        (26, [27, 28, 29]),      # 安全底线、暗号、求助
        (30, [31]),              # 替代人选与工具箱
    ],
    # ---------------- school ----------------
    "10-tips-to-help-your-child-fall-in-love-with-reading": [
        (2, [3, 13]),            # 家长示范、坚持共读
        (5, [8, 10, 11, 12]),    # 让书随手可得
        (6, [7]),                # 尊重兴趣、读什么都行
    ],
    "7-myths-facts-bilingual-children-learning-language": [
        (1, [2, 14, 15]),        # 多语好处、不会搞混或拖后腿
        (3, [4]),                # 里程碑与语言数量无关
        (5, [6, 9]),             # 词汇量相当、语言问题不由多语引起
        (7, [8, 16, 17, 18]),    # 多接触、用熟悉语言、长期练习
        (10, [11]),              # 多语常见、3 岁能区分
        (12, [13]),              # 有语言障碍也能学多语
    ],
    "back-to-school-back-to-the-doctor": [
        (1, [2, 3, 4, 5]),       # 年度/暑期体检查什么
        (6, [7, 8]),             # 疫苗要求与作用
        (9, [10]),               # 运动体检
        (11, [12]),              # 表格与学校健康团队沟通
    ],
    "back-to-school-tips": [
        (1, [2, 3, 4, 5]),       # 熟悉新环境、缓解紧张
        (6, [48]),               # 入学疫苗
        (7, [8, 9, 10, 11, 12]), # 调整作息、保证睡眠
        (13, [14, 17]),          # 校车安全
        (15, [16, 46]),          # 过马路
        (18, [19, 20]),          # 乘车与驾车安全
        (21, [22, 23]),          # 骑车/步行上学准备
        (24, [26]),              # 早餐
        (27, [28, 29]),          # 书包
        (30, [31, 32]),          # 霸凌是什么
        (33, [34, 38]),          # 被霸凌/旁观时求助
        (35, [36, 37]),          # 孩子霸凌别人时
        (39, [40, 41]),          # 放学后看护
        (42, [43, 44, 45]),      # 作业习惯与环境
    ],
    "checklist-for-the-first-day-of-school": [
        (4, [5]),                # 体检与疫苗
        (8, [9, 10]),            # 第一天安全安排
    ],
    "children-and-books-in-a-digital-world": [
        (1, [2, 3]),             # 阅读好处与亲子联结
        (4, [5]),                # 多感官体验
        (6, [7, 8, 9]),          # 纸书少分心、学更多
        (12, [13]),              # 互动效果与亲子投入
        (15, [16, 17]),          # 形式不重要，共读最重要
    ],
    "choosing-a-school": [
        (1, [2, 3, 4, 6, 7, 21]),  # 了解差异、按孩子选环境
        (5, [18, 19]),           # 压力氛围与教学风格匹配
        (8, [9, 11]),            # 特殊服务、尊重和平等
        (10, [15]),              # 多元友谊与互助
        (12, [13, 14]),          # 校长与师生比
        (16, [17]),              # 竞争不过度、安全第一
    ],
    "dealing-with-problems-at-school": [
        (1, [2]),                # 尽早会面、发展不均衡
        (3, [4, 5, 6, 7]),       # 会面怎么谈与跟进
        (8, [9]),                # 寻求外部意见
    ],
    "help-your-child-enjoy-reading-aloud-tips-for-parents": [
        (1, [2, 3]),             # 每天坚持朗读
        (4, [5, 6, 9, 10]),      # 快乐为主、跟着兴趣选书
        (7, [8]),                # 让孩子参与
    ],
    "how-to-reinforce-your-childs-learning": [
        (1, [2, 3, 14]),         # 阅读示范、聊天、借书证
        (6, [7, 8]),             # 鼓励自由写画
        (9, [10]),               # 高质量陪伴
        (11, [12]),              # 别迷信教育类屏幕
        (15, [16]),              # 饮食运动影响学习状态
    ],
    "prevent-the-summer-slide-fun-ways-to-keep-kids-reading-and-learning-over-school-break": [
        (1, [2, 3, 4]),          # 暑期滑坡与损失
        (5, [6]),                # 借书证与家里放书处
        (7, [8, 9]),             # 旅行结合阅读
        (10, [11]),              # 朗读与有声书
        (12, [13, 14]),          # 快乐阅读优先、纸质书更好
    ],
    "problems-with-peers": [
        (1, [2, 4, 7]),          # 被排斥很常见及原因
        (3, [5, 6, 11]),         # 家长支持与何时找老师
        (8, [9, 10]),            # 网络霸凌与设备限制
    ],
    "repeating-a-grade": [
        (1, [2, 3, 6, 7]),       # 留级的坏处
        (4, [5, 10, 11, 12]),    # AAP 立场、评估与替代方案
        (8, [9]),                # 出勤重要
    ],
    "school-bus-basics": [
        (2, [3, 4]),             # 乘车安全规则
        (5, [6]),                # 车上被欺负怎么办
    ],
    "school-discipline": [
        (1, [11]),               # 校规与纪律目的
        (2, [3, 4]),             # 尊重个体差异、不体罚
        (5, [6, 7, 8]),          # 家长如何参与处理
    ],
    "ten-tips-for-your-childs-success-in-school": [
        (1, [2, 3]),             # 影响学业的家庭因素
        (4, [5]),                # 睡眠早餐运动屏时间
        (6, [7, 8]),             # 规律作息与物品归位
        (10, [11, 12]),          # 每天共读、别变成压力
        (13, [14, 15, 16]),      # 榜样、沟通与期待
    ],
    "the-parent-teacher-conference": [
        (1, [2, 3, 4]),          # 家长会目的与合作关系
        (5, [6, 7, 9, 10]),      # 会前准备与现场安排
        (8, [11]),               # 会前安抚与会后沟通
    ],
    "when-to-keep-your-child-home-from-school": [
        (1, [2]),                # 如何判断
        (3, [4, 5]),             # 留家标准
        (6, [7, 8]),             # 联系与当地规定
    ],
    "why-school-recess-matters-for-kids-of-all-ages-aap-policy-explained": [
        (1, [17]),               # 课间不是奢侈品
        (4, [11, 12]),           # 大脑恢复、促进学习
        (6, [7, 16]),            # 社交与情绪能力
        (8, [18]),               # 减压
        (9, [10]),               # 身体活动
        (13, [14]),              # 自由玩耍与 AAP 政策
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
