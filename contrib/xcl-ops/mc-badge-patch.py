import sys
p=sys.argv[1]; s=open(p).read()
old='Tracked on MiningBoard</a></div>'
new=('Tracked on MiningBoard</a> · '
     '<a href="https://miningchamp.com/pool/project-xcl-pool" title="Tracked on MiningChamp" target="_blank" rel="noopener noreferrer" style="display:inline-flex;align-items:center;vertical-align:middle">'
     '<img src="https://miningchamp.com/brand/badge-tracked-dark.svg" alt="Tracked on MiningChamp" height="30" style="height:30px;width:auto"></a></div>')
if 'miningchamp.com/pool' in s: print('already'); sys.exit(0)
assert s.count(old)==1, 'anchor not found'
open(p,'w').write(s.replace(old,new)); print('patched')
