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


NAV = """      <a href="<?php echo esc_url(xclg_url('start')); ?>">Start here</a>
      <a href="<?php echo esc_url(xclg_url('learn')); ?>">Learn</a>
      <a href="{H}#mine">Mine</a>
      <a href="{H}#use">Use XCL</a>
      <a href="{H}#transparency">Transparency</a>
      <a href="{H}#bridge">Bridge</a>
      <a href="https://explorer.projectxcl.com/" target="_blank" rel="noopener">Explorer</a>
      <a class="xh-btn xh-btn-sm" href="<?php echo esc_url(xclg_url('start')); ?>">Start here</a>"""

FOOTER_GRID = """  <div class="xh-wrap xh-footer-grid">
    <div class="xh-footer-brand">
      <a class="xh-brand" href="<?php echo esc_url(home_url('/')); ?>"><img src="<?php echo $xh_logo_small; ?>" alt="" width="30" height="30"><span class="xh-brand-text"><b>Project Excelsior</b><small>XCL &middot; ChaosSnail L2</small></span></a>
      <p>A proof-of-work base chain anyone can mine, and a fast EVM Layer 2, connected by a 1:1 bridge.</p>
      <p class="xh-social"><a href="https://t.me/projectxcl" target="_blank" rel="noopener">Telegram</a> &middot; <a href="https://discord.gg/yc9zTTuB73" target="_blank" rel="noopener">Discord</a> &middot; <a href="https://x.com/ProjectXCL" target="_blank" rel="noopener">X</a> &middot; <a href="https://github.com/projectxcel" target="_blank" rel="noopener">GitHub</a></p>
    </div>
    <div>
      <h4>Learn</h4>
      <a href="<?php echo esc_url(xclg_url('start')); ?>">Start here</a>
      <a href="<?php echo esc_url(xclg_url('learn')); ?>">Knowledge base</a>
      <a href="<?php echo esc_url(xclg_url('staying-safe')); ?>">Staying safe</a>
      <a href="<?php echo esc_url(xclg_url('faq')); ?>">FAQ</a>
    </div>
    <div>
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
      <a href="{H}#bridge">Bridge to wXCL</a>
      <a href="https://community.projectxcl.com/" target="_blank" rel="noopener">Transparency</a>
    </div>
    <div>
      <h4>Explore</h4>
      <a href="https://explorer.projectxcl.com/" target="_blank" rel="noopener">XCL Explorer</a>
      <a href="https://explorer.chaossnail.com" target="_blank" rel="noopener">ChaosSnail Explorer</a>
      <a href="https://projectxcl.com/?page_id=111">.chaos names</a>
      <a href="https://github.com/projectxcel" target="_blank" rel="noopener">GitHub</a>
      <a href="https://projectxcl.com/?page_id=123">Terms &amp; Disclaimer</a>
      <a href="https://projectxcl.com/?page_id=3">Privacy Policy</a>
      <a href="https://projectxcl.com/?page_id=211">Careers</a>
    </div>
  </div>
"""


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
NAV.replace('{H}', ''))

# 2. Hero copy and buttons
t = replace_once(t, '<div class="xh-eyebrow"><span class="xh-pulse"></span>Proof-of-work L1 &middot; EVM L2 &middot; 1:1 bridge</div>',
                 '<div class="xh-eyebrow"><span class="xh-pulse"></span>Proof-of-work L1 &middot; 0% fee pool &middot; EVM L2</div>')
t = replace_once(t, '''          <a class="xh-btn" href="#bridge">Bridge XCL &rarr; wXCL</a>
          <a class="xh-btn xh-btn-ghost" href="https://faucet.chaossnail.com/" target="_blank" rel="noopener">Get test CHAOS</a>''',
'''          <a class="xh-btn" href="<?php echo esc_url(xclg_url('start')); ?>">Start here</a>
          <a class="xh-btn xh-btn-ghost" href="#mine">Start mining</a>
          <a class="xh-btn xh-btn-ghost" href="https://faucet.projectxcl.com/" target="_blank" rel="noopener">Claim free XCL</a>''')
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
          <span class="xh-card-tag">Core v0.21.7.3</span>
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
fa = t.index('  <div class="xh-wrap xh-footer-grid">'); fb = t.index('  <div class="xh-wrap xh-footer-bottom">')
t = t[:fa] + FOOTER_GRID.replace('{H}', '') + t[fb:]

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


# ---- styles shared with guide pages
t = replace_once(t, '@media (prefers-reduced-motion:reduce)', r"""/* start-here banner + 6-col footer (Dec 2026) */
.xh-section-tight{padding:28px 0 8px}
.xh-starthere{display:flex;justify-content:space-between;align-items:center;gap:28px;padding:30px 34px;border-radius:22px;border:1px solid var(--border-strong);background:radial-gradient(500px 240px at 0% 0%,rgba(0,232,255,.16),transparent 70%),linear-gradient(120deg,rgba(26,107,255,.18),rgba(0,240,255,.06)),var(--surface-solid)}
.xh-starthere h2{font-size:clamp(1.4rem,2.6vw,1.9rem);font-weight:800}
.xh-starthere p{margin-top:8px!important;color:var(--muted);max-width:620px}
.xh-footer-grid{grid-template-columns:1.4fr repeat(4,1fr)}
.xh-social{margin-top:10px!important;font-weight:600}.xh-social a{display:inline!important;color:var(--cyan)!important}
@media (max-width:860px){.xh-starthere{flex-direction:column;align-items:flex-start;padding:24px}}
@media (prefers-reduced-motion:reduce)""")

os.makedirs(os.path.join(HERE, 'out/xcl-home'), exist_ok=True)
open(os.path.join(HERE, 'out/xcl-home/home-template.php'), 'w').write(t)

# ---- guide (knowledge base) template, built from the same head/header/footer
lines = t.split('\n')
php_top_end = lines.index('?>')
top = '\n'.join(lines[:php_top_end])
logos = '\n'.join(l for l in top.split('\n') if l.startswith('$xh_'))
head_start = t.index('<!doctype html>')
head_end = t.index('</head>')
head = t[head_start:head_end]
head = re.sub(r'<title>.*?</title>', '<title><?php echo esc_html($xg_title); ?> &middot; Project XCL</title>', head, flags=re.S)
head = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="<?php echo esc_attr($xg_desc); ?>">', head)
head = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="<?php echo esc_attr($xg_title); ?>">', head)
head = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="<?php echo esc_attr($xg_desc); ?>">', head)
guide_css = r"""
/* knowledge base */
.xg-page{padding:44px 0 72px}
.xg-grid{display:grid;grid-template-columns:250px 1fr;gap:48px;align-items:start}
.xg-side{position:sticky;top:92px;padding:20px;border-radius:var(--radius);background:var(--surface);border:1px solid var(--border);font-size:.92rem}
.xg-side h4{font-size:.72rem;letter-spacing:.12em;text-transform:uppercase;color:var(--muted);margin:16px 0 6px!important}
.xg-side h4:first-child{margin-top:0!important}
.xg-side a{display:block;padding:5px 10px;margin:0 -10px;border-radius:9px;color:#cfe3ff}
.xg-side a:hover{background:rgba(90,170,255,.08);color:#fff}
.xg-side a.on{background:rgba(0,232,255,.1);color:var(--cyan);font-weight:600}
.xg-crumbs{font-size:.85rem;color:var(--muted);margin-bottom:14px}
.xg-crumbs a{color:var(--muted)}
.xg-art{max-width:760px;min-width:0}
.xg-art h1{font-size:clamp(2rem,4vw,2.7rem);font-weight:800}
.xg-sum{margin-top:10px!important;color:var(--muted);font-size:1.08rem}
.xg-body{margin-top:28px;font-size:1.02rem;line-height:1.7;color:#d6e4fb}
.xg-body h2{font-size:1.45rem;font-weight:800;margin:36px 0 10px!important}
.xg-body h3{font-size:1.15rem;font-weight:700;margin:0 0 6px!important}
.xg-body p,.xg-body ul,.xg-body ol,.xg-body table,.xg-body pre{margin:0 0 16px!important}
.xg-body ul,.xg-body ol{padding-left:22px}
.xg-body li{margin:6px 0}
.xg-body a:not(.xg-btn){color:var(--cyan);text-decoration:underline;text-underline-offset:3px;text-decoration-color:rgba(0,232,255,.35)}
.xg-body code{font-family:var(--mono);font-size:.88em;padding:2px 6px;border-radius:6px;background:rgba(2,13,42,.7);border:1px solid var(--border);color:#bfe9ff;word-break:break-all}
.xg-body pre{padding:16px;border-radius:14px;background:rgba(2,13,42,.8);border:1px solid var(--border-strong);overflow-x:auto;font:500 .9rem/1.55 var(--mono);color:#bfe9ff;white-space:pre}
.xg-body table{width:100%;border-collapse:collapse;font-size:.95rem;border:1px solid var(--border);border-radius:12px;overflow:hidden;display:table}
.xg-body th,.xg-body td{padding:10px 14px;border:0;border-bottom:1px solid var(--border);text-align:left;vertical-align:top;background:none;color:inherit}
.xg-body th{font-size:.75rem;letter-spacing:.08em;text-transform:uppercase;color:var(--muted);background:rgba(10,30,72,.5)}
.xg-body tr:last-child td{border-bottom:0}
.xg-lead{font-size:1.12rem;color:#e7f0ff}
.xg-note{margin:22px 0!important;padding:16px 18px;border-radius:14px;border:1px solid var(--border-strong);background:linear-gradient(120deg,rgba(0,240,255,.07),rgba(26,107,255,.1))}
.xg-btn{display:inline-flex;align-items:center;height:40px;padding:0 18px;margin:4px 6px 4px 0;border-radius:11px;background:var(--grad);color:#021233!important;font-weight:700;font-size:.92rem;text-decoration:none!important}
.xg-btn-ghost{background:rgba(255,255,255,.04);color:#fff!important;border:1px solid var(--border-strong)}
.xg-journey{list-style:none;padding:0!important;counter-reset:j;display:grid;gap:14px}
.xg-journey li{counter-increment:j;position:relative;margin:0;padding:22px 22px 14px 76px;border-radius:var(--radius);background:var(--surface);border:1px solid var(--border)}
.xg-journey li::before{content:counter(j);position:absolute;left:22px;top:20px;width:36px;height:36px;border-radius:11px;display:flex;align-items:center;justify-content:center;font-weight:800;color:#021233;background:var(--grad)}
.xg-journey p{margin:0 0 8px!important}
.xg-index{display:grid;grid-template-columns:repeat(2,1fr);gap:16px;margin-top:8px}
.xg-index section{padding:20px 22px;border-radius:var(--radius);background:var(--surface);border:1px solid var(--border)}
.xg-index h3{font-size:1.05rem!important;margin-bottom:8px!important}
.xg-index a{display:block;padding:7px 0;border-top:1px solid var(--border);text-decoration:none!important;color:#fff!important}
.xg-index a span{display:block;font-size:.86rem;color:var(--muted)}
.xg-pn{display:flex;justify-content:space-between;gap:14px;margin-top:40px;padding-top:22px;border-top:1px solid var(--border)}
.xg-pn a{flex:1;padding:14px 18px;border-radius:14px;border:1px solid var(--border);background:var(--surface);color:#fff!important}
.xg-pn a small{display:block;font-size:.74rem;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)}
.xg-pn a.next{text-align:right}
@media (max-width:960px){.xg-grid{grid-template-columns:1fr}.xg-side{position:static;order:2}.xg-index{grid-template-columns:1fr}}
@media (max-width:640px){.xg-journey li{padding:20px 18px 12px 64px}.xg-journey li::before{left:16px}}
</style>"""
head = head.replace('</style>', guide_css, 1) if head.count('</style>') == 1 else head[::-1].replace('>elyts/<', guide_css[::-1], 1)[::-1]
body_start = t.index('<body ')
header_end = t.index('</header>') + len('</header>')
header = t[body_start:header_end]
header = header.replace(NAV.replace('{H}', ''), NAV.replace('{H}', "<?php echo esc_url(home_url('/')); ?>"))
footer = t[t.index('<footer class="xh-footer">'):t.index('</footer>') + len('</footer>')]
footer = footer.replace(FOOTER_GRID.replace('{H}', ''), FOOTER_GRID.replace('{H}', "<?php echo esc_url(home_url('/')); ?>"))
guide = """<?php
/*
 * Template Name: XCL Guide
 * Description: Knowledge base and Start here pages in the projectxcl.com design.
 */
if (!defined('ABSPATH')) exit;
""" + logos + r"""
$xg_post = get_queried_object();
$xg_slug = $xg_post ? $xg_post->post_name : '';
$xg_title = get_the_title($xg_post);
$xg_desc = $xg_post && has_excerpt($xg_post) ? get_the_excerpt($xg_post) : '';
$xg_body = xclg_render_content($xg_post);
$xg_is_kb = xclg_in_kb($xg_slug);
list($xg_prev, $xg_next) = xclg_prev_next($xg_slug);
?>
""" + head + "</head>\n" + header + r"""

<main class="xg-page">
  <div class="xh-wrap xg-grid">
    <aside class="xg-side" aria-label="Knowledge base">
      <?php xclg_sidebar($xg_slug); ?>
    </aside>
    <article class="xg-art">
      <div class="xg-crumbs"><a href="<?php echo esc_url(home_url('/')); ?>">Home</a><?php if ($xg_is_kb && $xg_slug !== 'learn') : ?> / <a href="<?php echo esc_url(xclg_url('learn')); ?>">Knowledge base</a><?php endif; ?></div>
      <h1><?php echo esc_html($xg_title); ?></h1>
      <?php if ($xg_desc) : ?><p class="xg-sum"><?php echo esc_html($xg_desc); ?></p><?php endif; ?>
      <div class="xg-body"><?php echo $xg_body; ?></div>
      <?php if ($xg_prev || $xg_next) : ?>
      <nav class="xg-pn">
        <?php if ($xg_prev) : ?><a href="<?php echo esc_url($xg_prev['url']); ?>"><small>Previous</small><?php echo esc_html($xg_prev['title']); ?></a><?php else : ?><span></span><?php endif; ?>
        <?php if ($xg_next) : ?><a class="next" href="<?php echo esc_url($xg_next['url']); ?>"><small>Next</small><?php echo esc_html($xg_next['title']); ?></a><?php endif; ?>
      </nav>
      <?php endif; ?>
    </article>
  </div>
</main>

""" + footer + r"""

<script>
(function () {
  var y = document.getElementById('year'); if (y) y.textContent = new Date().getFullYear();
  var btn = document.querySelector('.xh-menu-btn'), menu = document.getElementById('xh-menu');
  if (btn && menu) {
    btn.addEventListener('click', function () { var o = document.body.classList.toggle('xh-menu-open'); btn.setAttribute('aria-expanded', o ? 'true' : 'false'); });
    menu.addEventListener('click', function (e) { if (e.target.tagName === 'A') document.body.classList.remove('xh-menu-open'); });
  }
})();
</script>
<?php wp_footer(); ?>
</body>
</html>
"""
open(os.path.join(HERE, 'out/xcl-home/guide-template.php'), 'w').write(guide)

import kb_content
sections_php = 'array(' + ', '.join("array(%s, array(%s))" % ("'" + n.replace("'", "\\'") + "'", ', '.join("'%s'" % x for x in slugs)) for n, slugs in kb_content.SECTIONS) + ')'
plugin = r"""<?php
/*
 * Plugin Name: XCL Home Page
 * Description: The projectxcl.com homepage and knowledge base in the XCL design (mining, faucet, tip bot, Pay with XCL, transparency, guides). Kept in a plugin so theme updates can't remove it.
 * Version: 1.2.0
 * Author: Project Excelsior
 */
if (!defined('ABSPATH')) exit;

const XCL_HOME_TEMPLATE = 'page-xcl-chaos-snail.php';
const XCL_GUIDE_TEMPLATE = 'page-xcl-guide.php';
// Older theme templates that no longer exist; render those pages with the guide layout.
const XCL_GUIDE_ALIASES = array('page-add-chaossnail-metamask.php', 'page-legal-disclaimer.php');

function xclg_sections() {
  return """ + sections_php + r""";
}

function xclg_page($slug) {
  static $cache = array();
  if (!array_key_exists($slug, $cache)) {
    $q = get_posts(array('name' => $slug, 'post_type' => 'page', 'post_status' => 'publish', 'numberposts' => 1));
    $cache[$slug] = $q ? $q[0] : null;
  }
  return $cache[$slug];
}

function xclg_url($slug) {
  $p = xclg_page($slug);
  return $p ? get_permalink($p) : home_url('/');
}

function xclg_in_kb($slug) {
  if ($slug === 'learn') return true;
  foreach (xclg_sections() as $s) if (in_array($slug, $s[1], true)) return true;
  return false;
}

function xclg_order() {
  $o = array('start');
  foreach (xclg_sections() as $s) foreach ($s[1] as $slug) $o[] = $slug;
  return $o;
}

function xclg_prev_next($slug) {
  $o = array_values(array_filter(xclg_order(), function ($s) { return xclg_page($s) !== null; }));
  $i = array_search($slug, $o, true);
  if ($i === false) return array(null, null);
  $mk = function ($s) { $p = xclg_page($s); return $p ? array('url' => get_permalink($p), 'title' => get_the_title($p)) : null; };
  return array($i > 0 ? $mk($o[$i - 1]) : null, $i < count($o) - 1 ? $mk($o[$i + 1]) : null);
}

// Links written as href="kb:slug" point at that guide, wherever it lives.
function xclg_links($html) {
  return preg_replace_callback('/href="kb:([a-z0-9-]+)"/', function ($m) { return 'href="' . esc_url(xclg_url($m[1])) . '"'; }, $html);
}

function xclg_render_content($post) {
  if (!$post) return '';
  $html = apply_filters('the_content', $post->post_content);
  return xclg_links($html);
}

function xclg_sidebar($current) {
  $a = function ($slug, $label = null) use ($current) {
    $p = xclg_page($slug);
    if (!$p) return;
    printf('<a href="%s"%s>%s</a>', esc_url(get_permalink($p)), $slug === $current ? ' class="on" aria-current="page"' : '', esc_html($label ?: get_the_title($p)));
  };
  echo '<h4>Get going</h4>';
  $a('start');
  $a('learn', 'All guides');
  foreach (xclg_sections() as $s) {
    echo '<h4>' . esc_html($s[0]) . '</h4>';
    foreach ($s[1] as $slug) $a($slug);
  }
}

add_shortcode('xcl_kb_index', function () {
  $out = '<div class="xg-index">';
  foreach (xclg_sections() as $s) {
    $out .= '<section><h3>' . esc_html($s[0]) . '</h3>';
    foreach ($s[1] as $slug) {
      $p = xclg_page($slug);
      if (!$p) continue;
      $out .= sprintf('<a href="%s">%s<span>%s</span></a>', esc_url(get_permalink($p)), esc_html(get_the_title($p)), esc_html(has_excerpt($p) ? get_the_excerpt($p) : ''));
    }
    $out .= '</section>';
  }
  return $out . '</div>';
});

add_action('init', function () { add_post_type_support('page', 'excerpt'); });

add_filter('theme_page_templates', function ($templates) {
  $templates[XCL_HOME_TEMPLATE] = 'XCL Home (2026)';
  $templates[XCL_GUIDE_TEMPLATE] = 'XCL Guide';
  return $templates;
});

add_filter('template_include', function ($template) {
  if (!is_page()) return $template;
  $slug = get_page_template_slug(get_queried_object_id());
  if ($slug === XCL_HOME_TEMPLATE) return __DIR__ . '/home-template.php';
  if ($slug === XCL_GUIDE_TEMPLATE || in_array($slug, XCL_GUIDE_ALIASES, true)) return __DIR__ . '/guide-template.php';
  return $template;
}, 99);
"""
open(os.path.join(HERE, 'out/xcl-home/xcl-home.php'), 'w').write(plugin)

zp = os.path.join(HERE, 'out/xcl-home.zip')
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
    for f in ('xcl-home.php', 'home-template.php', 'guide-template.php'):
        z.write(os.path.join(HERE, 'out/xcl-home', f), 'xcl-home/' + f)
print('ok', len(t), os.path.getsize(zp))
