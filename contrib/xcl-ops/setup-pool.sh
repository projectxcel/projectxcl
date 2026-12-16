#!/usr/bin/env bash
# Installs the community programs, faucet and sites on the pool server.
set -euo pipefail
S=/root/deploy/xcl-ops
mkdir -p /root/community /root/faucet/data /var/www/community/data /var/www/faucet
cp $S/community/*.py /root/community/
[ -f /root/community/config.json ] || cp $S/community/config.json /root/community/
cp $S/faucet/faucet.py /root/faucet/
[ -f /root/faucet/config.json ] || cp $S/faucet/config.json /root/faucet/
cp $S/web-community/index.html /var/www/community/
[ -f /var/www/community/data/bounties.json ] || cp $S/web-community/bounties.json /var/www/community/data/
[ -f /var/www/community/data/ledger.json ] || echo '{"entries":[]}' > /var/www/community/data/ledger.json
cp $S/web-faucet/index.html /var/www/faucet/
chmod +x /root/community/*.py
cp $S/faucet/xcl-faucet.service /etc/systemd/system/
systemctl daemon-reload && systemctl enable --now xcl-faucet && systemctl restart xcl-faucet
cp $S/nginx-community.conf /etc/nginx/sites-available/community
cp $S/nginx-faucet.conf /etc/nginx/sites-available/faucet
ln -sf /etc/nginx/sites-available/community /etc/nginx/sites-enabled/community
ln -sf /etc/nginx/sites-available/faucet /etc/nginx/sites-enabled/faucet
nginx -t && systemctl reload nginx
certbot --nginx -d community.projectxcl.com -d faucet.projectxcl.com --non-interactive --agree-tos --register-unsafely-without-email --redirect >/root/deploy/certbot-phase2.log 2>&1 || tail -5 /root/deploy/certbot-phase2.log
crontab -l 2>/dev/null > /root/crontab.bak-$(date +%Y%m%d-%H%M) || true
(crontab -l 2>/dev/null | grep -v '/root/community/'; echo '*/5 * * * * cd /root/community && /usr/bin/python3 stats.py >> /root/community/stats.log 2>&1'; echo '17 15 * * 2 cd /root/community && /usr/bin/python3 bonus.py >> /root/community/bonus.log 2>&1'; echo '*/5 * * * * cd /root/community && /usr/bin/python3 miningboard.py >> /root/community/miningboard.log 2>&1') | crontab -
cd /root/community && python3 stats.py && python3 -c "import json;d=json.load(open('/var/www/community/data/stats.json'));print(json.dumps({k:d[k] for k in ('chain','community','bridge')})[:600])"
curl -s http://127.0.0.1:4100/api/info | head -c 300; echo
echo PHASE2-DONE
