#!/bin/bash
# For each "200" hit, compare the body with the site's home page: identical = SPA fallback (not a leak).
for h in pool.projectxcl.com faucet.projectxcl.com community.projectxcl.com pay.projectxcl.com rpc.chaossnail.com faucet.chaossnail.com; do
  home=$(curl -s -m 8 "https://$h/" | sha256sum | cut -c1-12)
  real=""
  for p in /.env /.git/config /config.json /data/ /server.js /wallet.dat /settings.json /state.json /deposits.json /.htpasswd; do
    b=$(curl -s -m 8 "https://$h$p" | sha256sum | cut -c1-12)
    [ "$b" != "$home" ] && real="$real $p($(curl -s -m 8 "https://$h$p" | head -c 60 | tr -d '\n\r' | tr -c '[:print:]' '.'))"
  done
  echo "$h | differs-from-home:${real:- none}"
done
echo "== projectxcl.ai debug.log"
curl -s -m 8 -D - https://projectxcl.ai/wp-content/debug.log -o /tmp/dl.txt | grep -iE '^(content-type|content-length):'
head -c 300 /tmp/dl.txt | tr -c '[:print:]\n' '.'; echo; wc -c < /tmp/dl.txt; grep -c "PHP" /tmp/dl.txt
