document.querySelectorAll('[data-tensor-switch]').forEach(switcher => {
  const picker = switcher.querySelector('.tensor-picker');
  const panels = switcher.querySelectorAll('[data-tensor-pane]');

  function updatePanels() {
    const selected = picker.querySelector('input:checked').value;
    panels.forEach(panel => {
      panel.hidden = panel.dataset.tensorPane !== selected;
    });
  }

  picker.addEventListener('change', updatePanels);
  updatePanels();
  picker.hidden = false;
});
