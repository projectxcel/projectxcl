#!/usr/bin/env python3
"""Apply the bridge wind-down edits to a ChaosSwap index.html in place (used for /var/www/dex/beta)."""
import sys
p = sys.argv[1]
h = open(p, encoding='utf-8').read()
NOTICE = '<div class="bridge-notice" role="alert" style="margin:0 0 14px;padding:12px 14px;border:1px solid #f5b942;border-radius:10px;background:rgba(245,185,66,.12);font-size:14px;line-height:1.5"><strong>New XCL to wXCL bridge deposits are paused.</strong> Do not send XCL to any bridge deposit address. Nothing new is minted. Unwrapping wXCL 1:1 to XCL is guaranteed until April 4, 2027, and we plan to keep it running after that while wXCL is outstanding. If it ever stops, unwrap by emailing <a href="mailto:dev@projectxcl.com">dev@projectxcl.com</a>. If you already sent XCL to a bridge deposit address, email dev@projectxcl.com with the transaction ID. <a href="https://projectxcl.com/?page_id=149" target="_blank" rel="noopener">More info</a></div>'
def R(a, b):
    global h
    n = h.count(a)
    if n != 1:
        sys.exit('expected 1 match, found %d: %s' % (n, a[:60]))
    h = h.replace(a, b)
R('<button class="tab" data-view="bridge" role="tab">Bridge</button>', '<button class="tab" data-view="bridge" role="tab">Unwrap</button>')
R('<div class="card-head"><h1>Bridge</h1><span class="muted small">XCL ⇄ wXCL · 1:1</span></div>', '<div class="card-head"><h1>Unwrap wXCL</h1><span class="muted small">wXCL → XCL · 1:1</span></div>\n      ' + NOTICE)
s = h.find('      <div class="seg seg-full bridge-seg">'); e = h.find('      <div id="bWithdraw" hidden>')
if s < 0 or e < s: sys.exit('bridge block not found')
h = h[:s] + '      <div id="bWithdraw">' + h[e + len('      <div id="bWithdraw" hidden>'):]
R('<a href="#bridge">Bridge XCL</a>', '<a href="#bridge">Unwrap wXCL</a>')
R('<script src="bridge.js?v=1"></script>', '<script src="bridge.js?v=2"></script>')
open(p, 'w', encoding='utf-8').write(h)
print('patched', p)
