#!/usr/bin/env node
// Release-side tools for the burn scanner. Payouts run automatically; these are for checking and emergencies.
//   node release-tools.js                 status: pause, queue, last 24h released, unbacked mints
//   node release-tools.js --pause         stop all XCL releases now
//   node release-tools.js --unpause       resume (re-pauses by itself if an unbacked mint is still on record)
//   node release-tools.js --accept-mints  after investigating, accept the recorded unbacked mints as legacy
const fs = require("fs");
const path = require("path");
require("dotenv").config({ path: path.join(__dirname, ".env") });
const STATE = (process.env.BURN_STATE_PATH || "").trim() || path.join(__dirname, "burn_state.json");
const PAUSE = path.join(__dirname, "RELEASES_PAUSED");
const LEGACY = path.join(__dirname, "legacy-mints.json");
const read = (f, d) => { try { return JSON.parse(fs.readFileSync(f, "utf8")); } catch (e) { return d; } };
const arg = process.argv[2];

if (arg === "--pause") { fs.writeFileSync(PAUSE, new Date().toISOString() + " paused by hand\n"); console.log("Releases paused."); process.exit(0); }
if (arg === "--unpause") { if (fs.existsSync(PAUSE)) fs.unlinkSync(PAUSE); console.log("Releases resumed."); process.exit(0); }

const st = read(STATE, {});
if (arg === "--accept-mints") {
  const bad = (st.mints && st.mints.bad) || [];
  if (!bad.length) { console.log("No unbacked mints on record."); process.exit(0); }
  const leg = read(LEGACY, { mints: [] });
  for (const b of bad) leg.mints.push({ tx: b.tx, xcl: b.xcl, why: b.why, acceptedAt: new Date().toISOString() });
  fs.writeFileSync(LEGACY, JSON.stringify(leg, null, 2));
  // Rescan from the start so the accepted mints are counted as legacy, then stop the scanner from re-flagging them.
  st.mints = undefined;
  fs.writeFileSync(STATE + ".tmp", JSON.stringify(st, null, 2)); fs.renameSync(STATE + ".tmp", STATE);
  console.log("Accepted " + bad.length + " mint(s) as legacy. Restart the scanner: pm2 restart chaossnail-burn-scanner");
  process.exit(0);
}

if (fs.existsSync(PAUSE)) console.log("PAUSED: " + fs.readFileSync(PAUSE, "utf8").trim());
const p = st.processed || {};
const q = Object.keys(p).filter((k) => p[k].status === "queued" || p[k].status === "sending");
console.log("Waiting burns: " + q.length);
for (const k of q) console.log("  " + p[k].xclAmount + " XCL -> " + p[k].xclAddress + "  (" + p[k].status + (p[k].holdReason ? ", " + p[k].holdReason : "") + ")");
const cutoff = Date.now() - 864e5;
const used = (st.releaseLog || []).filter((r) => r.t >= cutoff).reduce((a, r) => a + Number(r.sats), 0) / 1e8;
console.log("Released in the last 24h: " + used + " XCL");
const bad = (st.mints && st.mints.bad) || [];
console.log("Mints checked: " + ((st.mints && st.mints.count) || 0) + ", unbacked: " + bad.length);
for (const b of bad) console.log("  " + b.tx + "  " + b.xcl + " XCL  " + b.why);
