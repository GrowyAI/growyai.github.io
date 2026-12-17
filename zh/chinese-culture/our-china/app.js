(function () {
  'use strict';

  var DATA = window.OUR_CHINA_DATA;
  var grid = document.getElementById('grid');
  if (!DATA || !DATA.items) {
    grid.textContent = '数据未加载，请先运行 python build_data.py';
    return;
  }

  var items = DATA.items;
  var byId = {};
  items.forEach(function (item) { byId[item.id] = item; });

  var I18N = {
    zh: {
      back: '← 返回',
      title: '我们的中国 · 建筑',
      attribution: '图片版权与署名 →',
      searchPlaceholder: '搜索名称…',
      location: '所在地',
      era: '年代',
      sources: '资料来源',
      imageCredit: '图片',
      listenZh: '中文朗读',
      listenEn: '英文朗读',
      resultCount: '共 {n} 处',
      notFound: '没有找到匹配的建筑。',
      imageFallback: '图片暂时无法加载',
      viewOnCommons: '在 Commons 查看原图 ↗',
      introZh: '中文简介',
      introEn: '英文简介'
    },
    en: {
      back: '← Back',
      title: 'Our China · Architecture',
      attribution: 'Image credits & licenses →',
      searchPlaceholder: 'Search names…',
      location: 'Location',
      era: 'Period',
      sources: 'Sources',
      imageCredit: 'Image',
      listenZh: 'Listen in Chinese',
      listenEn: 'Listen in English',
      resultCount: '{n} places',
      notFound: 'No matching place found.',
      imageFallback: 'Image unavailable',
      viewOnCommons: 'View original on Commons ↗',
      introZh: 'Chinese',
      introEn: 'English'
    }
  };

  function loadPref(key, fallback) {
    try { return localStorage.getItem(key) || fallback; } catch (e) { return fallback; }
  }
  function savePref(key, value) {
    try { localStorage.setItem(key, value); } catch (e) { /* storage may be disabled */ }
  }

  // One three-way switch: 中文 / EN / 双语.
  // Migrate legacy uiLang + mode prefs on first run.
  var legacyMode = loadPref('ourChinaMode', '');
  var legacyUi = loadPref('ourChinaUiLang', '');
  var initialLang = loadPref('ourChinaLang', '');
  if (!initialLang) {
    initialLang = ['zh', 'en', 'both'].indexOf(legacyMode) >= 0 ? legacyMode
      : (legacyUi === 'en' ? 'en' : 'both');
  }
  if (['zh', 'en', 'both'].indexOf(initialLang) < 0) initialLang = 'both';

  var state = { lang: initialLang, query: '' };

  function uiLang() { return state.lang === 'en' ? 'en' : 'zh'; }
  function t(key) {
    return (I18N[uiLang()] || I18N.zh)[key] || key;
  }

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = text;
    return node;
  }

  // ---------- Browser speech (games-style: one tap, one whole sentence) ----------
  var synth = window.speechSynthesis || null;
  var speechSupported = !!(synth && window.SpeechSynthesisUtterance);
  var voiceCache = { zh: null, en: null };
  var activeBtn = null;

  function pickVoice(lang) {
    if (!synth) return null;
    var voices = synth.getVoices() || [];
    var prefix = lang === 'en' ? 'en' : 'zh';
    for (var i = 0; i < voices.length; i += 1) {
      if ((voices[i].lang || '').toLowerCase().indexOf(prefix) === 0) return voices[i];
    }
    return null;
  }
  function refreshVoices() {
    voiceCache.zh = pickVoice('zh');
    voiceCache.en = pickVoice('en');
  }
  if (speechSupported) {
    refreshVoices();
    if (synth.addEventListener) synth.addEventListener('voiceschanged', refreshVoices);
    else synth.onvoiceschanged = refreshVoices;
  }

  function stopSpeaking() {
    if (synth) { try { synth.cancel(); } catch (e) { /* ignore */ } }
    if (activeBtn) {
      activeBtn.classList.remove('speaking');
      activeBtn = null;
    }
  }

  function speak(text, lang, btn) {
    if (!speechSupported) return;
    stopSpeaking();
    var utterance = new SpeechSynthesisUtterance(String(text));
    utterance.lang = lang === 'en' ? 'en-US' : 'zh-CN';
    if (voiceCache[lang]) utterance.voice = voiceCache[lang];
    activeBtn = btn;
    btn.classList.add('speaking');
    utterance.onend = utterance.onerror = function () {
      if (activeBtn === btn) {
        activeBtn = null;
        btn.classList.remove('speaking');
      }
    };
    try { synth.speak(utterance); } catch (e) {
      if (activeBtn === btn) {
        activeBtn = null;
        btn.classList.remove('speaking');
      }
    }
  }

  // ---------- Rendering ----------
  var homeView = document.getElementById('homeView');
  var detailView = document.getElementById('detailView');
  var detail = document.getElementById('detail');
  var searchInput = document.getElementById('searchInput');
  var resultLine = document.getElementById('resultLine');
  var backTop = document.getElementById('backTop');
  var backBtn = document.getElementById('backBtn');

  function goBack() {
    stopSpeaking();
    var hash = window.location.hash || '';
    if (hash.indexOf('#/landmark/') === 0 && (!window.history || window.history.length <= 1)) {
      window.location.hash = '';
      return;
    }
    if (window.history && window.history.length > 1) {
      window.history.back();
    } else if (hash.indexOf('#/landmark/') === 0) {
      window.location.hash = '';
    }
  }

  function applyI18n() {
    document.documentElement.lang = uiLang() === 'en' ? 'en' : 'zh-CN';
    document.querySelectorAll('[data-i18n]').forEach(function (node) {
      node.textContent = t(node.getAttribute('data-i18n'));
    });
    document.querySelectorAll('[data-i18n-placeholder]').forEach(function (node) {
      node.placeholder = t(node.getAttribute('data-i18n-placeholder'));
    });
    document.querySelectorAll('[data-lang]').forEach(function (node) {
      node.classList.toggle('active', node.getAttribute('data-lang') === state.lang);
    });
  }

  // Cards always show both names so the grid stays comparable across modes.
  function cardName(item) { return item.name_zh + ' / ' + item.name_en; }
  function detailName(item) {
    if (state.lang === 'zh') return item.name_zh;
    if (state.lang === 'en') return item.name_en;
    return item.name_zh + ' / ' + item.name_en;
  }

  function imageNode(item, large) {
    var img = el('img');
    img.src = item.image.thumb;
    img.alt = uiLang() === 'en' ? item.image.alt_en : item.image.alt_zh;
    img.loading = 'lazy';
    img.dataset.id = item.id;

    if (!large) {
      var box = el('div', 'card-img');
      box.appendChild(img);
      return box;
    }

    var figure = el('figure', 'detail-figure');
    figure.appendChild(img);
    var caption = el('figcaption', 'credit-line');
    caption.appendChild(el('span', '', item.image.author + ' · ' + item.image.license));
    var link = el('a', '', 'Commons ↗');
    link.href = item.image.page_url;
    link.target = '_blank';
    link.rel = 'noopener';
    caption.appendChild(link);
    figure.appendChild(caption);
    return figure;
  }

  function imageFallback(img) {
    var item = byId[img.dataset.id];
    if (!item || !img.parentNode) return;
    var box = el('div', 'image-fallback');
    box.appendChild(el('span', '', t('imageFallback')));
    var link = el('a', '', t('viewOnCommons'));
    link.href = item.image.page_url;
    link.target = '_blank';
    link.rel = 'noopener';
    box.appendChild(link);
    img.parentNode.replaceChild(box, img);
  }

  function attachImageErrors() {
    document.querySelectorAll('img[data-id]').forEach(function (img) {
      img.addEventListener('error', function () { imageFallback(img); });
      if (img.complete && img.naturalWidth === 0) imageFallback(img);
    });
  }

  function renderGrid() {
    homeView.hidden = false;
    detailView.hidden = true;
    var query = state.query.trim().toLowerCase();
    var list = items.filter(function (item) {
      return !query || item.search.indexOf(query) >= 0;
    });
    resultLine.textContent = t('resultCount').replace('{n}', list.length);
    grid.innerHTML = '';

    if (!list.length) {
      grid.appendChild(el('p', 'empty', t('notFound')));
      return;
    }

    list.forEach(function (item) {
      var card = el('a', 'landmark-card');
      card.href = '#/landmark/' + item.id;
      card.appendChild(imageNode(item, false));

      var body = el('div', 'card-body');
      body.appendChild(el('h2', 'card-name', cardName(item)));
      card.appendChild(body);
      grid.appendChild(card);
    });
    attachImageErrors();
  }

  function introSection(item, lang, text) {
    if (state.lang !== 'both' && state.lang !== lang) return null;
    var section = el('section', 'intro-block ' + lang);
    var head = el('div', 'intro-head');
    var label = lang === 'zh' ? t('introZh') : t('introEn');
    head.appendChild(el('h3', '', label));
    if (speechSupported) {
      var btn = el('button', 'speak-btn', '🔊');
      btn.type = 'button';
      btn.title = lang === 'zh' ? t('listenZh') : t('listenEn');
      btn.setAttribute('aria-label', btn.title);
      btn.addEventListener('click', function () {
        var textToSpeak = lang === 'zh'
          ? item.name_zh + '。' + item.intro_zh
          : item.name_en + '. ' + item.intro_en;
        speak(textToSpeak, lang, btn);
      });
      head.appendChild(btn);
    }
    section.appendChild(head);
    section.appendChild(el('p', 'intro-text', text));
    return section;
  }

  function renderDetail(id) {
    var item = byId[id];
    if (!item) { renderGrid(); return; }
    stopSpeaking();
    homeView.hidden = true;
    detailView.hidden = false;
    detail.innerHTML = '';

    var card = el('article', 'detail-card');
    card.appendChild(el('h2', 'detail-title', detailName(item)));

    var meta = el('p', 'detail-meta');
    meta.textContent = (uiLang() === 'en' ? item.location_en : item.location_zh)
      + ' · ' + (uiLang() === 'en' ? item.era_en : item.era_zh);
    card.appendChild(meta);

    card.appendChild(imageNode(item, true));

    var zhSection = introSection(item, 'zh', item.intro_zh);
    if (zhSection) card.appendChild(zhSection);
    var enSection = introSection(item, 'en', item.intro_en);
    if (enSection) card.appendChild(enSection);

    var sources = el('section', 'sources');
    sources.appendChild(el('h3', '', t('sources')));
    var list = el('ul');
    item.source_urls.forEach(function (url) {
      var li = el('li');
      var a = el('a', '', url.replace(/^https?:\/\//, ''));
      a.href = url;
      a.target = '_blank';
      a.rel = 'noopener';
      li.appendChild(a);
      list.appendChild(li);
    });
    sources.appendChild(list);
    card.appendChild(sources);

    var credit = el('div', 'detail-credit');
    credit.appendChild(el('span', '', t('imageCredit') + ': ' + item.image.author + ' · ' + item.image.license));
    var creditLink = el('a', '', t('attribution'));
    creditLink.href = 'attribution.html';
    credit.appendChild(creditLink);
    card.appendChild(credit);

    detail.appendChild(card);
    attachImageErrors();
  }

  function renderRoute() {
    var match = (window.location.hash || '').match(/^#\/landmark\/([^/]+)$/);
    if (match && byId[match[1]]) renderDetail(match[1]);
    else renderGrid();
  }

  // ---------- Events ----------
  document.querySelectorAll('[data-lang]').forEach(function (node) {
    node.addEventListener('click', function () {
      state.lang = node.getAttribute('data-lang');
      savePref('ourChinaLang', state.lang);
      applyI18n();
      renderRoute();
    });
  });

  searchInput.addEventListener('input', function () {
    state.query = this.value;
    if ((window.location.hash || '').indexOf('#/landmark/') === 0) {
      window.location.hash = '';
      return;
    }
    renderGrid();
  });

  backTop.addEventListener('click', goBack);
  backBtn.addEventListener('click', goBack);

  window.addEventListener('hashchange', function () {
    stopSpeaking();
    renderRoute();
  });

  applyI18n();
  renderRoute();
})();
