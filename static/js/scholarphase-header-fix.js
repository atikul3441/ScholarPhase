/* ScholarPhase nav polish. Keeps original login and navigation links intact. */
(() => {
  'use strict';
  if (window.__scholarphaseHeaderPolish) return;
  window.__scholarphaseHeaderPolish = true;
  function init(){
    const header = document.querySelector('header');
    if (!header) return;
    const language = header.querySelector('.sp-unified-language');
    const nav = (language && language.closest('nav')) || header.querySelector('nav') || header.querySelector('.nav-shell, .site-nav');
    if (nav) nav.classList.add('sp-header-refined');
    if (!language) return;
    // Keep the selector before the login action, in a predictable location.
    if (nav) {
      const login = Array.from(nav.querySelectorAll('a,button')).find(el=>
        /^(?:log in|login)$/i.test((el.textContent || '').trim()) ||
        /\/login\/?(?:\?|$)/i.test(el.getAttribute('href') || ''));
      if (login) {
        let slot = login;
        while (slot.parentElement && slot.parentElement !== nav) slot = slot.parentElement;
        if (slot.parentElement === nav && slot !== language && !language.contains(slot)) {
          nav.insertBefore(language, slot);
        }
      }
    }
    const indicator = language.querySelector('.sp-translation-status');
    if (!indicator) return;
    indicator.setAttribute('tabindex','0');
    const sync = () => {
      const message = (indicator.textContent || '').trim();
      indicator.title = message;
      indicator.setAttribute('aria-label', message || 'Translation status');
    };
    sync();
    new MutationObserver(sync).observe(indicator,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:['data-error']});
  }
  if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
