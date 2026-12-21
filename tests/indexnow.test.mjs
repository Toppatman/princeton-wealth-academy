import test from 'node:test';
import assert from 'node:assert/strict';
import { fetchWithRetry } from '../scripts/indexnow-retry.mjs';

const url = 'https://example.com/test';
const response = (status, headers = {}) => new Response(null, {status, headers});

test('retries temporary 503 and returns 200', async () => {
  let calls = 0;
  const delays = [];
  const result = await fetchWithRetry(url, {}, {
    request: async () => response(++calls === 1 ? 503 : 200),
    sleep: async ms => {delays.push(ms);},
  });
  assert.equal(result.status, 200);
  assert.deepEqual(delays, [2000]);
});

test('honors Retry-After and limits retries', async () => {
  let calls = 0;
  const delays = [];
  const result = await fetchWithRetry(url, {}, {
    request: async () => {calls++; return response(503, {'Retry-After': '4'});},
    sleep: async ms => {delays.push(ms);},
  });
  assert.equal(result.status, 503);
  assert.equal(calls, 3);
  assert.deepEqual(delays, [4000, 4000]);
});

test('does not retry permanent 403 or unqualified POST rate limit', async () => {
  for (const status of [403, 429]) {
    let calls = 0;
    const result = await fetchWithRetry(url, {method: 'POST'}, {
      request: async () => {calls++; return response(status);},
      sleep: async () => assert.fail('should not sleep'),
    });
    assert.equal(result.status, status);
    assert.equal(calls, 1);
  }
});

test('retries a network error but not indefinitely', async () => {
  let calls = 0;
  await assert.rejects(fetchWithRetry(url, {}, {
    request: async () => {calls++; throw new Error('offline');},
    sleep: async () => {},
  }), /offline/);
  assert.equal(calls, 3);
});
