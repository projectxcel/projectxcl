#!/usr/bin/env node
// Bridge tools. Deposits mint automatically (see README.md); approval is optional, never required.
//   node approve.js              list held deposits and whether the bridge is paused
//   node approve.js TXID:VOUT    optional: let one waiting deposit skip the rules
//   node approve.js --unpause    resume now (reorg pauses also lift by themselves after 24h)
//   node approve.js --pause      stop all minting now
const fs = require("fs");
const path = require("path");
const STATE = path.join(__dirname, "state.json");
const APPROVALS = path.join(__dirname, "approvals.json");
const PAUSE = path.join(__dirname, "PAUSED");
const read = (f, d) => { try { return JSON.parse(fs.readFileSync(f, "utf8")); } catch (e) { return d; } };
const arg = process.argv[2];

if (arg === "--unpause") { if (fs.existsSync(PAUSE)) fs.unlinkSync(PAUSE); console.log("Bridge resumed."); process.exit(0); }
if (arg === "--pause") { fs.writeFileSync(PAUSE, new Date().toISOString() + " paused by hand\n"); console.log("Bridge paused. No minting until --unpause."); process.exit(0); }

const state = read(STATE, {});
const pending = state.pending || {};
if (!arg) {
  if (fs.existsSync(PAUSE)) console.log("PAUSED: " + fs.readFileSync(PAUSE, "utf8").trim() + "\n");
  const keys = Object.keys(pending);
  if (!keys.length) { console.log("No deposits waiting."); process.exit(0); }
  for (const k of keys) {
    const d = pending[k];
    console.log(`${k}\n  ${(Number(d.sats) / 1e8).toLocaleString()} XCL -> ${d.evmTo}\n  height ${d.height}, ${d.confs} confirmations, reason: ${d.reason}${d.need ? " (needs " + d.need + ")" : ""}\n`);
  }
  process.exit(0);
}
if (!/^[0-9a-f]{64}:\d+$/.test(arg)) { console.error("Usage: node approve.js [TXID:VOUT | --pause | --unpause]"); process.exit(1); }
if (!pending[arg]) { console.error("That deposit is not held. Run `node approve.js` to list held deposits."); process.exit(1); }
const a = read(APPROVALS, { approved: [] });
if (a.approved.indexOf(arg) === -1) a.approved.push(arg);
fs.writeFileSync(APPROVALS, JSON.stringify(a, null, 2));
const d = pending[arg];
console.log(`Approved ${(Number(d.sats) / 1e8).toLocaleString()} XCL -> ${d.evmTo}. It mints on the next scan (a few seconds).`);
