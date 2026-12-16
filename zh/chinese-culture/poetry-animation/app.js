(function () {
  'use strict';

  var poems = window.POEMS || [];
  var listView = document.getElementById('listView');
  var detailView = document.getElementById('detailView');
  var grid = document.getElementById('grid');
  var brandTitle = document.getElementById('brandTitle');
  var brandSub = document.getElementById('brandSub');
  var video = document.getElementById('video');
  var overlay = document.getElementById('poemOverlay');
  var statusEl = document.getElementById('status');
  var modeABtn = document.getElementById('modeA');
  var modeBBtn = document.getElementById('modeB');
  var prevBtn = document.getElementById('prevBtn');
  var nextBtn = document.getElementById('nextBtn');
  var vernAudio = new Audio();
  vernAudio.preload = 'auto';

  var current = null;
  var mode = null;
  var raf = 0;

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
      m.textContent = [p.dynasty, p.author].filter(Boolean).join(' · ');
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
    brandTitle.textContent = '动画解诗歌';
    brandSub.textContent = '24首零基诗歌启蒙：读到哪，画面就演到哪。';
    listView.hidden = false;
    detailView.hidden = true;
    renderList();
  }

  function showDetail(p) {
    stopAll();
    current = p;
    document.title = p.title + ' · 动画解诗歌';
    brandTitle.textContent = p.title;
    brandSub.textContent = [p.dynasty, p.author].filter(Boolean).join(' · ');
    listView.hidden = true;
    detailView.hidden = false;
    statusEl.textContent = '';
    video.src = p.video;
    video.poster = p.poster;
    video.load();
    overlay.textContent = '';
    // 片头朗读标题与朝代作者：用一条字幕显示朝代作者，到首句开始前为止
    if (p.lines.length) {
      var metaLine = document.createElement('div');
      metaLine.className = 'poem-line';
      metaLine.textContent = [p.dynasty, p.author].filter(Boolean).join(' · ');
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
    statusEl.textContent = '';
    overlay.classList.remove('hidden');
    video.muted = false;
    video.playbackRate = 1;
    video.currentTime = 0;
    updateHighlight(0);
    var play = video.play();
    if (play && play.catch) play.catch(function () { statusEl.textContent = '点一下画面继续播放'; });
    raf = requestAnimationFrame(loopHighlight);
  }

  function startModeB() {
    if (!current) return;
    stopAll();
    mode = 'B';
    statusEl.textContent = '讲解播放中…';
    overlay.classList.add('hidden');
    video.muted = true;
    vernAudio.src = current.vern;
    vernAudio.currentTime = 0;
    var audioPlay = vernAudio.play();
    if (audioPlay && audioPlay.catch) audioPlay.catch(function () { statusEl.textContent = '讲解音频未能播放，请再点一次'; });

    function beginVideo() {
      if (mode !== 'B') return;
      video.playbackRate = current.playbackRate;
      var vp = video.play();
      if (vp && vp.catch) vp.catch(function () { statusEl.textContent = '点一下画面继续播放'; });
    }
    function seekAndPlay() {
      if (Math.abs(video.currentTime - current.introEnd) < 0.02) {
        beginVideo();
      } else {
        video.addEventListener('seeked', beginVideo, { once: true });
        video.currentTime = current.introEnd;
      }
    }
    if (video.readyState < 1) {
      video.addEventListener('loadedmetadata', seekAndPlay, { once: true });
    } else {
      seekAndPlay();
    }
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
  video.addEventListener('click', function () {
    if (mode === 'A') {
      if (video.paused) {
        var p = video.play();
        if (p && p.catch) p.catch(function () {});
      } else {
        video.pause();
      }
    }
  });
  video.addEventListener('ended', function () {
    if (raf) cancelAnimationFrame(raf);
    raf = 0;
    vernAudio.pause();
    statusEl.textContent = '看完啦。可以再看一遍，或换下一首。';
  });
  window.addEventListener('hashchange', route);

  route();
})();
