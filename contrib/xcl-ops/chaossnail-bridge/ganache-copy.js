// Runs fork-test.js against a local ganache chain holding byte-for-byte copies of the live
// ChaosSnail bridge and wXCL contracts and their stored settings (owner, token link, supply).
// Usage: node ganache-copy.js snap/   (snap/ holds bridge.hex and token.hex fetched from the live chain)
const path = require("path"), fs = require("fs");
const ganache = require("ganache");
const snap = process.argv[2] || "snap";
const B = "0xF343b089B78B6838d693d4baAcACf4C7F288da34", T = "0xe0Bc89DD2236a8705CDb4D625961c498b0802AF0";
const RELAYER = "0x6bf16615dc1c178dade0bae3a84d6629b3d2fc05";
const pad = (h) => "0x" + h.replace(/^0x/, "").padStart(64, "0");
(async () => {
  const server = ganache.server({ logging: { quiet: true }, chain: { chainId: 13371337 }, wallet: { totalAccounts: 6 } });
  await server.listen(8600);
  const p = server.provider;
  await p.request({ method: "evm_setAccountCode", params: [B, fs.readFileSync(path.join(snap, "bridge.hex"), "utf8").trim()] });
  await p.request({ method: "evm_setAccountCode", params: [T, fs.readFileSync(path.join(snap, "token.hex"), "utf8").trim()] });
  const set = (a, k, v) => p.request({ method: "evm_setAccountStorageAt", params: [a, pad(k), v] });
  await set(B, "0x0", pad(RELAYER.slice(2)));                       // bridge owner = relayer key
  await set(B, "0x1", pad(T.slice(2)));                             // bridge -> wXCL
  await set(B, "0x3", pad("25"));                                   // burnNonce
  await set(T, "0x2", "0x0000000000000000000000000000000000000000000037deef4f8c5793b0a000"); // totalSupply
  await set(T, "0x3", "0x577261707065642058434c000000000000000000000000000000000000000016"); // name
  await set(T, "0x4", "0x7758434c00000000000000000000000000000000000000000000000000000008"); // symbol
  await set(T, "0x5", pad(B.slice(2)));                             // wXCL owner = bridge
  const { spawn } = require("child_process");
  const child = spawn(process.execPath, [path.join(__dirname, "fork-test.js"), "http://127.0.0.1:8600"], { stdio: "inherit", cwd: __dirname });
  const code = await new Promise((res) => child.on("exit", res));
  await server.close();
  process.exit(code);
})();
