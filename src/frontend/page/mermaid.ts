import { loadResources, type RendererConfig } from '../chrome/resources';

/** Upgrade only Mermaid fences produced by markdown-it, after prose is visible. */
export async function renderMermaid(config: RendererConfig) {
  const blocks = document.querySelectorAll<HTMLElement>(
    '.tmd-md-rendered pre > code.language-mermaid'
  );
  if (!blocks.length) return;
  const resource = config.resources.find(entry => entry.name === 'mermaid');
  if (!resource) return;
  try {
    await loadResources([resource], config.cache);
  } catch (error) {
    console.warn('Could not load Mermaid', error);
    return;
  }
  window.mermaid.initialize({ startOnLoad: false });
  for (const [index, code] of blocks.entries()) {
    const pre = code.parentElement;
    const host = document.createElement('div');
    pre.before(host);
    try {
      const { svg } = await window.mermaid.render(
        'tmd-mermaid-' + index, code.textContent, host
      );
      host.innerHTML = svg;
      pre.hidden = true;
    } catch {
      host.remove();  // Keep an invalid diagram's source visible.
    }
  }
}
