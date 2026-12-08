/* ScholarPhase — site-wide translation, one selector, no misleading partial-language mode.
 * Requires the Django /sp-i18n/translate/ backend and a configured translation service.
 * All changes are textContent or safe text attributes; links and form data stay intact. */
(() => {
  'use strict';
  if (window.__scholarPhaseI18nV2) return;
  window.__scholarPhaseI18nV2 = true;
  const LANGUAGES = [
    ['en', 'English'], ['bn', 'বাংলা'], ['ar', 'العربية'], ['fr', 'Français'], ['de', 'Deutsch'],
    ['es', 'Español'], ['it', 'Italiano'], ['pt', 'Português'], ['nl', 'Nederlands'], ['tr', 'Türkçe'],
    ['ru', 'Русский'], ['zh-hans', '简体中文'], ['ja', '日本語'], ['ko', '한국어'], ['hi', 'हिन्दी'],
    ['ur', 'اردو'], ['th', 'ไทย'], ['vi', 'Tiếng Việt'], ['id', 'Bahasa Indonesia'], ['ms', 'Bahasa Melayu'],
    ['sv', 'Svenska'], ['da', 'Dansk'], ['no', 'Norsk'], ['fi', 'Suomi'], ['pl', 'Polski'],
    ['hu', 'Magyar'], ['cs', 'Čeština'], ['el', 'Ελληνικά'], ['ro', 'Română'], ['uk', 'Українська'],
    ['he', 'עברית'], ['fa', 'فارسی'], ['sk', 'Slovenčina'], ['sw', 'Kiswahili'], ['et', 'Eesti']
  ];
  const LANG_CODES = new Set(LANGUAGES.map(x => x[0]));
  const langKey = 'scholarphase_ui_language';
  const endpoint = '/sp-i18n/translate/';
  const originals = new WeakMap();
  const originalsAttrs = new WeakMap();
  let active = 'en', selector, status, providerReady = false, pending = 0, busy = false, started = false;
  let observer, debounceTimer;
  const local = new Map();
  const SKIP = 'script,style,noscript,textarea,pre,code,svg,canvas,template,[contenteditable="true"],[data-no-translate],[data-sp-ignore],.sp-unified-language,.sp-translation-status,.sp-translation-sensitive';
  const rtl = new Set(['ar', 'ur', 'he', 'fa']);
  const readLang = () => { try { const x = localStorage.getItem(langKey); return LANG_CODES.has(x) ? x : 'en'; } catch { return 'en'; } };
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
        const t = clean(node.textContent);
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
  async function requestTranslations(texts, code) {
    const map = local.get(code) || new Map(); local.set(code, map);
    const unique = [...new Set(texts)].filter(t => !map.has(t));
    for (let i = 0; i < unique.length; i += 22) {
      const slice = unique.slice(i, i + 22);
      const r = await fetch(endpoint, { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCSRF() }, body: JSON.stringify({ target: code, texts: slice }) });
      const result = await r.json().catch(() => ({}));
      if (!r.ok || !Array.isArray(result.translations) || result.translations.length !== slice.length) throw Error(result.error || 'Translation service unavailable');
      slice.forEach((source, j) => map.set(source, result.translations[j]));
    }
    return map;
  }
  async function translatePage(code) {
    if (busy || code === 'en') return;
    if (!providerReady && !await fetchProvider()) throw Error('Configure LibreTranslate or Google Cloud Translation first');
    busy = true; report('Translating page…');
    try {
      const entries = getNodes(), attrs = getAttrs();
      const texts = [...entries, ...attrs].map(x => clean(x.source)).filter(x => x.length < 900);
      const map = await requestTranslations(texts, code);
      if (active !== code) return;
      if (observer) observer.disconnect();
      entries.forEach(({ node, source }) => {
        const translation = map.get(clean(source)); if (!translation) return;
        const prefix = source.match(/^\s*/)?.[0] || '', suffix = source.match(/\s*$/)?.[0] || '';
        node.textContent = prefix + translation + suffix;
        const x = originals.get(node); if (x) x.last = node.textContent;
      });
      attrs.forEach(({ el, attr, source }) => {
        const t = map.get(clean(source)); if (!t) return; el.setAttribute(attr, t);
        const x = originalsAttrs.get(el)?.[attr]; if (x) x.last = t;
      });
      report('Translated automatically · verify scholarship terms on official sites.');
    } finally { busy = false; observe() }
  }
  async function setLanguage(code) {
    if (!LANG_CODES.has(code)) return;
    const prev = active;
    if (code === 'en') {
      active = code; saveLang(code); selector.value = code; document.documentElement.lang = 'en'; document.documentElement.dir = 'ltr'; originalState(); report(''); return;
    }
    if (!providerReady && !await fetchProvider()) {
      selector.value = prev; report('Full translation needs a configured provider.', true); return;
    }
    active = code; saveLang(code); selector.value = code; document.documentElement.lang = code;
    document.documentElement.dir = rtl.has(code) ? 'rtl' : 'ltr';
    try { originalState(); await translatePage(code) }
    catch (err) { active = 'en'; saveLang('en'); selector.value = 'en'; document.documentElement.dir = 'ltr'; document.documentElement.lang = 'en'; originalState(); report('Translation failed: ' + err.message, true) }
  }
  function observe() {
    if (!observer) return;
    observer.observe(document.body, { subtree: true, characterData: true, childList: true });
  }
  function schedule() {
    if (busy || active === 'en') return;
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(() => translatePage(active).catch(e => report('Translation update failed: ' + e.message, true)), 900);
  }
  function init() {
    if (started) return; started = true;
    if (!mountSelector()) return;
    try { document.cookie = 'django_language=en; path=/; SameSite=Lax' } catch { }
    observer = new MutationObserver(schedule); observe();
    const selected = readLang();
    fetchProvider().then(ok => { if (selected !== 'en' && ok) setLanguage(selected); else if (selected !== 'en') { selector.value = 'en'; saveLang('en'); } });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
