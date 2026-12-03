# -*- coding: utf-8 -*-
"""MVP 交互烟测：验证渲染、切换、拼音、释义、筛选。朗读/高亮依赖语音引擎，仅检查事件绑定。"""
import os
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "file:///" + (os.path.join(ROOT, "index.html").replace("\\", "/")) + "?noaudio=1"


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1400, "height": 900})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(URL)
        page.wait_for_timeout(400)

        def check(name, cond, extra=""):
            print(("PASS " if cond else "FAIL ") + name + (" " + extra if extra else ""))
            return cond

        ok = True
        ok &= check("侧栏副标题已移除", page.locator(".brand p").count() == 0)
        ok &= check("底部提示精简", page.locator(".hint").last.inner_text().strip() ==
                    "多音字按2026年现行教材规范注音。",
                    page.locator(".hint").last.inner_text())
        ok &= check("标题渲染", page.locator("#title").inner_text() == "江南")
        ok &= check("篇目数量", page.locator(".poem-item").count() == 123,
                    str(page.locator(".poem-item").count()))
        ok &= check("汉字拆分", page.locator(".ch").count() > 10,
                    str(page.locator(".ch").count()))

        # 注释：每篇每词只标首字的第一次出现（江南应为 5 处）
        marked = page.locator(".ch.has-note").count()
        ok &= check("江南注释去重", marked == 5, str(marked))
        seg = page.locator(".ch.note-seg").count()
        ok &= check("词语整词下划线", seg == 7, str(seg))
        cls3 = page.locator('.ch[data-line="0"][data-char="3"]').get_attribute("class") or ""
        cls4 = page.locator('.ch[data-line="0"][data-char="4"]').get_attribute("class") or ""
        cls6 = page.locator('.ch[data-line="0"][data-char="6"]').get_attribute("class") or ""
        ok &= check("词语首字标注", "has-note" in cls3)
        ok &= check("词内字不标注", "has-note" not in cls4)
        ok &= check("重复字不标注", "has-note" not in cls6)
        cls7 = page.locator('.ch[data-line="1"][data-char="7"]').get_attribute("class") or ""
        ok &= check("重复戏不标注", "has-note" not in cls7)

        page.locator('.ch[data-line="0"][data-char="3"]').click()
        ok &= check("首字显示整词注释", "采莲" in page.locator("#notepop").inner_text(),
                    page.locator("#notepop").inner_text())
        page.locator("#notepop .close").click()
        page.locator('.ch[data-line="0"][data-char="4"]').click()
        ok &= check("莲字不再显示采莲注释", not page.locator("#notepop").is_visible())

        # 同名《绝句》两篇的注释互不串用
        page.locator('.poem-item[data-id="g3下_41"]').click()
        page.wait_for_timeout(150)
        page.locator('.ch[data-line="0"][data-char="0"]').click()
        ok &= check("同名篇目注释独立", "迟日" in page.locator("#notepop").inner_text(),
                    page.locator("#notepop").inner_text())
        page.locator("#notepop .close").click()

        # 切换篇目
        page.locator('.poem-item[data-id="g1下_7"]').click()
        page.wait_for_timeout(200)
        ok &= check("切换篇目", page.locator("#title").inner_text() == "静夜思",
                    page.locator("#title").inner_text())

        # 拼音开关
        page.locator("#pinyin").click()
        ok &= check("拼音显示", page.locator(".py").count() > 0 and
                    page.locator(".py").first.is_visible(),
                    str(page.locator(".py").count()))
        head_py = page.locator("#titlePy span").all_text_contents()
        ok &= check("标题拼音", head_py == ["jìng", "yè", "sī"], str(head_py))
        author_py = page.locator("#authorPy").inner_text()
        ok &= check("朝代作者拼音", author_py == "táng dài lǐ bái", author_py)

        ok &= check("拼音按钮文案", page.locator("#pinyin").inner_text() == "拼音")
        ok &= check("读解说按钮紧跟拼音", page.locator("#pinyin + #readVern").count() == 1 and
                    page.locator("#readVern").inner_text() == "读解说")
        ok &= check("读解说默认关", "on" not in (page.locator("#readVern").get_attribute("class") or ""))
        page.locator("#readVern").click()
        ok &= check("读解说可开启", "on" in (page.locator("#readVern").get_attribute("class") or ""))
        page.locator("#readVern").click()
        ok &= check("词语开关已移除", page.locator("#notes").count() == 0 and
                    page.locator(".wi").count() == 0)

        # 只改间距不改字号：标题 30px / 正文 28px / 解说 15px 均保持原值
        title_fs = page.locator("#title").evaluate("e => getComputedStyle(e).fontSize")
        ok &= check("标题字号30px", title_fs == "30px", title_fs)
        title_lh = page.locator("#title").evaluate("e => getComputedStyle(e).lineHeight")
        ok &= check("标题行高1.5", title_lh == "45px", title_lh)
        ch_fs = page.locator(".ch").first.evaluate("e => getComputedStyle(e).fontSize")
        ok &= check("正文字号28px", ch_fs == "28px", ch_fs)
        ul_color = page.locator(".ch").first.evaluate(
            "e => getComputedStyle(e, '::after').borderBottomColor")
        ok &= check("下划线浅色", ul_color == "rgb(215, 206, 194)", ul_color)
        py_fs = page.locator(".py").first.evaluate("e => getComputedStyle(e).fontSize")
        ok &= check("拼音字号12px", py_fs == "12px", py_fs)
        py_top = page.locator(".py").first.evaluate("e => getComputedStyle(e).top")
        ok &= check("拼音 top -0.24em", py_top == "-2.88px", py_top)
        py_line_h = page.locator(".line").first.evaluate("e => getComputedStyle(e).lineHeight")
        ok &= check("拼音模式行高2", py_line_h == "30px", py_line_h)
        py_gap = page.locator(".ch:has(.py)").first.evaluate("""e => {
            var py = e.querySelector('.py');
            var range = document.createRange();
            range.selectNodeContents(e.childNodes[0]);
            var tr = range.getBoundingClientRect(), pr = py.getBoundingClientRect();
            var canvas = document.createElement('canvas'), ctx = canvas.getContext('2d');
            var cs = getComputedStyle(e), ps = getComputedStyle(py);
            ctx.font = cs.font;
            var m1 = ctx.measureText(e.childNodes[0].textContent);
            var base1 = tr.top + (m1.fontBoundingBoxAscent || parseFloat(cs.fontSize));
            var glyphTop = base1 - (m1.actualBoundingBoxAscent || m1.fontBoundingBoxAscent);
            ctx.font = ps.font;
            var m2 = ctx.measureText(py.textContent);
            var base2 = pr.top + (m2.fontBoundingBoxAscent || parseFloat(ps.fontSize));
            var pyBottom = base2 + (m2.actualBoundingBoxDescent || 0);
            return glyphTop - pyBottom;
        }""")
        ok &= check("短诗词拼音间距约5px", 4 <= py_gap <= 6, "gap=" + str(round(py_gap, 1)))
        bad_pairs = page.evaluate("""() => {
            var bad = [];
            document.querySelectorAll('#text .line').forEach(function (row) {
                var prev = null;
                row.querySelectorAll('.ch').forEach(function (ch) {
                    var py = ch.querySelector('.py');
                    if (!py) { prev = null; return; }
                    if (prev) {
                        var a = prev.getBoundingClientRect();
                        var b = py.getBoundingClientRect();
                        if (b.left < a.right - 0.5) bad.push([prev.textContent, py.textContent]);
                    }
                    prev = py;
                });
            });
            return bad;
        }""")
        ok &= check("短诗词相邻拼音不重叠", not bad_pairs, str(bad_pairs[:3]))
        page.locator("#pinyin").click()  # 关拼音，量基础值
        ul_bottom = page.locator(".ch").first.evaluate(
            "e => getComputedStyle(e, '::after').bottom")
        ok &= check("下划线基础 0.08em", ul_bottom == "2.24px", ul_bottom)
        page.locator("#pinyin").click()  # 开拼音，量补偿后的值
        ul_bottom_py = page.locator(".ch").first.evaluate(
            "e => getComputedStyle(e, '::after').bottom")
        ok &= check("拼音模式下划线补偿", ul_bottom_py == "9.24px", ul_bottom_py)

        # 注释和解说栏：默认收起，可展开，注释每词一行，解说有内容，字号 15px
        ok &= check("注释和解说标题", page.locator("#explainToggle").inner_text().strip().startswith("注释和解说"))
        ok &= check("栏默认收起", "open" not in (page.locator("#explainPanel").get_attribute("class") or ""))
        page.locator("#explainToggle").click()
        ok &= check("栏可展开", "open" in (page.locator("#explainPanel").get_attribute("class") or ""))
        ok &= check("解说小节标题", page.locator("#explainVernSection .explain-heading").inner_text() == "解说")
        ok &= check("解说有内容", len(page.locator("#explainVernacular").inner_text()) > 20,
                    page.locator("#explainVernacular").inner_text()[:40])
        ni_display = page.locator("#explainNotes .ni").first.evaluate("e => getComputedStyle(e).display")
        ok &= check("注释每词一行", ni_display == "block", ni_display)
        body_fs = page.locator("#explainBody").evaluate("e => getComputedStyle(e).fontSize")
        ok &= check("注释解说字号15px", body_fs == "15px", body_fs)
        copyright_align = page.locator(".copyright-note").evaluate("e => getComputedStyle(e).textAlign")
        ok &= check("版权声明居中", copyright_align == "center", copyright_align)
        polyphone_align = page.locator("#polyphoneHint").evaluate("e => getComputedStyle(e).textAlign")
        ok &= check("多音字提示居中", polyphone_align == "center", polyphone_align)

        # 切换篇目后保持展开状态
        page.locator('.poem-item[data-id="g1上_2"]').click()
        page.wait_for_timeout(150)
        ok &= check("展开状态跨篇保留", "open" in (page.locator("#explainPanel").get_attribute("class") or ""))
        page.locator('.poem-item[data-id="g1下_7"]').click()
        page.wait_for_timeout(150)

        # 点字释义
        page.locator('.ch[data-line="0"][data-char="0"]').click()
        ok &= check("点字释义", page.locator("#notepop").is_visible(),
                    page.locator("#notepop").inner_text())

        # 搜索过滤
        page.locator("#search").fill("静夜")
        page.wait_for_timeout(150)
        ok &= check("搜索过滤", page.locator(".poem-item").count() == 1,
                    str(page.locator(".poem-item").count()))
        page.locator("#search").fill("")

        # 年级筛选
        page.locator('.stage-btn[data-stage="六年级下"]').click()
        page.wait_for_timeout(150)
        cnt = page.locator(".poem-item").count()
        ok &= check("年级筛选", cnt > 0 and cnt < 123, str(cnt))

        ok &= check("循环/语速标签已移除", page.locator(".toolbar label").count() == 0)

        # 循环模式下拉（4 种，默认不循环）
        opts = page.locator("#loopMode option").all_text_contents()
        ok &= check("循环模式四种", len(opts) == 4 and opts[0] == "不循环", str(opts))
        ok &= check("列表循环文案", opts[2] == "列表循环" and
                    opts[3] == "每篇读3遍（列表循环）", str(opts))
        ok &= check("默认不循环", page.locator("#loopMode").input_value() == "off")
        page.locator("#loopMode").select_option("book3")
        ok &= check("循环模式可切换", page.locator("#loopMode").input_value() == "book3")

        # 语速三档：0.6 / 0.8 / 1.0，默认 0.8
        rates = page.locator("#rate option").evaluate_all("els => els.map(e => e.value)")
        ok &= check("语速数值", rates == ["0.6", "0.8", "1"], str(rates))
        rate_texts = page.locator("#rate option").all_text_contents()
        ok &= check("语速档位文案", rate_texts == ["慢速", "中速", "快速"], str(rate_texts))
        ok &= check("默认语速 0.8", page.locator("#rate").input_value() == "0.8")

        # 播放/停止已合并为单一按钮；从头链接存在
        ok &= check("仅一个播放按钮", page.locator("#play").count() == 1 and
                    page.locator("#stop").count() == 0)
        ok &= check("从头链接存在", page.locator("#restart").count() == 1)

        # 高亮 DOM 结构（不触发朗读）
        ok &= check("高亮单元存在", page.locator(".ch[data-char]").count() > 0)

        # 六个板块：小学/初中/高中 各「必背古诗文」「经典课文」
        tabs = page.locator(".corpus-btn").all_inner_texts()
        ok &= check("六板块入口", tabs == [
            "小学·必背古诗文", "小学·经典课文", "初中·必背古诗文",
            "初中·经典课文", "高中·必背古诗文", "高中·经典课文"], str(tabs))
        page.locator('.corpus-btn[data-corpus="junior"]').click()
        page.wait_for_timeout(150)
        ok &= check("初中必背 126", page.locator(".poem-item").count() == 126,
                    str(page.locator(".poem-item").count()))
        ok &= check("初中首篇", page.locator("#title").inner_text() == "观沧海")
        page.locator('.corpus-btn[data-corpus="prose"]').click()
        page.wait_for_timeout(150)
        ok &= check("小学课文 11 篇", page.locator(".poem-item").count() == 11,
                    str(page.locator(".poem-item").count()))
        ok &= check("经典课文分组按钮", page.locator("#stages").is_visible() and
                    page.locator(".stage-btn").all_inner_texts() ==
                    ["全部", "1-3年级", "4-6年级"],
                    str(page.locator(".stage-btn").all_inner_texts()))
        for key, label in [("juniorProse", "初中经典课文"), ("senior", "高中必背"),
                           ("seniorProse", "高中经典课文")]:
            page.locator(f'.corpus-btn[data-corpus="{key}"]').click()
            page.wait_for_timeout(150)
            ok &= check(label + " 非空", page.locator(".poem-item").count() > 0,
                        str(page.locator(".poem-item").count()))
        page.locator('.corpus-btn[data-corpus="primary"]').click()
        page.wait_for_timeout(150)
        ok &= check("切回小学 123 篇", page.locator(".poem-item").count() == 123,
                    str(page.locator(".poem-item").count()))
        ok &= check("必背古诗文恢复册次按钮", page.locator("#stages").is_visible(),
                    str(page.locator(".stage-btn").count()))

        ok &= check("无 JS 异常", len(errors) == 0, "; ".join(errors[:3]))
        browser.close()
        print("RESULT:", "ALL PASS" if ok else "SOME FAILED")


if __name__ == "__main__":
    main()
