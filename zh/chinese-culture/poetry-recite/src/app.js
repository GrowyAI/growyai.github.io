/* 古诗文朗读识字 —— 有预生成音频时走 <audio> + 逐字时间戳；否则回退 Web Speech API */
(function () {
  'use strict';

  // 六个板块：小学/初中/高中各有「必背古诗文」和「经典课文」（作者逝世 50 年以上的课文）
  var CORPORA = window.CORPORA || { primary: window.POEMS || [] };
  // 原文尚未可靠确认的篇目仍在数据中，但不进入列表、分组、循环和初始选中。
  var HIDDEN_IDS = {};
  (window.HIDDEN_IDS || []).forEach(function (id) { HIDDEN_IDS[id] = 1; });
  function isHidden(p) { return !!(p && HIDDEN_IDS[p.id]); }
  var CORPUS_LABELS = {
    primary: '小学·必背古诗文', prose: '小学·经典课文',
    junior: '初中·必背古诗文', juniorProse: '初中·经典课文',
    senior: '高中·必背古诗文', seniorProse: '高中·经典课文'
  };
  // 经典课文按学段自定义分组（小学 1-3 / 4-6 年级，初中按年级，高中按有数据的册次）；
  // 必背古诗文仍按原始册次筛选。
  var CLASSIC_CORPORA = { prose: 1, juniorProse: 1, seniorProse: 1 };
  // 超过 200 字符（含标点）的古文/文章自动进入长文模式；短诗词不会触及。
  // 数据可用 textMode:'short'/'poem' 显式关闭，或用 'long' 显式开启。
  var LONG_TEXT_MIN_CHARS = 200;
  var poems = CORPORA.primary || [];
  var $ = function (id) { return document.getElementById(id); };

  // 预生成音频清单；?noaudio=1 仅用于回归测试，强制走浏览器朗读
  var AUDIO = null;
  try {
    if (window.AUDIO_MANIFEST && window.AUDIO_MANIFEST.pieces &&
        /[?&]noaudio=1/.test(location.search) === false) AUDIO = window.AUDIO_MANIFEST;
  } catch (e) {}
  var audioEl = null;
  var audioSegment = null;
  var vernAudioEl = null;      // 「解说」标题旁喇叭：独立试听，不进正文循环
  var vernAloneToken = 0;

  var state = {
    poem: null,
    corpus: 'primary',
    stageFilter: null,
    line: -1,
    char: -1,
    playing: false,
    paused: false,
    loopMode: 'off',        // off | poem | book | book3
    repeatTimes: 0,         // 当前篇已读完的遍数（book3 用）
    showPinyin: false,
    readVern: false,       // 「读解说」开关，默认关
    vernReadFor: null,     // 本篇正文后是否已读过解说（每篇只读一次）
    pendingLine: null,     // 句间空隙暂停时记住下一句
    explainOpen: false,
    sentenceRanges: [],    // 长文本每段的句子区间 [{start,end}]，用于按句高亮
    rate: 0.8,
    voices: [],
    voice: null,
    timer: null,
    wakeLock: null,       // 屏幕常亮锁（移动端息屏会挂起语音合成）
    seq: 0,               // 朗读代次：停止/切篇后作废旧回调，防止插读
    estPerChar: 280,      // 每字估算毫秒，每句读完按实测时长校正
    lastHlLine: -1,
    anim: { phase: 'idle', raf: 0, start: 0, duration: 0, li: -1, from: null, to: null, pausedAt: 0 }
  };

  var CJK = /[\u3400-\u9fff]/;
  var PUNCT = /[，。！？；：、,.'"“”‘’（）()《》—…·]/;
  var EXPLAIN_KEY = 'growy-poetry-recite-explain-open';
  var READ_VERN_KEY = 'growy-poetry-recite-read-vern';
  var LOOP_KEY = 'growy-poetry-recite-loop-mode';
  // TTS 音频末尾常带 ~0.8s 静音；截断到末字后这点尾音，再加很短的句间间隔
  var LINE_TAIL_MS = 80;
  var LINE_GAP_MS = 80;
  // TTS 每段固定带约 350ms 首静音；从首个字幕起点前 40ms 开始播放。
  function audioStartMs(part) {
    var marks = part && part.marks;
    if (!marks || !marks.length) return 0;
    return Math.max(0, marks[0][0] - 40);
  }

  function escapeHtml(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function metaText(p, sep) {
    return [p.dynasty, p.author || '佚名'].filter(Boolean).join(sep || ' · ');
  }

  function introText(p) {
    return [p.title, p.dynasty, p.author || '佚名'].filter(Boolean).join('，') + '。';
  }

  function textCharCount(p) {
    if (!p || !p.lines) return 0;
    return p.lines.reduce(function (n, line) {
      return n + ((line && line.text) ? line.text.length : 0);
    }, 0);
  }

  function isLongText(p) {
    if (!p) return false;
    if (p.textMode === 'long') return true;
    if (p.textMode === 'short' || p.textMode === 'poem') return false;
    return textCharCount(p) > LONG_TEXT_MIN_CHARS;
  }

  // 把一段长文本切成句子区间；结束标点后若紧跟右引号，引号归入本句。
  function splitSentenceRanges(text) {
    var out = [], start = 0;
    for (var i = 0; i < text.length; i++) {
      var ch = text.charAt(i);
      if ('。！？；!?;'.indexOf(ch) >= 0) {
        var end = i + 1;
        while (end < text.length && '”’"\''.indexOf(text.charAt(end)) >= 0) end++;
        out.push({ start: start, end: end });
        start = end;
      }
    }
    if (start < text.length) out.push({ start: start, end: text.length });
    if (!out.length) out.push({ start: 0, end: text.length });
    return out;
  }

  // 标题 / 朝代作者上方的拼音：与正文逐字拼音同一套数据，按字对齐。
  function appendPinyinCells(target, chars, pys) {
    for (var i = 0; i < chars.length; i++) {
      var cell = document.createElement('span');
      cell.textContent = (pys && pys[i]) || '';
      target.appendChild(cell);
    }
  }

  function renderHeadPinyin(p) {
    var titlePy = $('titlePy');
    var authorPy = $('authorPy');
    titlePy.innerHTML = '';
    authorPy.innerHTML = '';
    if (p.titlePinyin && p.titlePinyin.length) {
      appendPinyinCells(titlePy, Array.from(p.title), p.titlePinyin);
    }
    if (p.dynastyPinyin && p.authorPinyin) {
      var chars = [];
      var pys = [];
      if (p.dynasty) {
        Array.from(p.dynasty).forEach(function (ch, i) {
          chars.push(ch); pys.push(p.dynastyPinyin[i] || '');
        });
      }
      if (p.dynasty && p.author) {
        Array.from(' · ').forEach(function (ch) { chars.push(ch); pys.push(''); });
      }
      var author = p.author || '佚名';
      Array.from(author).forEach(function (ch, i) {
        chars.push(ch); pys.push(p.authorPinyin[i] || '');
      });
      // 作者行字号只有 14px，逐字放拼音会挤在一起；用一整行带空格的拼音更清楚。
      authorPy.textContent = pys.filter(Boolean).join(' ');
    }
  }

  // 相邻两个字都有拼音时，后一个拼音必须排在前一个拼音之后。
  // 前一个字没有拼音、或当前字已换到下一视觉行，就正常居中；只做水平避让，不改字数和高亮。
  function layoutPinyinOverlaps() {
    var box = $('text');
    if (!box) return;
    var gap = 2;
    var lineBreakPx = 4;   // 拼音盒换行后的纵向落差远大于 4px
    Array.prototype.forEach.call(box.querySelectorAll('.line, .para'), function (row) {
      var prev = null;
      Array.prototype.forEach.call(row.querySelectorAll('.ch'), function (ch) {
        var py = ch.querySelector('.py');
        if (!py) { prev = null; return; }
        py.style.left = '';
        var b = py.getBoundingClientRect();
        var a = prev ? prev.getBoundingClientRect() : null;
        // 一个 .para 可能折成多个视觉行；行首字不该去躲上一行的拼音。
        if (a && b.top - a.top > lineBreakPx) {
          prev = null;
          a = null;
        }
        if (prev && state.showPinyin) {
          var shift = a.right + gap - b.left;
          if (shift > 0.5) {
            py.style.left = 'calc(50% + ' + (Math.round(shift * 10) / 10) + 'px)';
          }
        }
        prev = py;
      });
    });
  }

  // ---------- 初始化 ----------
  function init() {
    loadExplainState();
    loadReadVernState();
    loadLoopState();
    renderCorpusTabs();
    renderStageFilters();
    renderList();
    bindToolbar();
    loadVoices();
    if ('speechSynthesis' in window) {
      window.speechSynthesis.onvoiceschanged = loadVoices;
    } else {
      setHint('当前浏览器不支持语音朗读，请换用 Chrome / Edge / Safari。');
    }
    var first = visiblePoems()[0];
    if (first) selectPoem(first.id);
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(layoutPinyinOverlaps);
    }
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
  var CN_NUM = { '一': 1, '二': 2, '三': 3, '四': 4, '五': 5, '六': 6, '七': 7, '八': 8, '九': 9 };
  function stageRank(stage) {
    var m = /([一二三四五六七八九])年级(上|下)/.exec(stage || '');
    if (m) return CN_NUM[m[1]] * 2 + (m[2] === '上' ? 0 : 1);
    // 高中按 必修上/下 → 选择性必修上/中/下 → 选修 排序
    var s = stage || '';
    if (s.indexOf('必修上') === 0 && s.indexOf('选择性') !== 0) return 100;
    if (s.indexOf('必修下') === 0 && s.indexOf('选择性') !== 0) return 101;
    if (s.indexOf('选择性必修上') === 0) return 102;
    if (s.indexOf('选择性必修中') === 0) return 103;
    if (s.indexOf('选择性必修下') === 0) return 104;
    if (s.indexOf('选修') === 0) return 105;
    return 999;
  }

  // 经典课文的分组：小学按 1-3 / 4-6 年级，初中按年级（不分上下册），
  // 高中按册次但去掉「高中」前缀；必背古诗文沿用原始册次。
  var CLASSIC_GROUPS = {
    prose: function (stage) {
      var m = /([一二三四五六七八九])年级/.exec(stage || '');
      var g = m ? CN_NUM[m[1]] : 0;
      return g > 0 && g <= 3 ? '1-3年级' : '4-6年级';
    },
    juniorProse: function (stage) {
      var m = /([一二三四五六七八九])年级/.exec(stage || '');
      return m ? m[1] + '年级' : (stage || '其他');
    },
    seniorProse: function (stage) {
      return (stage || '').replace(/^高中/, '') || '其他';
    }
  };
  function isSearching() {
    return !!($('search') && $('search').value.trim());
  }
  function groupOf(p) {
    // 搜索态跨板块，分组标题用板块名；平时用当前板块的年级/册次分组
    if (isSearching()) return CORPUS_LABELS[corpusOf(p.id)] || '其他';
    var fn = CLASSIC_GROUPS[state.corpus];
    return fn ? fn(p.stage) : p.stage;
  }

  // 分组顺序按组内最早册次排，只列数据中实际出现的分组。
  function groupOrder() {
    var seen = {}, out = [];
    poems.slice().sort(function (a, b) {
      return stageRank(a.stage) - stageRank(b.stage);
    }).forEach(function (p) {
      if (isHidden(p)) return;
      var g = groupOf(p);
      if (g && !seen[g]) { seen[g] = 1; out.push(g); }
    });
    return out;
  }

  function renderCorpusTabs() {
    var box = $('corpora');
    if (!box) return;
    box.innerHTML = '';
    Object.keys(CORPORA).forEach(function (key) {
      var b = document.createElement('button');
      b.className = 'corpus-btn' + (key === state.corpus ? ' active' : '');
      b.textContent = CORPUS_LABELS[key] || key;
      b.dataset.corpus = key;
      b.onclick = function () { switchCorpus(key); };
      box.appendChild(b);
    });
  }

  function switchCorpus(key) {
    if (!CORPORA[key] || key === state.corpus) return;
    stopSpeech();
    state.corpus = key;
    poems = CORPORA[key];
    state.stageFilter = null;
    if ($('search')) $('search').value = '';
    renderCorpusTabs();
    renderStageFilters();
    renderList();
    var first = visiblePoems()[0];
    if (first) selectPoem(first.id);
  }

  // 正文/解说是否含搜索词：逐行 text + vernacular（白话讲解/总结），纯字符串匹配。
  function poemTextHas(p, q) {
    var lines = p.lines || [];
    for (var i = 0; i < lines.length; i++) {
      if ((lines[i].text || '').indexOf(q) >= 0) return true;
    }
    return (p.vernacular || '').indexOf(q) >= 0;
  }

  // 按 id 反查所属板块；搜索结果跨板块时用它定位和分组。
  function corpusOf(id) {
    var keys = Object.keys(CORPORA);
    for (var i = 0; i < keys.length; i++) {
      var arr = CORPORA[keys[i]] || [];
      for (var j = 0; j < arr.length; j++) {
        if (arr[j].id === id) return keys[i];
      }
    }
    return null;
  }

  // 当前可见列表：分组筛选 + 搜索，顺序与左侧列表一致。
  // 有搜索词时跨全部六个板块匹配（不限小学/初中/高中、不限必背/课文）；
  // 无搜索词时只看当前板块。循环也走这份列表。
  function visiblePoems() {
    var q = ($('search') ? $('search').value : '').trim();
    var group = state.stageFilter;
    var list, order;
    if (q) {
      list = [];
      Object.keys(CORPORA).forEach(function (key) {
        (CORPORA[key] || []).forEach(function (p) {
          if (isHidden(p)) return;
          // 匹配题名、作者、朝代，以及正文任意一行（可直接搜诗句/句子）
          if (p.title.indexOf(q) < 0 && (p.author || '').indexOf(q) < 0 &&
              (p.dynasty || '').indexOf(q) < 0 && !poemTextHas(p, q)) return;
          list.push(p);
        });
      });
      // 搜索结果按 板块顺序 → 册次 → id 排，稳定可预期；分组标题用板块名
      var corpusKeys = Object.keys(CORPORA);
      list.sort(function (a, b) {
        var d = corpusKeys.indexOf(corpusOf(a.id)) - corpusKeys.indexOf(corpusOf(b.id));
        if (d !== 0) return d;
        d = stageRank(a.stage) - stageRank(b.stage);
        return d !== 0 ? d : a.id.localeCompare(b.id);
      });
      return list;
    }
    list = poems.filter(function (p) {
      if (isHidden(p)) return false;
      if (group && groupOf(p) !== group) return false;
      return true;
    });
    order = groupOrder();
    list.sort(function (a, b) {
      var d = order.indexOf(groupOf(a)) - order.indexOf(groupOf(b));
      if (d !== 0) return d;
      d = stageRank(a.stage) - stageRank(b.stage);
      return d !== 0 ? d : a.id.localeCompare(b.id);
    });
    return list;
  }

  function renderStageFilters() {
    var box = $('stages');
    box.innerHTML = '';
    box.style.display = '';
    var groups = groupOrder();
    if (state.stageFilter && groups.indexOf(state.stageFilter) < 0) state.stageFilter = null;
    var all = document.createElement('button');
    all.className = 'stage-btn' + (state.stageFilter ? '' : ' active');
    all.textContent = '全部';
    all.onclick = function () {
      setActiveStage(this);
      state.stageFilter = null;
      renderList();
    };
    box.appendChild(all);
    groups.forEach(function (g) {
      var b = document.createElement('button');
      b.className = 'stage-btn' + (state.stageFilter === g ? ' active' : '');
      b.textContent = CLASSIC_CORPORA[state.corpus] ? g : g.replace('年级', '');
      b.dataset.stage = g;
      b.dataset.group = g;
      b.onclick = function () {
        setActiveStage(this);
        state.stageFilter = this.dataset.group;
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
    var list = visiblePoems();
    // 搜索态跨板块：年级/册次筛选不适用，隐藏分组栏
    if ($('stages')) $('stages').style.display = isSearching() ? 'none' : '';
    var box = $('list');
    box.innerHTML = '';
    if (!list.length) {
      box.innerHTML = '<div class="list-empty">没有匹配的篇目</div>';
      return;
    }
    var lastGroup = null;
    list.forEach(function (p) {
      var g = groupOf(p);
      if (g !== lastGroup) {
        var h = document.createElement('div');
        h.className = 'list-empty';
        h.style.padding = '12px 18px 4px';
        h.style.fontWeight = '600';
        h.style.color = 'var(--accent)';
        h.textContent = g;
        box.appendChild(h);
        lastGroup = g;
      }
      var d = document.createElement('div');
      d.className = 'poem-item' + (state.poem && state.poem.id === p.id ? ' active' : '');
      d.dataset.id = p.id;
      var t = document.createElement('span');
      t.className = 't';
      t.textContent = p.title;
      var a = document.createElement('span');
      a.className = 'a';
      a.textContent = metaText(p, '·');
      d.appendChild(t); d.appendChild(a);
      d.onclick = function () { selectPoem(p.id); };
      box.appendChild(d);
    });
  }

  // ---------- 选中与渲染 ----------
  function selectPoem(id) {
    stopSpeech();
    var p = poems.find(function (x) { return x.id === id; });
    // 搜索命中其它板块的篇目：把当前板块切过去，保证拼音/音频/分组按正确语料处理
    if (!p) {
      var key = corpusOf(id);
      if (key && CORPORA[key]) {
        state.corpus = key;
        poems = CORPORA[key];
        state.stageFilter = null;
        p = poems.find(function (x) { return x.id === id; });
        renderCorpusTabs();
      }
    }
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
    $('author').textContent = metaText(p);
    renderHeadPinyin(p);
    $('stage').textContent = p.stage;
    $('source').textContent = p.source;
    var box = $('text');
    var long = isLongText(p);
    box.classList.toggle('long-text', long);
    box.innerHTML = '';
    state.sentenceRanges = p.lines.map(function (line) {
      return long ? splitSentenceRanges(line.text) : [{ start: 0, end: line.text.length }];
    });
    var noteData = buildNoteMap(p);
    var rect = document.createElement('div');
    rect.id = 'hlrect';
    rect.className = 'hl-rect';
    box.appendChild(rect);
    state.lastHlLine = -1;
    p.lines.forEach(function (line, li) {
      var row = document.createElement('div');
      row.className = long ? 'para' : 'line';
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
        // 长文本只给关键点注音：数据里非目标字的拼音置 null，普通字不再铺满。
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
    renderImages(p);
    updateProgress();
    layoutPinyinOverlaps();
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

  function loadLoopState() {
    var saved = null;
    try { saved = localStorage.getItem(LOOP_KEY); } catch (e) {}
    if (['off', 'poem', 'book', 'book3'].indexOf(saved) >= 0) state.loopMode = saved;
    var select = $('loopMode');
    if (select) select.value = state.loopMode;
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

  // ---------- 正文下方配图：原比例一横排，不裁切 ----------
  var IMAGE_MAP = window.POEM_IMAGES || {};
  function renderImages(p) {
    var box = $('poemImages');
    if (!box) return;
    var list = IMAGE_MAP[p.id] || [];
    box.innerHTML = '';
    box.className = 'poem-images count-' + (list.length <= 5 ? list.length : 'many');
    box.style.display = list.length ? '' : 'none';
    list.forEach(function (it, i) {
      var img = document.createElement('img');
      img.src = it.src;
      img.alt = (p.title || '') + ' 配图 ' + (i + 1);
      if (it.w && it.h) { img.width = it.w; img.height = it.h; }
      box.appendChild(img);
    });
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
    // 长文本没有注释也没有解说时，整块面板隐藏，不留「暂无」空占位。
    var panel = $('explainPanel');
    if (panel) panel.style.display = (keys.length || vern) ? '' : 'none';
    var readBtn = $('readVern');
    if (readBtn) readBtn.style.display = vern ? '' : 'none';
    setExplainOpen(state.explainOpen, false);
  }

  // ---------- 屏幕常亮 ----------
  // 移动端锁屏会挂起 speechSynthesis；播放期间申请 Wake Lock 尽量阻止熄屏。
  // 不支持或被系统拒绝时静默降级，不影响朗读本身。
  function acquireWakeLock() {
    if (!('wakeLock' in navigator) || state.wakeLock) return;
    var p;
    try { p = navigator.wakeLock.request('screen'); } catch (e) { return; }
    if (!p || typeof p.then !== 'function') return;
    p.then(function (lock) {
      if (!state.playing || state.paused) {
        try { if (lock) lock.release(); } catch (e) {}
        return;
      }
      state.wakeLock = lock;
      if (lock && typeof lock.addEventListener === 'function') {
        lock.addEventListener('release', function () { state.wakeLock = null; });
      }
    }).catch(function () {});
  }

  function releaseWakeLock() {
    var lock = state.wakeLock;
    state.wakeLock = null;
    if (lock && typeof lock.release === 'function') {
      try { lock.release(); } catch (e) {}
    }
  }

  // ---------- 预生成音频（<audio> + 逐字时间戳） ----------
  function hasAudio(id) { return !!(AUDIO && AUDIO.pieces[id]); }
  function audioPiece() { return hasAudio(state.poem.id) ? AUDIO.pieces[state.poem.id] : null; }
  // 2026-12-10 用户定：免费档亲和女声三档听感整体 +0.2（方案B 0.8/1.0/1.2）；
  // 旧智宇 501003 音频保持原三档 0.6/0.8/1.0，不做改动。
  var FREE_TIER_BOOST = 0.2;
  function targetRate(base) {
    return state.rate + (base >= 1.0 ? FREE_TIER_BOOST : 0);
  }
  function audioRate(seg) {
    // 逐段归一化：旧智宇 0.8x / 新亲和女声 1.0x；落花生正文旧、总结新的混用按段取。
    // 播放倍率 = 目标听感 / 生成基准：智宇 0.8x 生成 × (0.8/0.8) = 0.8x 听感（不变）。
    var piece = audioPiece();
    var base = (seg && seg.baseRate) || (piece && piece.baseRate) || AUDIO.baseRate || 0.8;
    return Math.max(0.25, Math.min(2, targetRate(base) / base));
  }
  function logAudio(ev, detail) {
    if (window.__audioLog) window.__audioLog.push({ ev: ev, detail: detail });
  }

  function setMediaSession() {
    if (!('mediaSession' in navigator)) return;
    try {
      if (window.MediaMetadata && state.poem) {
        navigator.mediaSession.metadata = new MediaMetadata({
          title: state.poem.title,
          artist: metaText(state.poem),
          album: state.poem.stage
        });
      }
      navigator.mediaSession.playbackState = state.playing
        ? (state.paused ? 'paused' : 'playing') : 'none';
      if (!setMediaSession.bound) {
        setMediaSession.bound = true;
        navigator.mediaSession.setActionHandler('play', function () {
          if (state.playing && state.paused) resumeOrStart();
        });
        navigator.mediaSession.setActionHandler('pause', function () {
          if (state.playing && !state.paused) pauseSpeech();
        });
        navigator.mediaSession.setActionHandler('previoustrack', function () { playFrom(0); });
      }
    } catch (e) {}
  }

  function getAudioEl() {
    if (audioEl) return audioEl;
    audioEl = document.createElement('audio');
    audioEl.id = 'player';
    audioEl.preload = 'auto';
    audioEl.style.display = 'none';
    audioEl.addEventListener('ended', onAudioEnded);
    audioEl.addEventListener('error', onAudioError);
    document.body.appendChild(audioEl);
    window.__audioEl = audioEl;
    return audioEl;
  }

  function stopAudio() {
    audioSegment = null;
    if (!audioEl) return;
    try {
      audioEl.pause();
      audioEl.currentTime = 0;
      audioEl.removeAttribute('src');
      audioEl.load();
    } catch (e) {}
    setMediaSession();
  }

  function onAudioError() {
    var seg = audioSegment;
    if (!seg || seg.token !== state.seq) return;
    audioSegment = null;
    setHint('音频加载失败，已切换到浏览器朗读。');
    if (seg.kind === 'intro') speakIntro(seg.token);
    else if (seg.kind === 'line') speakLine(seg.li);
    else if (seg.kind === 'vern') speakVernacular(seg.token, function () { finishLoop(state.loopMode); });
  }

  function playAudioSegment(kind, li, partIdx, done) {
    var piece = audioPiece();
    if (!piece || !state.playing || state.paused) return;
    var seg = kind === 'intro' ? piece.intro
      : (kind === 'vern' ? piece.vern : piece.lines[li]);
    if (!seg || !seg.parts || partIdx >= seg.parts.length) {
      if (kind === 'intro') { playAudioSegment('line', 0, 0); return; }
      if (kind === 'line') { lineAudioDone(li || 0); return; }
      if (done) done();
      return;
    }
    var part = seg.parts[partIdx];
    var token = state.seq;
    audioSegment = {
      kind: kind, li: li || 0, partIdx: partIdx, token: token, done: done, part: part, seg: seg
    };
    var a = getAudioEl();
    a.src = part.file;
    a.playbackRate = audioRate(seg);
    var startSec = audioStartMs(part) / 1000;
    try { a.currentTime = startSec; } catch (e) {}
    logAudio('play', kind + ':' + (li || 0) + ':' + partIdx + ' ' + part.file);
    var pr = a.play();
    if (pr && typeof pr.catch === 'function') {
      pr.catch(function (e) { logAudio('playerror', String(e)); });
    }
    if (kind === 'line') {
      startAudioLineMotion(li || 0, partIdx, part, partIdx === seg.parts.length - 1);
    } else { stopMotion(); clearHighlight(); }
    setMediaSession();
  }

  function onAudioEnded() {
    var seg = audioSegment;
    if (!seg || seg.token !== state.seq || !state.playing) return;
    audioSegment = null;   // 同一段只消费一次，避免重复 ended 造成重播
    logAudio('ended', seg.kind + ':' + seg.li + ':' + seg.partIdx);
    if (seg.kind === 'intro') playAudioSegment('line', 0, 0);
    else if (seg.kind === 'line') playAudioSegment('line', seg.li, seg.partIdx + 1);
    else if (seg.kind === 'vern') {
      // 解说/总结按标点切成多个 part，必须逐段播完再回调，否则只播第一段
      if (seg.partIdx + 1 < seg.seg.parts.length) {
        playAudioSegment('vern', seg.li, seg.partIdx + 1, seg.done);
      } else {
        var d = seg.done;
        if (d) d();
      }
    }
  }

  function lineAudioDone(li) {
    var token = state.seq;
    audioSegment = null;
    setChar(li, (state.poem.lines[li].text || '').length - 1);
    if (li + 1 < state.poem.lines.length) {
      state.pendingLine = li + 1;
      startGapMotion(li, li + 1, LINE_GAP_MS);
      state.timer = setTimeout(function () {
        if (!state.playing || token !== state.seq || state.paused) return;
        state.pendingLine = null;
        playAudioSegment('line', li + 1, 0);
      }, LINE_GAP_MS);
    } else {
      finishPoem();
    }
  }

  function startAudioFrom(li) {
    state.playing = true;
    state.paused = false;
    $('play').textContent = '⏸ 暂停';
    acquireWakeLock();
    if (li === 0) playAudioSegment('intro', 0, 0);
    else playAudioSegment('line', li, 0);
  }

  function startAudioLineMotion(li, partIdx, part, isLastPart) {
    stopMotion();
    var a = state.anim;
    var marks = part.marks || [];
    a.phase = 'audio';
    a.li = li;
    a.partIdx = partIdx;
    a.marks = marks;
    a.offset = part.offset || 0;
    a.duration = part.duration || 1;
    a.cutoffMs = 0;
    if (isLastPart && marks.length) {
      a.cutoffMs = Math.min(a.duration, marks[marks.length - 1][1] + LINE_TAIL_MS);
    }
    a.start = performance.now();
    a.pausedAt = 0;
    a.raf = requestAnimationFrame(audioMotionStep);
  }

  function audioMotionStep() {
    var a = state.anim;
    if (!state.playing || state.paused || a.phase !== 'audio') { a.raf = 0; return; }
    var rate = audioEl ? audioEl.playbackRate : 1;
    var sourceMs = audioEl ? audioEl.currentTime * 1000 : 0;
    if (sourceMs > a.duration) sourceMs = a.duration;
    // 末字读完就不再等待 TTS 附带的长静音，直接进入句间过渡
    if (a.cutoffMs && sourceMs >= a.cutoffMs) {
      var seg = audioSegment;
      if (seg && seg.token === state.seq && seg.kind === 'line' && seg.partIdx === a.partIdx) {
        logAudio('trim', seg.kind + ':' + seg.li + ':' + seg.partIdx + ' ' +
          Math.round(sourceMs) + '/' + a.duration);
        if (audioEl) { try { audioEl.pause(); } catch (e) {} }
        onAudioEnded();
        return;
      }
    }
    var marks = a.marks || [];
    var idx = 0;
    for (var i = 0; i < marks.length; i++) {
      if (sourceMs < marks[i][1]) { idx = i; break; }
      idx = i;
    }
    var line = state.poem && state.poem.lines[a.li];
    var total = line ? Array.prototype.slice.call(line.text).length : 1;
    var gi = Math.min(total - 1, (a.offset || 0) + idx);
    var b = marks[idx] ? marks[idx][0] : 0;
    var e = marks[idx] ? marks[idx][1] : b + 200;
    var f = e > b ? Math.max(0, Math.min(1, (sourceMs - b) / (e - b))) : 0;
    if (isLongText(state.poem)) {
      // 长文本按句整块高亮，避免几百字逐字跳动。
      applyOverlay(sentenceRect(a.li, gi));
    } else {
      applyOverlay(lerpRect(charRect(a.li, gi), charRect(a.li, Math.min(total - 1, gi + 1)), f));
    }
    setActiveChar(a.li, gi);
    a.raf = requestAnimationFrame(audioMotionStep);
  }

  // ---------- 朗读控制 ----------
  function bindToolbar() {
    $('play').onclick = function () { if (state.playing && !state.paused) pauseSpeech(); else resumeOrStart(); };
    $('restart').onclick = function () { playFrom(0); };
    $('loopMode').onchange = function () {
      state.loopMode = this.value;
      state.repeatTimes = 0;
      try { localStorage.setItem(LOOP_KEY, state.loopMode); } catch (e) {}
    };
    $('pinyin').onclick = function () {
      state.showPinyin = !state.showPinyin;
      document.body.classList.toggle('show-pinyin', state.showPinyin);
      this.classList.toggle('on', state.showPinyin);
      layoutPinyinOverlaps();
      repositionHighlight();
    };
    $('readVern').classList.toggle('on', state.readVern);
    $('readVern').onclick = function () {
      state.readVern = !state.readVern;
      this.classList.toggle('on', state.readVern);
      try { localStorage.setItem(READ_VERN_KEY, state.readVern ? '1' : '0'); } catch (e) {}
    };
    $('rate').onchange = function () {
      state.rate = parseFloat(this.value);
      if (audioEl && audioSegment) {
        audioEl.playbackRate = audioRate(audioSegment.seg);
        logAudio('rate', String(audioEl.playbackRate));
        if (state.anim.phase === 'audio') state.anim.raf = requestAnimationFrame(audioMotionStep);
      }
    };
    $('explainToggle').onclick = function () { setExplainOpen(!state.explainOpen, true); };
    $('vernSpeak').onclick = function () {
      if (this.classList.contains('on')) stopVernAlone();
      else playVernAlone();
    };
    $('search').oninput = renderList;
    window.addEventListener('resize', function () {
      repositionHighlight();
      layoutPinyinOverlaps();
    });
    // 切后台时浏览器会自动释放锁，切回来且仍在播放则重新申请
    document.addEventListener('visibilitychange', function () {
      if (document.visibilityState === 'visible') {
        if (state.playing && !state.paused) acquireWakeLock();
      } else {
        releaseWakeLock();
      }
    });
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
      // 若在句间空隙暂停，下一句还没启动；继续时接上它，而不是恢复一个不存在的音频段
      if (state.pendingLine !== null && !audioSegment) {
        var nextLine = state.pendingLine;
        state.pendingLine = null;
        clearTimeout(state.timer);
        if (AUDIO) playAudioSegment('line', nextLine, 0);
        else speakLine(nextLine);
        acquireWakeLock();
        setMediaSession();
        $('play').textContent = '⏸ 暂停';
        return;
      }
      var a = state.anim;
      if (a.phase === 'audio') {
        a.pausedAt = 0;
        a.raf = requestAnimationFrame(audioMotionStep);
      } else if (a.phase !== 'idle' && a.pausedAt) {
        a.start += performance.now() - a.pausedAt;  // 补偿暂停时长，进度不跳
        a.pausedAt = 0;
        a.raf = requestAnimationFrame(motionStep);
      }
      if (audioSegment && audioEl) {
        var pr = audioEl.play();
        if (pr && typeof pr.catch === 'function') pr.catch(function () {});
        logAudio('resume', '');
      } else if ('speechSynthesis' in window) {
        window.speechSynthesis.resume();
      }
      acquireWakeLock();
      setMediaSession();
      $('play').textContent = '⏸ 暂停';
      return;
    }
    startFrom(state.line >= 0 ? state.line : 0);
  }

  function pauseSpeech() {
    state.paused = true;
    releaseWakeLock();
    if (state.anim.phase !== 'idle') state.anim.pausedAt = performance.now();
    if (audioSegment && audioEl) {
      audioEl.pause();
      logAudio('pause', '');
    } else if ('speechSynthesis' in window) {
      window.speechSynthesis.pause();
    }
    setMediaSession();
    $('play').textContent = '▶ 继续';
  }

  function stopSpeech() {
    stopVernAlone();   // 换篇/重播时停掉喇叭试听
    releaseWakeLock();
    state.seq += 1;
    state.playing = false;
    state.paused = false;
    stopAudio();
    // 停止后回到篇首：否则"不循环"读完后再次播放会从最后一句开始
    state.line = -1;
    state.char = -1;
    state.pendingLine = null;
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

  // 一篇读完：先按需读一次解说，再按循环模式停止、重读本篇或切到当前列表下一篇
  function finishPoem() {
    var mode = state.loopMode;
    var seq = state.seq;
    if (state.readVern && state.poem && state.poem.vernacular &&
        state.vernReadFor !== state.poem.id) {
      state.vernReadFor = state.poem.id;
      var piece = audioPiece();
      if (piece && piece.vern) {
        playAudioSegment('vern', 0, 0, function () {
          if (seq === state.seq && state.playing) finishLoop(mode);
        });
      } else {
        speakVernacular(seq, function () {
          if (seq === state.seq && state.playing) finishLoop(mode);
        });
      }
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
    var list = visiblePoems();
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
    if (hasAudio(state.poem.id)) { startAudioFrom(li); return; }
    state.playing = true;
    state.paused = false;
    $('play').textContent = '⏸ 暂停';
    acquireWakeLock();
    var seq = state.seq;
    // 每篇正文前先读一次「标题，朝代，作者。」；UI 不显示这行字，避免与正文重复
    if (li === 0) speakIntro(seq);
    else speakLine(li);
  }

  function speakIntro(seq) {
    var p = state.poem;
    var text = introText(p);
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

  // 「解说」标题旁喇叭：单独试听解说，不进正文循环、不驱动正文高亮。
  function stopVernAlone() {
    vernAloneToken += 1;
    if (vernAudioEl) {
      try {
        vernAudioEl.pause();
        vernAudioEl.removeAttribute('src');
        vernAudioEl.load();
      } catch (e) {}
    }
    var btn = $('vernSpeak');
    if (btn) btn.classList.remove('on');
  }

  function playVernAlone() {
    if (!state.poem || !state.poem.vernacular) return;
    stopSpeech();                 // 停正文，避免两路音频同时响
    var token = ++vernAloneToken;
    var btn = $('vernSpeak');
    if (btn) btn.classList.add('on');
    var text = state.poem.vernacular;
    var piece = audioPiece();
    var seg = piece && piece.vern;
    if (seg && seg.parts && seg.parts.length) {
      var el = vernAudioEl || (vernAudioEl = (function () {
        var a = document.createElement('audio');
        a.id = 'vernPlayer'; a.preload = 'auto'; a.style.display = 'none';
        document.body.appendChild(a);
        return a;
      })());
      var i = 0;
      function nextPart() {
        if (token !== vernAloneToken) return;
        if (i >= seg.parts.length) { stopVernAlone(); return; }
        var part = seg.parts[i++];
        el.onended = nextPart;
        el.onerror = function () {
          if (token !== vernAloneToken) return;
          // 预生成音频加载失败 → 浏览器朗读兜底
          speakVernAloneFallback(token, text);
        };
        el.src = part.file;
        el.playbackRate = audioRate(seg);
        try { el.currentTime = audioStartMs(part) / 1000; } catch (e) {}
        var pr = el.play();
        if (pr && typeof pr.catch === 'function') {
          pr.catch(function () { if (token === vernAloneToken) speakVernAloneFallback(token, text); });
        }
      }
      nextPart();
    } else {
      speakVernAloneFallback(token, text);
    }
  }

  function speakVernAloneFallback(token, text) {
    if (token !== vernAloneToken || !('speechSynthesis' in window)) {
      stopVernAlone(); return;
    }
    var u = new SpeechSynthesisUtterance(text);
    u.lang = 'zh-CN';
    u.rate = state.rate;
    if (state.voice) u.voice = state.voice;
    u.onend = function () { if (token === vernAloneToken) stopVernAlone(); };
    u.onerror = function () { if (token === vernAloneToken) stopVernAlone(); };
    window.speechSynthesis.speak(u);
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
        state.pendingLine = li + 1;
        startGapMotion(li, li + 1, LINE_GAP_MS);
        state.timer = setTimeout(function () {
          if (!state.playing || state.paused) return;
          state.pendingLine = null;
          speakLine(li + 1);
        }, LINE_GAP_MS);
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

  function sentenceIndexFor(li, ci) {
    var ranges = state.sentenceRanges[li] || [];
    for (var i = 0; i < ranges.length; i++) {
      if (ci >= ranges[i].start && ci < ranges[i].end) return i;
    }
    return Math.max(0, ranges.length - 1);
  }

  // 长文本按句高亮：只取当前字所在视觉行内的句子范围，跨行句子不会铺满整段。
  function sentenceRect(li, ci) {
    var ranges = state.sentenceRanges[li] || [];
    var s = ranges[sentenceIndexFor(li, ci)];
    if (!s) return charRect(li, ci);
    var cur = charRect(li, ci);
    var left = cur ? cur.left : 0, right = cur ? cur.left + cur.width : 0;
    var top = cur ? cur.top : 0, bottom = cur ? cur.top + cur.height : 0;
    for (var i = s.start; i < s.end; i++) {
      var r = charRect(li, i);
      if (!r || (cur && Math.abs(r.top - cur.top) > 4)) continue;
      left = Math.min(left, r.left);
      right = Math.max(right, r.left + r.width);
      top = Math.min(top, r.top);
      bottom = Math.max(bottom, r.top + r.height);
    }
    return { left: left, top: top, width: Math.max(1, right - left), height: Math.max(1, bottom - top) };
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
    if (!state.playing || state.paused || a.phase === 'idle' || a.phase === 'audio') { a.raf = 0; return; }
    // rAF 的 now 可能早于 performance.now() 起点，钳到 [0,1] 避免负索引。
    var t = a.duration > 0 ? Math.max(0, Math.min(1, (now - a.start) / a.duration)) : 1;
    if (a.phase === 'line') {
      if (isLongText(state.poem)) {
        var ranges = state.sentenceRanges[a.li] || [];
        var m = ranges.length;
        if (m > 0) {
          var spos = t * (m - 1);
          var s0 = Math.floor(spos), s1 = Math.min(s0 + 1, m - 1);
          applyOverlay(lerpRect(sentenceRect(a.li, ranges[s0].start),
                                sentenceRect(a.li, ranges[s1].start), spos - s0));
          setActiveChar(a.li, ranges[s0].start);
        }
      } else {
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
    var long = isLongText(state.poem);
    startMotion('gap', duration, {
      li: toLi,
      from: long ? sentenceRect(fromLi, n - 1) : charRect(fromLi, n - 1),
      to: long ? sentenceRect(toLi, 0) : charRect(toLi, 0)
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
    if (state.line >= 0 && state.char >= 0) {
      applyOverlay(isLongText(state.poem)
        ? sentenceRect(state.line, state.char)
        : charRect(state.line, state.char));
    }
  }

  function updateProgress() {
    if (!state.poem) return;
    var total = state.poem.lines.length;
    var li = state.line < 0 ? 0 : state.line;
    var pct = total ? (li / total) * 100 : 0;
    $('bar').style.width = pct + '%';
    var extra = state.loopMode === 'book3' && state.repeatTimes > 0
      ? ' · 已读 ' + state.repeatTimes + ' / 3 遍' : '';
    $('progress').textContent = (li + 1) + ' / ' + total + (isLongText(state.poem) ? ' 段' : ' 句') + extra;
  }

  init();
})();
