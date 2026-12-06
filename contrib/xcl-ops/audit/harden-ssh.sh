#!/bin/bash
# SSH lockdown for XCL servers: keys only, no root password login, fail2ban.
# The DigitalOcean web console logs in with its own key, so it keeps working.
set -euo pipefail
CFG=/etc/ssh/sshd_config
cp -a "$CFG" "$CFG.bak-audit-$(date +%Y%m%d%H%M)"

# Ubuntu 22.04+: files in sshd_config.d are read first and the first value wins,
# so a 00- file beats cloud-init's 50-cloud-init.conf (which turns passwords on).
if [ -d /etc/ssh/sshd_config.d ] && grep -qE '^Include /etc/ssh/sshd_config.d' "$CFG"; then
  printf 'PasswordAuthentication no\nPermitRootLogin prohibit-password\nKbdInteractiveAuthentication no\nChallengeResponseAuthentication no\n' \
    > /etc/ssh/sshd_config.d/00-xcl-hardening.conf
fi
# Also set it in the main file (Ubuntu 18.04 has no sshd_config.d).
for kv in "PasswordAuthentication no" "PermitRootLogin prohibit-password" "ChallengeResponseAuthentication no"; do
  k=${kv%% *}
  if grep -qE "^[#[:space:]]*$k[[:space:]]" "$CFG"; then
    sed -i -E "0,/^[#[:space:]]*$k[[:space:]].*/s//$kv/" "$CFG"
  else
    sed -i "1i $kv" "$CFG"
  fi
done

sshd -t
systemctl reload ssh 2>/dev/null || systemctl reload sshd
echo "== effective sshd settings"
sshd -T | grep -E '^(permitrootlogin|passwordauthentication|kbdinteractiveauthentication) '

echo "== fail2ban"
DEBIAN_FRONTEND=noninteractive apt-get install -y -q fail2ban < /dev/null > /dev/null
systemctl enable --now fail2ban > /dev/null 2>&1
sleep 3
fail2ban-client status sshd | grep -E 'Currently|Total' || true
echo HARDEN-SSH-DONE
