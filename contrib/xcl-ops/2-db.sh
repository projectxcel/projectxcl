#!/usr/bin/env bash
# PostgreSQL database for Miningcore.
set -euo pipefail
[ -f /root/pool-secrets/db.pass ] || openssl rand -hex 24 > /root/pool-secrets/db.pass
P=$(cat /root/pool-secrets/db.pass)
sudo -u postgres psql -tc "SELECT 1 FROM pg_roles WHERE rolname='miningcore'" | grep -q 1 || sudo -u postgres psql -c "CREATE ROLE miningcore LOGIN PASSWORD '$P'"
sudo -u postgres psql -tc "SELECT 1 FROM pg_database WHERE datname='miningcore'" | grep -q 1 || sudo -u postgres createdb -O miningcore miningcore
PGPASSWORD="$P" psql -h 127.0.0.1 -U miningcore -d miningcore -tc "SELECT to_regclass('public.shares')" | grep -q shares || PGPASSWORD="$P" psql -h 127.0.0.1 -U miningcore -d miningcore -f /root/miningcore/src/Miningcore/Persistence/Postgres/Scripts/createdb.sql >/dev/null
echo DB-DONE
