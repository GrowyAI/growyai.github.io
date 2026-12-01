/* 古诗文朗读识字 MVP —— 朗读用 Web Speech API，字级高亮用 boundary 事件 + 时间估算兜底 */
(function () {
  'use strict';

  var poems = window.POEMS || [];
  var $ = function (id) { return document.getElementById(id); };

  var state = {
    poem: null,
    line: -1,
    char: -1,
    playing: false,
    paused: false,
    loopMode: 'off',        // off | poem | book | book3
    repeatTimes: 0,         // 当前篇已读完的遍数（book3 用）
    showPinyin: false,
    showNotes: false,
    rate: 0.7,
    voices: [],
    voice: null,
    timer: null,
    boundarySeen: false,
    estPerChar: 280,      // 每字估算毫秒，播放中按 boundary 校正
    lastBoundaryAt: 0,
    lastHlLine: -1
  };

  var CJK = /[\u3400-\u9fff]/;
  var PUNCT = /[，。！？；：、,.'"“”‘’（）()《》—…·]/;

  // ---------- 初始化 ----------
  function init() {
    renderStageFilters();
    renderList();
    bindToolbar();
    loadVoices();
    if ('speechSynthesis' in window) {
      window.speechSynthesis.onvoiceschanged = loadVoices;
    } else {
      setHint('当前浏览器不支持语音朗读，请换用 Chrome / Edge / Safari。');
    }
    if (poems.length) selectPoem(poems[0].id);
  }

  function loadVoices() {
    if (!('speechSynthesis' in window)) return;
    state.voices = window.speechSynthesis.getVoices() || [];
    var zh = state.voices.filter(function (v) { return /^zh/i.test(v.lang); });
    state.voice = zh.find(function (v) { return /zh[-_]CN/i.test(v.lang); }) || zh[0] || null;
  }

  function setHint(txt) {
    var el = $('hint');
    if (el) el.textContent = txt;
  }

  // ---------- 篇目列表 ----------
  function stageOrder() {
    var out = [];
    for (var g = 1; g <= 6; g++) {
      out.push(['一', '二', '三', '四', '五', '六'][g - 1] + '年级上');
      out.push(['一', '二', '三', '四', '五', '六'][g - 1] + '年级下');
    }
    return out;
  }

  // 同一册（如"一年级下"）按篇目顺序排列，供整本书循环使用
  function stagePoems(stage) {
    var order = stageOrder();
    return poems.filter(function (p) { return p.stage === stage; }).sort(function (a, b) {
      var d = order.indexOf(a.stage) - order.indexOf(b.stage);
      return d !== 0 ? d : a.id.localeCompare(b.id);
    });
  }

  function renderStageFilters() {
    var box = $('stages');
    var all = document.createElement('button');
    all.className = 'stage-btn active';
    all.textContent = '全部';
    all.onclick = function () {
      setActiveStage(this);
      state.stageFilter = null;
      renderList();
    };
    box.appendChild(all);
    stageOrder().forEach(function (s) {
      var b = document.createElement('button');
      b.className = 'stage-btn';
      b.textContent = s.replace('年级', '');
      b.dataset.stage = s;
      b.onclick = function () {
        setActiveStage(this);
        state.stageFilter = this.dataset.stage;
        renderList();
      };
      box.appendChild(b);
    });
  }

  function setActiveStage(el) {
    Array.prototype.forEach.call($('stages').children, function (b) { b.classList.remove('active'); });
    el.classList.add('active');
  }

  function renderList() {
    var q = ($('search') ? $('search').value : '').trim();
    var stage = state.stageFilter;
    var list = poems.filter(function (p) {
      if (stage && p.stage !== stage) return false;
      if (q && p.title.indexOf(q) < 0 && (p.author || '').indexOf(q) < 0) return false;
      return true;
    });
    // 按年级册次排序
    var order = stageOrder();
    list.sort(function (a, b) {
      var d = order.indexOf(a.stage) - order.indexOf(b.stage);
      return d !== 0 ? d : a.id.localeCompare(b.id);
    });

    var box = $('list');
    box.innerHTML = '';
    if (!list.length) {
      box.innerHTML = '<div class="list-empty">没有匹配的篇目</div>';
      return;
    }
    var lastStage = null;
    list.forEach(function (p) {
      if (p.stage !== lastStage) {
        var h = document.createElement('div');
        h.className = 'list-empty';
        h.style.padding = '12px 18px 4px';
        h.style.fontWeight = '600';
        h.style.color = 'var(--accent)';
        h.textContent = p.stage;
        box.appendChild(h);
        lastStage = p.stage;
      }
      var d = document.createElement('div');
      d.className = 'poem-item' + (state.poem && state.poem.id === p.id ? ' active' : '');
      d.dataset.id = p.id;
      var t = document.createElement('span');
      t.className = 't';
      t.textContent = p.title;
      var a = document.createElement('span');
      a.className = 'a';
      a.textContent = p.dynasty + '·' + p.author;
      d.appendChild(t); d.appendChild(a);
      d.onclick = function () { selectPoem(p.id); };
      box.appendChild(d);
    });
  }

  // ---------- 选中与渲染 ----------
  function selectPoem(id) {
    stopSpeech();
    var p = poems.find(function (x) { return x.id === id; });
    if (!p) return;
    state.poem = p;
    state.line = -1;
    state.char = -1;
    state.repeatTimes = 0;
    Array.prototype.forEach.call(document.querySelectorAll('.poem-item'), function (el) {
      el.classList.toggle('active', el.dataset.id === id);
    });
    renderPoem(p);
  }

  function renderPoem(p) {
    $('title').textContent = p.title;
    $('author').textContent = p.dynasty + ' · ' + (p.author || '佚名');
    $('stage').textContent = p.stage;
    $('source').textContent = p.source;
    var box = $('text');
    box.innerHTML = '';
    var rect = document.createElement('div');
    rect.id = 'hlrect';
    rect.className = 'hl-rect';
    box.appendChild(rect);
    state.lastHlLine = -1;
    p.lines.forEach(function (line, li) {
      var row = document.createElement('div');
      row.className = 'line';
      row.dataset.line = li;
      row.onclick = function (e) {
        if (e.target.closest('.ch.has-note')) return; // 有释义的字交给释义弹窗
        playFrom(li);
      };
      Array.prototype.forEach.call(line.text, function (ch, ci) {
        var note = findNote(ch, p.notes);
        var s = document.createElement('span');
        s.className = 'ch' + (CJK.test(ch) ? '' : ' punct') + (note ? ' has-note' : '');
        s.dataset.line = li;
        s.dataset.char = ci;
        s.textContent = ch;
        var py = line.pinyin && line.pinyin[ci];
        if (py && CJK.test(ch)) {
          var r = document.createElement('span');
          r.className = 'py';
          r.textContent = py;
          s.appendChild(r);
        }
        if (note) {
          var wi = document.createElement('span');
          wi.className = 'wi';
          wi.textContent = note.meaning.length > 6 ? note.meaning.slice(0, 6) + '…' : note.meaning;
          s.appendChild(wi);
          s.onclick = function (e) { e.stopPropagation(); showNote(note, s); };
        }
        row.appendChild(s);
      });
      box.appendChild(row);
    });
    updateProgress();
    setHint('');
  }

  function findNote(ch, notes) {
    if (!notes) return null;
    if (notes[ch]) return { word: ch, meaning: notes[ch] };
    var found = null;
    Object.keys(notes).some(function (w) {
      if (w.length > 1 && w.indexOf(ch) >= 0) {
        found = { word: w, meaning: notes[w] };
        return true;
      }
      return false;
    });
    return found;
  }

  function showNote(note, el) {
    var pop = $('notepop');
    if (!note) { pop.style.display = 'none'; return; }
    pop.innerHTML = '<span class="close">×</span><b>' + note.word + '</b>：' + note.meaning;
    pop.querySelector('.close').onclick = function () { pop.style.display = 'none'; };
    var r = el.getBoundingClientRect();
    pop.style.left = Math.min(r.left, window.innerWidth - 280) + 'px';
    pop.style.top = (r.bottom + 6) + 'px';
    pop.style.display = 'block';
  }

  // ---------- 朗读控制 ----------
  function bindToolbar() {
    $('play').onclick = function () { if (state.playing && !state.paused) pauseSpeech(); else resumeOrStart(); };
    $('restart').onclick = function () { playFrom(0); };
    $('loopMode').onchange = function () { state.loopMode = this.value; state.repeatTimes = 0; };
    $('pinyin').onclick = function () {
      state.showPinyin = !state.showPinyin;
      document.body.classList.toggle('show-pinyin', state.showPinyin);
      this.classList.toggle('on', state.showPinyin);
      repositionHighlight();
    };
    $('notes').onclick = function () {
      state.showNotes = !state.showNotes;
      document.body.classList.toggle('show-notes', state.showNotes);
      this.classList.toggle('on', state.showNotes);
      repositionHighlight();
    };
    $('rate').onchange = function () { state.rate = parseFloat(this.value); };
    $('search').oninput = renderList;
    window.addEventListener('resize', repositionHighlight);
    document.addEventListener('keydown', function (e) {
      if (e.code === 'Space' && e.target.tagName !== 'INPUT' && e.target.tagName !== 'SELECT') {
        e.preventDefault();
        if (state.playing && !state.paused) pauseSpeech(); else resumeOrStart();
      }
    });
  }

  function resumeOrStart() {
    if (!state.poem) return;
    if (state.paused && state.playing) {
      state.paused = false;
      if ('speechSynthesis' in window) window.speechSynthesis.resume();
      $('play').textContent = '⏸ 暂停';
      return;
    }
    startFrom(state.line >= 0 ? state.line : 0);
  }

  function pauseSpeech() {
    state.paused = true;
    if ('speechSynthesis' in window) window.speechSynthesis.pause();
    $('play').textContent = '▶ 继续';
  }

  function stopSpeech() {
    state.playing = false;
    state.paused = false;
    clearTimeout(state.timer);
    if ('speechSynthesis' in window) window.speechSynthesis.cancel();
    if ($('play')) $('play').textContent = '▶ 播放';
    clearHighlight();
  }

  function playFrom(li) {
    stopSpeech();
    state.repeatTimes = 0;
    startFrom(li);
  }

  // 一篇读完：按循环模式决定停止、重读本篇或切到同册下一篇
  function finishPoem() {
    var mode = state.loopMode;
    if (mode === 'off') {
      stopSpeech();
      return;
    }
    if (mode === 'poem') {
      state.timer = setTimeout(function () { if (state.playing) startFrom(0); }, 700);
      return;
    }
    state.repeatTimes += 1;
    updateProgress();
    if (mode === 'book3' && state.repeatTimes < 3) {
      state.timer = setTimeout(function () { if (state.playing) startFrom(0); }, 700);
      return;
    }
    var list = stagePoems(state.poem.stage);
    var idx = -1;
    list.forEach(function (p, i) { if (p.id === state.poem.id) idx = i; });
    var next = list.length ? list[(idx + 1) % list.length] : state.poem;
    state.timer = setTimeout(function () {
      if (!state.playing) return;
      selectPoem(next.id);   // 内部会 stopSpeech 并重置 repeatTimes
      startFrom(0);
    }, 700);
  }

  function startFrom(li) {
    if (!state.poem || li >= state.poem.lines.length) return;
    state.playing = true;
    state.paused = false;
    $('play').textContent = '⏸ 暂停';
    speakLine(li);
  }

  function speakLine(li) {
    if (!state.playing || !state.poem) return;
    state.line = li;
    state.char = -1;
    markLine(li);
    var line = state.poem.lines[li];
    var text = line.text;

    var u = new SpeechSynthesisUtterance(text);
    u.lang = 'zh-CN';
    u.rate = state.rate;
    if (state.voice) u.voice = state.voice;

    state.boundarySeen = false;
    state.lastBoundaryAt = Date.now();
    var startAt = Date.now();
    var chars = Array.prototype.slice.call(text);
    var cjkCount = chars.filter(function (c) { return CJK.test(c); }).length || 1;
    var est = Math.max(1200, cjkCount * state.estPerChar / state.rate);

    u.onboundary = function (e) {
      if (!state.playing || state.paused) return;
      var ci = e.charIndex;
      if (typeof ci !== 'number' || ci < 0 || ci >= chars.length) return;
      state.boundarySeen = true;
      // 用实测首字时间校正估算速度
      if (!state._firstBoundaryAt) {
        state._firstBoundaryAt = Date.now();
        var elapsed = state._firstBoundaryAt - startAt;
        if (elapsed > 200 && ci > 0) {
          state.estPerChar = Math.round(elapsed / ci);
          if (state.estPerChar < 120) state.estPerChar = 120;
          if (state.estPerChar > 500) state.estPerChar = 500;
        }
      }
      state.lastBoundaryAt = Date.now();
      setChar(li, ci);
    };

    u.onend = function () {
      if (!state.playing || state.paused) return;
      setChar(li, chars.length - 1);
      if (li + 1 < state.poem.lines.length) {
        state.timer = setTimeout(function () { if (state.playing) speakLine(li + 1); }, 260);
      } else {
        finishPoem();
      }
    };

    u.onerror = function (e) {
      if (e.error === 'interrupted' || e.error === 'canceled') return;
      setHint('朗读出错：' + e.error + '（可尝试更换浏览器）');
    };

    if ('speechSynthesis' in window) window.speechSynthesis.speak(u);

    // 兜底：若 boundary 长时间不触发，按字数推进高亮
    var tick = function () {
      if (!state.playing || state.paused || state.line !== li) return;
      var quiet = Date.now() - state.lastBoundaryAt > 900;
      if (quiet && !state.boundarySeen) {
        var prog = (Date.now() - startAt) / est;
        var idx = Math.min(chars.length - 1, Math.floor(prog * cjkCount));
        var ci2 = 0, seen = 0;
        for (var i = 0; i < chars.length && seen <= idx; i++) {
          ci2 = i;
          if (CJK.test(chars[i])) seen++;
        }
        if (ci2 !== state.char) setChar(li, ci2);
      }
      state.timer = setTimeout(tick, 90);
    };
    clearTimeout(state.timer);
    state.timer = setTimeout(tick, 200);
  }

  // ---------- 高亮：单个圆角矩形背景滑到当前字 ----------
  function clearHighlight() {
    var rect = $('hlrect');
    if (rect) rect.classList.remove('on');
    Array.prototype.forEach.call(document.querySelectorAll('.ch.active'), function (el) {
      el.classList.remove('active');
    });
    state.lastHlLine = -1;
  }

  function markLine(li) {
    updateProgress();
  }

  function setChar(li, ci) {
    Array.prototype.forEach.call(document.querySelectorAll('.ch.active'), function (el) { el.classList.remove('active'); });
    var el = document.querySelector('.ch[data-line="' + li + '"][data-char="' + ci + '"]');
    if (!el) return;
    el.classList.add('active');   // 仅作状态标记，视觉由 .hl-rect 承担
    state.char = ci;
    moveHighlightRect(el, li);
    updateProgress();
  }

  function moveHighlightRect(el, li) {
    var rect = $('hlrect');
    var host = $('text');
    if (!rect || !host) return;
    var er = el.getBoundingClientRect();
    var hr = host.getBoundingClientRect();
    // 首字/换行时直接就位，不跨行滑行；同一行内平滑移动
    if (li !== state.lastHlLine) {
      rect.style.transition = 'none';
      state.lastHlLine = li;
    }
    rect.style.left = (er.left - hr.left - 3) + 'px';
    rect.style.top = (er.top - hr.top - 3) + 'px';
    rect.style.width = (er.width + 6) + 'px';
    rect.style.height = (er.height + 6) + 'px';
    rect.classList.add('on');
    if (rect.style.transition === 'none') {
      void rect.offsetWidth;               // 强制重排，使"不动画"生效
      rect.style.transition = '';          // 恢复 CSS 中的过渡
    }
  }

  function repositionHighlight() {
    if (!state.playing || state.line < 0 || state.char < 0) return;
    var el = document.querySelector('.ch[data-line="' + state.line + '"][data-char="' + state.char + '"]');
    if (el) moveHighlightRect(el, state.line);
  }

  function updateProgress() {
    if (!state.poem) return;
    var total = state.poem.lines.length;
    var li = state.line < 0 ? 0 : state.line;
    var pct = total ? (li / total) * 100 : 0;
    $('bar').style.width = pct + '%';
    var extra = state.loopMode === 'book3' && state.repeatTimes > 0
      ? ' · 已读 ' + state.repeatTimes + ' / 3 遍' : '';
    $('progress').textContent = (li + 1) + ' / ' + total + ' 句' + extra;
  }

  init();
})();
