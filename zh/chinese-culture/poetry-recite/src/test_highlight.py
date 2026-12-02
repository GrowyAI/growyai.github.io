# -*- coding: utf-8 -*-
"""匀速高亮测试：验证圆角矩形按字数比例连续移动，boundary 不再造成跳跃。"""
import os
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = "file:///" + (os.path.join(ROOT, "index.html").replace("\\", "/")) + "?noaudio=1"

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


def rect_state(page):
    return page.evaluate("""() => {
      var r = document.getElementById('hlrect');
      if (!r) return null;
      var b = r.getBoundingClientRect();
      var s = getComputedStyle(r);
      return {left: b.left, top: b.top, width: b.width, height: b.height,
              on: r.classList.contains('on'), transition: s.transitionProperty};
    }""")


def nearest_active(page):
    return page.evaluate("""() => {
      var r = document.getElementById('hlrect').getBoundingClientRect();
      var cx = r.left + r.width/2, cy = r.top + r.height/2;
      var best = null, bd = 1e9;
      document.querySelectorAll('.ch').forEach(function(el){
        var b = el.getBoundingClientRect();
        var d = Math.abs(b.left+b.width/2-cx) + Math.abs(b.top+b.height/2-cy);
        if (d < bd) { bd = d; best = el; }
      });
      var act = document.querySelector('.ch.active');
      return {nearest: best ? best.textContent : null,
              active: act ? act.textContent : null,
              same: best === act};
    }""")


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
        page.wait_for_timeout(150)
        spoken = page.evaluate("window.__spoken.length")
        print("PASS" if spoken > 0 else "FAIL", "朗读被调用", spoken)

        # 先读完题注（标题，朝代，作者。），正文才开始高亮
        page.evaluate("""() => { var u=window.__last; if(u&&u.handlers.end) u.handlers.end(); }""")
        page.wait_for_timeout(120)
        print("PASS" if page.evaluate("window.__spoken.length") >= 2 else "FAIL",
              "题注后进入正文", page.evaluate("window.__spoken.map(function(u){return u.text;})")[:2])

        # 逐帧采样矩形位置：应随时间单调向右、连续移动
        samples = []
        for _ in range(6):
            r = rect_state(page)
            samples.append(r["left"] if r else 0)
            page.wait_for_timeout(120)
        deltas = [round(samples[i + 1] - samples[i], 1) for i in range(len(samples) - 1)]
        smooth = (all(d >= -1 for d in deltas) and max(deltas) < 25 and
                  samples[-1] - samples[0] > 20)
        print("PASS" if smooth else "FAIL", "矩形匀速连续右移", deltas)

        r = rect_state(page)
        ok_rect = bool(r and r["on"] and r["width"] > 20 and r["transition"] == "opacity")
        print("PASS" if ok_rect else "FAIL", "无 CSS 位置过渡", str(r))

        near = nearest_active(page)
        print("PASS" if near["same"] else "FAIL", "活动字跟随矩形", str(near))

        # boundary 事件不应造成视觉跳跃（只用于校准时长）
        before = rect_state(page)["left"]
        page.evaluate("""() => {
          var u = window.__last;
          if (u && u.handlers.boundary) u.handlers.boundary({charIndex:2});
        }""")
        page.wait_for_timeout(60)
        after = rect_state(page)["left"]
        print("PASS" if abs(after - before) < 14 else "FAIL",
              "boundary 不引起跳跃", round(after - before, 1))

        # 实线下划线：首字 5 处、整词覆盖 7 字；采/莲两段首尾相接
        underlined = page.locator(".ch.has-note").count()
        seg_count = page.locator(".ch.note-seg").count()
        deco = page.evaluate("""() => {
          var first = document.querySelector('.ch[data-line="0"][data-char="3"]');
          var last = document.querySelector('.ch[data-line="0"][data-char="4"]');
          if (!first || !last) return null;
          var a = getComputedStyle(first, '::after');
          var b = getComputedStyle(last, '::after');
          return {style: a.borderBottomStyle, width: a.borderBottomWidth,
                  bottom: a.bottom, firstLeft: a.left, firstRight: a.right,
                  lastLeft: b.left, lastRight: b.right,
                  hasClassFirst: first.classList.contains('note-first'),
                  hasClassLast: last.classList.contains('note-last')};
        }""")
        ok_underline = (underlined == 5 and seg_count == 7 and deco and
                        deco["style"] == "solid" and deco["width"] == "2px" and
                        deco["hasClassFirst"] and deco["hasClassLast"] and
                        deco["firstLeft"] != "0px" and deco["lastRight"] != "0px")
        print("PASS" if ok_underline else "FAIL",
              "整词连续实线下划线", str(underlined), str(seg_count), str(deco))

        # 句末：先平滑过渡到下一行首字，再开始下一句朗读
        page.evaluate("""() => { var u=window.__last; if(u&&u.handlers.end) u.handlers.end(); }""")
        mid = rect_state(page)
        page.wait_for_timeout(120)
        later = rect_state(page)
        gap_moved = bool(mid and later and (abs(later["left"] - mid["left"]) > 2 or
                                            abs(later["top"] - mid["top"]) > 2))
        print("PASS" if gap_moved else "FAIL", "换行间隙连续移动",
              str((round(mid["left"], 1), round(mid["top"], 1))),
              str((round(later["left"], 1), round(later["top"], 1))))
        page.wait_for_timeout(450)
        spoken2 = page.evaluate("window.__spoken.length")
        print("PASS" if spoken2 > spoken else "FAIL", "自动进入下一句", spoken2)

        print("JS errors:", errors[:3])
        browser.close()


if __name__ == "__main__":
    main()
