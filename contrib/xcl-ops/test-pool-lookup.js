// Run with node --test contrib/xcl-ops/test-pool-lookup.js. No network or timers.
const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const {test} = require('node:test');
const vm = require('node:vm');

const html = readFileSync(join(__dirname, 'web-pool-index.html'), 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];

function page() {
  const elements = {}, requests = [], saved = {};
  const get = id => elements[id] ??= {style: {}, addEventListener() {}};
  const context = {
    document: {getElementById: get, querySelectorAll: () => []},
    location: {hash: ''},
    history: {replaceState: (_, title, url) => { saved.url = url; }},
    localStorage: {getItem: () => null, setItem: (key, value) => { saved[key] = value; }},
    setInterval() {},
    fetch(url) {
      if (url.includes('/miners/')) return new Promise(resolve => requests.push(resolve));
      return Promise.resolve({ok: true, json: () => url.endsWith('/xcl') ? {pool: {}} : []});
    }
  };
  vm.runInNewContext(script, context);
  return {lookup: context.lookup, requests, saved, get};
}

for (const order of [[1, 0], [0, 1]]) {
  for (const ok of [[true, true], [false, true], [true, false], [false, false]]) {
    test('lookup response order ' + order + ', success ' + ok, async () => {
      const {lookup, requests, saved, get} = page();
      const pending = [lookup('A'), lookup('B')];
      for (const i of order) {
        requests[i]({ok: ok[i], status: ok[i] ? 200 : 404, json: () => ({totalPaid: i ? 22 : 11})});
        await pending[i];
        if (i === 0 && order[0] === 0) {
          assert.equal(get('m-msg').textContent, 'Loading…');
          assert.deepEqual(saved, {});
        }
      }
      assert.equal(get('mine').style.display, ok[1] ? 'block' : 'none');
      assert.equal(get('m-total').textContent, ok[1] ? '22' : undefined);
      assert.match(get('m-msg').textContent, ok[1] ? /^$/ : /^No shares/);
      assert.deepEqual(saved, ok[1] ? {'xclpool.addr': 'B', url: '#lookup?a=B'} : {});
    });
  }
}
