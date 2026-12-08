(() => {
  const switcher = document.querySelector('[data-bench-switcher]');
  const picker = switcher.querySelector('.bench-picker');
  const panels = switcher.querySelectorAll('[data-bench]');

  function showSelectedPanel() {
    const selected = picker.querySelector('input:checked').value;
    for (const panel of panels) {
      panel.hidden = panel.dataset.bench !== selected;
    }
  }

  picker.addEventListener('change', showSelectedPanel);
  showSelectedPanel();
  picker.hidden = false;
})();
