# -*- coding: utf-8 -*-
"""预生成音频测试：验证 <audio> 路径、逐字高亮、暂停/继续与解说音频。"""
import os
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "file:///" + (os.path.join(ROOT, "index.html").replace("\\", "/"))
URL_QUIET = URL + "?noaudio=1"

STUB = """
window.__audioLog = [];
window.__spoken = [];
window.SpeechSynthesisUtterance = function(text){ this.text=text; this.handlers={}; };
['onboundary','onend','onerror'].forEach(function(k){
  Object.defineProperty(window.SpeechSynthesisUtterance.prototype,k,{
    set:function(f){this.handlers[k]=f;}, get:function(){return this.handlers[k];}
  });
});
window.__fakeSynth = {
  speak:function(u){ window.__spoken.push(u); },
  cancel:function(){}, pause:function(){}, resume:function(){}, getVoices:function(){return [];}
};
Object.defineProperty(window, 'speechSynthesis', {
  configurable: true, get:function(){ return window.__fakeSynth; }
});
"""


def audio_events(page):
    return page.evaluate("window.__audioLog.map(function(e){return e.ev + ':' + e.detail;})")


def end_audio(page):
    page.evaluate("window.__audioEl && window.__audioEl.dispatchEvent(new Event('ended'))")


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=[
            "--autoplay-policy=no-user-gesture-required", "--mute-audio"
        ])
        page = browser.new_page(viewport={"width": 1400, "height": 900})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.add_init_script(STUB)
        page.goto(URL)
        page.wait_for_timeout(400)

        def check(name, cond, extra=""):
            print(("PASS" if cond else "FAIL") + " " + name + (" " + extra if extra else ""))
            return cond

        ok = True
        page.locator("#play").click()
        page.wait_for_timeout(300)
        ev = audio_events(page)
        ok &= check("有音频篇目走 <audio> 题注", any(x.startswith("play:intro") for x in ev), str(ev[:2]))
        src = page.evaluate("window.__audioEl ? window.__audioEl.src : ''")
        ok &= check("题注音源正确", src.endswith("intro.mp3"), src[-60:])
        ok &= check("有音频时不调用浏览器朗读", page.evaluate("window.__spoken.length") == 0)

        end_audio(page)
        page.wait_for_timeout(200)
        ev = audio_events(page)
        ok &= check("题注结束进入正文", any(x.startswith("play:line:0:0") for x in ev), str(ev[-2:]))

        page.wait_for_timeout(1800)  # headless Chromium 启动媒体时钟较慢
        a = page.evaluate("""() => {
          var el=document.querySelector('.ch.active');
          var r=document.getElementById('hlrect').getBoundingClientRect();
          return {ch:el ? el.textContent : null, left:r.left, on:document.getElementById('hlrect').classList.contains('on')};
        }""")
        # 等实际字变化，而不是固定等 900ms：headless 媒体时钟偶发偏慢
        page.wait_for_function(
            "prev => { var el=document.querySelector('.ch.active'); return el && el.textContent !== prev; }",
            arg=a["ch"], timeout=4000)
        b = page.evaluate("""() => {
          var el=document.querySelector('.ch.active');
          var r=document.getElementById('hlrect').getBoundingClientRect();
          return {ch:el ? el.textContent : null, left:r.left, on:document.getElementById('hlrect').classList.contains('on')};
        }""")
        ok &= check("逐字高亮随时间推进", b["on"] and (b["left"] > a["left"] or b["ch"] != a["ch"]),
                    str((a, b)))

        page.wait_for_function("window.__audioLog.some(function(e){return e.ev==='trim';})", timeout=6000)
        trims = [x for x in audio_events(page) if x.startswith("trim:line:0:0")]
        ok &= check("句尾静音被截断", bool(trims), str(trims[:1]))

        page.locator("#play").click()
        page.wait_for_timeout(120)
        ok &= check("暂停暂停音频", page.evaluate("window.__audioEl.paused") is True)
        page.locator("#play").click()
        page.wait_for_timeout(120)
        ok &= check("继续恢复音频", page.evaluate("window.__audioEl.paused") is False)

        # 读解说：正文全部结束后朗读音频版解说
        page.locator("#readVern").click()
        page.locator("#loopMode").select_option("off")
        end_audio(page)
        page.wait_for_function("window.__audioLog.some(function(e){return e.ev==='play' && e.detail.indexOf('line:1:0')===0;})", timeout=3000)
        end_audio(page)
        page.wait_for_timeout(400)
        ev = audio_events(page)
        ok &= check("解说走音频", any(x.startswith("play:vern") for x in ev), str(ev[-3:]))

        # 无音频篇目回退浏览器朗读（用高中经典课文，必背音频正逐批生成）
        page.goto(URL)
        page.wait_for_timeout(300)
        page.locator('.corpus-btn[data-corpus="seniorProse"]').click()
        page.wait_for_timeout(150)
        page.locator('.poem-item[data-id="hP_红烛"]').click()
        page.wait_for_timeout(150)
        page.locator("#play").click()
        page.wait_for_timeout(200)
        ok &= check("无音频篇目回退浏览器朗读", page.evaluate("window.__spoken.length") > 0,
                    str(page.evaluate("window.__spoken.map(function(u){return u.text;})")[:2]))

        # 多 part 解说：每一段都必须播放，不能第一段结束就回调
        page.goto(URL)
        page.wait_for_timeout(300)
        page.locator('.corpus-btn[data-corpus="junior"]').click()
        page.wait_for_timeout(120)
        page.locator('.poem-item[data-id="j7上_4"]').click()
        page.wait_for_timeout(120)
        if not page.locator("#readVern").evaluate("e => e.classList.contains('on')"):
            page.locator("#readVern").click()
        page.locator("#loopMode").select_option("off")
        page.evaluate("window.__audioLog = []")
        page.locator("#play").click()
        page.wait_for_timeout(120)
        end_audio(page)  # intro -> line 0
        page.wait_for_function("window.__audioLog.some(function(e){return e.ev==='play' && e.detail.indexOf('line:0:0')===0;})", timeout=3000)
        page.wait_for_timeout(120)
        end_audio(page)  # line 0 -> vern part 0
        page.wait_for_function("window.__audioLog.some(function(e){return e.ev==='play' && e.detail.indexOf('vern:0:0')===0;})", timeout=3000)
        page.wait_for_timeout(120)
        end_audio(page)  # vern part 0 -> vern part 1
        page.wait_for_timeout(200)
        ev = audio_events(page)
        ok &= check("多段解说播完第一段后继续下一段",
                    any(x.startswith("play:vern:0:1") for x in ev), str([x for x in ev if x.startswith("play:vern")]))
        end_audio(page)  # vern part 1 (last) -> loop done
        page.wait_for_timeout(200)
        ok &= check("多段解说最终停止", page.evaluate("window.__audioEl.paused") is True)

        ok &= check("无 JS 异常", len(errors) == 0, "; ".join(errors[:3]))
        browser.close()
        print("RESULT:", "ALL PASS" if ok else "SOME FAILED")


if __name__ == "__main__":
    main()
