"""六板块烟测：小学/初中/高中 × 必背古诗文/经典课文，切换后数据非空且互不串台。"""
import os
import sys
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "file:///" + os.path.join(ROOT, "index.html").replace("\\", "/") + "?noaudio=1"


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (" " + detail if detail else ""))
    return bool(ok)


def main():
    ok = True
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(URL)
        page.wait_for_timeout(300)

        expected = {
            "primary": (123, "小学·必背古诗文"),
            "prose": (11, "小学·经典课文"),
            "junior": (126, "初中·必背古诗文"),
            "juniorProse": (20, "初中·经典课文"),
            "senior": (70, "高中·必背古诗文"),  # 旧选修 28 篇（h选修_71~98）按 hidden_ids.json 全部隐藏
            "seniorProse": (13, "高中·经典课文"),
        }
        tabs = page.locator(".corpus-btn").all_inner_texts()
        ok &= check("六个板块入口", len(tabs) == 6, str(tabs))
        for key, (count, label) in expected.items():
            page.locator(f'.corpus-btn[data-corpus="{key}"]').click()
            page.wait_for_timeout(120)
            n = page.locator(".poem-item").count()
            active = page.locator(".corpus-btn.active").inner_text()
            ok &= check(label + f" {count} 篇", n == count and active == label,
                        f"n={n} active={active}")
            stage_visible = page.locator("#stages").is_visible()
            labels = page.locator(".stage-btn").all_inner_texts()
            ok &= check(label + " 有二级筛选", stage_visible and len(labels) > 1,
                        f"stageVisible={stage_visible} labels={labels}")

        # 经典课文按学段分组，且「全部」保留
        classic_groups = {
            "prose": (["全部", "1-3年级", "4-6年级"], [4, 7]),
            "juniorProse": (["全部", "七年级", "八年级", "九年级"], [12, 5, 3]),
            "seniorProse": (["全部", "必修上册", "必修下册", "选择性必修下册"], [4, 7, 2]),
        }
        for key, (groups, counts) in classic_groups.items():
            page.locator(f'.corpus-btn[data-corpus="{key}"]').click()
            page.wait_for_timeout(120)
            actual = page.locator(".stage-btn").all_inner_texts()
            ok &= check(key + " 分组按钮", actual == groups, str(actual))
            for group, n in zip(groups[1:], counts):
                page.locator(f'.stage-btn[data-group="{group}"]').click()
                page.wait_for_timeout(100)
                got = page.locator(".poem-item").count()
                heads = page.evaluate("() => Array.from(document.querySelectorAll('#list > .list-empty')).map(e=>e.textContent)")
                ok &= check(key + " " + group + f" {n} 篇", got == n and heads == [group],
                            f"n={got} heads={heads}")
            page.locator(".stage-btn").first.click()
            page.wait_for_timeout(100)
            ok &= check(key + " 全部恢复", page.locator(".poem-item").count() ==
                        expected[key][0], str(page.locator(".poem-item").count()))

        # 高中必背：古文体裁进入长文模式（>200 字），短诗词不进入
        page.locator('.corpus-btn[data-corpus="senior"]').click()
        page.wait_for_timeout(120)
        page.locator("#search").fill("阿房宫赋")
        page.locator(".poem-item").first.click()
        page.wait_for_timeout(120)
        ok &= check("高中长文自动生效", page.locator("#text.long-text").count() == 1,
                    str(page.locator("#text.long-text").count()))
        fs = page.locator(".ch").first.evaluate("e => getComputedStyle(e).fontSize")
        ok &= check("高中长文字号16px", fs == "16px", fs)
        page.locator("#search").fill("静女")
        page.locator(".poem-item").first.click()
        page.wait_for_timeout(120)
        ok &= check("短诗词不进长文", page.locator("#text.long-text").count() == 0,
                    str(page.locator("#text.long-text").count()))

        ok &= check("无 JS 异常", not errors, "; ".join(errors[:3]))
        browser.close()
    print("RESULT: " + ("ALL PASS" if ok else "FAILED"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
