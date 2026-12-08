document.querySelectorAll('[data-path-explorer]').forEach((figure) => {
  const picker = figure.querySelector('[data-path-picker]');
  const plate = figure.querySelector('.fig-plate');
  const layers = figure.querySelectorAll('[data-paths]');
  const details = figure.querySelectorAll('[data-path-detail]');

  function showPath(path) {
    figure.dataset.activePath = path;
    layers.forEach((layer) => {
      const selected = layer.dataset.paths.split(' ').includes(path);
      if (layer.hasAttribute('data-reveal')) {
        layer.setAttribute('visibility', selected ? 'visible' : 'hidden');
      } else {
        layer.classList.toggle('is-muted', path !== 'overview' && !selected);
      }
    });
    details.forEach((detail) => {
      detail.hidden = detail.dataset.pathDetail !== path;
    });
  }

  picker.addEventListener('change', (event) => {
    const {value, dataset} = event.target;
    showPath(value);
    plate.scrollLeft = plate.scrollWidth * Number(dataset.pan ?? 0);
  });

  showPath(picker.querySelector('input:checked').value);
  picker.hidden = false;
});

function openLinkedEvidence() {
  const target = document.querySelector(':target');
  let disclosure = target?.closest('details.ascend-evidence');
  let opened = false;
  while (disclosure) {
    if (!disclosure.open) {
      disclosure.open = true;
      opened = true;
    }
    disclosure = disclosure.parentElement.closest('details.ascend-evidence');
  }
  if (opened) target.scrollIntoView();
}

window.addEventListener('hashchange', openLinkedEvidence);
openLinkedEvidence();
