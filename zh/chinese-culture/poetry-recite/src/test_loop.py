# -*- coding: utf-8 -*-
"""循环模式测试：模拟语音结束事件，验证不循环/单篇/列表/每篇3遍四种模式。"""
import os
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "file:///" + (os.path.join(ROOT, "index.html").replace("\\", "/")) + "?noaudio=1"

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
window.__wakeLog = [];
try {
  Object.defineProperty(navigator, 'wakeLock', {
    configurable: true,
    value: {
      request: function () {
        window.__wakeLog.push('request');
        var lock = {
          release: function () { window.__wakeLog.push('release'); },
          addEventListener: function () {}
        };
        return Promise.resolve(lock);
      }
    }
  });
} catch (e) {}
"""


def end_current(page):
    page.evaluate("""() => { var u=window.__last; if(u&&u.handlers.onend) u.handlers.onend(); }""")


def spoken_texts(page):
    return page.evaluate("window.__spoken.map(function(u){return u.text;})")


def fire_intro(page):
    """结束一篇开头的题注（标题，朝代，作者。），让正文开始。"""
    end_current(page)
    page.wait_for_timeout(120)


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
        ok_intro = spoken_texts(page)[0] == "江南，两汉，汉乐府。"
        print("PASS" if ok_intro else "FAIL", "题注格式", spoken_texts(page)[:1])
        wake_log = page.evaluate("window.__wakeLog")
        ok_wake = wake_log.count("request") >= 1
        print("PASS" if ok_wake else "FAIL", "播放时请求屏幕常亮", str(wake_log))
        page.locator("#play").click()   # 暂停应释放屏幕常亮
        page.wait_for_timeout(100)
        wake_log = page.evaluate("window.__wakeLog")
        ok_wake_release = wake_log.count("release") >= 1
        print("PASS" if ok_wake_release else "FAIL", "暂停时释放屏幕常亮", str(wake_log))
        page.locator("#play").click()   # 继续应重新申请
        page.wait_for_timeout(100)
        ok_wake_resume = page.evaluate("window.__wakeLog").count("request") >= 2
        print("PASS" if ok_wake_resume else "FAIL", "继续时重新申请屏幕常亮")
        fire_intro(page)
        fire_poem_end(page)
        page.wait_for_timeout(850)
        texts = spoken_texts(page)
        ok_off = (ok_default and ok_intro and len(texts) == lines + 1 and
                  "播放" in page.locator("#play").inner_text())
        print("PASS" if ok_off else "FAIL", "不循环（默认）", "朗读条数", len(texts), "/", lines + 1)

        # 不循环读完后再次点播放，应从篇首完整重读一遍（含题注），而不是只从最后一句开始
        page.locator("#play").click()
        page.wait_for_timeout(150)
        fire_intro(page)
        fire_poem_end(page)
        page.wait_for_timeout(850)
        texts2 = spoken_texts(page)
        ok_replay = (len(texts2) == (lines + 1) * 2 and
                     texts2[lines + 1] == "江南，两汉，汉乐府。" and texts2[lines + 2] == texts[1])
        print("PASS" if ok_replay else "FAIL", "不循环重播整篇",
              "朗读条数", len(texts2), "/", (lines + 1) * 2)

        # 循环设置：换篇与刷新页面后仍保留
        page.locator("#loopMode").select_option("poem")
        page.locator('.poem-item[data-id="g1上_1"]').click()
        page.wait_for_timeout(100)
        ok_loop_switch = page.locator("#loopMode").input_value() == "poem"
        page.reload()
        page.wait_for_timeout(300)
        ok_loop_reload = page.locator("#loopMode").input_value() == "poem"
        print("PASS" if ok_loop_switch and ok_loop_reload else "FAIL",
              "循环设置换篇/刷新保留", str((ok_loop_switch, ok_loop_reload)))
        page.locator("#loopMode").select_option("off")

        # 单篇循环：第一篇（江南）读完后仍回到本篇
        page.reload()
        page.wait_for_timeout(300)
        page.locator("#loopMode").select_option("poem")
        page.locator("#play").click()
        page.wait_for_timeout(150)
        fire_intro(page)
        first_text = spoken_texts(page)[1]
        fire_poem_end(page)
        page.wait_for_timeout(850)
        fire_intro(page)   # 循环回来后先读题注，再进正文
        titles = spoken_texts(page)
        ok_poem = (len(titles) >= lines + 3 and titles[0] == titles[lines + 1] and
                   titles[lines + 2] == first_text and page.locator("#title").inner_text() == "江南")
        print("PASS" if ok_poem else "FAIL", "单篇循环", str(titles[:4]))

        # 列表循环（有册次筛选）：一年级上最后一篇读完后回到一年级上第一篇
        page.reload()
        page.wait_for_timeout(300)
        page.locator('.stage-btn[data-stage="一年级上"]').click()
        page.locator(".poem-item").last.click()
        page.wait_for_timeout(150)
        last_title = page.locator("#title").inner_text()
        page.locator("#loopMode").select_option("book")
        page.locator("#play").click()
        page.wait_for_timeout(150)
        fire_intro(page)
        fire_poem_end(page)
        page.wait_for_timeout(850)
        new_title = page.locator("#title").inner_text()
        ok_book = (last_title != "江南" and new_title == "江南" and
                   any(t == "江南，两汉，汉乐府。" for t in spoken_texts(page)))
        print("PASS" if ok_book else "FAIL", "列表循环回绕（册次筛选）", last_title, "->", new_title)

        # 列表循环（选「全部」）：全学段最后一篇读完后回到全学段第一篇，而不是只回绕本册
        page.reload()
        page.wait_for_timeout(300)
        first_title = page.locator(".poem-item").first.locator(".t").inner_text()
        page.locator(".poem-item").last.click()
        page.wait_for_timeout(150)
        last_title = page.locator("#title").inner_text()
        page.locator("#loopMode").select_option("book")
        page.locator("#play").click()
        page.wait_for_timeout(150)
        fire_intro(page)
        fire_poem_end(page)
        page.wait_for_timeout(850)
        new_title = page.locator("#title").inner_text()
        ok_all = (last_title != first_title and new_title == first_title)
        print("PASS" if ok_all else "FAIL", "列表循环回绕（全部）", last_title, "->", new_title)

        # 经典课文没有册次按钮：搜索结果里跨册次回绕（女娲造人 → 中国人失掉自信力了吗）
        page.reload()
        page.wait_for_timeout(300)
        page.locator('.corpus-btn[data-corpus="juniorProse"]').click()
        page.wait_for_timeout(150)
        page.locator("#search").fill("人")
        page.wait_for_timeout(120)
        first_title = page.locator(".poem-item").first.locator(".t").inner_text()
        page.locator(".poem-item").last.click()
        page.wait_for_timeout(150)
        last_title = page.locator("#title").inner_text()
        line_count = page.locator("#text .para, #text .line").count()
        page.locator("#loopMode").select_option("book")
        page.locator("#play").click()
        page.wait_for_timeout(150)
        fire_intro(page)
        for _ in range(line_count):
            end_current(page)            # 长文用 .para，不能用只数 .line 的 fire_poem_end
            page.wait_for_timeout(160)   # 段间 gap 为 120ms，留余量等下一段开读
        page.wait_for_timeout(1200)
        new_title = page.locator("#title").inner_text()
        ok_classic = (last_title != first_title and new_title == first_title)
        print("PASS" if ok_classic else "FAIL", "经典课文列表循环回绕", last_title, "->", new_title)

        # 每篇读3遍：同一篇被朗读 3 次后才切下一篇
        page.reload()
        page.wait_for_timeout(300)
        page.locator("#loopMode").select_option("book3")
        page.locator("#play").click()
        page.wait_for_timeout(150)
        fire_intro(page)
        intro_text = spoken_texts(page)[0]
        first_text = spoken_texts(page)[1]
        for _ in range(2):
            fire_poem_end(page)
            page.wait_for_timeout(850)
            fire_intro(page)   # 每遍开头都要读题注
        texts = spoken_texts(page)
        repeats = texts.count(first_text)
        intros = texts.count(intro_text)
        ok_book3 = (repeats >= 3 and intros >= 3 and
                    page.locator("#title").inner_text() == "江南")
        print("PASS" if ok_book3 else "FAIL", "每篇读3遍",
              "本篇首句", repeats, "次，题注", intros, "次")

        # 读解说：默认关；开启后正文读完才读，每篇只读一次
        page.reload()
        page.wait_for_timeout(300)
        ok_vern_default = "on" not in (page.locator("#readVern").get_attribute("class") or "")
        page.locator("#loopMode").select_option("poem")
        page.locator("#readVern").click()
        page.locator("#play").click()
        page.wait_for_timeout(150)
        fire_intro(page)
        vern = page.evaluate("window.POEMS[0].vernacular")
        fire_poem_end(page)
        texts = spoken_texts(page)
        ok_vern = (ok_vern_default and texts[-1] == vern and texts.count(vern) == 1)
        print("PASS" if ok_vern else "FAIL", "读解说在正文后",
              "默认关", ok_vern_default, "末条", texts[-1][:24] if texts else "-")

        # 循环回本篇不再重复读解说
        end_current(page)   # 解说读完 → 进入下一遍
        page.wait_for_timeout(850)
        fire_intro(page)
        fire_poem_end(page)
        page.wait_for_timeout(200)
        ok_once = spoken_texts(page).count(vern) == 1
        print("PASS" if ok_once else "FAIL", "解说每篇只读一次",
              "出现", spoken_texts(page).count(vern), "次")

        print("JS errors:", errors[:3])
        browser.close()


if __name__ == "__main__":
    main()
