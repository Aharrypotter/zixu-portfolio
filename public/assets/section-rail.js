(() => {
  const main = document.querySelector('main');
  if (!main) return;

  const toc = main.querySelector('.jump, .toc');
  const entries = [];

  function addEntry(target, label) {
    if (!target || entries.some(entry => entry.target === target)) return;
    if (!target.id) target.id = 'page-overview';
    entries.push({target, label});
  }

  function isEnglish() {
    return document.documentElement.lang.startsWith('en');
  }

  addEntry(main, () => isEnglish() ? 'Overview' : '概览');
  if (toc) {
    toc.querySelectorAll('a[href^="#"]').forEach(link => {
      const id = link.getAttribute('href').slice(1);
      addEntry(document.getElementById(id), () => link.textContent.trim());
    });
  } else {
    main.querySelectorAll('[data-section-nav]').forEach(target => {
      addEntry(target, () => isEnglish()
        ? target.dataset.sectionNavEn || target.dataset.sectionNav
        : target.dataset.sectionNav);
    });
  }
  addEntry(document.getElementById('contact'), () => isEnglish() ? 'Contact' : '联系');
  if (entries.length < 2) return;

  const rail = document.createElement('nav');
  rail.className = 'section-rail';
  for (const entry of entries) {
    entry.link = document.createElement('a');
    entry.link.href = `#${encodeURIComponent(entry.target.id)}`;
    rail.append(entry.link);
  }
  const preview = document.createElement('div');
  preview.className = 'section-rail-preview';
  preview.setAttribute('aria-hidden', 'true');
  const previewTitle = document.createElement('strong');
  const previewCopy = document.createElement('span');
  preview.append(previewTitle, previewCopy);
  rail.append(preview);
  main.before(rail);

  function updateLabels() {
    rail.setAttribute('aria-label', isEnglish() ? 'Page sections' : '左侧章节导航');
    for (const entry of entries) {
      entry.link.setAttribute('aria-label', entry.label());
    }
    if (previewed) updatePreviewCopy(previewed);
  }

  let active;
  let previewed;
  let scheduled = false;

  function markCenter(entry) {
    return entry.link.offsetTop + entry.link.offsetHeight / 2;
  }

  function textOf(element) {
    return element.innerText.replace(/\s+/g, ' ').trim();
  }

  function updatePreviewCopy(entry) {
    previewTitle.textContent = entry.label();
    const introductions = entry.target.querySelectorAll(
      ':scope > p, .plede, .hero-copy, .catalog-heading p, .pr-lead'
    );
    const paragraphs = entry.target.querySelectorAll('p, .fig-cap-n, .dt-v, .fig-cap-t');
    for (const element of [...introductions, ...paragraphs]) {
      if (element.closest('[hidden], details:not([open])')) continue;
      const copy = textOf(element);
      if (!copy || copy === previewTitle.textContent) continue;
      previewCopy.textContent = copy;
      return;
    }
    const labels = entry.target.querySelectorAll('.device-card h2');
    previewCopy.textContent = [...labels].map(element => textOf(element).replace(/↗$/, '').trim()).join(' · ');
  }

  function showPreview(entry, pointerY) {
    const centers = entries.map(markCenter);
    const center = centers[entries.indexOf(entry)];
    const origin = pointerY ?? center;
    entries.forEach((item, index) => {
      const proximity = Math.max(0, 1 - Math.abs(centers[index] - origin) / 96);
      const width = item === entry ? 35 : Math.max(
        item === active ? 17 : 9, 9 + 25 * proximity ** 1.5
      );
      item.link.style.setProperty('--rail-mark-width', `${width.toFixed(2)}px`);
    });
    if (previewed !== entry) {
      previewed?.link.removeAttribute('data-previewed');
      entry.link.setAttribute('data-previewed', '');
      previewed = entry;
      updatePreviewCopy(entry);
      const top = rail.getBoundingClientRect().top;
      const half = preview.offsetHeight / 2;
      const y = Math.max(12 + half, Math.min(top + center, window.innerHeight - 12 - half));
      preview.style.setProperty('--rail-preview-y', `${y - top}px`);
      preview.setAttribute('data-visible', '');
    }
  }

  function clearPreview() {
    previewed?.link.removeAttribute('data-previewed');
    previewed = undefined;
    preview.removeAttribute('data-visible');
    entries.forEach(entry => entry.link.style.removeProperty('--rail-mark-width'));
  }

  function updatePosition() {
    scheduled = false;
    if (!rail.getClientRects().length) return;

    const readingLine = Math.max(104, Math.min(window.innerHeight * 0.2, 144));
    const tops = entries.map(entry => entry.target.getBoundingClientRect().top);
    const last = entries.length - 1;
    const documentBottom = document.documentElement.scrollHeight - window.innerHeight;
    let index = Math.max(0, tops.findLastIndex(top => top <= readingLine));
    if (documentBottom > 0 && window.scrollY >= documentBottom - 2
        && tops[last] < window.innerHeight) {
      index = last;
    }

    const next = entries[index];
    if (next !== active) {
      active?.link.removeAttribute('aria-current');
      next.link.setAttribute('aria-current', 'location');
      active = next;
    }
  }

  function schedulePosition() {
    if (scheduled) return;
    scheduled = true;
    requestAnimationFrame(updatePosition);
  }

  updateLabels();
  schedulePosition();
  function previewPointer(event) {
    if (event.pointerType === 'touch') return;
    const entry = entries.find(item => item.link === event.target.closest('a'));
    if (entry) showPreview(entry, event.clientY - rail.getBoundingClientRect().top);
  }
  rail.addEventListener('pointerover', previewPointer, {passive: true});
  rail.addEventListener('pointermove', previewPointer, {passive: true});
  rail.addEventListener('pointerleave', () => {
    const focused = entries.find(entry => entry.link === document.activeElement);
    if (focused?.link.matches(':focus-visible')) showPreview(focused);
    else clearPreview();
  });
  rail.addEventListener('focusin', event => {
    const entry = entries.find(item => item.link === event.target);
    if (entry?.link.matches(':focus-visible')) showPreview(entry);
  });
  rail.addEventListener('focusout', event => {
    if (!rail.contains(event.relatedTarget)) clearPreview();
  });
  rail.addEventListener('keydown', event => {
    if (event.key === 'Escape') clearPreview();
  });
  window.addEventListener('scroll', schedulePosition, {passive: true});
  window.addEventListener('resize', () => {
    clearPreview();
    schedulePosition();
  });
  window.addEventListener('hashchange', schedulePosition);
  new ResizeObserver(schedulePosition).observe(main);
  new MutationObserver(() => {
    requestAnimationFrame(updateLabels);
  }).observe(document.documentElement, {attributes: true, attributeFilter: ['lang']});
})();
