(async () => {
  const graphs = document.querySelectorAll('pre.transcript-dot');
  if (!graphs.length) return;
  try {
    if (!await window.transcriptLoadRendererScripts('graphviz')) return;
    const viz = await window.Viz.instance();
    for (const source of graphs) {
      try {
        const svg = viz.renderString(source.textContent, {format: 'svg'});
        const img = new Image();
        img.className = 'transcript-svg';
        img.alt = 'Graphviz diagram';
        img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
        await img.decode();
        source.replaceWith(img);
      } catch (error) { console.warn('Could not draw DOT', error); }
    }
  } catch (error) { console.warn('Could not load Graphviz', error); }
})();
