/* 全站返回与滚动位置记忆（C1 微调）
 * 返回按钮用固定父级 href，不拦截、不调用 history.back()，
 * 避免 PWA 独立窗口浏览历史栈错乱时与 href 兜底互相弹、形成死循环。
 * 离开页面时按 pathname 记住滚动位置，回到该页时恢复，避免弹回顶部。
 */
(function () {
  var PREFIX = 'growy_scroll:';
  // 把 /index.html 与目录 / 归一为同一页，保证从首页任意写法进入都能恢复滚动
  function key() { return PREFIX + location.pathname.replace(/\/index\.html$/, '/'); }

  // 离开时记住当前滚动位置
  window.addEventListener('pagehide', function () {
    try { sessionStorage.setItem(key(), String(window.scrollY || window.pageYOffset || 0)); } catch (e) {}
  });

  // 进入时恢复（一次性消费，避免过期值）
  var saved = null;
  try { saved = sessionStorage.getItem(key()); sessionStorage.removeItem(key()); } catch (e) {}
  if (saved !== null && saved !== '') {
    var y = parseInt(saved, 10) || 0;
    if (y > 0) {
      var restore = function () { window.scrollTo(0, y); };
      if (document.readyState === 'complete') {
        requestAnimationFrame(restore);
        setTimeout(restore, 80);
      } else {
        window.addEventListener('load', function () {
          requestAnimationFrame(restore);
          setTimeout(restore, 80);
        }, { once: true });
      }
    }
  }
})();
