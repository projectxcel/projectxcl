#!/usr/bin/env python3
"""Update the paused-deposits notice wording in a ChaosSwap index.html (used for /var/www/dex/beta)."""
import sys
p = sys.argv[1]
h = open(p, encoding='utf-8').read()
a = 'wXCL can be unwrapped 1:1 to XCL until April 4, 2027; after that, unwrapping is by request through <a href="mailto:dev@projectxcl.com">dev@projectxcl.com</a>.'
b = 'Unwrapping wXCL 1:1 to XCL is guaranteed until April 4, 2027, and we plan to keep it running after that while wXCL is outstanding. If it ever stops, unwrap by emailing <a href="mailto:dev@projectxcl.com">dev@projectxcl.com</a>.'
if h.count(a) != 1:
    sys.exit('expected 1 match, found %d' % h.count(a))
open(p, 'w', encoding='utf-8').write(h.replace(a, b))
print('updated', p)
