# -*- coding: utf-8 -*-
"""MVP 交互烟测：验证渲染、切换、拼音、释义、筛选。朗读/高亮依赖语音引擎，仅检查事件绑定。"""
import os
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "file:///" + (os.path.join(ROOT, "index.html").replace("\\", "/"))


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
        ok &= check("标题渲染", page.locator("#title").inner_text() == "江南")
        ok &= check("篇目数量", page.locator(".poem-item").count() == 123,
                    str(page.locator(".poem-item").count()))
        ok &= check("汉字拆分", page.locator(".ch").count() > 10,
                    str(page.locator(".ch").count()))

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

        # 词语小注开关（默认隐藏）
        ok &= check("词语小注默认隐藏", page.locator(".wi").count() > 0 and
                    not page.locator(".wi").first.is_visible())
        page.locator("#notes").click()
        ok &= check("词语小注可显示", page.locator(".wi").first.is_visible())
        page.locator("#notes").click()
        ok &= check("词语小注可隐藏", not page.locator(".wi").first.is_visible())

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

        # 循环模式下拉（4 种，默认不循环）
        opts = page.locator("#loopMode option").all_text_contents()
        ok &= check("循环模式四种", len(opts) == 4 and opts[0] == "不循环", str(opts))
        ok &= check("默认不循环", page.locator("#loopMode").input_value() == "off")
        page.locator("#loopMode").select_option("book3")
        ok &= check("循环模式可切换", page.locator("#loopMode").input_value() == "book3")

        # 语速三档：0.5 / 0.7 / 1.0，默认 0.7
        rates = page.locator("#rate option").evaluate_all("els => els.map(e => e.value)")
        ok &= check("语速数值", rates == ["0.5", "0.7", "1"], str(rates))
        ok &= check("默认语速 0.7", page.locator("#rate").input_value() == "0.7")

        # 播放/停止已合并为单一按钮；从头链接存在
        ok &= check("仅一个播放按钮", page.locator("#play").count() == 1 and
                    page.locator("#stop").count() == 0)
        ok &= check("从头链接存在", page.locator("#restart").count() == 1)

        # 高亮 DOM 结构（不触发朗读）
        ok &= check("高亮单元存在", page.locator(".ch[data-char]").count() > 0)

        ok &= check("无 JS 异常", len(errors) == 0, "; ".join(errors[:3]))
        browser.close()
        print("RESULT:", "ALL PASS" if ok else "SOME FAILED")


if __name__ == "__main__":
    main()
