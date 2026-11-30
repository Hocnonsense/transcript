(async () => {
  const charts = document.querySelectorAll('script.transcript-vegalite-spec');
  if (!charts.length) return;
  function state(node, value) {
    const status = node.parentElement.querySelector('.transcript-status');
    if (status) {
      status.dataset.state = value;
      status.textContent = value;
    }
  }
  function failed(node) {
    state(node, node.parentElement.querySelector('.transcript-preview') ? 'offline' : 'unavailable');
  }
  charts.forEach(node => state(node, 'rendering'));
  try {
    await window.transcriptLoadRendererScripts('vegalite');
  } catch {
    charts.forEach(failed);
    return;
  }
  const dark = matchMedia('(prefers-color-scheme: dark)').matches;
  const theme = dark ? {
    background: 'transparent',
    axis: {domainColor: '#888', gridColor: '#3a3a3a', tickColor: '#888',
           labelColor: '#d5d5d5', titleColor: '#d5d5d5'},
    legend: {labelColor: '#d5d5d5', titleColor: '#d5d5d5'},
    title: {color: '#d5d5d5'}, view: {stroke: '#888'},
  } : {background: 'transparent'};
  for (const node of charts) {
    try {
      const target = document.createElement('div');
      await window.vegaEmbed(target, JSON.parse(node.textContent), {renderer: 'svg', config: theme});
      const preview = node.parentElement.querySelector('.transcript-preview');
      if (preview) preview.replaceWith(target);
      else node.before(target);
      state(node, 'interactive');
      node.remove();
    } catch { failed(node); }
  }
})();
