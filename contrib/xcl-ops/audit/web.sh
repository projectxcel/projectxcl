#!/bin/bash
# Read-only web checks for our own sites: exposed files, old TLS, security headers, WordPress exposure.
for h in pool.projectxcl.com faucet.projectxcl.com community.projectxcl.com pay.projectxcl.com explorer.projectxcl.com bridgecall.projectxcl.com rpc.chaossnail.com explorer.chaossnail.com faucet.chaossnail.com; do
  bad=""
  for p in /.env /.git/config /config.json /data/ /server.js /backup.zip /wallet.dat /settings.json /state.json /deposits.json /.htpasswd; do
    c=$(curl -s -o /dev/null -w '%{http_code}' -m 8 "https://$h$p"); [ "$c" = 200 ] && bad="$bad $p"
  done
  t10=$(curl -s -o /dev/null -w '%{http_code}' -m 8 --tlsv1.0 --tls-max 1.1 "https://$h" 2>/dev/null)
  hd=$(curl -sI -m 8 "https://$h" | tr -d '\r' | grep -iE '^(strict-transport-security|x-frame-options|content-security-policy|x-content-type-options|server):' | cut -d: -f1 | tr '\n' ',')
  echo "$h | exposed:${bad:- none} | old-tls:$t10 | headers:$hd"
done
for s in projectxcl.com projectxcel.com projectxcl.ai chaossnail.com; do
  x=$(curl -s -o /dev/null -w '%{http_code}' -m 8 -X POST "https://$s/xmlrpc.php" -d '<methodCall><methodName>system.listMethods</methodName></methodCall>')
  u=$(curl -s -m 8 "https://$s/?rest_route=/wp/v2/users" | grep -o '"slug":"[^"]*"' | head -3 | tr '\n' ' ')
  a=$(curl -s -o /dev/null -w '%{redirect_url}' -m 8 "https://$s/?author=1")
  v=$(curl -s -m 8 "https://$s/" | grep -o 'content="WordPress [0-9.]*"' | head -1)
  r=$(curl -s -o /dev/null -w '%{http_code}' -m 8 "https://$s/readme.html")
  dl=$(curl -s -o /dev/null -w '%{http_code}' -m 8 "https://$s/wp-content/debug.log")
  lg=$(curl -s -o /dev/null -w '%{http_code}' -m 8 "https://$s/wp-login.php")
  echo "$s | xmlrpc:$x | users:${u:-hidden} | author1:${a:-none} | ${v:-no-generator} | readme:$r | debug.log:$dl | wp-login:$lg"
done
