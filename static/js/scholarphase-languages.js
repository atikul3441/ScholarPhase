/* ScholarPhase — site-wide translation, one selector, no misleading partial-language mode.
 * Requires the Django /sp-i18n/translate/ backend and a configured translation service.
 * All changes are textContent or safe text attributes; links and form data stay intact. */
(() => {
  'use strict';
  if (window.__scholarPhaseI18nV2) return;
  window.__scholarPhaseI18nV2 = true;
  const LANGUAGES = [
  [
    "en",
    "English"
  ],
  [
    "bn",
    "বাংলা"
  ],
  [
    "ar",
    "العربية"
  ],
  [
    "fr",
    "Français"
  ],
  [
    "de",
    "Deutsch"
  ],
  [
    "es",
    "Español"
  ],
  [
    "it",
    "Italiano"
  ],
  [
    "pt",
    "Português"
  ],
  [
    "pt-br",
    "Português (Brasil)"
  ],
  [
    "nl",
    "Nederlands"
  ],
  [
    "tr",
    "Türkçe"
  ],
  [
    "ru",
    "Русский"
  ],
  [
    "zh-hans",
    "简体中文"
  ],
  [
    "zh-hant",
    "繁體中文"
  ],
  [
    "ja",
    "日本語"
  ],
  [
    "ko",
    "한국어"
  ],
  [
    "hi",
    "हिन्दी"
  ],
  [
    "ur",
    "اردو"
  ],
  [
    "th",
    "ไทย"
  ],
  [
    "vi",
    "Tiếng Việt"
  ],
  [
    "id",
    "Bahasa Indonesia"
  ],
  [
    "ms",
    "Bahasa Melayu"
  ],
  [
    "sv",
    "Svenska"
  ],
  [
    "da",
    "Dansk"
  ],
  [
    "nb",
    "Norsk bokmål"
  ],
  [
    "fi",
    "Suomi"
  ],
  [
    "pl",
    "Polski"
  ],
  [
    "hu",
    "Magyar"
  ],
  [
    "cs",
    "Čeština"
  ],
  [
    "el",
    "Ελληνικά"
  ],
  [
    "ro",
    "Română"
  ],
  [
    "uk",
    "Українська"
  ],
  [
    "he",
    "עברית"
  ],
  [
    "fa",
    "فارسی"
  ],
  [
    "sk",
    "Slovenčina"
  ],
  [
    "sw",
    "Kiswahili"
  ],
  [
    "et",
    "Eesti"
  ],
  [
    "az",
    "Azərbaycan dili"
  ],
  [
    "bg",
    "Български"
  ],
  [
    "ca",
    "Català"
  ],
  [
    "eo",
    "Esperanto"
  ],
  [
    "eu",
    "Euskara"
  ],
  [
    "ga",
    "Gaeilge"
  ],
  [
    "gl",
    "Galego"
  ],
  [
    "ky",
    "Кыргызча"
  ],
  [
    "lt",
    "Lietuvių"
  ],
  [
    "lv",
    "Latviešu"
  ],
  [
    "sl",
    "Slovenščina"
  ],
  [
    "sq",
    "Shqip"
  ],
  [
    "tl",
    "Tagalog"
  ]
];
  const LANG_CODES = new Set(LANGUAGES.map(x => x[0]));
  const langKey = 'scholarphase_ui_language';
  const endpoint = '/sp-i18n/translate/';
  const originals = new WeakMap();
  const originalsAttrs = new WeakMap();
  let active = 'en', selector, status, providerReady = false, revision = 0, queued = false, busy = false, started = false;
  let observer, debounceTimer;
  const local = new Map();
  const SKIP = 'script,style,noscript,textarea,pre,code,svg,canvas,template,[contenteditable="true"],[data-no-translate],[data-sp-ignore],.sp-unified-language,.sp-translation-status,.sp-translation-sensitive,.sp-language-retired,#siteLanguage';
  const rtl = new Set(['ar', 'ur', 'he', 'fa']);
  const readLang = () => { try { const raw = localStorage.getItem(langKey); const x = raw === 'no' ? 'nb' : raw; return LANG_CODES.has(x) ? x : 'en'; } catch { return 'en'; } };
  const saveLang = x => { try { localStorage.setItem(langKey, x); } catch { } };
  const clean = x => String(x || '').replace(/\s+/g, ' ').trim();
  const isWords = x => x.length > 1 && /[^\s\d.,;:!?'"()\[\]{}\-+%=€$£&\/|]/u.test(x) && !/^https?:\/\//.test(x) && !/\S+@\S+\.\S+/.test(x);
  function report(message, error = false) { if (!status) return; status.textContent = message; status.dataset.error = String(error); }
  function getCSRF() {
    const metaToken = document.querySelector(
      'meta[name="csrf-token"]'
    )?.content?.trim();

    const validToken = /^[a-zA-Z0-9]{32}$|^[a-zA-Z0-9]{64}$/;

    if (metaToken && validToken.test(metaToken)) {
      return metaToken;
    }

    const cookies = document.cookie.split(';');

    for (const cookie of cookies) {
      const item = cookie.trim();

      if (item.startsWith('csrftoken=')) {
        const token = decodeURIComponent(
          item.substring('csrftoken='.length)
        );

        if (validToken.test(token)) {
          return token;
        }
      }
    }

    throw new Error('Valid CSRF token not found. Refresh the page.');
  }
  function hasLanguageOptions(el) { return el instanceof HTMLSelectElement && Array.from(el.options).some(o => /^(en|bn|ar|fr|de|ja)$/i.test(o.value)) && Array.from(el.options).some(o => /english|বাংলা|français|العربية/i.test(o.textContent)); }
  function isLanguageControl(el) {
    if (el.closest('.sp-unified-language')) return false;
    if (el.classList.contains('sp-language-addon') || el.classList.contains('sp-language-extended')) return true;
    if (hasLanguageOptions(el)) return true;
    const t = clean(el.textContent);
    const tag = el.tagName.toLowerCase();
    if (tag === 'button' || tag === 'summary') {
      if (/^(EN|BN|English|বাংলা|Language|Languages|ভাষা)$/i.test(t)) return true;
    }
    if ((tag === 'label' || tag === 'span') && /^(Languages|Language|ভাষা)$/i.test(t)) return true;
    return false;
  }
  function retireOldLanguageControls(header) {
    Array.from(header.querySelectorAll('.sp-language-addon,.sp-language-extended,select,button,summary,label,span')).forEach(el => {
      if (!isLanguageControl(el)) return;
      let toHide = el;
      if (el.classList.contains('sp-language-addon') || el.classList.contains('sp-language-extended')) { toHide = el; }
      else if (el.matches('button,summary')) {
        const wrapper = el.closest('.dropdown,[class*="lang-switch"],[class*="language-switch"],details');
        if (wrapper && header.contains(wrapper)) toHide = wrapper;
      }
      else if (el.matches('select') || el.matches('label')) {
        const wrapper = el.closest('.sp-language-addon,[class*="language-picker"],[class*="language-selector"]');
        if (wrapper && header.contains(wrapper)) toHide = wrapper;
      }
      // Never hide a wrapper holding unrelated Login/Sign-up buttons.
      if (/login|log in|sign up|get started/i.test(clean(toHide.textContent)) && toHide !== el) toHide = el;
      toHide.classList.add('sp-language-retired');
    });
  }
  function mountSelector() {
    const header = document.querySelector('header') || document.querySelector('nav');
    if (!header) return false;
    const oldAddon = header.querySelector('.sp-language-addon');
    const legacy = Array.from(header.querySelectorAll('select')).find(hasLanguageOptions);
    let anchor = oldAddon || legacy || Array.from(header.querySelectorAll('button')).find(x => /^(EN|BN|English|বাংলা)$/i.test(clean(x.textContent)));
    const container = document.createElement('div'); container.className = 'sp-unified-language'; container.dataset.spIgnore = 'true';
    const label = document.createElement('label'); label.setAttribute('for', 'sp-language-choice'); label.textContent = 'Language';
    selector = document.createElement('select'); selector.id = 'sp-language-choice'; selector.setAttribute('aria-label', 'Choose language for the whole website');
    for (const [code, name] of LANGUAGES) { const option = document.createElement('option'); option.value = code; option.textContent = name; selector.appendChild(option) }
    status = document.createElement('div'); status.className = 'sp-translation-status'; status.setAttribute('role', 'status'); status.setAttribute('aria-live', 'polite');
    container.append(label, selector, status);
    if (anchor && anchor.parentElement) { anchor.parentElement.insertBefore(container, anchor) }
    else { const nav = header.querySelector('nav') || header; nav.appendChild(container) }
    retireOldLanguageControls(header);
    selector.value = readLang();
    selector.addEventListener('change', () => setLanguage(selector.value));
    return true;
  }
  function getNodes() {
    const arr = [];
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        const parent = node.parentElement;
        if (!parent || parent.closest(SKIP)) return NodeFilter.FILTER_REJECT;
        const known = originals.get(node);
        const t = clean(known && node.textContent === known.last ? known.text : node.textContent);
        if (!isWords(t) || /^(scholar\s?phase)$/i.test(t)) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    let node; while ((node = walker.nextNode())) {
      const existing = originals.get(node);
      if (!existing) originals.set(node, { text: node.textContent, last: node.textContent });
      else if (node.textContent !== existing.last) { existing.text = node.textContent; existing.last = node.textContent; }
      arr.push({ node, source: originals.get(node).text });
    }
    return arr;
  }
  function getAttrs() {
    const arr = [];
    document.querySelectorAll('input[placeholder],textarea[placeholder],button[title],a[title],img[alt],input[aria-label],button[aria-label]').forEach(el => {
      if (el.closest(SKIP)) return;
      let known = originalsAttrs.get(el);
      if (!known) { known = {}; originalsAttrs.set(el, known) }
      for (const attr of ['placeholder', 'title', 'alt', 'aria-label']) {
        if (!el.hasAttribute(attr)) continue;
        const v = el.getAttribute(attr), entry = known[attr];
        if (!entry) known[attr] = { text: v, last: v };
        else if (entry.last !== v) { entry.text = v; entry.last = v; }
        if (isWords(clean(known[attr].text))) arr.push({ el, attr, source: known[attr].text });
      }
    });
    return arr;
  }
  function originalState() {
    if (observer) observer.disconnect();
    for (const item of getNodes()) { const x = originals.get(item.node); if (x) { item.node.textContent = x.text; x.last = x.text } }
    for (const item of getAttrs()) { const x = originalsAttrs.get(item.el)?.[item.attr]; if (x) { item.el.setAttribute(item.attr, x.text); x.last = x.text } }
    observe();
  }
  async function fetchProvider() {
    try {
      const r = await fetch(endpoint, { credentials: 'same-origin' });
      if (!r.ok) throw Error('Translation endpoint unavailable');
      const data = await r.json(); providerReady = Boolean(data.configured);
      if (!providerReady) report('Set up a translation provider to translate every page.', true);
      return providerReady;
    } catch (e) { providerReady = false; report('Translation server not configured. See README.', true); return false; }
  }
  let controller;
  function isCurrent(code, version) { return active === code && revision === version; }
  function applyTranslations(entries, attrs, map, code, version) {
    if (!isCurrent(code, version)) return;
    if (observer) observer.disconnect();
    try {
      for (const {node, source} of entries) {
        const x = originals.get(node), t = map.get(clean(source));
        if (!node.isConnected || !x || x.text !== source || node.textContent !== x.last || typeof t !== 'string' || !t) continue;
        const value = (source.match(/^\s*/)?.[0] || '') + t + (source.match(/\s*$/)?.[0] || '');
        if (node.textContent !== value) node.textContent = value;
        x.last = value;
      }
      for (const {el, attr, source} of attrs) {
        const x = originalsAttrs.get(el)?.[attr], t = map.get(clean(source));
        if (!el.isConnected || !x || x.text !== source || el.getAttribute(attr) !== x.last || typeof t !== 'string' || !t) continue;
        if (el.getAttribute(attr) !== t) el.setAttribute(attr, t);
        x.last = t;
      }
    } finally { observe(); }
  }
  function priority(item) {
    const el = item.el || item.node.parentElement;
    if (!el || !el.getClientRects().length) return 2;
    const r = el.getBoundingClientRect();
    return r.bottom >= 0 && r.top <= window.innerHeight ? 0 : 1;
  }
  async function translatePage(code, version) {
    if (!providerReady && !await fetchProvider()) throw Error('Configure LibreTranslate first.');
    if (!isCurrent(code, version)) return;
    const entries = getNodes(), attrs = getAttrs();
    const items = [...entries, ...attrs].sort((a,b) => priority(a)-priority(b));
    const texts = [...new Set(items.map(x => clean(x.source)).filter(x => x.length && x.length <= 900))];
    const map = local.get(code) || new Map(); local.set(code, map);
    const missing = texts.filter(t => !map.has(t));
    applyTranslations(entries, attrs, map, code, version);
    const total = missing.length;
    if (total) report('Translating ' + code + ' · 0/' + total);
    const signal = controller.signal;
    for (let i=0; i<total; i+=22) {
      if (!isCurrent(code, version)) return;
      const slice = missing.slice(i,i+22);
      const r = await fetch(endpoint, {method:'POST', credentials:'same-origin', signal,
        headers:{'Content-Type':'application/json','X-CSRFToken':getCSRF()},
        body:JSON.stringify({target:code,texts:slice})});
      const result = await r.json().catch(() => ({}));
      if (!isCurrent(code, version)) return;
      if (!r.ok || !Array.isArray(result.translations) || result.translations.length !== slice.length || result.translations.some(t=>typeof t!=='string')) {
        throw Error(result.error || 'Translation service returned an invalid response (HTTP '+r.status+').');
      }
      slice.forEach((source,j)=>map.set(source,result.translations[j]));
      applyTranslations(entries,attrs,map,code,version);
      report('Translating '+code+' · '+Math.min(i+22,total)+'/'+total);
    }
    if (isCurrent(code, version)) report('Translation complete · '+code+' · verify scholarship terms on official sites.');
  }
  function setLanguage(code) {
    if (!LANG_CODES.has(code)) return;
    revision++;
    if (controller) controller.abort();
    controller = new AbortController();
    clearTimeout(debounceTimer);
    active = code; saveLang(code); selector.value = code;
    document.documentElement.lang = code;
    document.documentElement.dir = rtl.has(code) ? 'rtl' : 'ltr';
    originalState();
    queued = code !== 'en';
    report(queued ? 'Translating '+code+'…' : '');
    if (queued) drain();
  }
  async function drain() {
    if (busy || !queued || active === 'en') return;
    busy = true;
    try {
      while (queued && active !== 'en') {
        queued = false;
        const version = revision, code = active;
        try { await translatePage(code, version); }
        catch (err) {
          if (isCurrent(code, version)) {
            queued = false; clearTimeout(debounceTimer);
            report('Translation failed ('+code+'): '+err.message+' · select English to reset.', true);
          }
        }
      }
    } finally { busy = false; }
  }
  function observe() {
    if (!observer) return;
    observer.observe(document.body, { subtree: true, characterData: true, childList: true, attributes: true, attributeFilter: ['placeholder','title','alt','aria-label'] });
  }
  function schedule(records) {
    if (active === 'en') return;
    const relevant = records.some(r => {
      const el = r.target.nodeType === 1 ? r.target : r.target.parentElement;
      return el && !el.closest(SKIP);
    });
    if (!relevant) return;
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => { queued = true; drain(); }, 900);
  }
  function init() {
    if (started) return; started = true;
    if (!mountSelector()) return;
    try { localStorage.removeItem('scholarphase-lang'); document.cookie = 'django_language=en; path=/; SameSite=Lax'; } catch { }
    observer = new MutationObserver(schedule); observe();
    setLanguage(readLang());
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
