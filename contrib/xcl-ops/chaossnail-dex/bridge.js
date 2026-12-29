// ChaosSwap unwrap tab: wXCL -> XCL via the bridge contract's burnToXCL.
// New XCL -> wXCL deposits are paused; this page no longer requests or shows deposit addresses.
(function () {
  const E = window.ethers, C = window.CHAOSSWAP_CONFIG, S = () => window.ChaosSwap;
  const $ = (id) => document.getElementById(id);
  const BRIDGE = '0xf343b089b78b6838d693d4baacacf4c7f288da34';
  const WXCL = '0xe0bc89dd2236a8705cdb4d625961c498b0802af0';
  const BRIDGE_ABI = ['function burnToXCL(uint256 amount, string xclAddress) external'];
  const ERC20 = ['function balanceOf(address) view returns (uint256)'];
  let wxclBal = null, busy = false;

  const isXcl = (a) => /^xcl1[02-9ac-hj-np-z]{20,90}$/.test(a);

  async function render() {
    if ($('view-bridge').hidden) return;
    const sw = S(); if (!sw) return;
    const st = sw.state;
    const btn = $('bBurnBtn');
    if (!st.account) {
      $('bBal').textContent = '';
      if (!busy) { btn.textContent = 'Connect wallet'; btn.disabled = false; }
      return;
    }
    try { wxclBal = await new E.Contract(WXCL, ERC20, sw.rp).balanceOf(st.account); $('bBal').textContent = 'Balance: ' + Number(E.utils.formatEther(wxclBal)).toLocaleString(undefined, { maximumFractionDigits: 6 }) + ' wXCL'; } catch (e) { /* ignore */ }
    if (busy) return;
    if (!st.chainOk) { btn.textContent = 'Switch to ChaosSnail'; btn.disabled = false; return; }
    const amt = parse(), to = $('bTo').value.trim();
    if (!amt) { btn.textContent = 'Enter an amount'; btn.disabled = true; }
    else if (wxclBal && amt.gt(wxclBal)) { btn.textContent = 'Not enough wXCL'; btn.disabled = true; }
    else if (!isXcl(to)) { btn.textContent = 'Enter your XCL address'; btn.disabled = true; }
    else { btn.textContent = 'Withdraw to XCL'; btn.disabled = false; }
  }
  function parse() { try { const v = E.utils.parseEther(($('bAmt').value || '').replace(/,/g, '')); return v.gt(0) ? v : null; } catch (e) { return null; } }

  $('bMax').onclick = () => { if (wxclBal) { $('bAmt').value = E.utils.formatEther(wxclBal); render(); } };
  ['bAmt', 'bTo'].forEach((id) => $(id).addEventListener('input', render));
  $('bBurnBtn').onclick = async () => {
    const sw = S(), st = sw.state;
    if (!st.account) return sw.connect();
    if (!st.chainOk) return sw.switchChain();
    const amt = parse(), to = $('bTo').value.trim();
    if (!amt || !isXcl(to)) return;
    busy = true; $('bBurnBtn').disabled = true; $('bBurnBtn').textContent = 'Withdrawing…';
    try {
      const bridge = new E.Contract(BRIDGE, BRIDGE_ABI, st.signer);
      await bridge.callStatic.burnToXCL(amt, to);
      sw.toast('Withdraw: confirm in your wallet…', '', 0);
      const tx = await bridge.burnToXCL(amt, to);
      sw.toast('Withdraw submitted… ' + sw.txLink(tx.hash), '', 0);
      const r = await tx.wait();
      if (r.status !== 1) throw new Error('Transaction failed');
      sw.toast(`Burned ${E.utils.formatEther(amt)} wXCL. XCL will be sent to ${to.slice(0, 10)}… once the relayer processes it. ` + sw.txLink(tx.hash), 'ok', 12000);
      $('bAmt').value = '';
    } catch (e) { sw.toast(sw.errMsg(e), 'err', 9000); }
    finally { busy = false; render(); }
  };

  setInterval(render, 4000);
  window.addEventListener('hashchange', () => setTimeout(render, 50));
  document.querySelectorAll('.tab[data-view="bridge"]').forEach((t) => t.addEventListener('click', () => setTimeout(render, 50)));
  setTimeout(render, 1200);
})();
