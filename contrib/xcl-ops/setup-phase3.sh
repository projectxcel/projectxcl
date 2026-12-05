#!/usr/bin/env bash
# Phase 3 on the pool server: Pay with XCL, and the tip bots (started once tokens exist).
set -uo pipefail
S=/root/deploy/xcl-ops
# wallets
for w in payments tipbot; do
  [ -d /root/.projectxcl/wallets/$w ] || projectxcl-cli createwallet $w false false "" false false true >/dev/null
done
projectxcl-cli listwallets | tr -d ' \n'; echo
# Pay with XCL
mkdir -p /root/pay/data /var/www/pay
cp $S/pay/pay.py /root/pay/ && cp $S/web-pay/*.html /var/www/pay/
cp $S/pay/xcl-pay.service /etc/systemd/system/
cp $S/pay/nginx-pay.conf /etc/nginx/sites-available/pay && ln -sf /etc/nginx/sites-available/pay /etc/nginx/sites-enabled/pay
# Tip bots
mkdir -p /root/tipbot/data
cp $S/tipbot/*.py /root/tipbot/ && cp $S/tipbot/*.service /etc/systemd/system/
[ -d /root/tipbot/venv ] || { apt-get install -yq python3-venv >/dev/null 2>&1; python3 -m venv /root/tipbot/venv; }
/root/tipbot/venv/bin/pip install -q 'discord.py>=2.4,<3' 'python-telegram-bot>=21,<23' 2>&1 | tail -2
[ -f /root/tipbot/secrets.env ] || { printf 'DISCORD_TOKEN=\nTELEGRAM_TOKEN=\n' > /root/tipbot/secrets.env; }
chmod 600 /root/tipbot/secrets.env
systemctl daemon-reload
systemctl enable --now xcl-pay xcl-tipbot-scanner
nginx -t && systemctl reload nginx
certbot --nginx -d pay.projectxcl.com --non-interactive --agree-tos --register-unsafely-without-email --redirect > /root/deploy/certbot-pay.log 2>&1 || tail -4 /root/deploy/certbot-pay.log
for w in payments tipbot; do projectxcl-cli -rpcwallet=$w backupwallet /root/backups/$w-wallet-$(date +%Y%m%d).dat; done
chmod 600 /root/backups/*.dat
sleep 2; curl -s http://127.0.0.1:4200/api/invoices/nonexistent; echo
systemctl is-active xcl-pay xcl-tipbot-scanner
echo PHASE3-DONE
