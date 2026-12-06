#!/usr/bin/env bash
# Builds Miningcore with the XCL coin definition and writes its config.
set -euo pipefail
cd /root
[ -d miningcore ] || git clone --depth 1 https://github.com/oliverw/miningcore
cd miningcore
# XCL coin definition (Litecoin-style scrypt)
jq '. + {"projectxcl": (.litecoin + {"name":"Project XCL","canonicalName":"Project XCL","symbol":"XCL","website":"https://projectxcl.com","explorerBlockLink":"https://explorer.projectxcl.com/block/$hash$","explorerTxLink":"https://explorer.projectxcl.com/tx/{0}","explorerAccountLink":"https://explorer.projectxcl.com/address/{0}"})}' src/Miningcore/coins.json > /tmp/coins.json && mv /tmp/coins.json src/Miningcore/coins.json
# API fix: GetPoolInfo 500s when no shares exist since the last block (fast single miner)
sed -i 's/PoolEffort = poolEffort.Value;/PoolEffort = poolEffort ?? 0;/' src/Miningcore/Api/Controllers/PoolApiController.cs
docker build -t miningcore:xcl . > /root/miningcore-build.log 2>&1
mkdir -p /root/pool/logs
POOLADDR=$(cat /root/pool-secrets/pool.address)
RPCPASS=$(cat /root/pool-secrets/rpc.pass)
DBPASS=$(cat /root/pool-secrets/db.pass)
jq -n --arg addr "$POOLADDR" --arg rpc "$RPCPASS" --arg db "$DBPASS" '{
  logging: {level: "info", enableConsoleLog: true, enableConsoleColors: false, logFile: "core.log", apiLogFile: "api.log", logBaseDirectory: "/app/logs", perPoolLogFile: false},
  banning: {manager: "Integrated", banOnJunkReceive: true, banOnInvalidShares: false},
  notifications: {enabled: false},
  persistence: {postgres: {host: "127.0.0.1", port: 5432, user: "miningcore", password: $db, database: "miningcore"}},
  paymentProcessing: {enabled: true, interval: 600, shareRecoveryFile: "recovered-shares.txt"},
  api: {enabled: true, listenAddress: "127.0.0.1", port: 4000, metricsIpWhitelist: [], rateLimiting: {disabled: true}},
  pools: [{
    id: "xcl", enabled: true, coin: "projectxcl", address: $addr,
    rewardRecipients: [],
    blockRefreshInterval: 500, jobRebroadcastTimeout: 10, clientConnectionTimeout: 600,
    banning: {enabled: true, time: 600, invalidPercent: 50, checkThreshold: 50},
    ports: {
      "3333": {listenAddress: "0.0.0.0", name: "CPU / GPU / small miners", difficulty: 0.01, varDiff: {minDiff: 0.001, targetTime: 15, retargetTime: 90, variancePercent: 30, maxDelta: 500}},
      "3334": {listenAddress: "0.0.0.0", name: "Scrypt ASICs", difficulty: 64, varDiff: {minDiff: 8, targetTime: 15, retargetTime: 90, variancePercent: 30}}
    },
    daemons: [{host: "127.0.0.1", port: 9332, user: "pool", password: $rpc, httpPath: "/wallet/pool"}],
    paymentProcessing: {enabled: true, minimumPayment: 1, payoutScheme: "PPLNS", payoutSchemeConfig: {factor: 2.0}}
  }]
}' > /root/pool/config.json
chmod 600 /root/pool/config.json
docker rm -f miningcore 2>/dev/null || true
docker run -d --name miningcore --restart unless-stopped --network host -v /root/pool/config.json:/app/config.json:ro -v /root/pool/logs:/app/logs miningcore:xcl
sleep 20
docker logs --tail 30 miningcore
echo MC-DONE
