# ElectrumX servers for XCL

Two public Electrum servers, needed for light wallets and for the Komodo Wallet DEX listing.

| Server | Droplet | Node it reads |
|---|---|---|
| electrum1.projectxcl.com | xcl-pool (198.199.68.12) | the pool's XCL node |
| electrum2.projectxcl.com | explorer (165.227.91.143) | the explorer's XCL node |

Ports: 50001 TCP, 50002 SSL, 50004 WSS (Komodo web wallet). Admin RPC on 127.0.0.1:8001 only.

Install (as root, on a droplet with an XCL node, Docker and certbot):

    curl -fsSL https://raw.githubusercontent.com/projectxcel/projectxcl/<commit>/contrib/xcl-ops/electrumx/setup.sh -o /root/electrumx-setup.sh
    bash /root/electrumx-setup.sh <commit> electrum1.projectxcl.com /root/.projectxcl/projectxcl.conf

ElectrumX doesn't ship an XCL definition, so the image appends `xcl_coin.py` (class `ProjectExcelsior`)
to ElectrumX's coin list at build time. Status: `docker exec electrumx-xcl electrumx_rpc -p 8001 getinfo`.
