#!/usr/bin/env bash
# Upgrade XCL Core on this server to a release from GitHub, keeping data and config.
# Usage: bash upgrade-core.sh 0.21.7
# Finds the running projectxcld (systemd service or plain process), stops it cleanly,
# installs the new binaries over the old ones and starts it the same way again.
# Run it detached so a dropped console cannot stop it halfway:
#   setsid nohup bash upgrade-core.sh 0.21.7 > /root/upgrade-core.log 2>&1 &
set -euo pipefail
V="${1:?version, e.g. 0.21.7}"
URL="https://github.com/projectxcel/projectxcl/releases/download/v$V/projectxcl-$V-linux-x86_64.tar.gz"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

echo "== download $URL"
curl -fsSL "$URL" -o "$TMP/core.tgz"
tar -xzf "$TMP/core.tgz" -C "$TMP"
NEWBIN=$(dirname "$(find "$TMP" -type f -name projectxcld | head -1)")
"$NEWBIN/projectxcld" -version | head -1

OLD=$(command -v projectxcld || true)
PID=$(pgrep -x projectxcld | head -1 || true)
[ -n "$PID" ] && OLD=$(readlink -f /proc/$PID/exe | sed 's/ (deleted)$//')
[ -z "$OLD" ] && { echo "projectxcld not found on this server"; exit 1; }
DEST=$(dirname "$OLD")
UNIT=$(systemctl list-units --type=service --all --no-legend 2>/dev/null | awk '{print $1}' | grep -E '^projectxcl' | head -1 || true)
CMD=""
[ -n "$PID" ] && CMD=$(tr '\0' ' ' < /proc/$PID/cmdline)
[ -z "$CMD" ] && CMD="$DEST/projectxcld"
USER_OF=$( [ -n "$PID" ] && ps -o user= -p "$PID" || echo root)
echo "== current: $OLD (pid ${PID:-none}, unit ${UNIT:-none}, user $USER_OF)"
"$OLD" -version | head -1 || true

cp -a "$OLD" "$OLD.bak-$(date +%Y%m%d%H%M)"
if [ -n "$UNIT" ] && systemctl is-active --quiet "$UNIT"; then
  systemctl stop "$UNIT"
elif [ -n "$PID" ]; then
  kill -TERM "$PID"
fi
for i in $(seq 1 120); do pgrep -x projectxcld >/dev/null || break; sleep 1; done
pgrep -x projectxcld >/dev/null && { echo "projectxcld did not stop within 2 minutes"; exit 1; }

for b in projectxcld projectxcl-cli projectxcl-tx projectxcl-wallet; do
  [ -f "$NEWBIN/$b" ] && [ -e "$DEST/$b" -o "$b" = projectxcld -o "$b" = projectxcl-cli ] && install -m 755 "$NEWBIN/$b" "$DEST/$b"
done

sleep 5  # let the old process release its data-directory lock
for try in 1 2 3; do
  if [ -n "$UNIT" ]; then
    systemctl start "$UNIT" && break
  else
    (cd ~"$USER_OF" && sudo -u "$USER_OF" setsid bash -c "$CMD -daemon") >/dev/null 2>&1 && break
  fi
  echo "start attempt $try failed, retrying"; sleep 10
done
sleep 15
CLI="$DEST/projectxcl-cli"
OPTS=$(echo "$CMD" | grep -oE -- '-(datadir|conf)=[^ ]+' | tr '\n' ' ' || true)
for i in $(seq 1 20); do sudo -u "$USER_OF" "$CLI" $OPTS getblockcount >/dev/null 2>&1 && break; sleep 5; done
echo "== after upgrade"
sudo -u "$USER_OF" "$CLI" $OPTS getnetworkinfo | grep -E '"version"|"subversion"'
sudo -u "$USER_OF" "$CLI" $OPTS getblockchaininfo | grep -E '"blocks"|"headers"'
