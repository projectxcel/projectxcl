// Tests for amountToSats (outputs under 100 sats used to crash the scanner).
// Loads the function straight from scanner.js so the test runs without the bridge's .env.
const src = require("fs").readFileSync(__dirname + "/scanner.js", "utf8");
const body = src.slice(src.indexOf("function amountToSats("), src.indexOf("function extractAddressesFromVout"));
const amountToSats = new Function(body + "; return amountToSats;")();
const cases = [
  [0.00000001, 1n], [0.00000099, 99n], [9.9e-7, 99n], [0.000001, 100n], [0.0000015, 150n],
  [5, 500000000n], [28.267414, 2826741400n], [8488.14, 848814000000n], [210240000, 21024000000000000n],
  ["0.00000050", 50n], ["1e-8", 1n], [0, 0n],
  ["abc", -1n], [-0.5, -1n], [NaN, -1n], [Infinity, -1n], [null, -1n], [undefined, -1n],
];
let ok = 0;
for (const [v, want] of cases) {
  let got;
  try { got = amountToSats(v); } catch (e) { got = "THREW " + e.message; }
  const pass = got === want;
  if (pass) ok++; else console.log("FAIL", String(v), "->", String(got), "want", String(want));
}
console.log(ok + "/" + cases.length + " passed");
process.exit(ok === cases.length ? 0 : 1);
