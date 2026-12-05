# Run your own Pay with XCL

Run the same invoice service on your own server, so payments go straight to your
wallet and never touch anyone else's.

## What you need

- A Linux server (Ubuntu 22.04 or 24.04, 1 CPU / 2 GB RAM is plenty) with a domain pointing at it.
- XCL Core 0.21.6 or newer. Download it from https://github.com/projectxcel/projectxcl/releases,
  or use the Docker image `ghcr.io/projectxcel/projectxcl`.

## 1. Run an XCL node

```
mkdir -p ~/.projectxcl
cat > ~/.projectxcl/projectxcl.conf <<CONF
server=1
rpcbind=127.0.0.1
rpcallowip=127.0.0.1
rpcport=9332
rpcuser=pay
rpcpassword=CHOOSE-A-LONG-RANDOM-PASSWORD
CONF
projectxcld -daemon
projectxcl-cli createwallet payments false false "" false false true
```

Wait until `projectxcl-cli getblockchaininfo` shows it is synced.

## 2. Install the service

```
mkdir -p /root/community /root/pay /var/www/pay
B=https://raw.githubusercontent.com/projectxcel/projectxcl/master/contrib/xcl-ops
curl -fsSL -o /root/community/common.py $B/community/common.py
curl -fsSL -o /root/pay/pay.py         $B/pay/pay.py
curl -fsSL -o /etc/systemd/system/xcl-pay.service $B/pay/xcl-pay.service
curl -fsSL -o /var/www/pay/index.html   $B/web-pay/index.html
curl -fsSL -o /var/www/pay/invoice.html $B/web-pay/invoice.html
systemctl daemon-reload && systemctl enable --now xcl-pay
cat /root/pay/data/apikey     # your owner API key: keep it private
```

`common.py` reads the RPC password from `/root/.projectxcl/projectxcl.conf`; adjust the
path at its top if your node runs as another user.

## 3. Put it behind HTTPS

Use `pay/nginx-pay.conf` from this folder, change `server_name` to your domain, then:

```
certbot --nginx -d pay.yourdomain.com
```

## Using it

Open your domain, paste the owner key, and create invoices, or call the API from your
site (see the "For developers" box on the page). Paid invoices stay in your node's
`payments` wallet. Back it up with
`projectxcl-cli -rpcwallet=payments backupwallet /somewhere/safe/payments.dat`.
