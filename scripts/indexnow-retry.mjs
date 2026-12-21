const TRANSIENT_STATUS = new Set([408, 429, 500, 502, 503, 504]);
const MAX_RETRY_DELAY = 60_000;

function retryDelay(response, attempt) {
  const header = response?.headers.get("retry-after");
  if (!header) return 2 ** attempt * 1000;
  const seconds = Number(header);
  const date = Date.parse(header);
  const wait = Number.isFinite(seconds) ? seconds * 1000 : date - Date.now();
  if (!Number.isFinite(wait)) return 2 ** attempt * 1000;
  // Never retry earlier than a server-requested delay.
  return wait > MAX_RETRY_DELAY ? null : Math.max(0, wait);
}

/** Retry temporary network failures only. Each attempt has its own timeout. */
export async function fetchWithRetry(url, options = {}, {
  request = globalThis.fetch,
  sleep = ms => new Promise(resolve => setTimeout(resolve, ms)),
  attempts = 3,
} = {}) {
  for (let attempt = 1; attempt <= attempts; attempt++) {
    let response;
    try {
      response = await request(url, { ...options, signal: AbortSignal.timeout(20_000) });
    } catch (error) {
      if (attempt === attempts) throw error;
      console.warn(`Request failed (${error.message}); retrying ${attempt + 1}/${attempts}.`);
      await sleep(2 ** attempt * 1000);
      continue;
    }
    if (!TRANSIENT_STATUS.has(response.status) || attempt === attempts) return response;
    // For submission rate limits, wait only when the service explicitly permits it.
    if (response.status === 429 && options.method === "POST" && !response.headers.get("retry-after")) return response;
    const delay = retryDelay(response, attempt);
    if (delay === null) return response;
    await response.body?.cancel();
    console.warn(`HTTP ${response.status}; retrying ${attempt + 1}/${attempts} in ${delay / 1000}s.`);
    await sleep(delay);
  }
}
