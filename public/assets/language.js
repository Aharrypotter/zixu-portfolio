/* Shared language preference. Explicit links win over the saved preference. */
(() => {
  const root = document.documentElement;
  const key = 'zixu-language';
  const requested = new URLSearchParams(location.search).get('lang');
  let saved;
  try { saved = localStorage.getItem(key); } catch {}
  const initial = requested === 'en' || requested === 'zh' ? requested : saved === 'en' ? 'en' : 'zh';
  root.lang = initial === 'en' ? 'en' : 'zh-CN';
  window.PortfolioLanguage = {initial};
  const current = () => root.lang === 'en' ? 'en' : 'zh';
  const localizeLinks = container => container.querySelectorAll('a[href]').forEach(a => {
    if (a.hasAttribute('download') || a.getAttribute('href').startsWith('#')) return;
    const url = new URL(a.href, location.href);
    if (url.origin !== location.origin || !/\/$|\.html$/.test(url.pathname)) return;
    url.searchParams.set('lang', current());
    if (a.href !== url.href) a.href = url.href;
  });
  const apply = () => {
    const lang = current();
    const url = new URL(location.href);
    url.searchParams.set('lang', lang);
    if (url.href !== location.href) history.replaceState(null, '', url);
    try { localStorage.setItem(key, lang); } catch {}
    const title = document.querySelector('title[data-title-en]');
    if (title) document.title = title.dataset[lang === 'en' ? 'titleEn' : 'titleZh'];
    const meta = document.querySelector('meta[name="description"][data-description-en]');
    if (meta) meta.content = meta.dataset[lang === 'en' ? 'descriptionEn' : 'descriptionZh'];
    document.querySelectorAll('[data-aria-en]').forEach(e => e.setAttribute('aria-label', e.dataset[lang === 'en' ? 'ariaEn' : 'ariaZh']));
    const button = document.querySelector('#language');
    if (button) {
      button.innerHTML = `<span lang="zh-CN" class="${lang === 'zh' ? 'is-current' : ''}">中文</span><span aria-hidden="true"> / </span><span lang="en" class="${lang === 'en' ? 'is-current' : ''}">EN</span>`;
      button.setAttribute('aria-label', lang === 'en' ? 'Switch language to Chinese / 切换为中文' : '切换为英文 / Switch to English');
      button.title = lang === 'en' ? 'Read this page in Chinese' : '阅读英文版';
    }
    localizeLinks(document);
  };
  document.addEventListener('DOMContentLoaded', () => {
    apply();
    new MutationObserver(apply).observe(root, {attributes: true, attributeFilter: ['lang']});
    // Dynamic project and article links also retain the selected language.
    new MutationObserver(records => {
      records.forEach(record => record.addedNodes.forEach(node => {
        if (node.nodeType !== 1) return;
        if (node.matches('a[href]')) localizeLinks(node.parentElement);
        else localizeLinks(node);
      }));
    }).observe(document.body, {childList: true, subtree: true});
  });
})();
