// Phase 2 go-live helper for the ChaosSnail bridge. Runs on xclnode from /opt/chaos-snail-backend
// (uses its .env: SIDECHAIN_RPC_URL, CHAIN_ID, BRIDGE_CONTRACT, RELAYER_PRIVATE_KEY). Node 12 safe.
//
//   node go-live.js deploy <ownerAddr> <guardianAddr> [maxPerMintXcl=25000] [maxPerDayXcl=25000]
//       Deploys BridgeController from the relayer key. Minter = relayer. Prints the address.
//       Changes nothing on the bridge.
//   node go-live.js check <controllerAddr>
//       Reads the controller and bridge and says whether everything lines up for the handover.
//   node go-live.js handover <controllerAddr> --yes
//       Relayer (current bridge owner) transfers bridge ownership to the controller.
//       Run only after `check` passes and the scanner is paused (release-tools / approve.js --pause).
//
// Private keys never leave .env and are never printed.
require("dotenv").config();
const path = require("path");
const { ethers } = require("ethers");
const art = require(path.join(__dirname, "BridgeController.json"));

const RPC = process.env.SIDECHAIN_RPC_URL;
const CHAIN_ID = parseInt(process.env.CHAIN_ID || "13371337", 10);
const BRIDGE = process.env.BRIDGE_CONTRACT;
const KEY = process.env.RELAYER_PRIVATE_KEY;
if (!RPC || !BRIDGE || !KEY) { console.error("Missing SIDECHAIN_RPC_URL / BRIDGE_CONTRACT / RELAYER_PRIVATE_KEY"); process.exit(1); }

const provider = new ethers.providers.JsonRpcProvider(RPC, CHAIN_ID);
const relayer = new ethers.Wallet(KEY, provider);
const bridgeAbi = ["function owner() view returns (address)", "function transferOwnership(address)", "function token() view returns (address)"];
const bridge = new ethers.Contract(BRIDGE, bridgeAbi, relayer);
const xcl = (n) => ethers.utils.parseUnits(String(n), 18);
const fmt = (w) => ethers.utils.formatUnits(w, 18);
const isAddr = (a) => { try { return ethers.utils.getAddress(a); } catch (e) { return null; } };

async function deploy(owner, guardian, perMint, perDay) {
  owner = isAddr(owner); guardian = isAddr(guardian);
  if (!owner || !guardian) throw new Error("owner and guardian must be valid addresses");
  const me = await relayer.getAddress();
  if (owner.toLowerCase() === me.toLowerCase()) throw new Error("owner must NOT be the relayer key (the point is to take that power off the server)");
  const f = new ethers.ContractFactory(art.abi, art.bytecode, relayer);
  const c = await f.deploy(BRIDGE, owner, me, guardian, xcl(perMint), xcl(perDay));
  console.log("deploy tx", c.deployTransaction.hash);
  await c.deployed();
  console.log("CONTROLLER", c.address);
  console.log("owner", owner, "| minter (relayer)", me, "| guardian", guardian, "| perMint", perMint, "| perDay", perDay);
}

async function check(addr) {
  const c = new ethers.Contract(isAddr(addr), art.abi, provider);
  const me = await relayer.getAddress();
  const r = {
    controllerBridge: await c.bridge(), owner: await c.owner(), minter: await c.minter(), guardian: await c.guardian(),
    paused: await c.paused(), maxPerMint: fmt(await c.maxPerMint()), maxPerDay: fmt(await c.maxPerDay()),
    remainingToday: fmt(await c.remainingToday()), bridgeOwnerNow: await bridge.owner(),
  };
  console.log(JSON.stringify(r, null, 2));
  const problems = [];
  if (r.controllerBridge.toLowerCase() !== BRIDGE.toLowerCase()) problems.push("controller points at a different bridge");
  if (r.minter.toLowerCase() !== me.toLowerCase()) problems.push("minter is not this relayer");
  if (r.owner.toLowerCase() === me.toLowerCase()) problems.push("owner is the relayer key");
  if (r.paused) problems.push("controller is paused");
  const handedOver = r.bridgeOwnerNow.toLowerCase() === c.address.toLowerCase();
  console.log(problems.length ? "PROBLEMS: " + problems.join("; ") : "OK" + (handedOver ? " (bridge already owned by controller)" : " (ready for handover)"));
  return problems.length === 0;
}

async function handover(addr, yes) {
  addr = isAddr(addr);
  if (!yes) throw new Error("add --yes to confirm the ownership transfer");
  if (!(await check(addr))) throw new Error("check failed; not handing over");
  const me = await relayer.getAddress();
  const cur = await bridge.owner();
  if (cur.toLowerCase() !== me.toLowerCase()) throw new Error("relayer is not the bridge owner (owner is " + cur + ")");
  const tx = await bridge.transferOwnership(addr);
  console.log("transferOwnership tx", tx.hash);
  await tx.wait(1);
  console.log("bridge owner now", await bridge.owner());
}

(async () => {
  const [cmd, a, b, c, d] = process.argv.slice(2);
  if (cmd === "deploy") await deploy(a, b, c || 25000, d || 25000);
  else if (cmd === "check") await check(a);
  else if (cmd === "handover") await handover(a, process.argv.indexOf("--yes") !== -1);
  else console.log("usage: deploy <owner> <guardian> [perMint] [perDay] | check <controller> | handover <controller> --yes");
})().catch((e) => { console.error("ERROR", e.message || e); process.exit(1); });
