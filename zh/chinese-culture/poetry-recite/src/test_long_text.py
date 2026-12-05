# -*- coding: utf-8 -*-
"""长文本模式烟测：超过 200 字自动段落排版 + 16px + 按句高亮，短诗词不受影响。"""
import os
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "file:///" + (os.path.join(ROOT, "index.html").replace("\\", "/")) + "?noaudio=1"


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 1000})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(URL)
        page.wait_for_timeout(300)

        def check(name, cond, extra=""):
            print(("PASS " if cond else "FAIL ") + name + (" " + extra if extra else ""))
            return cond

        ok = True
        # 默认小学短文本：没有 long-text 类
        ok &= check("默认短文本", not page.locator("#text").evaluate(
            "e => e.classList.contains('long-text')"))

        page.locator('[data-corpus="prose"]').click()
        page.wait_for_timeout(150)
        page.locator('.poem-item', has_text="落花生").first.click()
        page.wait_for_timeout(150)
        ok &= check("课文标题", page.locator("#title").inner_text() == "落花生")
        ok &= check("长文本模式开启", page.locator("#text").evaluate(
            "e => e.classList.contains('long-text')"))
        ok &= check("段落数", page.locator("#text .para").count() == 15,
                    str(page.locator("#text .para").count()))
        ok &= check("进度按段", page.locator("#progress").inner_text() == "1 / 15 段",
                    page.locator("#progress").inner_text())
        body = page.locator("#text").inner_text()
        ok &= check("正文用统编版课文", "我们家的后园有半亩空地" in body
                    and "花生的味道很美" in body and "争着回答" in body)
        ok &= check("无旧版原文字样", not any(s in body for s in ("隙地", "爹爹", "底食品", "夜阑")))

        fs = page.locator(".ch").first.evaluate("e => getComputedStyle(e).fontSize")
        lh = page.locator(".para").first.evaluate("e => getComputedStyle(e).lineHeight")
        ok &= check("正文字号16px", fs == "16px", fs)
        ok &= check("段落行高1.8", lh == "28.8px", lh)
        cw = page.locator(".ch").first.evaluate("e => e.getBoundingClientRect().width")
        ok &= check("字盒未被 text-indent 撑开", cw < 30, str(round(cw, 1)))

        py_count = page.locator(".py").count()
        ok &= check("只标关键点拼音", py_count == 34, str(py_count))
        page.locator("#pinyin").click()
        page.wait_for_timeout(100)
        ok &= check("拼音可显示", page.locator(".py").first.is_visible())
        lh_py = page.locator(".para").first.evaluate("e => getComputedStyle(e).lineHeight")
        ok &= check("开拼音行高2.4", lh_py == "38.4px", lh_py)
        py_fs = page.locator(".py").first.evaluate("e => getComputedStyle(e).fontSize")
        ok &= check("长文拼音12px", py_fs == "12px", py_fs)
        gap = page.locator(".ch:has(.py)").first.evaluate("""e => {
            var py = e.querySelector('.py');
            var range = document.createRange();
            range.selectNodeContents(e.childNodes[0]);
            var tr = range.getBoundingClientRect();
            var pr = py.getBoundingClientRect();
            var canvas = document.createElement('canvas');
            var ctx = canvas.getContext('2d');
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
        ok &= check("拼音间距约5px", 4 <= gap <= 6, "gap=" + str(round(gap, 1)))
        bad_pairs = page.evaluate("""() => {
            var bad = [];
            document.querySelectorAll('#text .para').forEach(function (row) {
                var prev = null;
                row.querySelectorAll('.ch').forEach(function (ch) {
                    var py = ch.querySelector('.py');
                    if (!py) { prev = null; return; }
                    var a = prev ? prev.getBoundingClientRect() : null;
                    var b = py.getBoundingClientRect();
                    if (a && b.top - a.top > 4) { prev = null; a = null; }
                    if (prev && b.left < a.right - 0.5) bad.push([prev.textContent, py.textContent]);
                    prev = py;
                });
            });
            return bad;
        }""")
        ok &= check("相邻拼音不重叠", not bad_pairs, str(bad_pairs[:3]))

        disp = page.locator("#explainPanel").evaluate("e => getComputedStyle(e).display")
        vbtn = page.locator("#readVern").evaluate("e => getComputedStyle(e).display")
        ok &= check("有注释时面板显示", disp != "none", disp)
        ok &= check("落花生注释 11 条", page.locator("#explainNotes .ni").count() == 11,
                    str(page.locator("#explainNotes .ni").count()))
        ok &= check("有总结时读解说按钮显示", vbtn != "none", vbtn)

        # 点击第二段直接进入朗读，验证按句整块高亮（无音频回退路径）
        page.locator(".para").nth(1).click()
        page.wait_for_timeout(400)
        r = page.locator("#hlrect").evaluate("""e => ({
            w: parseFloat(e.style.width) || 0,
            on: e.classList.contains('on')
        })""")
        ok &= check("按句整块高亮", r["on"] and r["w"] > cw * 10,
                    "w=" + str(round(r["w"], 1)) + " char=" + str(round(cw, 1)))

        # 初中长古文按字数自动进入长文模式，无需 textMode 标记
        page.locator('[data-corpus="junior"]').click()
        page.wait_for_timeout(150)
        page.locator("#search").fill("木兰诗")
        page.locator(".poem-item").first.click()
        page.wait_for_timeout(150)
        ok &= check("木兰诗标题", page.locator("#title").inner_text() == "木兰诗")
        ok &= check("木兰诗自动长文", page.locator("#text").evaluate(
            "e => e.classList.contains('long-text')"))
        fs_mulan = page.locator(".ch").first.evaluate("e => getComputedStyle(e).fontSize")
        ok &= check("木兰诗字号16px", fs_mulan == "16px", fs_mulan)
        mulan_py = page.locator(".py").count()
        ok &= check("木兰诗只标重点拼音", mulan_py == 66, str(mulan_py))
        mulan_bad = page.evaluate("""() => {
            var bad = [];
            document.querySelectorAll('#text .para').forEach(function (row) {
                var prev = null;
                row.querySelectorAll('.ch').forEach(function (ch) {
                    var py = ch.querySelector('.py');
                    if (!py) { prev = null; return; }
                    var a = prev ? prev.getBoundingClientRect() : null;
                    var b = py.getBoundingClientRect();
                    if (a && b.top - a.top > 4) { prev = null; a = null; }
                    if (prev && b.left < a.right - 0.5) bad.push([prev.textContent, py.textContent]);
                    prev = py;
                });
            });
            return bad;
        }""")
        ok &= check("木兰诗相邻拼音不重叠", not mulan_bad, str(mulan_bad[:3]))

        # 窄屏强制长文折行：视觉行首字的拼音应该正常居中，不去躲上一行的拼音
        page.set_viewport_size({"width": 420, "height": 1000})
        page.wait_for_timeout(180)
        wrap = page.evaluate("""() => {
            var bad = [], heads = 0;
            document.querySelectorAll('#text .para').forEach(function (row) {
                var mins = {};
                var chars = Array.prototype.slice.call(row.querySelectorAll('.ch'));
                chars.forEach(function (ch) {
                    var r = ch.getBoundingClientRect(), top = Math.round(r.top);
                    if (mins[top] === undefined || r.left < mins[top]) mins[top] = r.left;
                });
                chars.forEach(function (ch) {
                    var py = ch.querySelector('.py');
                    if (!py) return;
                    var r = ch.getBoundingClientRect();
                    if (r.left - mins[Math.round(r.top)] <= 1) {
                        heads += 1;
                        if (py.style.left) bad.push(py.textContent);
                    }
                });
            });
            return {bad: bad, heads: heads};
        }""")
        ok &= check("窄屏存在行首拼音", wrap["heads"] > 0, str(wrap["heads"]))
        ok &= check("视觉行首拼音不右移", not wrap["bad"], str(wrap["bad"][:5]))
        page.set_viewport_size({"width": 1280, "height": 1000})
        page.wait_for_timeout(150)

        # 短诗词保持普通模式
        page.locator("#search").fill("观沧海")
        page.locator(".poem-item").first.click()
        page.wait_for_timeout(150)
        ok &= check("短诗词不用长文", not page.locator("#text").evaluate(
            "e => e.classList.contains('long-text')"))

        # 切回小学短文本：字号/面板恢复，避免长文本样式泄漏
        page.locator('[data-corpus="primary"]').click()
        page.wait_for_timeout(150)
        ok &= check("短文本类移除", not page.locator("#text").evaluate(
            "e => e.classList.contains('long-text')"))
        fs2 = page.locator(".ch").first.evaluate("e => getComputedStyle(e).fontSize")
        ok &= check("短文本字号恢复28px", fs2 == "28px", fs2)
        ok &= check("解说面板恢复", page.locator("#explainPanel").evaluate(
            "e => getComputedStyle(e).display") != "none")
        ok &= check("读解说按钮恢复", page.locator("#readVern").evaluate(
            "e => getComputedStyle(e).display") != "none")

        ok &= check("无 JS 异常", not errors, str(errors[:3]))
        browser.close()
    print("RESULT: " + ("ALL PASS" if ok else "FAIL"))


if __name__ == "__main__":
    main()
