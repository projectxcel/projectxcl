# Explorer: network hashrate in automatic units

`/root/explorer/views/layout.pug` on the explorer server (backup: `layout.pug.bak-20261210`).
The summary returns hashrate in `settings.nethash_units` (K). The page now converts it to H/s and shows
it with the largest fitting unit (H/s, KH/s, MH/s, GH/s, TH/s, PH/s), 2 decimals, the same as the pool.

```pug
              var hps = parseFloat(d.hashrate) * ({H:1,K:1e3,M:1e6,G:1e9,T:1e12,P:1e15}['#{settings.nethash_units}'] || 1);
              var hu = ['H/s','KH/s','MH/s','GH/s','TH/s','PH/s'], hi = 0;
              while (hps >= 1000 && hi < hu.length - 1) { hps /= 1000; hi++; }
              hashrateString = hps.toLocaleString('en', {minimumFractionDigits: 2, maximumFractionDigits: 2});
              $('#hashrate').siblings('.xcl-unit').text(hu[hi]);
```
and the unit placeholder `small.xcl-unit= hashUnit` became `small.xcl-unit` (filled by the script).
Apply, then `systemctl restart xcl-explorer`.
