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
            "prose": (8, "小学·经典课文"),
            "junior": (126, "初中·必背古诗文"),
            "juniorProse": (18, "初中·经典课文"),
            "senior": (98, "高中·必背古诗文"),
            "seniorProse": (11, "高中·经典课文"),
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
            is_classic = key in ("prose", "juniorProse", "seniorProse")
            stage_visible = page.locator("#stages").is_visible()
            ok &= check(label + (" 无册次按钮" if is_classic else " 有册次按钮"),
                        stage_visible != is_classic,
                        f"stageVisible={stage_visible}")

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
