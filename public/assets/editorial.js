(() => {
  'use strict';
  const root = document.documentElement;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const english = () => root.lang === 'en';
  const translate = container => container.querySelectorAll('[data-zh]').forEach(el => {
    el.innerHTML = el.dataset[english() ? 'en' : 'zh'];
  });
  const browsers = [];
  document.querySelectorAll('[data-editorial-browser]').forEach(container => {
    const rows = Array.from(container.querySelectorAll('[data-entry]'));
    const preview = container.querySelector('[data-preview-content]');
    let active;
    const select = row => {
      if (!row || row.hidden) return;
      active = row;
      rows.forEach(item => item.classList.toggle('is-active', item === row));
      preview.replaceChildren(row.querySelector('template').content.cloneNode(true));
      translate(preview);
    };
    rows.forEach(row => {
      row.addEventListener('pointerenter', event => { if (event.pointerType !== 'touch') select(row); });
      row.addEventListener('focus', () => select(row));
    });
    select(rows[0]);
    browsers.push({rows, select, refresh: () => select(active)});
  });
  let topic = 'all';
  const updateFilter = () => {
    let count = 0;
    browsers.forEach(browser => {
      browser.rows.forEach(row => { row.hidden = topic !== 'all' && row.dataset.topic !== topic; if (!row.hidden) count++; });
      browser.select(browser.rows.find(row => !row.hidden));
    });
    document.querySelectorAll('[data-writing-filter]').forEach(button => button.setAttribute('aria-pressed', String(button.dataset.writingFilter === topic)));
    const counter = document.querySelector('[data-writing-count]');
    if (counter) counter.textContent = english() ? `${count} articles` : `${count} 篇`;
  };
  document.querySelectorAll('[data-writing-filter]').forEach(button => button.addEventListener('click', () => {
    topic = button.dataset.writingFilter;
    updateFilter();
  }));
  const legacyLanguage = document.querySelector('.career-home, #work-list, #pr-results');
  if (!legacyLanguage) {
    root.lang = (globalThis.PortfolioLanguage?.initial || new URLSearchParams(location.search).get('lang')) === 'en' ? 'en' : 'zh-CN';
    const button = document.querySelector('#language');
    const apply = () => {
      translate(document);
      button.textContent = english() ? '中' : 'EN';
      button.setAttribute('aria-label', english() ? '切换为中文' : 'Switch to English');
    };
    button?.addEventListener('click', () => {
      root.lang = english() ? 'zh-CN' : 'en'; apply();
      const url = new URL(location.href);
      if (english()) url.searchParams.set('lang', 'en'); else url.searchParams.delete('lang');
      history.replaceState(null, '', url);
    });
    apply();
  }
  new MutationObserver(() => { browsers.forEach(b => b.refresh()); if(document.querySelector('[data-writing-count]')) updateFilter(); }).observe(root, {attributes:true, attributeFilter:['lang']});
  if (document.querySelector('[data-writing-count]')) updateFilter();
  const menu = document.querySelector('#site-menu');
  const toggle = document.querySelector('.menu-toggle');
  const close = document.querySelector('.menu-close');
  let oldOverflow = '';
  toggle?.addEventListener('click', () => {
    oldOverflow = document.body.style.overflow;
    menu.showModal(); document.body.style.overflow = 'hidden';
    toggle.setAttribute('aria-expanded', 'true'); close.focus();
  });
  close?.addEventListener('click', () => menu.close());
  menu?.addEventListener('close', () => {
    document.body.style.overflow = oldOverflow;
    toggle.setAttribute('aria-expanded', 'false'); toggle.focus({preventScroll:true});
  });
  menu?.addEventListener('click', event => { if (event.target.closest('a')) menu.close(); });
  const path = url => url.pathname.replace(/index\.html$/, '').replace(/\/$/, '') || '/';
  document.querySelectorAll('.site-header nav a').forEach(a => {
    const url = new URL(a.href); if (path(url) === path(new URL(location.href)) && !url.hash) a.setAttribute('aria-current', 'page');
  });
  // Navigation stays native; motion never delays following a link.
  document.addEventListener('click', event => {
    const a = event.target.closest('a[href]');
    if (!a || event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || a.hasAttribute('download') || (a.target && a.target !== '_self')) return;
    const url = new URL(a.href, location.href);
    if (english() && url.origin === location.origin && /^https?:$/.test(url.protocol) && path(url) !== path(new URL(location.href)) && /\/$|\.html$/.test(url.pathname)) {
      url.searchParams.set('lang', 'en');
      event.preventDefault(); location.assign(url.href);
    }
  });
  // A user can reduce motion further; the OS preference always takes precedence.
  let quiet = false;
  try { quiet = localStorage.getItem('zixu-quiet-motion') === 'true'; } catch {}
  const motionButton = document.createElement('button');
  motionButton.type = 'button'; motionButton.className = 'motion-control';
  document.querySelector('footer')?.append(motionButton);
  const applyMotion = () => {
    const off = quiet || reduced.matches;
    root.dataset.motion = off ? 'reduced' : 'system';
    motionButton.setAttribute('aria-pressed', String(off));
    motionButton.disabled = reduced.matches;
    motionButton.textContent = reduced.matches ? (english() ? 'Reduced motion · system' : '已减少动效 · 系统设置') : quiet ? (english() ? 'Reduced motion · on' : '减少动效 · 已开启') : (english() ? 'Reduce motion' : '减少动效');
    if (off) document.getAnimations?.().forEach(animation => animation.cancel());
  };
  motionButton.addEventListener('click', () => {
    quiet = !quiet;
    try { localStorage.setItem('zixu-quiet-motion', String(quiet)); } catch {}
    applyMotion();
  });
  reduced.addEventListener('change', applyMotion);
  new MutationObserver(applyMotion).observe(root, {attributes:true, attributeFilter:['lang']});
  applyMotion();

  // Reading position follows the existing section links, including deep links.
  const toc = document.querySelector('.toc');
  if (toc) {
    const entries = Array.from(toc.querySelectorAll('a[href^="#"]')).flatMap(link => {
      let id; try { id = decodeURIComponent(link.hash.slice(1)); } catch { return []; }
      const section = document.getElementById(id);
      return section ? [{link, section}] : [];
    });
    if (entries.length) {
      const status = document.createElement('p'); status.className = 'reading-position';
      toc.prepend(status);
      let pending = false;
      const update = () => {
        pending = false;
        let current = 0;
        entries.forEach((entry, i) => {
          const offset = (parseFloat(getComputedStyle(root).scrollPaddingTop) || 0) + (parseFloat(getComputedStyle(entry.section).scrollMarginTop) || 0) + 24;
          if (entry.section.getBoundingClientRect().top <= Math.max(140, offset)) current = i;
        });
        entries.forEach((entry, i) => {
          if (i === current) entry.link.setAttribute('aria-current', 'location');
          else entry.link.removeAttribute('aria-current');
        });
        status.textContent = english() ? `Section ${current + 1} / ${entries.length}` : `正在阅读 ${current + 1} / ${entries.length}`;
      };
      const schedule = () => { if (!pending) { pending = true; requestAnimationFrame(update); } };
      entries.forEach(({link, section}) => link.addEventListener('click', event => {
        if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        if (location.hash !== link.hash) history.pushState(null, '', link.hash);
        section.scrollIntoView({behavior: root.dataset.motion === 'reduced' ? 'instant' : 'smooth', block:'start'});
        const heading = section.querySelector('h2, h3') || section;
        heading.setAttribute('tabindex', '-1');
        heading.focus({preventScroll:true});
        schedule();
      }));
      window.addEventListener('scroll', schedule, {passive:true});
      window.addEventListener('resize', schedule);
      window.addEventListener('pageshow', schedule);
      new MutationObserver(schedule).observe(root, {attributes:true, attributeFilter:['lang']});
      update();
    }
  }
  root.classList.add('editorial-ready');
})();

function revealPortfolioHash(){let id;try{id=decodeURIComponent(location.hash.slice(1));}catch{return;}if(!id)return;const el=document.getElementById(id);if(!el)return;let parent=el.parentElement;let opened=false;while(parent){if(parent.tagName==='DETAILS'&&!parent.open){parent.open=true;opened=true;}parent=parent.parentElement;}if(opened)el.scrollIntoView();}window.addEventListener('hashchange',revealPortfolioHash);revealPortfolioHash();
