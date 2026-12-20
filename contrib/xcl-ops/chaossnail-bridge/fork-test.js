// Fork test for BridgeController against a local copy of live ChaosSnail (anvil --fork-url).
// Usage: node fork-test.js http://127.0.0.1:8600
// Changes nothing on the real chain: everything happens inside the anvil fork.
const { ethers } = require("ethers");
const art = require("./BridgeController.json");

const RPC = process.argv[2] || "http://127.0.0.1:8600";
const BRIDGE = "0xF343b089B78B6838d693d4baAcACf4C7F288da34";
const WXCL = "0xe0Bc89DD2236a8705CDb4D625961c498b0802AF0";
const E = (n) => ethers.utils.parseEther(String(n));
let passed = 0, failed = 0;
function ok(cond, msg) { if (cond) { passed++; console.log("PASS", msg); } else { failed++; console.log("FAIL", msg); } }
async function reverts(p, msg) {
  try { const tx = await p; await tx.wait(); ok(false, msg + " (should revert)"); }
  catch (e) { ok(true, msg); }
}

(async () => {
  const provider = new ethers.providers.JsonRpcProvider(RPC);
  const bridgeRead = new ethers.Contract(BRIDGE, ["function owner() view returns (address)",
    "function burnToXCL(uint256 amount,string xclAddress)",
    "function mintFromXCL(bytes32,address,uint256)",
    "function transferOwnership(address)",
    "event Burned(uint256 indexed burnId, address indexed from, string xclAddress, uint256 amount)"], provider);
  const token = new ethers.Contract(WXCL, ["function totalSupply() view returns (uint256)", "function balanceOf(address) view returns (uint256)", "function owner() view returns (address)"], provider);

  const relayerAddr = await bridgeRead.owner();
  try {
    await provider.send("anvil_impersonateAccount", [relayerAddr]);
    await provider.send("anvil_setBalance", [relayerAddr, "0x56BC75E2D63100000"]);
  } catch (e) { // ganache
    await provider.send("evm_addAccount", [relayerAddr, ""]);
    await provider.send("personal_unlockAccount", [relayerAddr, "", 0]);
    await provider.send("evm_setAccountBalance", [relayerAddr, "0x56BC75E2D63100000"]);
  }
  const relayer = provider.getSigner(relayerAddr);
  const accts = await provider.listAccounts();
  const owner = provider.getSigner(accts[1]), guardian = provider.getSigner(accts[2]);
  const stranger = provider.getSigner(accts[3]), user = provider.getSigner(accts[4]);
  const supply0 = await token.totalSupply();
  const tokenOwner0 = await token.owner();
  console.log("bridge owner (relayer)", relayerAddr, "supply", ethers.utils.formatEther(supply0));

  // Deploy with 25,000 wXCL per mint and per day
  const F = new ethers.ContractFactory(art.abi, art.bytecode, provider.getSigner(accts[0]));
  const ctl = await F.deploy(BRIDGE, accts[1], relayerAddr, accts[2], E(25000), E(25000));
  await ctl.deployed();
  ok((await ctl.owner()) === accts[1] && (await ctl.minter()) === relayerAddr, "deployed with owner, minter, guardian");

  // Hand the bridge to the controller
  await (await bridgeRead.connect(relayer).transferOwnership(ctl.address)).wait();
  ok((await bridgeRead.owner()) === ctl.address, "bridge owner is now the controller");
  ok((await token.owner()) === tokenOwner0, "wXCL token owner unchanged (still the bridge)");

  const tx = (n) => ethers.utils.hexZeroPad(ethers.utils.hexlify(n), 32);
  const u = await user.getAddress();

  await reverts(bridgeRead.connect(relayer).mintFromXCL(tx(1), u, E(1), { gasLimit: 300000 }), "relayer key can no longer mint on the bridge directly");
  await reverts(ctl.connect(stranger).mintFromXCL(tx(2), u, E(1), { gasLimit: 300000 }), "stranger cannot mint through the controller");
  await reverts(ctl.connect(owner).mintFromXCL(tx(2), u, E(1), { gasLimit: 300000 }), "even the owner cannot mint (minter only)");

  await (await ctl.connect(relayer).mintFromXCL(tx(3), u, E(100), { gasLimit: 300000 })).wait();
  ok((await token.balanceOf(u)).eq(E(100)), "minter mints 100 wXCL through the controller");
  ok((await token.totalSupply()).eq(supply0.add(E(100))), "supply up by exactly 100");

  await reverts(ctl.connect(relayer).mintFromXCL(tx(3), u, E(1), { gasLimit: 300000 }), "same XCL txid cannot mint twice (bridge rule still applies)");
  await reverts(ctl.connect(relayer).mintFromXCL(tx(4), u, E(25001), { gasLimit: 300000 }), "over 25,000 per mint is refused");
  await reverts(ctl.connect(relayer).mintFromXCL(tx(5), u, E(1000000000), { gasLimit: 300000 }), "a stolen-key style 1,000,000,000 mint is refused");

  await (await ctl.connect(relayer).mintFromXCL(tx(6), u, E(24900), { gasLimit: 300000 })).wait();
  ok((await ctl.remainingToday()).eq(0), "daily room used up at 25,000");
  await reverts(ctl.connect(relayer).mintFromXCL(tx(7), u, E(1), { gasLimit: 300000 }), "over the daily limit is refused");
  await provider.send("evm_increaseTime", [86400]); await provider.send("evm_mine", []);
  await (await ctl.connect(relayer).mintFromXCL(tx(7), u, E(1), { gasLimit: 300000 })).wait();
  ok(true, "next day the limit resets");

  await (await ctl.connect(guardian).pause()).wait();
  await reverts(ctl.connect(relayer).mintFromXCL(tx(8), u, E(1), { gasLimit: 300000 }), "paused: minting stops");
  await reverts(ctl.connect(guardian).unpause({ gasLimit: 100000 }), "guardian cannot unpause");
  await reverts(ctl.connect(relayer).unpause({ gasLimit: 100000 }), "minter cannot unpause");
  await (await ctl.connect(owner).unpause()).wait();
  await (await ctl.connect(relayer).mintFromXCL(tx(8), u, E(1), { gasLimit: 300000 })).wait();
  ok(true, "owner unpauses and minting works again");

  await reverts(ctl.connect(relayer).setLimits(E(1e9), E(1e9), { gasLimit: 100000 }), "minter cannot raise limits");
  await reverts(ctl.connect(relayer).setRoles(u, u, { gasLimit: 100000 }), "minter cannot change roles");
  await reverts(ctl.connect(relayer).handOverBridge(u, { gasLimit: 100000 }), "minter cannot take the bridge");
  await reverts(ctl.connect(stranger).transferOwnership(u, { gasLimit: 100000 }), "stranger cannot take the controller");

  // Burns still work exactly as before
  const supplyBefore = await token.totalSupply();
  const r = await (await bridgeRead.connect(user).burnToXCL(E(50), "xcl1qtestaddressxxxxxxxxxxxxxxxxxxxxxxxxxxx", { gasLimit: 300000 })).wait();
  const burned = r.logs.map((l) => { try { return bridgeRead.interface.parseLog(l); } catch (e) { return null; } }).filter((x) => x && x.name === "Burned");
  ok(burned.length === 1 && burned[0].args.amount.eq(E(50)), "user burnToXCL still emits Burned on the same bridge");
  ok((await token.totalSupply()).eq(supplyBefore.sub(E(50))), "burn lowers supply by 50");

  // Escape hatch: the offline owner can hand the bridge on
  await (await ctl.connect(owner).handOverBridge(relayerAddr)).wait();
  ok((await bridgeRead.owner()) === relayerAddr, "owner can hand the bridge to a new owner (upgrade path)");

  console.log(`\n${passed} passed, ${failed} failed`);
  process.exit(failed ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(2); });
