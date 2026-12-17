"""Baby 段筛选决策。

按 WORKFLOW.md 第五节两条规则，对每篇文章打标签：
  keep = 全文条目保留（核心发展事实 / 家长高频决策）
  core = 只收核心条目（高频护理操作，精简到决策点）
  link = 只留话题+原文链接，不记条目（专业医疗 / 低频）

输出 screening/baby-screen.json。不改动 raw/aap/baby/ 下的任何文件。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / 'raw' / 'aap' / 'baby'
OUT = ROOT / 'screening' / 'baby-screen.json'

# ---- keep：全文保留 ----
KEEP = {
 # 发展核心（development/growth/behavior 全模块）
 'development/cognitive-4-7m','development/cognitive-8-12m','development/crawling-styles',
 'development/early-literacy','development/emotional-0-3m','development/emotional-4-7m',
 'development/emotional-8-12m','development/hands-talking','development/hearing-sounds',
 'development/how-infants-learn','development/language-4-7m','development/language-8-12m',
 'development/milestones-1m','development/milestones-3m','development/milestones-7m',
 'development/movement-0-3m','development/movement-4-7m','development/movement-8-12m',
 'development/smarter-baby','development/vision',
 'growth/appearance-0-1m','growth/appearance-1-3m','growth/appearance-8-12m','growth/babys-head',
 'behavior/active-baby','behavior/bonding','behavior/massage','behavior/temperament','behavior/transitional-objects',
 # 健康高频 + 政策
 'health/habits-0-2y','health/jaundice','health/poop-colors','health/pooping-numbers','health/rsv',
 'policy/first-1000-days',
 # 新生儿：发展相关
 'newborn/consciousness','newborn/newborn-behavior','newborn/reflexes',
 # 哭闹/安抚核心
 'crying-colic/calming-a-fussy-baby','crying-colic/pacifiers-and-thumb-sucking',
 'crying-colic/responding-to-your-babys-cries','crying-colic/self-soothing-helping-your-baby-learn-this-life-skill',
 # 出牙里程碑 + 家长可操作
 'teething-tooth-care/babys-first-tooth-facts-parents-should-know','teething-tooth-care/teething-4-to-7-months',
 'teething-tooth-care/how-to-help-teething-symptoms-without-medications',
 'teething-tooth-care/how-to-prevent-tooth-decay-in-your-baby',
 # 安全睡眠（必知）
 'sleep/a-parents-guide-to-safe-sleep','sleep/back-to-sleep-tummy-to-play',
 'sleep/inclined-sleepers-and-other-baby-registry-items-to-avoid','sleep/phases-of-sleep',
 'sleep/preventing-sids','sleep/sleep-position-why-back-is-best','sleep/sleeping-through-the-night',
 'sleep/suitable-sleeping-sites','sleep/the-importance-of-tummy-time',
 # 哺乳核心操作
 'breastfeeding/ensuring-proper-latch-on','breastfeeding/how-often-to-breastfeed',
 'breastfeeding/how-to-tell-if-baby-is-getting-enough-milk','breastfeeding/positioning-your-baby-for-breastfeeding',
 'breastfeeding/the-first-feeding','breastfeeding/colostrum-your-babys-first-meal',
 'breastfeeding/storing-and-preparing-expressed-breast-milk',
 'breastfeeding/warning-signs-of-breastfeeding-problems',
 'breastfeeding/breastfeeding-mealtime-milestones',
 # 警示信号 / 高频疾病判断
 'feeding-nutrition/signs-of-feeding-difficulties','diapers-clothing/diaper-rash',
 'diapers-clothing/diarrhea-in-babies','diapers-clothing/infant-constipation',
 'diapers-clothing/swaddling-is-it-safe',
 # 进食能力 / 辅食
 'feeding-nutrition/baby-led-weaning-is-it-safe','feeding-nutrition/how-often-and-how-much-should-your-baby-eat',
 'feeding-nutrition/is-your-baby-hungry-or-full-responsive-feeding-explained',
 'feeding-nutrition/starting-solid-foods','feeding-nutrition/the-first-month-feeding-and-nutrition',
 'feeding-nutrition/tips-for-introducing-solid-foods',
 # 安全操作（必知）
 'bathing-skin-care/baby-sunburn-prevention',
 # 配方奶安全冲调 / 喂养量
 'formula-feeding/amount-and-schedule-of-formula-feedings',
 'formula-feeding/how-to-safely-prepare-formula-with-water',
 # 早产儿：家长需要的概念（矫正月龄 + 里程碑）
 'preemie/preemie-milestones','preemie/corrected-age-for-preemies',
}

# ---- core：只收核心条目 ----
CORE = {
 # 新生儿外观/第一次排便（高频"正不正常"，精简）
 'newborn/common-conditions','newborn/first-bowel','newborn/newborn-looks',
 # 哭闹/肠绞痛（安抚方法精简）
 'crying-colic/colic',
 # 出牙（低频话题给警示，高频精简）
 'teething-tooth-care/amber-teething-necklaces','teething-tooth-care/drooling-and-your-baby',
 'teething-tooth-care/teething-pain',
 # 睡眠：方法类精简
 'sleep/getting-your-baby-to-sleep','sleep/good-night-sleep-tight',
 'sleep/putting-back-sleeping-concerns-to-rest','sleep/reversing-day-night-reversal',
 'sleep/safe-sleep-tips-for-sleep-deprived-parents','sleep/waking-up-is-sometimes-hard-to-do',
 # 哺乳：高频操作精简
 'breastfeeding/alcohol-breast-milk','breastfeeding/birth-control-and-breastfeeding',
 'breastfeeding/breastfeeding-after-cesarean-delivery',
 'breastfeeding/breastfeeding-benefits-your-babys-immune-system','breastfeeding/breastmilk-and-your-diet',
 'breastfeeding/when-your-baby-gets-teeth',
 'breastfeeding/clogged-milk-ducts','breastfeeding/discomfort-when-breastfeeding','breastfeeding/engorgement',
 'breastfeeding/establishing-a-breastfeeding-routine','breastfeeding/expressing-breastmilk-on-the-job',
 'breastfeeding/hand-expressing-milk','breastfeeding/how-to-clean-your-breast-pump',
 'breastfeeding/infant-allergies-and-food-sensitivities','breastfeeding/introducing-the-bottle',
 'breastfeeding/low-breast-milk-supply','breastfeeding/mastitis','breastfeeding/medications-and-breastfeeding',
 'breastfeeding/postpartum-depression-breastfeeding','breastfeeding/settling-in-the-first-few-weeks-of-breastfeeding',
 'breastfeeding/stick-with-breastfeeding-its-worth-it','breastfeeding/weaning-your-baby',
 'breastfeeding/when-not-to-wean','breastfeeding/continuing-breastfeeding-beyond-the-first-year',
 'breastfeeding/why-breastfeed','breastfeeding/working-together-breastfeeding-and-solid-foods',
 # 尿布/护理操作精简
 'diapers-clothing/a-word-on-wipes','diapers-clothing/breaking-up-gas','diapers-clothing/buying-diapers',
 'diapers-clothing/changing-diapers','diapers-clothing/diapers-disposable-or-cloth','diapers-clothing/dressing-your-newborn',
 # 家庭角色（精简）
 'family/fathers','family/fourth-trimester',
 # 进食操作/高频担忧精简
 'feeding-nutrition/baby-bottles-and-bisphenol-a-bpa','feeding-nutrition/baby-burping-hiccups-and-spit-up',
 'feeding-nutrition/bottle-feeding-how-its-done','feeding-nutrition/cereal-in-a-bottle-solid-food-shortcuts-to-avoid',
 'feeding-nutrition/discontinuing-the-bottle','feeding-nutrition/metals-in-baby-food',
 'feeding-nutrition/reduce-arsenic','feeding-nutrition/why-babies-spit-up',
 'feeding-nutrition/vitamin-iron-supplements','feeding-nutrition/fluoride-supplements',
 # 配方奶选择/操作精简
 'formula-feeding/choosing-an-infant-formula','formula-feeding/forms-of-baby-formula',
 'formula-feeding/how-to-sterilize-and-warm-baby-bottles-safely',
 'formula-feeding/is-homemade-baby-formula-safe','formula-feeding/why-formula-instead-of-cows-milk',
 # 洗澡/皮肤高频操作精简
 'bathing-skin-care/bathing-your-newborn','bathing-skin-care/cradle-cap','bathing-skin-care/heat-rash',
 'bathing-skin-care/nail-care-fingers-and-toes','bathing-skin-care/umbilical-cord-care',
 'bathing-skin-care/your-newborns-skin-birthmarks-and-rashes',
 # 早产儿：家长可参与/观察的少数
 'preemie/about-skin-to-skin-care','preemie/baby-wearing','preemie/preemie-sleep-patterns',
 'preemie/watching-for-complications',
}

# ---- link：只留话题 + 原文链接 ----
# preemie 除 keep/core 外全部（专业医疗）
# 其余为低频 / 专业 / 倡导类

def main():
    files = sorted(BASE.rglob('*.raw.json'))
    decisions = {}
    unknown = []
    for f in files:
        rel = f.relative_to(BASE)
        slug = str(rel).replace('\\', '/').replace('.raw.json', '')
        if slug in KEEP:
            dec, reason = 'keep', '核心发展事实或家长高频决策，全文保留'
        elif slug in CORE:
            dec, reason = 'core', '高频护理操作，只收核心条目'
        else:
            dec, reason = 'link', '专业医疗或低频话题，只留话题+原文链接'
        d = json.loads(f.read_text(encoding='utf-8'))
        decisions[slug] = {
            'decision': dec,
            'reason': reason,
            'title_en': d['title_en'],
            'url': d['url'],
            'module': d.get('module', slug.split('/')[0]),
            'original_items': len(d.get('items', [])),
        }
    # 校验：KEEP/CORE 必须都在文件中
    slugs = set(decisions)
    ghost = (KEEP | CORE) - slugs
    if ghost:
        raise SystemExit('ERROR slug not found in raw: ' + repr(sorted(ghost)))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        '_note': 'Baby 段筛选决策。keep/core/link 见 WORKFLOW.md 第五节。原始 items 在 raw/aap/baby/ 保留不删。',
        'rules': '规则1 专业医疗只留话题+链接；规则2 低频内容只收核心（决策点筛选法）',
        'articles': decisions,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    import collections
    cnt = collections.Counter(v['decision'] for v in decisions.values())
    items = collections.Counter()
    for v in decisions.values():
        items[v['decision']] += v['original_items']
    print('articles', len(decisions), dict(cnt))
    print('original items by decision', dict(items))
    # 估算筛选后体量：keep 全量 + core 按每篇 5 条 + link 0
    est = items['keep'] + sum(1 for v in decisions.values() if v['decision'] == 'core') * 5
    print('estimated after screen: keep', items['keep'], '+ core~5each',
          sum(1 for v in decisions.values() if v['decision'] == 'core') * 5, '=', est)

if __name__ == '__main__':
    main()
