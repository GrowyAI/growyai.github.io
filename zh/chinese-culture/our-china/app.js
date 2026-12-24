(function () {
  'use strict';

  var DATA = window.OUR_CHINA_DATA;
  var grid = document.getElementById('grid');
  if (!DATA || !DATA.items) {
    grid.textContent = '内容暂时无法显示，请稍后重试。';
    return;
  }

  var items = DATA.items;
  var byId = {};
  items.forEach(function (item) { byId[item.id] = item; });

  // Human-readable names for category identifiers. Add here when a new
  // category is introduced; unknown ids fall back to the raw value.
  var CATEGORY_LABELS = {
    zh: { landscape: '山河', architecture: '建筑', painting: '绘画' },
    en: { landscape: 'Landscapes', architecture: 'Architecture', painting: 'Painting' }
  };
  // Fixed display order for the top-level tabs. Categories present in the
  // data but absent here are appended at the end, in data order.
  var CATEGORY_ORDER = ['landscape', 'architecture', 'painting'];

  var I18N = {
    zh: {
      back: '←',
      title: '我们的中国',
      attribution: '图片来源与授权 →',
      searchPlaceholder: '搜索…',
      sources: '资料来源',
      imageCredit: '图片',
      listenZh: '听中文',
      listenEn: '听英文',
      resultCount: '共{n}条',
      notFound: '无匹配结果',
      imageFallback: '图片暂时无法显示',
      viewOriginal: '查看原图 ↗',
      introZh: '简介',
      introEn: 'Introduction',
      scrollHint: '← 左右滑动查看完整画面 →',
      scrollHintV: '↑ 上下滑动查看完整画面 ↓',
      imageCount: '共{n}张'
    },
    en: {
      back: '←',
      title: 'Our China',
      attribution: 'Image credits →',
      searchPlaceholder: 'Search…',
      sources: 'Sources',
      imageCredit: 'Image',
      listenZh: 'Listen in Chinese',
      listenEn: 'Listen in English',
      resultCount: '{n} items',
      notFound: 'No matches',
      imageFallback: 'Image unavailable',
      viewOriginal: 'View original ↗',
      introZh: 'Chinese',
      introEn: 'Introduction',
      scrollHint: '← Swipe sideways to see the full image →',
      scrollHintV: '↑ Swipe up and down to see the full image ↓',
      imageCount: '{n} images'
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

  var rawCategories = (DATA.categories && DATA.categories.length)
    ? DATA.categories.slice()
    : ['architecture'];
  // Order by the fixed display sequence, keep any unknown category last.
  var categories = CATEGORY_ORDER.filter(function (id) {
    return rawCategories.indexOf(id) >= 0;
  }).concat(rawCategories.filter(function (id) {
    return CATEGORY_ORDER.indexOf(id) < 0;
  }));
  var state = { lang: initialLang, query: '', category: categories[0] };

  function uiLang() { return state.lang === 'en' ? 'en' : 'zh'; }
  function t(key) {
    return (I18N[uiLang()] || I18N.zh)[key] || key;
  }
  function categoryLabel(id) {
    var labels = CATEGORY_LABELS[uiLang()] || CATEGORY_LABELS.zh;
    return labels[id] || id;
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
  var categoryTabs = document.getElementById('categoryTabs');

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
    } else {
      window.location.href = uiLang() === 'en' ? '/en/' : '/zh/';
    }
  }

  function applyI18n() {
    document.documentElement.lang = uiLang() === 'en' ? 'en' : 'zh-CN';
    document.querySelectorAll('[data-i18n]').forEach(function (node) {
      node.textContent = t(node.getAttribute('data-i18n'));
    });
    document.querySelectorAll('[data-back]').forEach(function (node) {
      node.setAttribute('aria-label', uiLang() === 'en' ? 'Back' : '返回上一级');
    });
    document.querySelectorAll('[data-i18n-placeholder]').forEach(function (node) {
      node.placeholder = t(node.getAttribute('data-i18n-placeholder'));
    });
    document.querySelectorAll('[data-lang]').forEach(function (node) {
      node.classList.toggle('active', node.getAttribute('data-lang') === state.lang);
    });
    renderCategoryTabs();
  }

  function renderCategoryTabs() {
    if (!categoryTabs) return;
    categoryTabs.innerHTML = '';
    if (categories.length < 2) return;
    categories.forEach(function (id) {
      var btn = el('button', 'category-tab', categoryLabel(id));
      btn.type = 'button';
      btn.setAttribute('role', 'tab');
      btn.setAttribute('data-category', id);
      if (id === state.category) btn.classList.add('active');
      btn.addEventListener('click', function () {
        if (state.category === id) return;
        stopSpeaking();
        state.category = id;
        if ((window.location.hash || '').indexOf('#/landmark/') === 0) {
          window.location.hash = '';
        }
        applyI18n();
        renderGrid();
      });
      categoryTabs.appendChild(btn);
    });
  }

  // Cards always show both names so the grid stays comparable across modes.
  function cardName(item) { return item.name_zh + ' / ' + item.name_en; }
  function detailName(item) {
    if (state.lang === 'zh') return item.name_zh;
    if (state.lang === 'en') return item.name_en;
    return item.name_zh + ' / ' + item.name_en;
  }

  function allImages(item) {
    return [item.image].concat(item.images || []);
  }

  function imageNode(image, item, large) {
    var img = el('img');
    // Cards keep the cropped thumbnail; the detail view uses the full picture
    // when one is available, so long horizontal scrolls / tall hanging scrolls
    // can be explored instead of showing only the centre crop.
    img.src = large && image.full ? image.full : image.thumb;
    img.alt = uiLang() === 'en' ? image.alt_en : image.alt_zh;
    img.loading = 'lazy';
    img.dataset.id = item.id;
    img.dataset.page = image.page_url;

    if (!large) {
      // Every card thumbnail uses the same landscape 4:3 frame, centre-cropped,
      // so the grid stays uniform even for tall hanging scrolls.
      var box = el('div', 'card-img');
      box.appendChild(img);
      return box;
    }

    var figure = el('figure', 'detail-figure');
    var ratio = image.full_ratio;
    // Only scroll when aspect ratio exceeds 2:1 (landscape) or 1:2 (portrait).
    // Everything in between shows the whole picture with no cropping or scrolling.
    if (image.full) {
      if (ratio && ratio > 2) figure.classList.add('pan-x');
      else if (ratio && ratio < 0.5) figure.classList.add('pan-y');
      else figure.classList.add('portrait');
    } else if (image.orientation === 'portrait') {
      figure.classList.add('portrait');
    }

    var scroller = el('div', 'detail-image-scroll');
    scroller.appendChild(img);
    figure.appendChild(scroller);

    if (figure.classList.contains('pan-x') || figure.classList.contains('pan-y')) {
      var hint = el('div', 'scroll-hint');
      hint.textContent = figure.classList.contains('pan-x') ? t('scrollHint') : t('scrollHintV');
      figure.appendChild(hint);
    }
    return figure;
  }

  // Per-image bilingual caption lines with speech buttons (one line per visible
  // language), using the image's own alt text as its name.
  function captionNode(image) {
    var box = el('div', 'gallery-caption');
    ['zh', 'en'].forEach(function (lang) {
      if (state.lang !== 'both' && state.lang !== lang) return;
      var text = lang === 'zh' ? image.alt_zh : image.alt_en;
      if (!text) return;
      var line = el('div', 'caption-line ' + lang);
      line.appendChild(el('span', 'caption-text', text));
      if (speechSupported) {
        var btn = el('button', 'speak-btn caption-speak', '🔊');
        btn.type = 'button';
        btn.title = lang === 'zh' ? t('listenZh') : t('listenEn');
        btn.setAttribute('aria-label', btn.title);
        btn.addEventListener('click', function () {
          speak(text, lang, btn);
        });
        line.appendChild(btn);
      }
      box.appendChild(line);
    });
    return box;
  }

  function creditNode(image) {
    var line = el('div', 'credit-line');
    line.appendChild(el('span', '', image.author + ' · ' + image.license));
    var link = el('a', '', t('viewOriginal'));
    link.href = image.page_url;
    link.target = '_blank';
    link.rel = 'noopener';
    line.appendChild(link);
    return line;
  }

  // Single image: full figure + caption + credit. Multiple images: a main
  // stage plus a thumbnail strip; tapping a thumb swaps the stage in place.
  // Swiping is intentionally not used to change images (would fight pan-x).
  function galleryNode(item) {
    var imgs = allImages(item);
    var wrap = el('div', 'detail-gallery');
    var stage = el('div', 'gallery-stage');
    var thumbs = el('div', 'gallery-thumbs');
    var buttons = [];

    function show(index) {
      stopSpeaking();
      var image = imgs[index];
      stage.innerHTML = '';
      stage.appendChild(imageNode(image, item, true));
      stage.appendChild(captionNode(image));
      stage.appendChild(creditNode(image));
      buttons.forEach(function (b, i) {
        b.classList.toggle('active', i === index);
        b.setAttribute('aria-pressed', i === index ? 'true' : 'false');
      });
      attachImageErrors();
    }

    if (imgs.length > 1) {
      imgs.forEach(function (image, i) {
        var btn = el('button', 'gallery-thumb');
        btn.type = 'button';
        btn.title = uiLang() === 'en' ? image.alt_en : image.alt_zh;
        btn.setAttribute('aria-label', btn.title);
        var t = el('img');
        t.src = image.thumb;
        t.alt = '';
        t.loading = 'lazy';
        btn.appendChild(t);
        btn.addEventListener('click', function () { show(i); });
        buttons.push(btn);
        thumbs.appendChild(btn);
      });
    }

    wrap.appendChild(stage);
    if (imgs.length > 1) wrap.appendChild(thumbs);
    show(0);
    return wrap;
  }

  function imageFallback(img) {
    if (!img.parentNode) return;
    var box = el('div', 'image-fallback');
    box.appendChild(el('span', '', t('imageFallback')));
    var link = el('a', '', t('viewOriginal'));
    link.href = img.dataset.page || '#';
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
      // Level 2 entries stay in the data and in the credits, but the
      // public-facing grid only shows the Level 1 core collection.
      if (item.level !== 1) return false;
      if (item.category !== state.category) return false;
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
      card.appendChild(imageNode(item.image, item, false));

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

    function joinMeta(location, era) {
      return [location, era].filter(function (part) {
        return part && String(part).trim();
      }).join(' · ');
    }
    var metaZh = joinMeta(item.location_zh, item.era_zh);
    var metaEn = joinMeta(item.location_en, item.era_en);
    var visibleLangs = ['zh', 'en'].filter(function (lang) {
      if (state.lang !== 'both' && state.lang !== lang) return false;
      return lang === 'zh' ? !!metaZh : !!metaEn;
    });
    if (visibleLangs.length) {
      var meta = el('div', 'detail-meta');
      visibleLangs.forEach(function (lang) {
        var metaText = lang === 'zh' ? metaZh : metaEn;
        var line = el('div', 'meta-line ' + lang);
        line.appendChild(el('span', 'meta-text', metaText));
        if (speechSupported) {
          var btn = el('button', 'speak-btn meta-speak', '🔊');
          btn.type = 'button';
          btn.title = lang === 'zh' ? t('listenZh') : t('listenEn');
          btn.setAttribute('aria-label', btn.title);
          btn.addEventListener('click', function () {
            var label = lang === 'zh' ? item.name_zh : item.name_en;
            speak(label + '。' + metaText, lang, btn);
          });
          line.appendChild(btn);
        }
        meta.appendChild(line);
      });
      card.appendChild(meta);
    }

    card.appendChild(galleryNode(item));

    var zhSection = introSection(item, 'zh', item.intro_zh);
    if (zhSection) card.appendChild(zhSection);
    var enSection = introSection(item, 'en', item.intro_en);
    if (enSection) card.appendChild(enSection);

    var sources = el('section', 'sources');
    sources.appendChild(el('h3', '', t('sources')));
    var list = el('ul');
    item.sources.forEach(function (source) {
      var li = el('li');
      var a = el('a', '', uiLang() === 'en' ? source.label_en : source.label_zh);
      a.href = source.url;
      a.target = '_blank';
      a.rel = 'noopener';
      li.appendChild(a);
      list.appendChild(li);
    });
    sources.appendChild(list);
    card.appendChild(sources);

    var credit = el('div', 'detail-credit');
    var count = allImages(item).length;
    credit.appendChild(el('span', '', t('imageCount').replace('{n}', count)));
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
