import sys
p=sys.argv[1]; s=open(p).read()
old='<a href="https://github.com/projectxcel/projectxcl">GitHub</a></div>'
new=('<a href="https://github.com/projectxcel/projectxcl">GitHub</a> · '
     '<a href="https://miningboard.com/pools/pool.projectxcl.com?utm_source=pool.projectxcl.com&amp;utm_medium=referral&amp;utm_campaign=tracked_on_miningboard" '
     'title="Tracked on MiningBoard" target="_blank" rel="noopener" style="display:inline-flex;align-items:center;gap:6px;vertical-align:middle">'
     '<img src="https://miningboard.com/brand-kit/mark.svg" alt="MiningBoard" width="30" height="30">Tracked on MiningBoard</a></div>')
if 'miningboard.com/pools' in s: print('already'); sys.exit(0)
assert s.count(old)==1, 'anchor not found'
open(p,'w').write(s.replace(old,new)); print('patched')
