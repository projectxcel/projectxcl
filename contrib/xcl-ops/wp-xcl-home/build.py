#!/usr/bin/env python3
"""Build the updated XCL home template and package it as a small WordPress plugin.

The November template lived inside the Twenty Twenty-Five theme folder and was
removed when that theme updated. Shipping it inside a plugin keeps it safe from
theme updates.
"""
import json, os, re, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'template.php')).read()
payload = json.load(open(os.path.join(HERE, 'payload.json')))
new_sections = open(os.path.join(HERE, 'new_sections.html')).read()


def replace_once(text, old, new):
    assert text.count(old) == 1, ('expected exactly one match', old[:80], text.count(old))
    return text.replace(old, new)


t = src.replace('Template Name: XCL Home (2026)', 'Template Name: XCL Home (2026)', 1)

# 1. Navigation
t = replace_once(t, '''      <a href="#ecosystem">Ecosystem</a>
      <a href="#how">How it works</a>
      <a href="#bridge">Bridge</a>
      <a href="https://explorer.projectxcl.com/" target="_blank" rel="noopener">Explorer</a>
      <a href="https://github.com/projectxcel" target="_blank" rel="noopener">GitHub</a>
      <a class="xh-btn xh-btn-sm" href="#bridge">Bridge XCL</a>''',
'''      <a href="#mine">Mine</a>
      <a href="#start">Get XCL</a>
      <a href="#use">Use XCL</a>
      <a href="#transparency">Transparency</a>
      <a href="#ecosystem">Ecosystem</a>
      <a href="#bridge">Bridge</a>
      <a href="https://explorer.projectxcl.com/" target="_blank" rel="noopener">Explorer</a>
      <a class="xh-btn xh-btn-sm" href="#mine">Start mining</a>''')

# 2. Hero copy and buttons
t = replace_once(t, '<div class="xh-eyebrow"><span class="xh-pulse"></span>Proof-of-work L1 &middot; EVM L2 &middot; 1:1 bridge</div>',
                 '<div class="xh-eyebrow"><span class="xh-pulse"></span>Proof-of-work L1 &middot; 0% fee pool &middot; EVM L2</div>')
t = replace_once(t, '''          <a class="xh-btn" href="#bridge">Bridge XCL &rarr; wXCL</a>
          <a class="xh-btn xh-btn-ghost" href="https://faucet.chaossnail.com/" target="_blank" rel="noopener">Get test CHAOS</a>''',
'''          <a class="xh-btn" href="#mine">Start mining XCL</a>
          <a class="xh-btn xh-btn-ghost" href="https://faucet.projectxcl.com/" target="_blank" rel="noopener">Claim free XCL</a>
          <a class="xh-btn xh-btn-ghost" href="#bridge">Bridge to wXCL</a>''')
t = replace_once(t, '''          <li><b>XCL</b> base chain</li>
          <li><b>ChaosSnail</b> EVM L2</li>
          <li><b>wXCL</b> wrapped 1:1</li>
          <li><b>MetaMask</b> ready</li>''',
'''          <li><b>Scrypt</b> PoW</li>
          <li><b>0%</b> pool fee</li>
          <li><b>wXCL</b> wrapped 1:1</li>
          <li><b>Open</b> books</li>''')

# 3. New sections right after the hero, then the markets section after the ecosystem grid
t = replace_once(t, '  <!-- ECOSYSTEM -->' if '  <!-- ECOSYSTEM -->' in t else '  <section class="xh-section" id="ecosystem">',
                 new_sections + ('  <!-- ECOSYSTEM -->' if '  <!-- ECOSYSTEM -->' in t else '  <section class="xh-section" id="ecosystem">'))
t = replace_once(t, '  <!-- HOW IT WORKS -->', payload['sec'].rstrip() + '\n\n  <!-- HOW IT WORKS -->')

# 4. Ecosystem: point the core card at the downloads, add the XCL faucet and community cards
t = replace_once(t, '''        <a class="xh-card" href="https://github.com/projectxcel" target="_blank" rel="noopener">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><path d="M8 9l-4 3 4 3M16 9l4 3-4 3M13.5 6l-3 12"/></svg></span>
          <span class="xh-card-tag">Core</span>
          <h3>XCL Wallets &amp; Node</h3>
          <p>Official XCL core wallets for Windows and Linux, plus everything you need to run a node and mine.</p>
          <span class="xh-card-cta">View on GitHub &rarr;</span>
        </a>''',
'''        <a class="xh-card" href="https://github.com/projectxcel/projectxcl/releases/latest" target="_blank" rel="noopener">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><path d="M8 9l-4 3 4 3M16 9l4 3-4 3M13.5 6l-3 12"/></svg></span>
          <span class="xh-card-tag">Core v0.21.6</span>
          <h3>XCL Wallets &amp; Node</h3>
          <p>Official XCL Core wallets for Windows and Linux, plus everything you need to run a node and mine.</p>
          <span class="xh-card-cta">Download &rarr;</span>
        </a>
        <a class="xh-card" href="https://faucet.projectxcl.com/" target="_blank" rel="noopener">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><path d="M12 3c3 4 6 7.2 6 10.5A6 6 0 016 13.5C6 10.2 9 7 12 3z"/></svg></span>
          <span class="xh-card-tag">XCL &middot; L1</span>
          <h3>XCL Faucet</h3>
          <p>Claim 2 free XCL every 24 hours to try the wallet, the tip bot and the bridge.</p>
          <span class="xh-card-cta">Claim XCL &rarr;</span>
        </a>
        <a class="xh-card" href="https://pool.projectxcl.com/" target="_blank" rel="noopener">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><path d="M14 4l6 6M4 20l9-9M12 6l6 6-3 3-6-6z"/></svg></span>
          <span class="xh-card-tag">Mining</span>
          <h3>XCL Mining Pool</h3>
          <p>Live pool hashrate, blocks found and your own payouts. No fee, with automatic payments.</p>
          <span class="xh-card-cta">Open pool &rarr;</span>
        </a>
        <a class="xh-card" href="https://community.projectxcl.com/" target="_blank" rel="noopener">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><circle cx="9" cy="8" r="3"/><circle cx="17" cy="9" r="2.5"/><path d="M3 19c0-3 3-5 6-5s6 2 6 5M15 15c3 0 6 1.5 6 4"/></svg></span>
          <span class="xh-card-tag">Open books</span>
          <h3>Community &amp; Bounties</h3>
          <p>Supply, reserves, the community wallet, bounties and the address checker, all in one place.</p>
          <span class="xh-card-cta">View &rarr;</span>
        </a>
        <a class="xh-card" href="https://pay.projectxcl.com/" target="_blank" rel="noopener">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="14" rx="3"/><path d="M3 10h18M7 15h4"/></svg></span>
          <span class="xh-card-tag">Payments</span>
          <h3>Pay with XCL</h3>
          <p>Invoices with QR codes and signed webhooks for any site or product that wants to accept XCL.</p>
          <span class="xh-card-cta">Open &rarr;</span>
        </a>
        <a class="xh-card" href="https://t.me/XCLTIPBOT" target="_blank" rel="noopener">
          <span class="xh-icon"><svg viewBox="0 0 24 24"><path d="M21 4L3 11l6 2 2 6 3-4 5 4z"/><path d="M9 13l8-6"/></svg></span>
          <span class="xh-card-tag">Telegram</span>
          <h3>@XCLTIPBOT</h3>
          <p>Tip XCL in Telegram chats. Deposits and withdrawals go through the real XCL chain.</p>
          <span class="xh-card-cta">Open &rarr;</span>
        </a>''')
t = replace_once(t, '<p>Explorers, faucet, name service, wallets and node software for XCL and ChaosSnail.</p>',
                 '<p>Mining, faucets, payments, explorers, name service, wallets and node software for XCL and ChaosSnail.</p>')

# 5. Closing CTA
t = replace_once(t, '''          <h2>Ready to build on ChaosSnail?</h2>
          <p>Get gas from the faucet, watch your transactions in the explorers, and bridge XCL in when you're ready to move value.</p>''',
'''          <h2>Mine it. Use it. Build with it.</h2>
          <p>Start mining on the 0% fee pool, claim free XCL from the faucet, or bridge to ChaosSnail and build. Everything is open, and you can check all of it on chain.</p>''')
t = replace_once(t, '''          <a class="xh-btn" href="https://faucet.chaossnail.com/" target="_blank" rel="noopener">Get faucet funds</a>
          <a class="xh-btn xh-btn-ghost" href="https://explorer.chaossnail.com" target="_blank" rel="noopener">View latest blocks</a>''',
'''          <a class="xh-btn" href="https://pool.projectxcl.com/" target="_blank" rel="noopener">Start mining</a>
          <a class="xh-btn xh-btn-ghost" href="https://faucet.projectxcl.com/" target="_blank" rel="noopener">Claim free XCL</a>''')

# 6. Footer
t = replace_once(t, '''    <div>
      <h4>Explore</h4>
      <a href="https://explorer.projectxcl.com/" target="_blank" rel="noopener">XCL Explorer</a>''',
'''    <div>
      <h4>Mine &amp; earn</h4>
      <a href="https://pool.projectxcl.com/" target="_blank" rel="noopener">Mining pool</a>
      <a href="https://faucet.projectxcl.com/" target="_blank" rel="noopener">XCL faucet</a>
      <a href="https://community.projectxcl.com/#bounties" target="_blank" rel="noopener">Bounties</a>
      <a href="https://github.com/projectxcel/projectxcl/releases/latest" target="_blank" rel="noopener">Download XCL Core</a>
    </div>
    <div>
      <h4>Use XCL</h4>
      <a href="https://t.me/XCLTIPBOT" target="_blank" rel="noopener">Tip bot (@XCLTIPBOT)</a>
      <a href="https://pay.projectxcl.com/" target="_blank" rel="noopener">Pay with XCL</a>
      <a href="https://community.projectxcl.com/" target="_blank" rel="noopener">Transparency</a>
      <a href="https://community.projectxcl.com/#official" target="_blank" rel="noopener">Official links &amp; safety</a>
    </div>
    <div>
      <h4>Explore</h4>
      <a href="https://explorer.projectxcl.com/" target="_blank" rel="noopener">XCL Explorer</a>''')
t = replace_once(t, '<p>A proof-of-work base chain and a fast EVM Layer 2, connected by a 1:1 bridge.</p>',
                 '<p>A proof-of-work base chain anyone can mine, and a fast EVM Layer 2, connected by a 1:1 bridge.</p>')

# 7. CSS: markets styles plus the new pieces
extra_css = payload['css'] + '''
/* mine / transparency / safety (Dec 2026) */
.xh-code{margin-top:18px;border-radius:var(--radius);border:1px solid var(--border-strong);background:rgba(2,13,42,.7);overflow:hidden}
.xh-code-head{display:flex;justify-content:space-between;align-items:center;padding:10px 16px;border-bottom:1px solid var(--border);font-size:.78rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
.xh-code pre{margin:0;padding:16px;overflow-x:auto;background:none;border:0;color:#bfe9ff;font:500 .92rem/1.5 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;white-space:pre}
.xh-copy{cursor:pointer;font:600 .78rem/1 inherit;color:var(--cyan);background:none;border:1px solid var(--border-strong);border-radius:8px;padding:6px 10px}
.xh-steps a,.xh-why a:not(.xh-btn),.xh-safe a{color:var(--cyan)}
.xh-steps code,.xh-card code{font-size:.86em;padding:1px 6px;border-radius:6px;background:rgba(2,13,42,.6);color:#bfe9ff}
.xh-stats-6{grid-template-columns:repeat(6,1fr);margin-top:0;margin-bottom:22px}
.xh-stats-6 .xh-stat b{font-size:1.2rem}
.xh-fine{margin-top:12px!important;font-size:.8rem;color:var(--muted)}
.xh-safe{display:grid;grid-template-columns:1.2fr 1fr;gap:18px}
.xh-safe-card{padding:26px;border-radius:var(--radius);background:var(--surface);border:1px solid var(--border)}
.xh-safe-card h3{font-size:1.15rem;font-weight:700;margin-bottom:10px}
.xh-safe-card p{color:var(--muted);font-size:.95rem}
.xh-safe-tbl{width:100%;border-collapse:collapse;font-size:.93rem;margin:0}
.xh-safe-tbl td{padding:9px 6px;border:0;border-bottom:1px solid var(--border);vertical-align:top;color:var(--text);background:none}
.xh-safe-tbl td:first-child{color:var(--muted);white-space:nowrap;width:1%;padding-right:16px}
.xh-safe-rules{margin:14px 0 0;padding-left:18px;color:var(--muted);font-size:.9rem}
.xh-safe-rules li{margin:4px 0}
.xh-check{display:flex;gap:10px;margin-top:14px}
.xh-check input{flex:1;min-width:0;height:38px;padding:0 12px;border-radius:11px;border:1px solid var(--border-strong);background:rgba(2,13,42,.6);color:#fff;font:500 .9rem ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
.xh-check-msg{margin-top:12px!important;font-size:.92rem;min-height:1.4em}
.xh-check-msg.ok{color:var(--green)}
.xh-check-msg.warn{color:#ffd27a}
.xh-check-msg.err{color:#ff8a8a}
@media (max-width:1024px){.xh-stats-6{grid-template-columns:repeat(3,1fr)}.xh-safe{grid-template-columns:1fr}.xh-footer-grid{grid-template-columns:1fr 1fr 1fr}}
@media (max-width:640px){.xh-stats-6{grid-template-columns:1fr 1fr}.xh-footer-grid{grid-template-columns:1fr 1fr}}
'''
t = replace_once(t, '@media (prefers-reduced-motion:reduce)', extra_css + '@media (prefers-reduced-motion:reduce)')

# 8. JS: transparency numbers, copy button, address checker
extra_js = r'''
  // transparency (community.projectxcl.com/data/stats.json)
  function loadTransparency() {
    fetch('https://community.projectxcl.com/data/stats.json', { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (s) {
      var x = function (n) { return fmt(n, 0) + ' XCL'; };
      $('xhTSupply').textContent = x(s.chain.supply);
      $('xhTHeight').textContent = '#' + fmt(s.chain.height, 0);
      $('xhTFounder').textContent = x(s.founder.total);
      $('xhTCommunity').textContent = x(s.community.balance);
      $('xhTBridge').textContent = x(s.bridge.xcl);
      var pct = s.bridge.wxcl > 0 ? (s.bridge.xcl / s.bridge.wxcl) * 100 : 100;
      $('xhTBacked').textContent = (pct >= 100 ? '100' : pct.toFixed(2)) + '%';
      $('xhTUpdated').textContent = 'Updated ' + timeAgo(s.updatedAt) + ' from community.projectxcl.com.';
    }).catch(function () { $('xhTUpdated').textContent = 'Live numbers are on community.projectxcl.com.'; });
  }
  loadTransparency(); setInterval(loadTransparency, 60000);

  document.querySelectorAll('.xh-copy').forEach(function (b) {
    b.addEventListener('click', function () {
      var el = $(b.getAttribute('data-copy'));
      if (navigator.clipboard) navigator.clipboard.writeText(el.textContent).then(function () { b.textContent = 'Copied'; setTimeout(function () { b.textContent = 'Copy'; }, 1500); });
    });
  });

  $('xhVerify').addEventListener('submit', function (e) {
    e.preventDefault();
    var a = $('xhVerifyIn').value.trim(), m = $('xhVerifyMsg');
    if (!a) return;
    m.className = 'xh-check-msg'; m.textContent = 'Checking…';
    fetch('https://pay.projectxcl.com/api/verify/' + encodeURIComponent(a), { cache: 'no-store' }).then(function (r) { return r.json(); }).then(function (r) {
      if (!r.valid) { m.className = 'xh-check-msg err'; m.textContent = 'That is not a valid XCL address.'; }
      else if (r.official) { m.className = 'xh-check-msg ok'; m.textContent = 'Official: ' + r.owner + '.'; }
      else { m.className = 'xh-check-msg warn'; m.textContent = 'Not an official XCL wallet. That is normal for a person\'s own address, but if someone claimed it belongs to the tip bot, faucet, pool or bridge, it is a scam.'; }
    }).catch(function () { m.className = 'xh-check-msg err'; m.textContent = 'Could not check right now. Try again.'; });
  });
'''
t = replace_once(t, '  loadLiquidity(); loadL2(); loadL1();', extra_js + '\n  loadLiquidity(); loadL2(); loadL1();')

os.makedirs(os.path.join(HERE, 'out/xcl-home'), exist_ok=True)
open(os.path.join(HERE, 'out/xcl-home/home-template.php'), 'w').write(t)

plugin = r'''<?php
/*
 * Plugin Name: XCL Home Page
 * Description: The projectxcl.com homepage design (mining, faucet, tip bot, Pay with XCL, transparency, ChaosSnail bridge). Kept in a plugin so theme updates can't remove it.
 * Version: 1.1.0
 * Author: Project Excelsior
 */
if (!defined('ABSPATH')) exit;

const XCL_HOME_TEMPLATE = 'page-xcl-chaos-snail.php';

add_filter('theme_page_templates', function ($templates) {
  $templates[XCL_HOME_TEMPLATE] = 'XCL Home (2026)';
  return $templates;
});

add_filter('template_include', function ($template) {
  if (is_page() && get_page_template_slug(get_queried_object_id()) === XCL_HOME_TEMPLATE) {
    return __DIR__ . '/home-template.php';
  }
  return $template;
}, 99);
'''
open(os.path.join(HERE, 'out/xcl-home/xcl-home.php'), 'w').write(plugin)

zp = os.path.join(HERE, 'out/xcl-home.zip')
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
    for f in ('xcl-home.php', 'home-template.php'):
        z.write(os.path.join(HERE, 'out/xcl-home', f), 'xcl-home/' + f)
print('ok', len(t), os.path.getsize(zp))
