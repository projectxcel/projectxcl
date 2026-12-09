/* global CSN_NAMES_CONFIG, ethers */
(function () {
  "use strict";

  const CFG = window.CSN_NAMES_CONFIG || {};
  const $ = (id) => document.getElementById(id);
  const EXPLORER = (CFG.blockscout || "https://explorer.chaossnail.com").replace(/\/$/, "");
  const CHAIN_ID = Number(CFG.chainId || 13371337);
  const CHAIN_HEX = "0x" + CHAIN_ID.toString(16);
  const ZERO = "0x0000000000000000000000000000000000000000";

  const NS_ABI = [
    "function wXCL() view returns (address)",
    "function namehash(string label) pure returns (bytes32)",
    "function pricePerYear(string label) view returns (uint256)",
    "function isAvailable(bytes32 node) view returns (bool)",
    "function ownerOf(bytes32 node) view returns (address)",
    "function expiresAt(bytes32 node) view returns (uint256)",
    "function register(string label, address owner_)",
    "function renew(string label)",
  ];
  const ERC20_ABI = [
    "function decimals() view returns (uint8)",
    "function balanceOf(address) view returns (uint256)",
    "function allowance(address owner, address spender) view returns (uint256)",
    "function approve(address spender, uint256 amount) returns (bool)",
  ];
  const RESOLVER_ABI = [
    "function resolve(bytes32 node) view returns (address)",
    "function setAddr(bytes32 node, address newAddress)",
    "function setAddrByLabel(string label, address newAddress)",
  ];

  const el = {
    dot: $("csnDot"), title: $("csnWalletTitle"), sub: $("csnWalletSub"),
    connect: $("csnConnectBtn"), switchBtn: $("csnSwitchBtn"),
    searchForm: $("csnSearchForm"), name: $("csnName"), result: $("csnResult"),
    mineCard: $("csnMineCard"), mine: $("csnMine"), refresh: $("csnRefreshBtn"),
    status: $("csnStatus"), prices: $("csnPrices"),
    lookupForm: $("csnLookupForm"), lookup: $("csnLookup"), lookupOut: $("csnLookupOut"),
  };
  if (!el.searchForm || typeof ethers === "undefined") return;

  const read = new ethers.providers.JsonRpcProvider(CFG.rpcUrl, { chainId: CHAIN_ID, name: "chaossnail" });
  const nsRead = new ethers.Contract(CFG.nameService, NS_ABI, read);
  const resRead = new ethers.Contract(CFG.resolver, RESOLVER_ABI, read);
  let wxclAddr = null, wxclDec = 18, wxclRead = null;

  let web3 = null, signer = null, me = null, onChain = false, busy = false;
  let bal = { wxcl: null, chaos: null };
  let lastSearch = null;

  // ---------- helpers ----------
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const short = (a) => (a ? a.slice(0, 6) + "…" + a.slice(-4) : "");
  const addrLink = (a) => `<a class="csn-mono" href="${EXPLORER}/address/${a}" target="_blank" rel="noopener">${short(a)}</a>`;
  const txLink = (h) => `<a href="${EXPLORER}/tx/${h}" target="_blank" rel="noopener">view transaction</a>`;
  const fmt = (wei, dec) => {
    const s = ethers.utils.formatUnits(wei, dec);
    const n = Number(s);
    return n >= 1000 ? n.toLocaleString(undefined, { maximumFractionDigits: 2 }) : String(Number(n.toFixed(4)));
  };
  const date = (ts) => new Date(Number(ts) * 1000).toLocaleDateString(undefined, { year: "numeric", month: "short", day: "numeric" });
  const daysLeft = (ts) => Math.floor((Number(ts) * 1000 - Date.now()) / 86400000);

  function clean(raw) {
    return String(raw || "").trim().toLowerCase().replace(/\.chaos$/, "");
  }
  function invalid(label) {
    if (!label) return "Type a name first.";
    if (label.length < 3 || label.length > 32) return "Names are 3 to 32 characters long.";
    if (!/^[a-z0-9-]+$/.test(label)) return "Use only lowercase letters, numbers and dashes.";
    if (label.startsWith("-") || label.endsWith("-")) return "A name can't start or end with a dash.";
    return null;
  }

  function status(html, kind) {
    el.status.hidden = !html;
    el.status.className = "csn-status" + (kind ? " csn-" + kind : "");
    el.status.innerHTML = html || "";
    if (html && kind !== "info") el.status.scrollIntoView({ block: "nearest", behavior: "smooth" });
  }

  function errText(e) {
    if (!e) return "Something went wrong.";
    if (e.code === 4001 || e.code === "ACTION_REJECTED") return "You cancelled it in your wallet. Nothing was sent.";
    const raw = e.reason || (e.error && (e.error.data && e.error.data.message || e.error.message)) || e.data && e.data.message || e.message || "";
    const m = String(raw);
    if (/insufficient funds/i.test(m)) return `Not enough CHAOS to pay for gas. Get some free from the <a href="${esc(CFG.faucetUrl)}" target="_blank" rel="noopener">faucet</a>.`;
    if (/not name owner/i.test(m)) return "Only the owner of this name can change where it points.";
    if (/transfer amount exceeds balance|insufficient balance/i.test(m)) return "Not enough wXCL for this name.";
    const rev = m.match(/reverted with reason string ['"]([^'"]+)['"]/) || m.match(/execution reverted:?\s*([^"(]+)/);
    if (rev) return "The contract refused: " + esc(rev[1].trim());
    return esc(m.split(" (")[0].slice(0, 200)) || "Something went wrong.";
  }

  async function ensureWxcl() {
    if (wxclRead) return;
    wxclAddr = await nsRead.wXCL();
    wxclRead = new ethers.Contract(wxclAddr, ERC20_ABI, read);
    try { wxclDec = await wxclRead.decimals(); } catch (e) { wxclDec = 18; }
  }

  // ---------- prices ----------
  async function loadPrices() {
    try {
      await ensureWxcl();
      const cells = el.prices.querySelectorAll("td[data-len]");
      await Promise.all([...cells].map(async (td) => {
        const p = await nsRead.pricePerYear("a".repeat(Number(td.dataset.len)));
        td.textContent = fmt(p, wxclDec) + " wXCL";
      }));
    } catch (e) {
      el.prices.querySelectorAll("td[data-len]").forEach((td) => { td.textContent = "Couldn't load"; });
    }
  }

  // ---------- wallet ----------
  function renderWallet() {
    if (!me) {
      el.dot.className = "csn-dot";
      el.title.textContent = "Wallet not connected";
      el.sub.innerHTML = window.ethereum
        ? "You can search names without connecting. Connect MetaMask to register one."
        : `No wallet found in this browser. Install MetaMask, or on a phone open this page in the MetaMask app's browser.`;
      el.connect.hidden = false;
      el.switchBtn.hidden = true;
      el.mineCard.hidden = true;
      return;
    }
    el.connect.hidden = true;
    el.title.innerHTML = `Connected: <span class="csn-mono">${short(me)}</span>`;
    if (!onChain) {
      el.dot.className = "csn-dot csn-dot-warn";
      el.sub.textContent = "Your wallet is on a different network. Switch to ChaosSnail to register names.";
      el.switchBtn.hidden = false;
      el.mineCard.hidden = true;
      return;
    }
    el.switchBtn.hidden = true;
    el.dot.className = "csn-dot csn-dot-ok";
    const w = bal.wxcl ? fmt(bal.wxcl, wxclDec) : "…";
    const c = bal.chaos ? fmt(bal.chaos, 18) : "…";
    el.sub.innerHTML = `ChaosSnail · <b>${w}</b> wXCL · <b>${c}</b> CHAOS`;
    el.mineCard.hidden = false;
  }

  async function refreshBalances() {
    if (!me) return;
    await ensureWxcl();
    const [w, c] = await Promise.all([wxclRead.balanceOf(me), read.getBalance(me)]);
    bal = { wxcl: w, chaos: c };
    renderWallet();
  }

  async function syncWallet() {
    if (!window.ethereum) { me = null; renderWallet(); return; }
    web3 = new ethers.providers.Web3Provider(window.ethereum, "any");
    const accounts = await web3.listAccounts();
    me = accounts[0] ? ethers.utils.getAddress(accounts[0]) : null;
    if (!me) { signer = null; renderWallet(); return; }
    signer = web3.getSigner();
    const net = await web3.getNetwork();
    onChain = Number(net.chainId) === CHAIN_ID;
    renderWallet();
    if (onChain) {
      await refreshBalances();
      loadMine();
    }
    if (lastSearch) search(lastSearch, true);
  }

  async function switchNetwork() {
    try {
      await window.ethereum.request({ method: "wallet_switchEthereumChain", params: [{ chainId: CHAIN_HEX }] });
    } catch (e) {
      if (e && (e.code === 4902 || /unrecognized|not been added/i.test(e.message || ""))) {
        await window.ethereum.request({
          method: "wallet_addEthereumChain",
          params: [{
            chainId: CHAIN_HEX,
            chainName: "ChaosSnail",
            nativeCurrency: { name: "CHAOS", symbol: "CHAOS", decimals: 18 },
            rpcUrls: [CFG.rpcUrl],
            blockExplorerUrls: [EXPLORER],
          }],
        });
      } else {
        throw e;
      }
    }
  }

  async function connect() {
    if (!window.ethereum) {
      status(`No wallet found. Install <a href="https://metamask.io" target="_blank" rel="noopener">MetaMask</a>. On a phone, open this page inside the MetaMask app's browser.`, "error");
      return;
    }
    try {
      await window.ethereum.request({ method: "eth_requestAccounts" });
      const net = await new ethers.providers.Web3Provider(window.ethereum, "any").getNetwork();
      if (Number(net.chainId) !== CHAIN_ID) await switchNetwork();
      status("");
      await syncWallet();
    } catch (e) {
      status(errText(e), "error");
    }
  }

  async function requireReady() {
    if (!me) { await connect(); if (!me) return false; }
    if (!onChain) {
      try { await switchNetwork(); await syncWallet(); } catch (e) { status(errText(e), "error"); return false; }
    }
    return onChain;
  }

  // ---------- search ----------
  async function lookupState(label) {
    const node = await nsRead.namehash(label);
    const [available, owner, exp, price] = await Promise.all([
      nsRead.isAvailable(node), nsRead.ownerOf(node), nsRead.expiresAt(node), nsRead.pricePerYear(label),
    ]);
    return { label, node, available, owner, exp: exp.toString(), price };
  }

  function needsHtml(price) {
    if (!me || !onChain || !bal.wxcl) return "";
    const parts = [];
    if (bal.wxcl.lt(price)) {
      parts.push(`You have ${fmt(bal.wxcl, wxclDec)} wXCL and need ${fmt(price, wxclDec)}. <a href="${esc(CFG.bridgeUrl)}">Bridge XCL to get wXCL</a>.`);
    }
    if (bal.chaos && bal.chaos.isZero()) {
      parts.push(`You need a little CHAOS for gas. <a href="${esc(CFG.faucetUrl)}" target="_blank" rel="noopener">Get it free from the faucet</a>.`);
    }
    return parts.length ? `<div class="csn-need">${parts.join("<br>")}</div>` : "";
  }

  async function search(raw, quiet) {
    const label = clean(raw);
    el.name.value = label;
    const bad = invalid(label);
    el.result.hidden = false;
    if (bad) { el.result.className = "csn-result csn-bad"; el.result.textContent = bad; return; }
    lastSearch = label;
    if (!quiet) { el.result.className = "csn-result"; el.result.innerHTML = `<span class="csn-muted">Checking ${esc(label)}.chaos…</span>`; }
    try {
      await ensureWxcl();
      const s = await lookupState(label);
      if (lastSearch !== label) return;
      const price = `${fmt(s.price, wxclDec)} wXCL`;
      const hasOwner = s.owner && s.owner !== ZERO;
      const mine = hasOwner && me && s.owner.toLowerCase() === me.toLowerCase();

      if (s.available) {
        el.result.className = "csn-result csn-good";
        el.result.innerHTML = `
          <div class="csn-result-main">
            <div><div class="csn-result-name">${esc(label)}.chaos</div><div class="csn-ok-text">Available · ${price} for 1 year</div></div>
            <button type="button" class="csn-btn" data-act="register" data-label="${esc(label)}">${me && onChain ? "Register" : "Connect to register"}</button>
          </div>${needsHtml(s.price)}`;
      } else if (!hasOwner || daysLeft(s.exp) < 0) {
        el.result.className = "csn-result csn-warn";
        el.result.innerHTML = `
          <div class="csn-result-main">
            <div><div class="csn-result-name">${esc(label)}.chaos</div>
            <div>Expired${s.exp !== "0" ? " on " + date(s.exp) : ""} and in its grace period. Only the previous owner${hasOwner ? " (" + addrLink(s.owner) + ")" : ""} can renew it for now. Check back later.</div></div>
            ${mine ? `<button type="button" class="csn-btn" data-act="renew" data-label="${esc(label)}">Renew · ${price}</button>` : ""}
          </div>`;
      } else if (mine) {
        el.result.className = "csn-result csn-good";
        el.result.innerHTML = `
          <div class="csn-result-main">
            <div><div class="csn-result-name">${esc(label)}.chaos</div><div class="csn-ok-text">You own this name · expires ${date(s.exp)}</div></div>
            <button type="button" class="csn-btn csn-btn-ghost" data-act="renew" data-label="${esc(label)}">Renew 1 year · ${price}</button>
          </div>`;
      } else {
        el.result.className = "csn-result csn-bad";
        el.result.innerHTML = `
          <div class="csn-result-main">
            <div><div class="csn-result-name">${esc(label)}.chaos</div>
            <div>Taken. Owned by ${addrLink(s.owner)} until ${date(s.exp)}.</div></div>
          </div>`;
      }
    } catch (e) {
      el.result.className = "csn-result csn-bad";
      el.result.innerHTML = "Couldn't reach ChaosSnail to check this name. Try again in a moment.";
    }
  }

  // ---------- transactions ----------
  async function approveExact(price, stepNote) {
    const token = new ethers.Contract(wxclAddr, ERC20_ABI, signer);
    const allowance = await token.allowance(me, CFG.nameService);
    if (allowance.gte(price)) return;
    status(`Confirm in your wallet: allow the name service to take ${fmt(price, wxclDec)} wXCL${stepNote}.`, "info");
    const tx = await token.approve(CFG.nameService, price);
    status(`Waiting for the approval to confirm… (${txLink(tx.hash)})`, "info");
    await tx.wait();
  }

  async function runTx(label, kind) {
    if (busy) return;
    if (!(await requireReady())) return;
    busy = true;
    document.querySelectorAll(".csn [data-act]").forEach((b) => { b.disabled = true; });
    try {
      await ensureWxcl();
      const s = await lookupState(label);
      if (kind === "register" && !s.available) { status(`${esc(label)}.chaos was just taken. Try another name.`, "error"); return; }
      await refreshBalances();
      if (bal.wxcl.lt(s.price)) { status(`You need ${fmt(s.price, wxclDec)} wXCL and have ${fmt(bal.wxcl, wxclDec)}. <a href="${esc(CFG.bridgeUrl)}">Bridge XCL to get wXCL</a>.`, "error"); return; }

      const token = new ethers.Contract(wxclAddr, ERC20_ABI, read);
      const needsApprove = (await token.allowance(me, CFG.nameService)).lt(s.price);
      await approveExact(s.price, needsApprove ? " (step 1 of 2)" : "");

      const ns = new ethers.Contract(CFG.nameService, NS_ABI, signer);
      const step = needsApprove ? " (step 2 of 2)" : "";
      status(`Confirm in your wallet: ${kind === "register" ? "register" : "renew"} ${esc(label)}.chaos for ${fmt(s.price, wxclDec)} wXCL${step}.`, "info");
      const tx = kind === "register" ? await ns.register(label, me) : await ns.renew(label);
      status(`Waiting for confirmation… (${txLink(tx.hash)})`, "info");
      await tx.wait();

      if (kind === "register") {
        status(`<b>${esc(label)}.chaos is yours.</b> One more step: point it at your wallet under "Your names" so people can send to it. (${txLink(tx.hash)})`, "success");
      } else {
        status(`<b>${esc(label)}.chaos renewed</b> for another year. (${txLink(tx.hash)})`, "success");
      }
      await refreshBalances();
      await search(label, true);
      await loadMine(label);
    } catch (e) {
      status(errText(e), "error");
    } finally {
      busy = false;
      document.querySelectorAll(".csn [data-act]").forEach((b) => { b.disabled = false; });
    }
  }

  async function pointTo(label, target) {
    if (busy) return;
    if (!(await requireReady())) return;
    if (!ethers.utils.isAddress(target)) { status("That isn't a valid 0x address.", "error"); return; }
    busy = true;
    try {
      const r = new ethers.Contract(CFG.resolver, RESOLVER_ABI, signer);
      let useLabel = true;
      try { await r.callStatic.setAddrByLabel(label, target); } catch (e) {
        if (/not name owner/i.test(errText(e))) throw e;
        useLabel = false;
      }
      status(`Confirm in your wallet: point ${esc(label)}.chaos to ${short(target)}.`, "info");
      const tx = useLabel ? await r.setAddrByLabel(label, target) : await r.setAddr(await nsRead.namehash(label), target);
      status(`Waiting for confirmation… (${txLink(tx.hash)})`, "info");
      await tx.wait();
      status(`<b>${esc(label)}.chaos</b> now points to <span class="csn-mono">${short(target)}</span>. (${txLink(tx.hash)})`, "success");
      await loadMine();
    } catch (e) {
      status(errText(e), "error");
    } finally {
      busy = false;
    }
  }

  // ---------- your names ----------
  async function fetchOwnedNames() {
    const out = [];
    let url = `${EXPLORER}/api/v2/addresses/${me}/nft?type=ERC-721`;
    for (let page = 0; page < 10 && url; page++) {
      const r = await fetch(url);
      if (!r.ok) throw new Error("explorer " + r.status);
      const j = await r.json();
      for (const it of j.items || []) {
        const tokenAddr = (it.token && (it.token.address_hash || it.token.address)) || "";
        if (tokenAddr.toLowerCase() !== CFG.namesNft.toLowerCase()) continue;
        const md = it.metadata || {};
        const name = String(md.name || "");
        const label = name.replace(/\.chaos$/, "");
        if (!label || invalid(label)) continue;
        out.push({ label, id: it.id });
      }
      const n = j.next_page_params;
      url = n ? `${EXPLORER}/api/v2/addresses/${me}/nft?type=ERC-721&` + new URLSearchParams(n).toString() : null;
    }
    return out;
  }

  async function loadMine(justAdded) {
    if (!me || !onChain) return;
    el.mine.innerHTML = `<p class="csn-muted">Loading your names…</p>`;
    let names;
    try {
      names = await fetchOwnedNames();
      if (justAdded && !names.some((n) => n.label === justAdded)) names.unshift({ label: justAdded, id: null });
    } catch (e) {
      el.mine.innerHTML = `<p class="csn-muted">Couldn't load your names from the explorer. <a href="${EXPLORER}/address/${me}?tab=token_transfers" target="_blank" rel="noopener">See them on Blockscout</a>.</p>`;
      return;
    }
    if (!names.length) {
      el.mine.innerHTML = `<p class="csn-muted">You don't own any .chaos names yet. Search for one above.</p>`;
      return;
    }
    const rows = await Promise.all(names.map(async (n) => {
      try {
        const node = await nsRead.namehash(n.label);
        const [owner, exp, to] = await Promise.all([nsRead.ownerOf(node), nsRead.expiresAt(node), resRead.resolve(node).catch(() => ZERO)]);
        return Object.assign(n, { owner, exp: exp.toString(), to });
      } catch (e) { return null; }
    }));
    const live = rows.filter((r) => r && r.owner && r.owner.toLowerCase() === me.toLowerCase());
    if (!live.length) {
      el.mine.innerHTML = `<p class="csn-muted">You don't own any .chaos names yet. Search for one above.</p>`;
      return;
    }
    live.sort((a, b) => a.label.localeCompare(b.label));
    el.mine.innerHTML = live.map((r) => {
      const d = daysLeft(r.exp);
      const expTxt = d < 0 ? `<span class="csn-tag csn-tag-bad">Expired ${date(r.exp)} · renew now</span>`
        : d < 30 ? `<span class="csn-tag csn-tag-warn">Expires ${date(r.exp)}</span>` : `Expires ${date(r.exp)}`;
      const pointsMe = r.to && r.to.toLowerCase() === me.toLowerCase();
      const toTxt = !r.to || r.to === ZERO ? `<span class="csn-tag csn-tag-warn">Not pointed at a wallet yet</span>`
        : pointsMe ? "Points to this wallet" : `Points to ${addrLink(r.to)}`;
      const nft = r.id ? `<a href="${EXPLORER}/token/${CFG.namesNft}/instance/${r.id}" target="_blank" rel="noopener">NFT</a>` : "";
      return `
        <div class="csn-name-row" data-label="${esc(r.label)}">
          <div class="csn-name-main">
            <div class="csn-result-name">${esc(r.label)}.chaos</div>
            <div class="csn-name-meta">${toTxt} · ${expTxt}</div>
          </div>
          <div class="csn-name-actions">
            ${pointsMe ? "" : `<button type="button" class="csn-btn csn-btn-sm" data-act="point-me" data-label="${esc(r.label)}">Point to this wallet</button>`}
            <button type="button" class="csn-btn csn-btn-sm csn-btn-ghost" data-act="point-other" data-label="${esc(r.label)}">Point elsewhere</button>
            <button type="button" class="csn-btn csn-btn-sm csn-btn-ghost" data-act="renew" data-label="${esc(r.label)}">Renew</button>
            ${nft}
          </div>
          <form class="csn-point-form" hidden>
            <input class="csn-input" placeholder="0x… address this name should point to" spellcheck="false">
            <button type="submit" class="csn-btn csn-btn-sm">Save</button>
          </form>
        </div>`;
    }).join("");
  }

  // ---------- look up ----------
  async function lookup(raw) {
    const label = clean(raw);
    el.lookup.value = label;
    el.lookupOut.hidden = false;
    const bad = invalid(label);
    if (bad) { el.lookupOut.className = "csn-result csn-bad"; el.lookupOut.textContent = bad; return; }
    el.lookupOut.className = "csn-result";
    el.lookupOut.innerHTML = `<span class="csn-muted">Looking up ${esc(label)}.chaos…</span>`;
    try {
      const node = await nsRead.namehash(label);
      const [owner, exp, to] = await Promise.all([nsRead.ownerOf(node), nsRead.expiresAt(node), resRead.resolve(node).catch(() => ZERO)]);
      if (!owner || owner === ZERO) {
        el.lookupOut.className = "csn-result csn-warn";
        el.lookupOut.innerHTML = `<b>${esc(label)}.chaos</b> isn't registered.`;
      } else if (!to || to === ZERO || daysLeft(exp.toString()) < 0) {
        el.lookupOut.className = "csn-result csn-warn";
        el.lookupOut.innerHTML = `<b>${esc(label)}.chaos</b> is owned by ${addrLink(owner)} but ${daysLeft(exp.toString()) < 0 ? "has expired" : "doesn't point to a wallet yet"}. Don't send anything to it.`;
      } else {
        el.lookupOut.className = "csn-result csn-good";
        el.lookupOut.innerHTML = `<b>${esc(label)}.chaos</b> points to <a class="csn-mono csn-full" href="${EXPLORER}/address/${to}" target="_blank" rel="noopener">${to}</a><br><span class="csn-muted">Expires ${date(exp.toString())}</span>`;
      }
    } catch (e) {
      el.lookupOut.className = "csn-result csn-bad";
      el.lookupOut.textContent = "Couldn't reach ChaosSnail. Try again in a moment.";
    }
  }

  // ---------- events ----------
  el.connect.addEventListener("click", connect);
  el.switchBtn.addEventListener("click", async () => { try { await switchNetwork(); await syncWallet(); } catch (e) { status(errText(e), "error"); } });
  el.refresh.addEventListener("click", () => { refreshBalances().catch(() => {}); loadMine(); });
  el.searchForm.addEventListener("submit", (e) => { e.preventDefault(); search(el.name.value); });
  el.lookupForm.addEventListener("submit", (e) => { e.preventDefault(); lookup(el.lookup.value); });

  let typing;
  el.name.addEventListener("input", () => {
    clearTimeout(typing);
    const v = clean(el.name.value);
    if (!v) { el.result.hidden = true; lastSearch = null; return; }
    typing = setTimeout(() => { if (!invalid(v)) search(v); }, 500);
  });

  document.getElementById("csnApp").addEventListener("click", (e) => {
    const b = e.target.closest("[data-act]");
    if (!b) return;
    const label = b.dataset.label;
    const act = b.dataset.act;
    if (act === "register" || act === "renew") runTx(label, act);
    else if (act === "point-me") pointTo(label, me);
    else if (act === "point-other") {
      const f = b.closest(".csn-name-row").querySelector(".csn-point-form");
      f.hidden = !f.hidden;
      if (!f.hidden) f.querySelector("input").focus();
    }
  });
  el.mine.addEventListener("submit", (e) => {
    const f = e.target.closest(".csn-point-form");
    if (!f) return;
    e.preventDefault();
    pointTo(f.closest(".csn-name-row").dataset.label, f.querySelector("input").value.trim());
  });

  if (window.ethereum && window.ethereum.on) {
    window.ethereum.on("accountsChanged", () => syncWallet().catch(() => {}));
    window.ethereum.on("chainChanged", () => syncWallet().catch(() => {}));
  }

  renderWallet();
  loadPrices();
  syncWallet().catch(() => {});
  const q = new URLSearchParams(location.search).get("chaos");
  if (q) { el.name.value = q; search(q); }
})();
