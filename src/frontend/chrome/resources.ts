interface BrowserResource {
  type?: 'script' | 'style';  // default 'script'
  url: string;
  integrity: string;
  window_alias?: string;
  optional?: boolean;
  renderer?: string;
}

export interface RendererConfig {
  cache: string;
  resources: Record<string, BrowserResource>;
}

const encoder = new TextEncoder();

function base64(bytes) {
  let binary = '';
  bytes.forEach(byte => { binary += String.fromCharCode(byte); });
  return btoa(binary);
}

/** Check a library against the SRI hash recorded in the page config,
 *  so a tampered CDN response or cache entry is never executed.
 */
async function verified(resource: BrowserResource, text: string) {
  const [algorithm, expected] = resource.integrity.split('-', 2);
  if (algorithm !== 'sha384' || !expected) return false;
  const digest = await crypto.subtle.digest('SHA-384', encoder.encode(text));
  return base64(new Uint8Array(digest)) === expected;
}

/** Cache first, then the CDN. Both paths go through `verified`,
 *  so a stale or tampered cache entry is dropped and refetched instead of trusted.
 */
async function download(resource: BrowserResource, cacheName: string) {
  let cache;
  if ('caches' in window) {
    try { cache = await caches.open(cacheName); } catch (error) { cache = null; }
  }
  if (cache) {
    const found = await cache.match(resource.url);
    if (found) {
      const text = await found.text();
      if (await verified(resource, text)) return text;
      await cache.delete(resource.url);
    }
  }
  const response = await fetch(resource.url, { mode: 'cors', credentials: 'omit' });
  if (!response.ok) throw new Error(`${resource.url}: HTTP ${response.status}`);
  const text = await response.text();
  if (!await verified(resource, text)) {
    throw new Error(`${resource.url}: SHA-384 integrity check failed`);
  }
  if (cache) {
    await cache.put(resource.url, new Response(text, {
      headers: {
        'Content-Type': resource.type === 'style'
          ? 'text/css; charset=utf-8' : 'text/javascript; charset=utf-8'
      }
    }));
  }
  return text;
}

async function install(name: string, resource: BrowserResource, text: string) {
  // resource.type in 'style|script'
  if (resource.type === 'style') {
    // A stylesheet is inlined
    const style = document.createElement('style');
    style.dataset.tmdLibrary = name;
    style.textContent = text;
    document.head.appendChild(style);
    return Promise.resolve();
  }
  // a script runs from a blob URL, which keeps the CSP at `blob:`
  //  instead of allowing each CDN host to run code directly.
  return new Promise<void>((resolve, reject) => {
    const blob = new Blob([text], { type: 'text/javascript' });
    const url = URL.createObjectURL(blob);
    const script = document.createElement('script');
    script.src = url;
    script.dataset.tmdLibrary = name;
    script.onload = () => { URL.revokeObjectURL(url); resolve(); };
    script.onerror = () => { URL.revokeObjectURL(url); reject(new Error(`could not execute ${name}`)); };
    document.head.appendChild(script);
  });
}

export async function loadResource(name: string, config: RendererConfig): Promise<boolean> {
  try {
    const resource = config.resources[name];
    if (resource.type !== 'style' && window[resource.window_alias ?? name]) return true;
    await install(name, resource, await download(resource, config.cache));
    return true;
  } catch (error) {
    console.error(`Could not load ${name}`, error);
    return false;
  }
}
