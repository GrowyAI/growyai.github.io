# -*- coding: utf-8 -*-
"""模拟 Web Speech boundary 事件，验证逐字高亮链路。"""
import os
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "file:///" + (os.path.join(ROOT, "index.html").replace("\\", "/"))

# 在页面脚本执行前注入语音引擎桩
STUB = """
window.__spoken = [];
window.SpeechSynthesisUtterance = function(text){ this.text=text; this.handlers={}; };
Object.defineProperty(window.SpeechSynthesisUtterance.prototype,'onboundary',{
  set:function(f){this.handlers.boundary=f;}, get:function(){return this.handlers.boundary;}
});
Object.defineProperty(window.SpeechSynthesisUtterance.prototype,'onend',{
  set:function(f){this.handlers.end=f;}, get:function(){return this.handlers.end;}
});
Object.defineProperty(window.SpeechSynthesisUtterance.prototype,'onerror',{
  set:function(f){this.handlers.error=f;}, get:function(){return this.handlers.error;}
});
window.__fakeSynth = {
  speak:function(u){ window.__spoken.push(u); window.__last=u; },
  cancel:function(){}, pause:function(){}, resume:function(){},
  getVoices:function(){return [];}
};
Object.defineProperty(window, 'speechSynthesis', {
  configurable: true, get:function(){ return window.__fakeSynth; }
});
"""


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.add_init_script(STUB)
        page.goto(URL)
        page.wait_for_timeout(300)

        page.locator("#play").click()
        page.wait_for_timeout(200)
        spoken = page.evaluate("window.__spoken.length")
        print("PASS" if spoken > 0 else "FAIL", "朗读被调用", spoken)

        page.evaluate("""() => {
          var u = window.__last;
          if (u && u.handlers.boundary) u.handlers.boundary({charIndex:2});
        }""")
        page.wait_for_timeout(100)
        active = page.locator(".ch.active")
        cnt = active.count()
        txt = active.first.inner_text() if cnt else ""
        print("PASS" if cnt == 1 and txt == "可" else "FAIL", "boundary 高亮", str(cnt), txt)

        # 移动矩形高亮：覆盖当前字、字本身颜色/大小不变
        visual = page.evaluate("""() => {
          var rect = document.getElementById('hlrect');
          var ch = document.querySelector('.ch.active');
          if (!rect || !ch) return null;
          var rr = rect.getBoundingClientRect(), cr = ch.getBoundingClientRect();
          var cs = getComputedStyle(ch);
          return {
            on: rect.classList.contains('on'),
            overlaps: rr.left <= cr.left && rr.right >= cr.right && rr.top <= cr.top && rr.bottom >= cr.bottom,
            color: cs.color, transform: cs.transform
          };
        }""")
        ok_visual = bool(visual and visual["on"] and visual["overlaps"] and
                         visual["transform"] in ("none", ""))
        print("PASS" if ok_visual else "FAIL", "圆角矩形高亮覆盖当前字", str(visual))

        # 浅下划线标注可释义字
        underlined = page.locator(".ch.has-note").count()
        deco = page.evaluate("""() => {
          var el = document.querySelector('.ch.has-note');
          return el ? getComputedStyle(el).textDecorationLine : '';
        }""")
        print("PASS" if underlined > 0 and "underline" in deco else "FAIL",
              "可释义字浅下划线", str(underlined), deco)

        page.evaluate("""() => { var u=window.__last; if(u&&u.handlers.end) u.handlers.end(); }""")
        page.wait_for_timeout(500)
        spoken2 = page.evaluate("window.__spoken.length")
        print("PASS" if spoken2 > spoken else "FAIL", "自动进入下一句", spoken2)

        print("JS errors:", errors[:3])
        browser.close()


if __name__ == "__main__":
    main()
