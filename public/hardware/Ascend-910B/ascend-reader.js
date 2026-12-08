document.querySelectorAll('.ascend-page [data-path-explorer]').forEach((figure) => {
  const controls = figure.querySelector('.fig-foot');
  controls.classList.add('memory-controls');
  figure.querySelector('figcaption').after(controls);
  figure.querySelector('.b910-path-options').classList.add('ascend-path-options');
});
