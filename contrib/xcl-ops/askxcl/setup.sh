#!/bin/bash
# Install or update Ask XCL on the pool server.
#   bash setup.sh <git-commit>          install/update code and services
#   bash setup.sh <git-commit> secrets  also (re)enter the API key and bot tokens
set -e
REF="${1:?git commit, e.g. main}"
D=/root/askxcl
RAW="https://raw.githubusercontent.com/projectxcel/projectxcl/$REF/contrib/xcl-ops/askxcl"
mkdir -p "$D"
for f in askcore.py features.py telegram_bot.py discord_bot.py askxcl-telegram.service askxcl-discord.service; do
  curl -fsS -o "$D/$f" "$RAW/$f"
done
if [ ! -x "$D/venv/bin/python" ]; then
  apt-get install -y -q python3-venv >/dev/null
  python3 -m venv "$D/venv"
fi
"$D/venv/bin/pip" install -q --upgrade pip
"$D/venv/bin/pip" install -q --upgrade anthropic "python-telegram-bot>=21" "discord.py>=2.3"
if [ "$2" = "secrets" ] || [ ! -f "$D/secrets.env" ]; then
  echo "Paste each value and press Enter. Nothing will show while you paste. Leave blank to keep the current value."
  touch "$D/secrets.env"; chmod 600 "$D/secrets.env"
  for k in ANTHROPIC_API_KEY TELEGRAM_TOKEN DISCORD_TOKEN; do
    read -rsp "$k: " v; echo
    if [ -n "$v" ]; then
      grep -v "^$k=" "$D/secrets.env" > "$D/secrets.tmp" || true
      echo "$k=$v" >> "$D/secrets.tmp"; mv "$D/secrets.tmp" "$D/secrets.env"; chmod 600 "$D/secrets.env"
    fi
    unset v
  done
fi
cp "$D/askxcl-telegram.service" "$D/askxcl-discord.service" /etc/systemd/system/
systemctl daemon-reload
for b in telegram discord; do
  K=$(echo "$b" | tr a-z A-Z)_TOKEN
  if grep -q "^$K=." "$D/secrets.env"; then
    systemctl enable -q "askxcl-$b" && systemctl restart "askxcl-$b" && echo "askxcl-$b: $(systemctl is-active askxcl-$b)"
  else
    echo "askxcl-$b: no token yet, not started"
  fi
done
