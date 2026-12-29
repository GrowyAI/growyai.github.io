(function () {
  'use strict';

  var poems = window.POEMS || [];
  var listView = document.getElementById('listView');
  var detailView = document.getElementById('detailView');
  var grid = document.getElementById('grid');
  var backLink = document.getElementById('backLink');
  var brand = document.getElementById('brand');
  var brandTitle = document.getElementById('brandTitle');
  var brandSub = document.getElementById('brandSub');
  var video = document.getElementById('video');
  var overlay = document.getElementById('poemOverlay');
  var modeABtn = document.getElementById('modeA');
  var modeBBtn = document.getElementById('modeB');
  var prevBtn = document.getElementById('prevBtn');
  var nextBtn = document.getElementById('nextBtn');
  var textPanel = document.getElementById('textPanel');
  var textToggle = document.getElementById('textToggle');
  var textLines = document.getElementById('textLines');
  var textVern = document.getElementById('textVern');
  var textVernEn = document.getElementById('textVernEn');
  var texts = window.POEM_TEXTS || {};
  var reciteAudio = new Audio();
  reciteAudio.preload = 'auto';
  var vernAudio = new Audio();
  vernAudio.preload = 'auto';

  var current = null;
  var mode = null;
  var raf = 0;
  var blobCache = {};

  // 部分静态服务不支持 HTTP Range，video 无法 seek（seekable=[0,0]）。
  // 用 Blob URL 加载可正常 seek；缓存避免重复 fetch。
  function getBlobUrl(path, cb) {
    if (blobCache[path]) { cb(blobCache[path]); return; }
    if (!window.fetch) { cb(null); return; }
    fetch(path).then(function (r) {
      if (!r.ok) throw new Error('fetch failed');
      return r.blob();
    }).then(function (blob) {
      var u = URL.createObjectURL(blob);
      blobCache[path] = u;
      cb(u);
    }).catch(function () { cb(null); });
  }

  function renderList() {
    grid.innerHTML = '';
    poems.forEach(function (p) {
      var card = document.createElement('button');
      card.type = 'button';
      card.className = 'card';
      var img = document.createElement('img');
      img.src = p.poster;
      img.alt = p.title;
      if (p.posterPosition) img.style.objectPosition = p.posterPosition;
      var body = document.createElement('span');
      body.className = 'card-body';
      var t = document.createElement('span');
      t.className = 'card-title';
      t.textContent = p.title;
      var m = document.createElement('span');
      m.className = 'card-meta';
      // 作者/朝代为空时用不换行空格占位，保持所有卡片标题与文字区等高、图片贴顶
      m.textContent = [p.dynasty, p.author].filter(Boolean).join(' · ') || '\u00a0';
      body.appendChild(t);
      body.appendChild(m);
      card.appendChild(img);
      card.appendChild(body);
      card.addEventListener('click', function () {
        location.hash = encodeURIComponent(p.title);
      });
      grid.appendChild(card);
    });
  }

  function stopAll() {
    if (raf) cancelAnimationFrame(raf);
    raf = 0;
    video.pause();
    reciteAudio.pause();
    vernAudio.pause();
    video.playbackRate = 1;
    video.muted = false;
    mode = null;
    overlay.classList.add('hidden');
  }

  function showList() {
    stopAll();
    current = null;
    document.title = '动画解诗歌 · Growy';
    backLink.href = new URLSearchParams(location.search).get('from') === 'en' ? '/en/' : '../../index.html';
    brand.classList.remove('inline');
    brandTitle.textContent = '动画解诗歌';
    brandSub.textContent = '24首零基础诗歌启蒙：读到哪，画面就演到哪。';
    listView.hidden = false;
    detailView.hidden = true;
    renderList();
  }

  function showDetail(p) {
    stopAll();
    current = p;
    document.title = p.title + ' · 动画解诗歌';
    backLink.href = 'index.html' + location.search;
    brand.classList.add('inline');
    brandTitle.textContent = p.title;
    brandSub.textContent = [p.dynasty, p.author].filter(Boolean).join(' · ');
    listView.hidden = true;
    detailView.hidden = false;
    video.src = p.video;
    video.poster = p.poster;
    video.load();
    overlay.textContent = '';
    // 片头朗读标题与朝代作者：用一条字幕显示《标题》朝代·作者，到首句开始前为止
    if (p.lines.length) {
      var metaLine = document.createElement('div');
      metaLine.className = 'poem-line';
      metaLine.textContent = '《' + p.title + '》' + [p.dynasty, p.author].filter(Boolean).join(' · ');
      metaLine.dataset.start = 0;
      metaLine.dataset.end = p.lines[0].start;
      overlay.appendChild(metaLine);
    }
    p.lines.forEach(function (line) {
      var span = document.createElement('div');
      span.className = 'poem-line';
      span.textContent = line.text;
      span.dataset.start = line.start;
      span.dataset.end = line.end;
      overlay.appendChild(span);
    });
    renderTexts(p);
  }

  function renderTexts(p) {
    // 面板默认展开，切篇保持展开（内容原地替换，无需收起）
    var t = texts[p.id] || {};
    textLines.innerHTML = '';
    (t.lines || []).forEach(function (line) {
      var div = document.createElement('div');
      div.textContent = line;
      textLines.appendChild(div);
    });
    textVern.textContent = t.vernacular || '暂无';
    textVernEn.textContent = t.vernacularEn || '';
  }

  function updateHighlight(t) {
    var lines = overlay.querySelectorAll('.poem-line');
    var active = -1;
    for (var i = 0; i < lines.length; i++) {
      var a = parseFloat(lines[i].dataset.start);
      var b = parseFloat(lines[i].dataset.end);
      if (t >= a && t < b) { active = i; break; }
      if (t >= b) active = i;
    }
    for (var j = 0; j < lines.length; j++) {
      lines[j].classList.toggle('active', j === active);
    }
  }

  function loopHighlight() {
    if (!current || mode !== 'A') return;
    updateHighlight(video.currentTime);
    raf = requestAnimationFrame(loopHighlight);
  }

  function startModeA() {
    if (!current) return;
    stopAll();
    mode = 'A';
    overlay.classList.remove('hidden');
    // 视频静音，整体变速到与男声朗读等长；高亮仍按 video.currentTime 对齐画面
    video.muted = true;
    video.playbackRate = current.reciteRate || 1;
    reciteAudio.src = current.recite;
    reciteAudio.currentTime = 0;
    video.currentTime = 0;
    updateHighlight(0);
    var ap = reciteAudio.play();
    if (ap && ap.catch) ap.catch(function () {});
    var vp = video.play();
    if (vp && vp.catch) vp.catch(function () {});
    raf = requestAnimationFrame(loopHighlight);
  }

  function startModeB() {
    if (!current) return;
    stopAll();
    mode = 'B';
    overlay.classList.add('hidden');
    video.muted = true;
    vernAudio.src = current.vern;

    // 视频 seek 到片头之后，再与讲解音频同时起播，保证音画对齐
    function beginVideo() {
      if (mode !== 'B') return;
      video.playbackRate = current.playbackRate;
      vernAudio.currentTime = 0;
      var ap = vernAudio.play();
      if (ap && ap.catch) ap.catch(function () {});
      var vp = video.play();
      if (vp && vp.catch) vp.catch(function () {});
    }
    function seekToIntro() {
      if (Math.abs(video.currentTime - current.introEnd) < 0.02) {
        beginVideo();
      } else {
        video.addEventListener('seeked', beginVideo, { once: true });
        video.currentTime = current.introEnd;
      }
    }
    function whenReady() {
      if (mode !== 'B') return;
      seekToIntro();
    }
    // Blob URL 的 seekable 完整，规避无 Range 服务下 currentTime 被重置的问题
    getBlobUrl(current.video, function (u) {
      if (mode !== 'B') return;
      if (u && video.src !== u) {
        video.src = u;
        video.load();
      }
      if (video.readyState >= 1) whenReady();
      else video.addEventListener('loadedmetadata', whenReady, { once: true });
    });
  }

  function step(delta) {
    var i = poems.indexOf(current);
    if (i < 0 || !poems.length) return;
    var next = poems[(i + delta + poems.length) % poems.length];
    location.hash = encodeURIComponent(next.title);
  }

  function route() {
    var raw = decodeURIComponent(location.hash.replace(/^#/, ''));
    var p = raw ? poems.filter(function (x) { return x.title === raw; })[0] : null;
    if (p) showDetail(p); else showList();
  }

  modeABtn.addEventListener('click', startModeA);
  modeBBtn.addEventListener('click', startModeB);
  prevBtn.addEventListener('click', function () { step(-1); });
  nextBtn.addEventListener('click', function () { step(1); });
  textToggle.addEventListener('click', function () {
    var open = textPanel.classList.toggle('open');
    textToggle.setAttribute('aria-expanded', open ? 'true' : 'false');
  });
  video.addEventListener('click', function () {
    if (mode === 'A') {
      if (video.paused) {
        var ap = reciteAudio.play();
        if (ap && ap.catch) ap.catch(function () {});
        var p = video.play();
        if (p && p.catch) p.catch(function () {});
      } else {
        video.pause();
        reciteAudio.pause();
      }
    }
  });
  video.addEventListener('ended', function () {
    if (raf) cancelAnimationFrame(raf);
    raf = 0;
    reciteAudio.pause();
    vernAudio.pause();
  });
  window.addEventListener('hashchange', route);

  route();
})();
