// Run a trusted jihoop command module with Node's WASI Preview 1 host.
// Only grant access to a working directory when --dir is explicit.
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const { WASI } = require("node:wasi");

const args = process.argv.slice(2);
const preopens = {};
if (args[0] === "--dir" && args.length > 2) {
  preopens["."] = path.resolve(args[1]);
  args.splice(0, 2);
}
if (!args.length || args[0].startsWith("-")) {
  console.error("usage: node scripts/wasi.cjs [--dir DIRECTORY] MODULE.wasm [ARG ...]");
  process.exit(2);
}

const wasi = new WASI({ version: "preview1", args, preopens, returnOnExit: true });
const mod = new WebAssembly.Module(fs.readFileSync(args[0]));
const app = new WebAssembly.Instance(mod, { wasi_snapshot_preview1: wasi.wasiImport });
process.exitCode = wasi.start(app);
