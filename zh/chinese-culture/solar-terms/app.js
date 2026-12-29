(function () {
  'use strict';

  var DATA = window.SOLAR_TERM_UI_DATA;
  var AUDIO = window.SOLAR_TERM_AUDIO || null;
  var AUDIO_TERMS = (AUDIO && AUDIO.terms) || {};
  var app = document.getElementById('app');
  var live = document.getElementById('live');

  if (!DATA || !DATA.terms) {
    app.innerHTML = '<div class="wrap"><p class="empty">无法加载数据。请通过本地静态服务器打开本页面，并确认 ui-data.js 存在。</p></div>';
    return;
  }

  var TERMS = DATA.terms.slice().sort(function (a, b) { return a.order - b.order; });
  var BY_ID = {};
  TERMS.forEach(function (t) { BY_ID[t.id] = t; });

  // One representative illustration per season for the home intro card.
  var INTRO_TERM_IDS = ['jingzhe', 'xiazhi', 'hanlu', 'xiaoxue'];

  var I18N = {
    title: { zh: '二十四节气', en: 'The 24 Solar Terms' },
    subtitle: {
      zh: '一起来用中英文认识四季的变化。搜一搜、读一读，再挑战一下。',
      en: 'Let’s explore how the four seasons change, in Chinese and English. Search, read, challenge.'
    },
    introTitle: { zh: '二十四节气是什么？', en: 'What Are the 24 Solar Terms?' },
    aboutTitle: { zh: '二十四节气是什么？', en: 'What Are the 24 Solar Terms?' },
    aboutSections: [
      {
        zhTitle: '概述', enTitle: 'Overview',
        zh: '二十四节气是中国人理解自然、安排生活的传统智慧，已被列入联合国教科文组织人类非物质文化遗产代表作名录。它很贴近每个人的生活，讲述一年里大自然的细微变化；这种对自然的觉察，古今中外都是相通的。',
        en: 'The 24 solar terms are a traditional Chinese wisdom for understanding nature and planning life. UNESCO has listed them as Intangible Cultural Heritage of Humanity. They are close to everyone’s life. They tell the small changes in nature during a year. People in the past and today, in China and other countries, can all notice these changes.'
      },
      {
        zhTitle: '由来', enTitle: 'Where They Come From',
        zh: '很久以前，中国人通过观察太阳、天气、草木和农事，慢慢总结出二十四节气。它最早主要帮农民安排播种、管理和收割，后来也成了大家顺应季节变化安排生活、饮食和节日的参考。',
        en: 'Long ago, Chinese people watched the sun, the weather, plants, and farm work. Little by little, they summed up the 24 solar terms. At first, they mainly helped farmers plan sowing, caring for crops, and harvesting. Later, they also helped people plan life, food, and festivals as the seasons change.'
      },
      {
        zhTitle: '划分', enTitle: 'How They Are Divided',
        zh: '一年分为24个节气，每个节气约15天。每个季节有6个节气，每个月约有两个节气。每个节气还进一步分成“三候”，每候五天。',
        en: 'A year has 24 solar terms. Each one lasts about 15 days. Each season has 6 solar terms. Each month has about 2 solar terms. Each solar term is also divided into three “periods.” Each period lasts five days.'
      }
    ],
    songTitle: { zh: '二十四节气歌', en: 'The Solar Terms Rhyme' },
    search: { zh: '搜节气，也可以搜正文里的词，比如 饺子 / dumpling', en: 'Search a term or a word inside, e.g. 饺子 / dumpling' },
    all: { zh: '全部', en: 'All' },
    spring: { zh: '春', en: 'Spring' },
    summer: { zh: '夏', en: 'Summer' },
    autumn: { zh: '秋', en: 'Autumn' },
    winter: { zh: '冬', en: 'Winter' },
    continueLabel: { zh: '接着学：', en: 'Continue: ' },
    emptyTitle: { zh: '没有找到节气', en: 'No solar term found' },
    emptyHint: { zh: '换个关键词，或点季节筛选看看。', en: 'Try another keyword or a season filter.' },
    back: { zh: '←', en: '←' },
    backHomeAria: { zh: '返回首页', en: 'Back to home' },
    backTermsAria: { zh: '返回全部节气', en: 'Back to all terms' },
    prevTerm: { zh: '上一个节气', en: 'Previous term' },
    nextTerm: { zh: '下一个节气', en: 'Next term' },
    readRow: { zh: '朗读这个词', en: 'Read this word' },
    learn: { zh: '学一学', en: 'Learn' },
    challenge: { zh: '小挑战', en: 'Challenge' },
    modeAligned: { zh: '中英对照', en: 'Aligned' },
    modeZh: { zh: '仅中文', en: 'Chinese' },
    modeEn: { zh: '仅英文', en: 'English' },
    modeGlossary: { zh: '词汇表', en: 'Glossary' },
    play: { zh: '朗读全文', en: 'Read all' },
    pause: { zh: '暂停', en: 'Pause' },
    resume: { zh: '继续', en: 'Resume' },
    restart: { zh: '重头播放', en: 'From start' },
    stop: { zh: '停止', en: 'Stop' },
    rate: { zh: '语速', en: 'Speed' },
    rateSlow: { zh: '慢', en: 'Slow' },
    rateNormal: { zh: '中', en: 'Normal' },
    rateFast: { zh: '快', en: 'Fast' },
    speechTip: { zh: '点任意一段文字即可听它；再点一次停止。', en: 'Tap any paragraph to hear it; tap again to stop.' },
    noAudio: { zh: '音频文件未找到，请确认 audio 目录与 audio-manifest.js 已一起部署。', en: 'Audio files are missing. Check the audio folder and audio-manifest.js.' },
    readDone: { zh: '朗读完成', en: 'Finished reading' },
    paused: { zh: '已暂停', en: 'Paused' },
    resumed: { zh: '继续朗读', en: 'Resumed' },
    source: { zh: '查看原文', en: 'Source' },
    challengeIntro: { zh: '3 道小题，选完再提交。答错也没关系。', en: 'Three quick questions. Choose, then submit. It is fine to get one wrong.' },
    badgeWhy: { zh: '名称释义', en: 'Name' },
    badgePentad: { zh: '三候', en: 'Pentads' },
    badgeCustom: { zh: '习俗', en: 'Customs' },
    submit: { zh: '提交答案', en: 'Submit' },
    submitted: { zh: '已作答', en: 'Answered' },
    correct: { zh: '答对了！', en: 'Correct!' },
    incorrect: { zh: '再看看原文', en: 'Not quite' },
    backToText: { zh: '回原文看看', en: 'See in the text' },
    next: { zh: '学下一个节气', en: 'Next term' },
    retry: { zh: '再试一次', en: 'Try again' },
    summaryTitle: { zh: '完成啦！', en: 'Well done!' },
    chooseFirst: { zh: '先选一个答案再提交。', en: 'Choose an answer first.' }
  };

  var MODES = ['aligned', 'zh', 'en', 'glossary'];
  var RATE_OPTIONS = [0.9, 1.1, 1.4];
  var RATE_KEYS = ['rateSlow', 'rateNormal', 'rateFast'];

  // Traditional name rhyme. No English wording is supplied: there is no
  // authoritative translation, and invented lines would be misleading.
  var SONG_LINES = [
    { zh: '春雨惊春清谷天', pinyin: 'chūn yǔ jīng chūn qīng gǔ tiān',
      ids: ['lichun', 'yushui', 'jingzhe', 'chunfen', 'qingming', 'guyu'] },
    { zh: '夏满芒夏暑相连', pinyin: 'xià mǎn máng xià shǔ xiāng lián',
      ids: ['lixia', 'xiaoman', 'mangzhong', 'xiazhi', 'xiaoshu', 'dashu'] },
    { zh: '秋处露秋寒霜降', pinyin: 'qiū chǔ lù qiū hán shuāng jiàng',
      ids: ['liqiu', 'chushu', 'bailu', 'qiufen', 'hanlu', 'shuangjiang'] },
    { zh: '冬雪雪冬小大寒', pinyin: 'dōng xuě xuě dōng xiǎo dà hán',
      ids: ['lidong', 'xiaoxue', 'daxue', 'dongzhi', 'xiaohan', 'dahan'] }
  ];

  function stored(key, fallback) {
    try { return localStorage.getItem(key) || fallback; } catch (e) { return fallback; }
  }
  function save(key, value) {
    try { localStorage.setItem(key, value); } catch (e) {}
  }

  var state = {
    uiLang: stored('solar-terms.ui-lang', 'zh') === 'en' ? 'en' : 'zh',
    mode: MODES.indexOf(stored('solar-terms.read-mode', 'aligned')) >= 0
      ? stored('solar-terms.read-mode', 'aligned') : 'aligned',
    rate: (function () {
      var r = parseFloat(stored('solar-terms.audio-rate', '1.1'));
      return RATE_OPTIONS.indexOf(r) >= 0 ? r : 1.1;
    })(),
    season: 'all',
    query: '',
    tab: 'learn',
    focusUnit: null,
    currentTerm: null,
    challenge: null,
    lastRoute: null
  };

  var speech = {
    seq: 0, playing: false, paused: false,
    queue: [], index: 0, part: 0, single: false, last: null,
    wakeLock: null
  };

  // Pre-generated MP3s replace the browser SpeechSynthesis voice.
  var audioEl = null;
  if (typeof Audio !== 'undefined') {
    audioEl = new Audio();
    audioEl.id = 'solar-audio';
    audioEl.preload = 'auto';
    audioEl.hidden = true;
    if (document.body) document.body.appendChild(audioEl);
  }

  function t(key) { return (I18N[key] && I18N[key][state.uiLang]) || key; }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function termName(term) { return state.uiLang === 'zh' ? term.name_zh : term.name_en; }
  function groupTitle(term, kind) {
    if (state.uiLang === 'zh') {
      if (kind === 'why') return '为什么叫「' + term.name_zh + '」';
      if (kind === 'pentad') return term.name_zh + '的三候（每候5天）';
      return term.name_zh + '的习俗';
    }
    if (kind === 'why') return 'Why is it called ' + term.name_en;
    if (kind === 'pentad') return 'The three periods of ' + term.name_en + ' (five days each)';
    return 'Customs of ' + term.name_en;
  }
  function seasonName(term) { return term.seasonLabel[state.uiLang]; }
  function unitLabel(unit) { return unit.label[state.uiLang]; }
  function termNo(n) { return String(n); }
  function progressLabel(i, total) {
    return state.uiLang === 'zh'
      ? '第 ' + (i + 1) + ' / ' + total + ' 单元'
      : 'Unit ' + (i + 1) + ' of ' + total;
  }
  function scoreLabel(done, score) {
    return state.uiLang === 'zh'
      ? '已完成 ' + done + '/3 · 答对 ' + score
      : done + '/3 done · ' + score + ' correct';
  }
  function whyStem(name) {
    return state.uiLang === 'zh' ? '为什么叫「' + name + '」？' : 'Why is it called "' + name + '"?';
  }
  function pentadStem(name) {
    return state.uiLang === 'zh' ? '下面哪些是「' + name + '」的三候？' : 'Which are the three pentads of "' + name + '"?';
  }
  function customStem(name) {
    return state.uiLang === 'zh' ? '下面哪些是「' + name + '」的习俗？' : 'Which are customs of "' + name + '"?';
  }

  function announce(msg) {
    if (live) live.textContent = msg || '';
    var el = document.getElementById('speechStatus');
    if (el) el.textContent = msg || '';
  }

  // ---------- Speech ----------

  function termAudio(term) {
    return (term && AUDIO_TERMS[term.id]) || null;
  }
  function partsForUnit(term, unit, lang) {
    var au = termAudio(term);
    var entry = au && au.units[unit];
    return (entry && entry.audio[lang] && entry.audio[lang].parts) || [];
  }
  function acquireWakeLock() {
    if (!('wakeLock' in navigator) || speech.wakeLock) return;
    var p;
    try { p = navigator.wakeLock.request('screen'); } catch (e) { return; }
    if (!p || typeof p.then !== 'function') return;
    p.then(function (lock) {
      if (!speech.playing) { try { if (lock) lock.release(); } catch (e) {} return; }
      speech.wakeLock = lock;
      if (lock && typeof lock.addEventListener === 'function') {
        lock.addEventListener('release', function () { speech.wakeLock = null; });
      }
    }).catch(function () {});
  }
  function releaseWakeLock() {
    var lock = speech.wakeLock;
    speech.wakeLock = null;
    if (lock && typeof lock.release === 'function') { try { lock.release(); } catch (e) {} }
  }
  function setMediaSession(term) {
    if (!('mediaSession' in navigator) || !window.MediaMetadata) return;
    try {
      navigator.mediaSession.metadata = new MediaMetadata({
        title: term.name_zh + ' / ' + term.name_en,
        artist: '24 Solar Terms'
      });
      navigator.mediaSession.setActionHandler('play', function () { togglePlay(); });
      navigator.mediaSession.setActionHandler('pause', function () { togglePlay(); });
      navigator.mediaSession.setActionHandler('stop', function () { stopSpeech(); });
    } catch (e) {}
  }
  function clearHighlight() {
    var els = document.querySelectorAll('.speaking');
    for (var i = 0; i < els.length; i++) els[i].classList.remove('speaking');
  }
  function highlight(unit, lang) {
    clearHighlight();
    var el = document.querySelector('.unit-text[data-unit="' + unit + '"][data-lang="' + lang + '"]');
    if (el) el.classList.add('speaking');
  }
  function highlightGlossary(index, lang) {
    clearHighlight();
    var el = document.querySelector('.glossary-item[data-index="' + index + '"] .glossary-' + lang);
    if (el) el.classList.add('speaking');
  }
  function updatePlayButton() {
    var btn = document.getElementById('playBtn');
    if (!btn) return;
    btn.textContent = (speech.playing && !speech.paused) ? '❚❚ ' + t('pause')
      : (speech.playing && speech.paused) ? '▶ ' + t('resume') : '▶ ' + t('play');
  }
  function stopSpeech(silent) {
    speech.seq++;
    speech.playing = false;
    speech.paused = false;
    speech.queue = [];
    speech.index = 0;
    speech.part = 0;
    speech.single = false;
    speech.last = null;
    releaseWakeLock();
    if (audioEl) {
      try { audioEl.pause(); } catch (e) {}
      try { audioEl.removeAttribute('src'); audioEl.load(); } catch (e) {}
    }
    clearHighlight();
    updatePlayButton();
    if (!silent) announce('');
  }
  function buildQueue(term) {
    var q = [];
    var au = termAudio(term);
    if (!au) return q;
    term.units.forEach(function (u, i) {
      var auUnit = au.units[i];
      if (!auUnit) return;
      ['zh', 'en'].forEach(function (lang) {
        if (state.mode === 'aligned' || state.mode === lang) {
          var parts = auUnit.audio[lang] && auUnit.audio[lang].parts;
          if (parts && parts.length) q.push({ unit: i, lang: lang, parts: parts });
        }
      });
    });
    return q;
  }
  function finish(seq) {
    if (seq !== speech.seq) return;
    stopSpeech(true);
    announce(t('readDone'));
  }
  function playPart(seq) {
    var s = speech;
    while (seq === s.seq && s.playing && !s.paused) {
      var item = s.queue[s.index];
      if (!item) { finish(seq); return; }
      var part = item.parts[s.part];
      if (!part) { s.index++; s.part = 0; continue; }
      if (item.glossary != null) {
        highlightGlossary(item.glossary, item.lang);
        announce('');
      } else {
        highlight(item.unit, item.lang);
        announce(progressLabel(item.unit, state.currentTerm.units.length));
      }
      try {
        audioEl.src = part.file;
        // Setting src runs the media load algorithm, which resets playbackRate
        // to defaultPlaybackRate. Set both AFTER src, or the rate is lost.
        audioEl.defaultPlaybackRate = state.rate;
        audioEl.playbackRate = state.rate;
        audioEl.currentTime = 0;
        var src = part.file;
        var p = audioEl.play();
        if (p && typeof p.catch === 'function') {
          // A newer src aborts this play() promise; only stop on the active one.
          p.catch(function () {
            if (seq === speech.seq && audioEl.getAttribute('src') === src) stopSpeech();
          });
        }
      } catch (e) { stopSpeech(); }
      return;
    }
  }
  function onEnded() {
    var s = speech;
    if (!s.playing || s.paused) return;
    var seq = s.seq;
    var item = s.queue[s.index];
    if (!item) return;
    s.part++;
    if (s.part >= item.parts.length) { s.index++; s.part = 0; }
    if (s.index >= s.queue.length) finish(seq);
    else playPart(seq);
  }
  function onAudioError() { onEnded(); }
  function playFrom(start) {
    if (!audioEl || !termAudio(state.currentTerm)) { announce(t('noAudio')); return; }
    stopSpeech(true);
    var s = speech;
    s.queue = buildQueue(state.currentTerm);
    if (!s.queue.length) { announce(t('noAudio')); return; }
    s.index = Math.max(0, Math.min(start || 0, s.queue.length - 1));
    s.part = 0;
    s.playing = true;
    s.paused = false;
    s.single = false;
    s.last = null;
    acquireWakeLock();
    setMediaSession(state.currentTerm);
    updatePlayButton();
    playPart(s.seq);
  }
  function togglePlay() {
    if (!audioEl || !termAudio(state.currentTerm)) { announce(t('noAudio')); return; }
    if (speech.playing && !speech.paused) {
      try { audioEl.pause(); } catch (e) {}
      speech.paused = true;
      updatePlayButton();
      announce(t('paused'));
    } else if (speech.playing && speech.paused) {
      var seq = speech.seq;
      var src = audioEl.getAttribute('src');
      speech.paused = false;
      updatePlayButton();
      announce(t('resumed'));
      var p;
      try { p = audioEl.play(); } catch (e) { stopSpeech(); return; }
      if (p && typeof p.catch === 'function') {
        p.catch(function () {
          if (seq === speech.seq && audioEl.getAttribute('src') === src) stopSpeech();
        });
      }
      acquireWakeLock();
    } else {
      playFrom(0);
    }
  }
  function speakOnce(unit, lang) {
    if (!audioEl) { announce(t('noAudio')); return; }
    var s = speech;
    if (s.single && s.last && s.last.unit === unit && s.last.lang === lang) {
      stopSpeech();
      return;
    }
    var parts = partsForUnit(state.currentTerm, unit, lang);
    if (!parts.length) { announce(t('noAudio')); return; }
    stopSpeech(true);
    s.queue = [{ unit: unit, lang: lang, parts: parts }];
    s.index = 0;
    s.part = 0;
    s.single = true;
    s.playing = true;
    s.paused = false;
    s.last = { unit: unit, lang: lang };
    acquireWakeLock();
    updatePlayButton();
    playPart(s.seq);
  }
  function speakGlossaryRow(index) {
    if (!audioEl) { announce(t('noAudio')); return; }
    var s = speech;
    if (s.single && s.last && s.last.glossary === index) {
      stopSpeech();
      return;
    }
    var au = termAudio(state.currentTerm);
    var item = au && au.vocabulary[index];
    if (!item || !item.audio.zh.parts.length || !item.audio.en.parts.length) {
      announce(t('noAudio'));
      return;
    }
    stopSpeech(true);
    s.queue = [
      { glossary: index, lang: 'zh', parts: item.audio.zh.parts },
      { glossary: index, lang: 'en', parts: item.audio.en.parts }
    ];
    s.index = 0;
    s.part = 0;
    s.single = true;
    s.playing = true;
    s.paused = false;
    s.last = { glossary: index };
    acquireWakeLock();
    updatePlayButton();
    playPart(s.seq);
  }

  if (audioEl) {
    audioEl.addEventListener('ended', onEnded);
    audioEl.addEventListener('error', onAudioError);
  }

  // ---------- Routing ----------

  function parseRoute() {
    var raw = location.hash.replace(/^#\/?/, '');
    var parts = raw.split('/').filter(Boolean);
    if (parts[0] === 'about') {
      return { about: true, term: null, tab: 'learn', unit: null };
    }
    if (parts[0] === 'term' && parts[1]) {
      return {
        term: parts[1],
        tab: parts[2] === 'challenge' ? 'challenge' : 'learn',
        unit: parts.length > 3 ? parseInt(parts[3], 10) : null
      };
    }
    return { term: null, tab: 'learn', unit: null };
  }

  function render() {
    var routeKey = location.hash || '#/';
    var changed = routeKey !== state.lastRoute;
    var y = changed ? 0 : (window.scrollY || 0);
    stopSpeech(true);
    state.lastRoute = routeKey;
    if (changed) state.challenge = null;

    var route = parseRoute();
    if (route.about) {
      renderAbout();
    } else if (route.term && BY_ID[route.term]) {
      state.currentTerm = BY_ID[route.term];
      state.tab = route.tab;
      state.focusUnit = route.unit;
      save('solar-terms.last-term', route.term);
      renderDetail();
    } else {
      state.currentTerm = null;
      renderHome();
    }
    window.scrollTo(0, y);
  }

  // ---------- Home ----------

  function filteredTerms() {
    var q = state.query.trim().toLowerCase();
    var list = TERMS.filter(function (term) {
      if (state.season !== 'all' && term.season !== state.season) return false;
      return !q || term.search.indexOf(q) >= 0;
    });
    if (q) {
      list.sort(function (a, b) {
        var an = (a.name_zh + ' ' + a.name_en + ' ' + a.id).toLowerCase().indexOf(q) >= 0 ? 0 : 1;
        var bn = (b.name_zh + ' ' + b.name_en + ' ' + b.id).toLowerCase().indexOf(q) >= 0 ? 0 : 1;
        return an - bn || a.order - b.order;
      });
    }
    return list;
  }

  function headerHtml(backHref, ariaKey) {
    return '<header class="topbar">' +
      '<a class="back-link" href="' + esc(backHref) + '" data-back aria-label="' + esc(t(ariaKey)) + '">' +
      esc(t('back')) + '</a>' +
      '<div class="lang-switch" role="group" aria-label="Language">' +
      '<button type="button" data-lang="zh" class="' + (state.uiLang === 'zh' ? 'active' : '') + '">中文</button>' +
      '<button type="button" data-lang="en" class="' + (state.uiLang === 'en' ? 'active' : '') + '">EN</button>' +
      '</div></header>';
  }

  function illustrationsHtml(term) {
    var list = term.illustrations || [];
    if (!list.length) return '';
    return '<section class="illustrations">' +
      '<div class="illustration-grid">' + list.map(function (item) {
        return '<figure class="illustration">' +
          '<img src="' + esc(item.src) + '" alt="' + esc(item.zh) + '" loading="lazy">' +
          '<figcaption><span class="illustration-zh">' + esc(item.zh) + '</span>' +
          '<span class="illustration-en">' + esc(item.en) + '</span></figcaption>' +
          '</figure>';
      }).join('') + '</div></section>';
  }

  function introCardHtml() {
    var shots = INTRO_TERM_IDS.map(function (id) {
      var term = BY_ID[id];
      var cap = (term.illustrations || [])[0] || {};
      return '<figure class="intro-shot season-' + term.season + '">' +
        '<img src="' + esc(term.image) + '" alt="' + esc(cap.zh || term.name_zh) + '" loading="lazy">' +
        '</figure>';
    }).join('');
    return '<a class="intro-card" href="#/about">' +
      '<div class="intro-images">' + shots + '</div>' +
      '<div class="card-text">' +
      '<div class="card-name">' + esc(t('introTitle')) + '</div>' +
      '<div class="card-en"><span class="card-en-name">' + esc(I18N.introTitle.en) + '</span></div>' +
      '</div></a>';
  }

  function songBlockHtml() {
    return '<section class="song-block">' +
      '<h2>' + esc(t('songTitle')) + '</h2>' +
      '<div class="song-lines">' + SONG_LINES.map(function (line) {
        var han = line.zh.split('').map(function (ch) {
          return '<span>' + esc(ch) + '</span>';
        }).join(' ');
        var links = line.ids.map(function (id) {
          var term = BY_ID[id];
          return term ? '<a class="song-term" href="#/term/' + id + '">' +
            '<img src="' + esc(term.image) + '" alt="" loading="lazy">' +
            '<span>' + esc(term.name_zh) + '</span></a>' : '';
        }).join('');
        return '<div class="song-line">' +
          '<div class="song-han">' + han + '</div>' +
          '<div class="song-pinyin">' + esc(line.pinyin) + '</div>' +
          '<div class="song-terms">' + links + '</div></div>';
      }).join('') + '</div></section>';
  }

  function cardHtml(term) {
    return '<a class="term-card season-' + term.season + '" href="#/term/' + term.id + '">' +
      '<span class="season-tag">' + esc(term.seasonLabel.zh) + ' · ' + esc(term.seasonLabel.en) + '</span>' +
      '<img class="card-image" src="' + esc(term.image) + '" alt="" loading="lazy">' +
      '<div class="card-text">' +
      '<div class="card-name">' + esc(term.name_zh) + '</div>' +
      '<div class="card-en"><span class="card-en-name">' + esc(term.name_en) + '</span>' +
      '<span class="card-num">' + esc(termNo(term.order)) + '</span></div></div></a>';
  }

  function renderGrid() {
    var list = filteredTerms();
    var grid = document.getElementById('cardGrid');
    var line = document.getElementById('resultLine');
    if (!grid) return;
    grid.innerHTML = list.length ? list.map(cardHtml).join('')
      : '<div class="empty"><div class="empty-title">' + esc(t('emptyTitle')) + '</div>' +
        '<div>' + esc(t('emptyHint')) + '</div></div>';
    if (line) {
      line.textContent = state.uiLang === 'zh'
        ? list.length + ' / 24 个节气'
        : list.length + ' of 24 terms';
    }
  }

  function renderHome() {
    var seasons = [['all', t('all')], ['spring', t('spring')], ['summer', t('summer')],
      ['autumn', t('autumn')], ['winter', t('winter')]];
    var last = stored('solar-terms.last-term', '');
    var lastTerm = BY_ID[last];
    var backHome = new URLSearchParams(location.search).get('from') === 'en' ? '/en/' : (state.uiLang === 'en' ? '/en/' : '/zh/');
    app.innerHTML = headerHtml(backHome, 'backHomeAria') + '<main class="wrap">' +
      '<h1 class="page-title">' + esc(t('title')) + '</h1>' +
      '<p class="page-sub">' + esc(t('subtitle')) + '</p>' +
      introCardHtml() +
      (lastTerm ? '<p class="continue-row">' + esc(t('continueLabel')) +
        '<a href="#/term/' + lastTerm.id + '"><img class="continue-image" src="' + esc(lastTerm.image) + '" alt=""> ' + esc(termName(lastTerm)) + '</a></p>' : '') +
      '<div class="search-row"><input id="searchInput" type="search" autocomplete="off" value="' + esc(state.query) +
        '" placeholder="' + esc(t('search')) + '" aria-label="' + esc(t('search')) + '"><span class="search-icon">⌕</span></div>' +
      '<div class="chips">' + seasons.map(function (s) {
        return '<button type="button" class="chip ' + (state.season === s[0] ? 'active' : '') +
          '" data-season="' + s[0] + '">' + esc(s[1]) + '</button>';
      }).join('') + '</div>' +
      '<p class="result-line" id="resultLine"></p>' +
      '<div class="grid" id="cardGrid"></div></main>';

    renderGrid();
    bindLangSwitch();

    var input = document.getElementById('searchInput');
    var timer = null;
    input.addEventListener('input', function () {
      var value = this.value;
      clearTimeout(timer);
      timer = setTimeout(function () { state.query = value; renderGrid(); }, 150);
    });
    var chips = document.querySelectorAll('.chip');
    for (var i = 0; i < chips.length; i++) {
      chips[i].addEventListener('click', function () {
        state.season = this.getAttribute('data-season');
        var all = document.querySelectorAll('.chip');
        for (var j = 0; j < all.length; j++) all[j].classList.toggle('active', all[j] === this);
        renderGrid();
      });
    }
  }

  function bindLangSwitch() {
    var buttons = document.querySelectorAll('.lang-switch button');
    for (var i = 0; i < buttons.length; i++) {
      buttons[i].addEventListener('click', function () {
        state.uiLang = this.getAttribute('data-lang') === 'en' ? 'en' : 'zh';
        save('solar-terms.ui-lang', state.uiLang);
        render();
      });
    }
  }

  // ---------- About ----------

  function renderAbout() {
    var sections = I18N.aboutSections.map(function (s) {
      return '<section class="about-section">' +
        '<h2><span class="about-h-zh">' + esc(s.zhTitle) + '</span>' +
        '<span class="about-h-en">' + esc(s.enTitle) + '</span></h2>' +
        '<p class="about-zh">' + esc(s.zh) + '</p>' +
        '<p class="about-en">' + esc(s.en) + '</p></section>';
    }).join('');
    app.innerHTML = headerHtml('#/', 'backTermsAria') + '<main class="wrap about-wrap">' +
      '<h1 class="page-title">' + esc(t('aboutTitle')) + '</h1>' +
      sections + songBlockHtml() + '</main>';
    bindLangSwitch();
  }

  // ---------- Learn ----------

  function unitCardHtml(term, u, i, showLabel) {
    var cols;
    if (state.mode === 'aligned') {
      cols = '<div class="unit-cols">' +
        '<button type="button" class="unit-text zh" data-unit="' + i + '" data-lang="zh">' + esc(u.zh) + '<span class="speaker">🔊</span></button>' +
        '<button type="button" class="unit-text en" data-unit="' + i + '" data-lang="en">' + esc(u.en) + '<span class="speaker">🔊</span></button>' +
        '</div>';
    } else {
      cols = '<button type="button" class="unit-text" data-unit="' + i + '" data-lang="' + state.mode + '">' +
        esc(u[state.mode]) + '<span class="speaker">🔊</span></button>';
    }
    return '<article class="unit-card season-' + term.season + '" data-unit="' + i + '">' +
      (showLabel ? '<div class="unit-label">' + esc(unitLabel(u)) + '</div>' : '') + cols + '</article>';
  }

  function unitsHtml(term) {
    var html = '';
    term.units.forEach(function (u, i) {
      if (u.type === 'intro') html += unitCardHtml(term, u, i, false);
    });

    var groups = [
      { kind: 'why', match: function (u) { return u.type === 'why'; }, badge: false },
      { kind: 'pentad', match: function (u) { return /^pentad/.test(u.type); }, badge: true },
      { kind: 'custom', match: function (u) { return u.type === 'custom'; }, badge: false }
    ];
    groups.forEach(function (group) {
      var items = [];
      term.units.forEach(function (u, i) {
        if (group.match(u)) items.push(unitCardHtml(term, u, i, group.badge));
      });
      if (items.length) {
        html += '<section class="unit-group"><h2>' + esc(groupTitle(term, group.kind)) + '</h2>' +
          '<div class="single-list">' + items.join('') + '</div></section>';
      }
    });

    term.units.forEach(function (u, i) {
      if (u.type === 'closing') html += '<div class="unit-tail">' + unitCardHtml(term, u, i, false) + '</div>';
    });
    return html;
  }

  function glossaryHtml(term) {
    return '<div class="glossary">' + (term.vocabulary || []).map(function (item, i) {
      return '<div class="glossary-item' + (i === 0 ? ' primary' : '') + '" data-index="' + i + '">' +
        '<div class="glossary-words">' +
        '<span class="glossary-zh">' + esc(item.zh) + '</span>' +
        '<span class="glossary-en">' + esc(item.en) + '</span>' +
        '</div>' +
        '<button type="button" class="glossary-speak" data-index="' + i + '" aria-label="' + esc(t('readRow')) + '">' +
        '<span aria-hidden="true">🔊</span></button>' +
        '</div>';
    }).join('') + '</div>';
  }

  function renderLearn(term) {
    var panel = document.getElementById('tabPanel');
    var modes = [['aligned', t('modeAligned')], ['zh', t('modeZh')], ['en', t('modeEn')], ['glossary', t('modeGlossary')]];
    var isGlossary = state.mode === 'glossary';

    var toolbar = '<section class="learn-toolbar">' +
      '<div class="segment" role="group" aria-label="Reading mode">' + modes.map(function (m) {
        return '<button type="button" data-mode="' + m[0] + '" class="' + (state.mode === m[0] ? 'active' : '') + '">' + esc(m[1]) + '</button>';
      }).join('') + '</div>';
    if (!isGlossary) {
      toolbar += '<div class="speech-bar">' +
        '<button type="button" class="btn primary" id="playBtn">' + esc(t('play')) + '</button>' +
        '<button type="button" class="btn" id="restartBtn">' + esc(t('restart')) + '</button>' +
        '<label class="rate-label">' + esc(t('rate')) +
        '<select id="rateSel">' + RATE_OPTIONS.map(function (r, ri) {
          return '<option value="' + r + '"' + (Math.abs(state.rate - r) < 0.01 ? ' selected' : '') + '>' +
            esc(t(RATE_KEYS[ri])) + '</option>';
        }).join('') + '</select></label>' +
        '<span class="status" id="speechStatus" aria-live="polite"></span></div>' +
        '<p class="hint">' + esc(t('speechTip')) + '</p>';
    }
    toolbar += '</section>';

    panel.innerHTML = toolbar + (isGlossary
      ? glossaryHtml(term)
      : '<div class="units">' + unitsHtml(term) + '</div>');

    if (!isGlossary) {
      updatePlayButton();
      if (!audioEl || !termAudio(term)) {
        document.getElementById('playBtn').disabled = true;
        document.getElementById('restartBtn').disabled = true;
        var hint = panel.querySelector('.hint');
        if (hint) hint.textContent = t('noAudio');
      }
    } else if (!audioEl || !termAudio(term)) {
      var buttons = panel.querySelectorAll('.glossary-speak');
      for (var n = 0; n < buttons.length; n++) {
        buttons[n].disabled = true;
        buttons[n].title = t('noAudio');
      }
    }

    var modeButtons = panel.querySelectorAll('.segment button');
    for (var i = 0; i < modeButtons.length; i++) {
      modeButtons[i].addEventListener('click', function () {
        var mode = this.getAttribute('data-mode');
        if (mode === state.mode) return;
        stopSpeech(true);
        state.mode = mode;
        save('solar-terms.read-mode', mode);
        var y = window.scrollY;
        renderLearn(term);
        window.scrollTo(0, y);
      });
    }
    if (isGlossary) {
      var speakButtons = panel.querySelectorAll('.glossary-speak');
      for (var k = 0; k < speakButtons.length; k++) {
        speakButtons[k].addEventListener('click', function () {
          speakGlossaryRow(parseInt(this.getAttribute('data-index'), 10));
        });
      }
    }
    if (!isGlossary) {
      document.getElementById('playBtn').addEventListener('click', togglePlay);
      document.getElementById('restartBtn').addEventListener('click', function () { playFrom(0); });
      document.getElementById('rateSel').addEventListener('change', function () {
        state.rate = parseFloat(this.value) || 1.1;
        save('solar-terms.audio-rate', String(state.rate));
        stopSpeech();
      });
      var texts = panel.querySelectorAll('.unit-text');
      for (var j = 0; j < texts.length; j++) {
        texts[j].addEventListener('click', function () {
          speakOnce(parseInt(this.getAttribute('data-unit'), 10), this.getAttribute('data-lang'));
        });
      }

      if (state.focusUnit != null) {
        var target = panel.querySelector('.unit-card[data-unit="' + state.focusUnit + '"]');
        if (target) setTimeout(function () { target.scrollIntoView({ block: 'center' }); }, 60);
        state.focusUnit = null;
      }
    }
  }

  // ---------- Challenge ----------

  function shuffle(arr) {
    var a = arr.slice();
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var tmp = a[i]; a[i] = a[j]; a[j] = tmp;
    }
    return a;
  }
  function shortText(unit) { return (unit.short && unit.short.zh) || unit.zh; }
  function unitOption(unit, correct) {
    var idx = state.currentTerm.units.indexOf(unit);
    var short = unit.short || {};
    return {
      text: short.zh || unit.zh,
      sub: short.en || '',
      correct: correct,
      unitIndex: idx
    };
  }
  function generateQuestions(term) {
    var otherTerms = TERMS.filter(function (x) { return x.id !== term.id; });
    var sameSeasonTerms = otherTerms.filter(function (x) { return x.season === term.season; });
    var ownWhy = term.units.filter(function (u) { return u.type === 'why'; })[0];
    var seenWhy = {};
    seenWhy[shortText(ownWhy)] = true;
    var otherWhys = [];
    shuffle(sameSeasonTerms).forEach(function (x) {
      var u = x.units.filter(function (v) { return v.type === 'why'; })[0];
      if (!u || seenWhy[shortText(u)]) return;
      seenWhy[shortText(u)] = true;
      otherWhys.push(u);
    });
    otherWhys = otherWhys.slice(0, 3);
    var whyOptions = shuffle([ownWhy].concat(otherWhys)).map(function (u) {
      return unitOption(u, u === ownWhy);
    });

    var ownPentads = term.units.filter(function (u) { return /^pentad/.test(u.type); });
    var chosenP = shuffle(ownPentads).slice(0, 2);
    var seenP = {};
    chosenP.forEach(function (u) { seenP[shortText(u)] = true; });
    var poolP = [];
    shuffle(otherTerms).forEach(function (x) {
      x.units.filter(function (u) { return /^pentad/.test(u.type); }).forEach(function (u) {
        if (!seenP[shortText(u)]) { seenP[shortText(u)] = true; poolP.push(u); }
      });
    });
    var pentadOpts = shuffle(chosenP.concat(poolP.slice(0, 2))).map(function (u) {
      return unitOption(u, chosenP.indexOf(u) >= 0);
    });

    var ownCustoms = term.units.filter(function (u) { return u.type === 'custom'; });
    var chosenC = shuffle(ownCustoms).slice(0, 2);
    var seenC = {};
    chosenC.forEach(function (u) { seenC[shortText(u)] = true; });
    var poolC = [];
    shuffle(otherTerms).forEach(function (x) {
      x.units.filter(function (u) { return u.type === 'custom'; }).forEach(function (u) {
        if (!seenC[shortText(u)]) { seenC[shortText(u)] = true; poolC.push(u); }
      });
    });
    var customOpts = shuffle(chosenC.concat(poolC.slice(0, 2))).map(function (u) {
      return unitOption(u, chosenC.indexOf(u) >= 0);
    });

    return {
      termId: term.id,
      questions: [
        {
          type: 'why', multi: false, stem: whyStem(term.name_zh),
          badge: t('badgeWhy'), options: whyOptions,
          linkUnit: term.units.indexOf(ownWhy)
        },
        {
          type: 'pentad', multi: true, stem: pentadStem(term.name_zh),
          badge: t('badgePentad'), options: pentadOpts,
          linkUnit: term.units.indexOf(chosenP[0])
        },
        {
          type: 'custom', multi: true, stem: customStem(term.name_zh),
          badge: t('badgeCustom'), options: customOpts,
          linkUnit: term.units.indexOf(chosenC[0])
        }
      ],
      selected: [new Set(), new Set(), new Set()],
      submitted: [false, false, false],
      score: 0
    };
  }

  function isAnswerCorrect(q, selected) {
    var expected = {};
    q.options.forEach(function (o, i) { if (o.correct) expected[i] = true; });
    if (selected.size !== Object.keys(expected).length) return false;
    var ok = true;
    selected.forEach(function (i) { if (!expected[i]) ok = false; });
    return ok;
  }

  function questionHtml(q, qi, term) {
    var c = state.challenge;
    var submitted = c.submitted[qi];
    var correct = submitted && isAnswerCorrect(q, c.selected[qi]);
    var letters = ['A', 'B', 'C', 'D'];
    var options = q.options.map(function (o, oi) {
      var selected = c.selected[qi].has(oi);
      var cls = ['option'];
      if (q.multi) cls.push('multi');
      if (selected) cls.push('selected');
      if (submitted) {
        cls.push('locked');
        if (o.correct) cls.push(selected ? 'right' : 'missed');
        else if (selected) cls.push('wrong');
      }
      return '<button type="button" class="' + cls.join(' ') + '" data-q="' + qi + '" data-o="' + oi + '"' +
        (submitted ? ' aria-disabled="true"' : '') + '>' +
        '<span class="marker">' + letters[oi] + '</span><span class="body">' +
        '<strong>' + esc(o.text) + '</strong>' + (o.sub ? '<small>' + esc(o.sub) + '</small>' : '') +
        '</span></button>';
    }).join('');

    return '<section class="question" id="q' + qi + '">' +
      '<div class="q-top"><span class="q-badge">' + esc(q.badge) + '</span>' +
      '<span class="q-badge">' + (qi + 1) + ' / 3</span></div>' +
      '<h3 class="q-stem">' + esc(q.stem) + '</h3>' +
      '<div class="options">' + options + '</div>' +
      '<div class="q-actions">' +
      '<button type="button" class="btn primary submit" data-q="' + qi + '"' + (submitted ? ' disabled' : '') + '>' +
      esc(submitted ? t('submitted') : t('submit')) + '</button>' +
      '<a class="link-btn" href="#/term/' + term.id + '/learn/' + q.linkUnit + '">' + esc(t('backToText')) + '</a>' +
      (submitted ? '<span class="feedback ' + (correct ? 'good' : 'bad') + '">' +
        esc(correct ? t('correct') : t('incorrect')) + '</span>' : '') +
      '</div></section>';
  }

  function renderChallenge(term) {
    var panel = document.getElementById('tabPanel');
    if (!state.challenge || state.challenge.termId !== term.id) {
      state.challenge = generateQuestions(term);
    }
    var c = state.challenge;
    var done = c.submitted.filter(Boolean).length;
    var html = '<div class="challenge-head"><p>' + esc(t('challengeIntro')) + '</p>' +
      '<span class="score-pill">' + esc(scoreLabel(done, c.score)) + '</span></div>' +
      '<div class="questions">' + c.questions.map(function (q, i) { return questionHtml(q, i, term); }).join('') + '</div>';
    if (done === 3) {
      var next = TERMS.filter(function (x) { return x.order === term.order % 24 + 1; })[0] || TERMS[0];
      html += '<div class="summary"><h3>' + esc(t('summaryTitle')) + '</h3>' +
        '<p>' + esc(scoreLabel(done, c.score)) + '</p>' +
        '<button type="button" class="btn" id="retryBtn">' + esc(t('retry')) + '</button>' +
        '<a class="btn primary" href="#/term/' + next.id + '">' + esc(t('next')) + '</a></div>';
    }
    panel.innerHTML = html;

    var opts = panel.querySelectorAll('.option');
    for (var i = 0; i < opts.length; i++) {
      opts[i].addEventListener('click', function () {
        var qi = parseInt(this.getAttribute('data-q'), 10);
        var oi = parseInt(this.getAttribute('data-o'), 10);
        var ch = state.challenge;
        if (ch.submitted[qi]) return;
        if (ch.selected[qi].has(oi)) ch.selected[qi].delete(oi);
        else ch.selected[qi].add(oi);
        renderChallenge(term);
      });
    }
    var submits = panel.querySelectorAll('.submit');
    for (var j = 0; j < submits.length; j++) {
      submits[j].addEventListener('click', function () {
        var qi = parseInt(this.getAttribute('data-q'), 10);
        var ch = state.challenge;
        var q = ch.questions[qi];
        if (!ch.selected[qi].size) { announce(t('chooseFirst')); return; }
        if (isAnswerCorrect(q, ch.selected[qi])) ch.score++;
        ch.submitted[qi] = true;
        renderChallenge(term);
      });
    }
    var retry = document.getElementById('retryBtn');
    if (retry) retry.addEventListener('click', function () {
      state.challenge = generateQuestions(term);
      renderChallenge(term);
    });
  }

  // ---------- Detail ----------

  function renderDetail() {
    var term = state.currentTerm;
    var idx = TERMS.indexOf(term);
    var prev = TERMS[(idx - 1 + TERMS.length) % TERMS.length];
    var next = TERMS[(idx + 1) % TERMS.length];
    var termHash = function (t) { return '#/term/' + t.id + '/' + state.tab; };
    app.innerHTML = headerHtml('#/', 'backTermsAria') + '<main class="wrap season-' + term.season + '">' +
      '<section class="hero season-' + term.season + '">' +
      '<a class="term-nav prev" href="' + termHash(prev) + '" aria-label="' + esc(t('prevTerm') + '：' + termName(prev)) + '">‹</a>' +
      '<a class="term-nav next" href="' + termHash(next) + '" aria-label="' + esc(t('nextTerm') + '：' + termName(next)) + '">›</a>' +
      '<div><h1>' + esc(term.name_zh) + '<small>' + esc(term.name_en) + '</small></h1>' +
      '<p class="hero-meta">' + esc(seasonName(term) + ' · ' + termNo(term.order) + ' · ' + term.published) +
      (term.source_url ? ' · <a href="' + esc(term.source_url) + '" target="_blank" rel="noopener">' + esc(t('source')) + '</a>' : '') +
      '</p></div></section>' +
      illustrationsHtml(term) +
      '<nav class="tabs" role="tablist">' +
      '<button type="button" data-tab="learn" class="' + (state.tab === 'learn' ? 'active' : '') + '" role="tab">' + esc(t('learn')) + '</button>' +
      '<button type="button" data-tab="challenge" class="' + (state.tab === 'challenge' ? 'active' : '') + '" role="tab">' + esc(t('challenge')) + '</button>' +
      '</nav><div id="tabPanel"></div></main>';

    bindLangSwitch();
    var tabs = document.querySelectorAll('.tabs button');
    for (var i = 0; i < tabs.length; i++) {
      tabs[i].addEventListener('click', function () {
        location.hash = '#/term/' + term.id + '/' + this.getAttribute('data-tab');
      });
    }
    if (state.tab === 'challenge') renderChallenge(term);
    else renderLearn(term);
  }

  window.addEventListener('hashchange', render);
  window.addEventListener('pagehide', function () { stopSpeech(true); });
  render();
})();
