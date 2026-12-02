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
    readVern: false,       // 「读解说」开关，默认关
    vernReadFor: null,     // 本篇正文后是否已读过解说（每篇只读一次）
    explainOpen: false,
    rate: 0.7,
    voices: [],
    voice: null,
    timer: null,
    seq: 0,               // 朗读代次：停止/切篇后作废旧回调，防止插读
    estPerChar: 280,      // 每字估算毫秒，每句读完按实测时长校正
    lastHlLine: -1,
    anim: { phase: 'idle', raf: 0, start: 0, duration: 0, li: -1, from: null, to: null, pausedAt: 0 }
  };

  var CJK = /[\u3400-\u9fff]/;
  var PUNCT = /[，。！？；：、,.'"“”‘’（）()《》—…·]/;
  var EXPLAIN_KEY = 'growy-poetry-recite-explain-open';
  var READ_VERN_KEY = 'growy-poetry-recite-read-vern';

  function escapeHtml(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  // ---------- 初始化 ----------
  function init() {
    loadExplainState();
    loadReadVernState();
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
    state.vernReadFor = null;   // 换篇后可再读一次解说
    Array.prototype.forEach.call(document.querySelectorAll('.poem-item'), function (el) {
      el.classList.toggle('active', el.dataset.id === id);
    });
    renderPoem(p);
  }

  // 每篇每词只出现一次；marks 只给首字（用于点击释义），spans 覆盖整个词（用于连续下划线）
  function buildNoteMap(p) {
    var result = { marks: {}, spans: {} };
    if (!p.notes) return result;
    var keys = Object.keys(p.notes).filter(function (k) { return !!k; });
    keys.sort(function (a, b) { return b.length - a.length; });
    var used = {};
    p.lines.forEach(function (line, li) {
      var text = line.text;
      for (var ci = 0; ci < text.length; ci++) {
        var matched = null;
        for (var ki = 0; ki < keys.length; ki++) {
          var k = keys[ki];
          if (used[k]) continue;
          if (text.substr(ci, k.length) === k) { matched = k; break; }
        }
        if (matched) {
          result.marks[li + ':' + ci] = { word: matched, meaning: p.notes[matched] };
          for (var j = 0; j < matched.length; j++) {
            result.spans[li + ':' + (ci + j)] =
              matched.length === 1 ? 'single' : (j === 0 ? 'first' : (j === matched.length - 1 ? 'last' : 'mid'));
          }
          used[matched] = true;
          ci += matched.length - 1;
        }
      }
    });
    return result;
  }

  function renderPoem(p) {
    $('title').textContent = p.title;
    $('author').textContent = p.dynasty + ' · ' + (p.author || '佚名');
    $('stage').textContent = p.stage;
    $('source').textContent = p.source;
    var box = $('text');
    box.innerHTML = '';
    var noteData = buildNoteMap(p);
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
        var key = li + ':' + ci;
        var note = noteData.marks[key];
        var role = noteData.spans[key];
        var s = document.createElement('span');
        s.className = 'ch' + (CJK.test(ch) ? '' : ' punct') +
          (role ? ' note-seg note-' + role : '') + (note ? ' has-note' : '');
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
          s.onclick = function (e) { e.stopPropagation(); showNote(note, s); };
        }
        row.appendChild(s);
      });
      box.appendChild(row);
    });
    renderExplain(p);
    updateProgress();
    setHint('');
  }

  function showNote(note, el) {
    var pop = $('notepop');
    if (!note) { pop.style.display = 'none'; return; }
    pop.innerHTML = '<span class="close">×</span><b>' + escapeHtml(note.word) + '</b>：' + escapeHtml(note.meaning);
    pop.querySelector('.close').onclick = function () { pop.style.display = 'none'; };
    var r = el.getBoundingClientRect();
    pop.style.left = Math.min(r.left, window.innerWidth - 280) + 'px';
    pop.style.top = (r.bottom + 6) + 'px';
    pop.style.display = 'block';
  }

  function loadReadVernState() {
    var saved = null;
    try { saved = localStorage.getItem(READ_VERN_KEY); } catch (e) {}
    state.readVern = saved === '1';
  }

  // ---------- 正文下方：词语注释 + 大白话（收起状态跨篇保留） ----------
  function loadExplainState() {
    var saved = null;
    try { saved = localStorage.getItem(EXPLAIN_KEY); } catch (e) {}
    state.explainOpen = saved === '1';
  }

  function setExplainOpen(open, persist) {
    state.explainOpen = !!open;
    var panel = $('explainPanel');
    if (panel) panel.classList.toggle('open', state.explainOpen);
    if (persist) {
      try { localStorage.setItem(EXPLAIN_KEY, state.explainOpen ? '1' : '0'); } catch (e) {}
    }
  }

  function renderExplain(p) {
    var notes = p.notes || {};
    var keys = Object.keys(notes).filter(function (k) { return !!k && !!notes[k]; });
    var notesEl = $('explainNotes');
    if (notesEl) {
      notesEl.innerHTML = keys.length
        ? keys.map(function (k) {
            return '<span class="ni"><b>' + escapeHtml(k) + '</b>：' + escapeHtml(notes[k]) + '</span>';
          }).join('')
        : '（本篇暂无词语注释）';
    }
    var vern = p.vernacular || '';
    var vernEl = $('explainVernacular');
    var vernSection = $('explainVernSection');
    if (vernEl) vernEl.textContent = vern;
    if (vernSection) vernSection.style.display = vern ? '' : 'none';
    setExplainOpen(state.explainOpen, false);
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
    $('readVern').classList.toggle('on', state.readVern);
    $('readVern').onclick = function () {
      state.readVern = !state.readVern;
      this.classList.toggle('on', state.readVern);
      try { localStorage.setItem(READ_VERN_KEY, state.readVern ? '1' : '0'); } catch (e) {}
    };
    $('rate').onchange = function () { state.rate = parseFloat(this.value); };
    $('explainToggle').onclick = function () { setExplainOpen(!state.explainOpen, true); };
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
      var a = state.anim;
      if (a.phase !== 'idle' && a.pausedAt) {
        a.start += performance.now() - a.pausedAt;  // 补偿暂停时长，进度不跳
        a.pausedAt = 0;
        a.raf = requestAnimationFrame(motionStep);
      }
      if ('speechSynthesis' in window) window.speechSynthesis.resume();
      $('play').textContent = '⏸ 暂停';
      return;
    }
    startFrom(state.line >= 0 ? state.line : 0);
  }

  function pauseSpeech() {
    state.paused = true;
    if (state.anim.phase !== 'idle') state.anim.pausedAt = performance.now();
    if ('speechSynthesis' in window) window.speechSynthesis.pause();
    $('play').textContent = '▶ 继续';
  }

  function stopSpeech() {
    state.seq += 1;
    state.playing = false;
    state.paused = false;
    // 停止后回到篇首：否则"不循环"读完后再次播放会从最后一句开始
    state.line = -1;
    state.char = -1;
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

  // 一篇读完：先按需读一次解说，再按循环模式停止、重读本篇或切到同册下一篇
  function finishPoem() {
    var mode = state.loopMode;
    var seq = state.seq;
    if (state.readVern && state.poem && state.poem.vernacular &&
        state.vernReadFor !== state.poem.id) {
      state.vernReadFor = state.poem.id;
      speakVernacular(seq, function () {
        if (seq === state.seq && state.playing) finishLoop(mode);
      });
      return;
    }
    finishLoop(mode);
  }

  function finishLoop(mode) {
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
    var seq = state.seq;
    // 每篇正文前先读一次「标题，朝代，作者。」；UI 不显示这行字，避免与正文重复
    if (li === 0) speakIntro(seq);
    else speakLine(li);
  }

  function speakIntro(seq) {
    var p = state.poem;
    var text = p.title + '，' + (p.dynasty || '') + '，' + (p.author || '') + '。';
    var u = new SpeechSynthesisUtterance(text);
    u.lang = 'zh-CN';
    u.rate = state.rate;
    if (state.voice) u.voice = state.voice;
    var proceed = function () {
      if (seq !== state.seq || !state.playing) return;
      speakLine(0);
    };
    u.onend = proceed;
    u.onerror = function (e) {
      if (e.error === 'interrupted' || e.error === 'canceled') return;
      proceed();  // 引擎读不出题注时仍继续正文，不让朗读卡住
    };
    if ('speechSynthesis' in window) window.speechSynthesis.speak(u);
    else proceed();
  }

  // 正文之后朗读本篇大白话解说；不驱动正文高亮，读完后才继续循环逻辑
  function speakVernacular(seq, done) {
    var text = (state.poem && state.poem.vernacular) || '';
    if (!text) { done(); return; }
    var u = new SpeechSynthesisUtterance(text);
    u.lang = 'zh-CN';
    u.rate = state.rate;
    if (state.voice) u.voice = state.voice;
    u.onend = function () { if (seq === state.seq && state.playing) done(); };
    u.onerror = function (e) {
      if (e.error === 'interrupted' || e.error === 'canceled') return;
      if (seq === state.seq && state.playing) done();
    };
    if ('speechSynthesis' in window) window.speechSynthesis.speak(u);
    else done();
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

    state._firstBoundaryAt = null;
    var startAt = Date.now();
    var chars = Array.prototype.slice.call(text);
    var cjkCount = chars.filter(function (c) { return CJK.test(c); }).length || 1;
    var est = Math.max(1200, cjkCount * state.estPerChar / state.rate);

    // boundary 只用于校准后续句的估算时长，不驱动视觉位置
    u.onboundary = function (e) {
      if (!state.playing || state.paused || state._firstBoundaryAt) return;
      var ci = e.charIndex;
      if (typeof ci !== 'number' || ci <= 0 || ci >= chars.length) return;
      state._firstBoundaryAt = Date.now();
      var elapsed = state._firstBoundaryAt - startAt;
      if (elapsed > 200) {
        var per = Math.round(elapsed * state.rate / ci);
        state.estPerChar = Math.max(120, Math.min(500, per));
      }
    };

    u.onend = function () {
      if (!state.playing || state.paused) return;
      var actual = Date.now() - startAt;
      if (actual > 400) {
        var per = Math.round(actual * state.rate / cjkCount);
        state.estPerChar = Math.max(120, Math.min(500, per));
      }
      setChar(li, chars.length - 1);
      if (li + 1 < state.poem.lines.length) {
        startGapMotion(li, li + 1, 260);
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
    startLineMotion(li, est);
  }

  // ---------- 高亮：按字符数比例匀速连续移动的圆角矩形 ----------
  function stopMotion() {
    var a = state.anim;
    if (a.raf) cancelAnimationFrame(a.raf);
    a.raf = 0;
    a.phase = 'idle';
    a.pausedAt = 0;
  }

  function charRect(li, ci) {
    var host = $('text');
    var el = document.querySelector('.ch[data-line="' + li + '"][data-char="' + ci + '"]');
    if (!host || !el) return null;
    var er = el.getBoundingClientRect();
    var hr = host.getBoundingClientRect();
    return {
      left: er.left - hr.left - 3, top: er.top - hr.top - 3,
      width: er.width + 6, height: er.height + 6
    };
  }

  function lerpRect(a, b, t) {
    if (!a) return b;
    if (!b) return a;
    return {
      left: a.left + (b.left - a.left) * t,
      top: a.top + (b.top - a.top) * t,
      width: a.width + (b.width - a.width) * t,
      height: a.height + (b.height - a.height) * t
    };
  }

  function applyOverlay(r) {
    var rect = $('hlrect');
    if (!rect || !r) return;
    rect.style.left = r.left + 'px';
    rect.style.top = r.top + 'px';
    rect.style.width = r.width + 'px';
    rect.style.height = r.height + 'px';
    rect.classList.add('on');
  }

  function setActiveChar(li, ci) {
    if (ci === state.char && li === state.line) return;
    Array.prototype.forEach.call(document.querySelectorAll('.ch.active'), function (el) {
      el.classList.remove('active');
    });
    var el = document.querySelector('.ch[data-line="' + li + '"][data-char="' + ci + '"]');
    if (el) el.classList.add('active');
    state.char = ci;
    state.line = li;
    updateProgress();
  }

  // 兼容旧调用：只更新状态标记，视觉位置交给匀速动画
  function setChar(li, ci) { setActiveChar(li, ci); }

  function motionStep(now) {
    var a = state.anim;
    if (!state.playing || state.paused || a.phase === 'idle') { a.raf = 0; return; }
    var t = a.duration > 0 ? Math.min(1, (now - a.start) / a.duration) : 1;
    if (a.phase === 'line') {
      var line = state.poem && state.poem.lines[a.li];
      var n = line ? Array.prototype.slice.call(line.text).length : 0;
      if (n > 0) {
        var pos = t * (n - 1);
        var i0 = Math.floor(pos), i1 = Math.min(i0 + 1, n - 1);
        var f = pos - i0;
        // 相邻字符之间线性插值，整句按时间匀速扫过
        applyOverlay(lerpRect(charRect(a.li, i0), charRect(a.li, i1), f));
        setActiveChar(a.li, f < 0.5 ? i0 : i1);
      }
    } else if (a.phase === 'gap') {
      applyOverlay(lerpRect(a.from, a.to, t));
    }
    if (t < 1) {
      a.raf = requestAnimationFrame(motionStep);
    } else {
      a.raf = 0;
      a.phase = 'idle';
    }
  }

  function startMotion(phase, duration, extra) {
    stopMotion();
    var a = state.anim;
    a.phase = phase;
    a.start = performance.now();
    a.duration = Math.max(1, duration);
    if (extra) { a.li = extra.li; a.from = extra.from || null; a.to = extra.to || null; }
    a.raf = requestAnimationFrame(motionStep);
  }

  function startLineMotion(li, duration) {
    startMotion('line', duration, { li: li, from: null, to: null });
  }

  function startGapMotion(fromLi, toLi, duration) {
    var n = state.poem ? Array.prototype.slice.call(state.poem.lines[fromLi].text).length : 1;
    startMotion('gap', duration, {
      li: toLi,
      from: charRect(fromLi, n - 1),
      to: charRect(toLi, 0)
    });
  }

  function clearHighlight() {
    stopMotion();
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

  function repositionHighlight() {
    // 逐帧读取 DOM 矩形，切换拼音/词语或窗口缩放后下一帧自动适配
    if (state.anim.phase !== 'idle') return;
    if (state.line >= 0 && state.char >= 0) applyOverlay(charRect(state.line, state.char));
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
