(() => {
  const switcher = document.querySelector('.device-switch');
  if (switcher) {
    document.addEventListener('click', event => {
      if (!switcher.contains(event.target)) switcher.open = false;
    });
    switcher.addEventListener('keydown', event => {
      if (event.key === 'Escape' && switcher.open) {
        switcher.open = false;
        switcher.querySelector('summary').focus();
      }
    });
  }
  const figures = document.querySelectorAll('.fig');
  function setFit(fig, fit) {
    fig.dataset.fit = fit ? '1' : '0';
    const button = fig.querySelector('.fig-btn');
    if (!button) return;
    button.setAttribute('aria-pressed', fit ? 'false' : 'true');
    button.textContent = fit ? '1:1' : '适应宽度';
  }
  document.querySelectorAll('.fig-btn').forEach(button => {
    button.addEventListener('click', () => {
      const fig = button.closest('.fig');
      if (fig) setFit(fig, fig.dataset.fit !== '1');
    });
  });
  if (window.matchMedia('(max-width: 860px)').matches) {
    figures.forEach(fig => {
      if (!fig.hasAttribute('data-compact')) setFit(fig, false);
    });
  }
  let theme = 'light';
  try { if (localStorage.getItem('zixu-hardware-theme') === 'dark') theme = 'dark'; } catch (_) {}
  const button = document.querySelector('#theme');
  function applyTheme() {
    document.documentElement.dataset.theme = theme;
    button.textContent = theme.toUpperCase();
    button.setAttribute('aria-label', theme === 'light' ? '切换为深色主题' : '切换为浅色主题');
    try { localStorage.setItem('zixu-hardware-theme', theme); } catch (_) {}
  }
  button.addEventListener('click', () => { theme = theme === 'light' ? 'dark' : 'light'; applyTheme(); });
  applyTheme();
})();
