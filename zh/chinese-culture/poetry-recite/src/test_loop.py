# -*- coding: utf-8 -*-
"""循环模式测试：模拟语音结束事件，验证不循环/单篇/整本书/每篇3遍四种模式。"""
import os
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "file:///" + (os.path.join(ROOT, "index.html").replace("\\", "/"))

STUB = """
window.__spoken = [];
window.SpeechSynthesisUtterance = function(text){ this.text=text; this.handlers={}; };
['onboundary','onend','onerror'].forEach(function(k){
  Object.defineProperty(window.SpeechSynthesisUtterance.prototype,k,{
    set:function(f){this.handlers[k]=f;}, get:function(){return this.handlers[k];}
  });
});
window.__fakeSynth = {
  speak:function(u){ window.__spoken.push(u); window.__last=u; },
  cancel:function(){}, pause:function(){}, resume:function(){}, getVoices:function(){return [];}
};
Object.defineProperty(window, 'speechSynthesis', {
  configurable: true, get:function(){ return window.__fakeSynth; }
});
"""


def end_current(page):
    page.evaluate("""() => { var u=window.__last; if(u&&u.handlers.onend) u.handlers.onend(); }""")


def spoken_texts(page):
    return page.evaluate("window.__spoken.map(function(u){return u.text;})")


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.add_init_script(STUB)
        page.goto(URL)
        page.wait_for_timeout(300)

        def fire_poem_end(page):
            """把当前篇目的每一句都模拟读完后触发 onend。"""
            lines = page.locator(".line").count()
            for _ in range(lines):
                end_current(page)
                page.wait_for_timeout(320)

        # 不循环（默认）：一篇读完即停止，不再朗读
        ok_default = page.locator("#loopMode").input_value() == "off"
        lines = page.locator(".line").count()
        page.locator("#play").click()
        page.wait_for_timeout(150)
        fire_poem_end(page)
        page.wait_for_timeout(850)
        texts = spoken_texts(page)
        ok_off = ok_default and len(texts) == lines and "播放" in page.locator("#play").inner_text()
        print("PASS" if ok_off else "FAIL", "不循环（默认）", "朗读句数", len(texts), "/", lines)

        # 不循环读完后再次点播放，应从篇首完整重读一遍，而不是只从最后一句开始
        page.locator("#play").click()
        page.wait_for_timeout(150)
        fire_poem_end(page)
        page.wait_for_timeout(850)
        texts2 = spoken_texts(page)
        ok_replay = len(texts2) == lines * 2 and texts2[lines] == texts[0]
        print("PASS" if ok_replay else "FAIL", "不循环重播整篇",
              "朗读句数", len(texts2), "/", lines * 2, "首句", texts2[lines] if len(texts2) > lines else "-")

        # 单篇循环：第一篇（江南）读完后仍回到本篇
        page.reload()
        page.wait_for_timeout(300)
        page.locator("#loopMode").select_option("poem")
        page.locator("#play").click()
        page.wait_for_timeout(150)
        first_text = spoken_texts(page)[0]
        fire_poem_end(page)
        page.wait_for_timeout(850)
        titles = spoken_texts(page)
        ok_poem = len(titles) >= 3 and titles[2] == first_text and page.locator("#title").inner_text() == "江南"
        print("PASS" if ok_poem else "FAIL", "单篇循环", str(titles[:4]))

        # 整本书循环：一年级上最后一篇读完后回到一年级上第一篇
        page.reload()
        page.wait_for_timeout(300)
        page.locator('.stage-btn[data-stage="一年级上"]').click()
        page.locator(".poem-item").last.click()
        page.wait_for_timeout(150)
        last_title = page.locator("#title").inner_text()
        page.locator("#loopMode").select_option("book")
        page.locator("#play").click()
        page.wait_for_timeout(150)
        fire_poem_end(page)
        page.wait_for_timeout(850)
        new_title = page.locator("#title").inner_text()
        ok_book = last_title != "江南" and new_title == "江南"
        print("PASS" if ok_book else "FAIL", "整本书循环回绕", last_title, "->", new_title)

        # 每篇读3遍：同一篇被朗读 3 次后才切下一篇
        page.reload()
        page.wait_for_timeout(300)
        page.locator("#loopMode").select_option("book3")
        page.locator("#play").click()
        page.wait_for_timeout(150)
        first_text = spoken_texts(page)[0]
        for _ in range(2):
            fire_poem_end(page)
            page.wait_for_timeout(850)
        texts = spoken_texts(page)
        repeats = texts.count(first_text)
        ok_book3 = repeats >= 3 and page.locator("#title").inner_text() == "江南"
        print("PASS" if ok_book3 else "FAIL", "每篇读3遍", "本篇首句出现", repeats, "次")

        print("JS errors:", errors[:3])
        browser.close()


if __name__ == "__main__":
    main()
