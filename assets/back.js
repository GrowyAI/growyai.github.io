/* 全站统一返回行为（C1）
 * 站内来路：history.back()，浏览器自动恢复来源页滚动位置
 * 无站内来路（分享/收藏直开）：走元素自身 href 的固定父级兜底
 * 修饰键/新标签打开：不拦截，保留原生行为
 */
(function () {
  function sameSiteReferrer() {
    var ref = document.referrer;
    if (!ref) return false;
    try {
      return new URL(ref).origin === window.location.origin;
    } catch (e) {
      return false;
    }
  }
  document.addEventListener('click', function (e) {
    var el = e.target && e.target.closest ? e.target.closest('[data-back]') : null;
    if (!el) return;
    if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    if (window.history.length > 1 && sameSiteReferrer()) {
      e.preventDefault();
      window.history.back();
    }
  });
})();
