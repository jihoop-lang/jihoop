// The WASI runner exits on a trap. Keep this instance alive to inspect
// memory on both sides of the stack, including across memory.grow.
import { strict as assert } from 'node:assert'
import { readFileSync } from 'node:fs'
import { WASI } from 'node:wasi'

const path = process.argv[2]
const wasi = new WASI({ version: 'preview1', args: [path, 'overflow'], returnOnExit: true })
const mod = new WebAssembly.Module(readFileSync(path))
const app = new WebAssembly.Instance(mod, { wasi_snapshot_preview1: wasi.wasiImport })
const { memory } = app.exports
const base = 4096
const top = base + 8 * 1024 * 1024
const before = new Uint8Array(memory.buffer)
before.fill(0x5a, 256, base)
const low = before.slice(256, base)
const high = before.slice(top)
assert.throws(() => wasi.start(app), { name: 'RuntimeError', message: /memory access out of bounds/ })
const after = new Uint8Array(memory.buffer)
assert.deepEqual(after.subarray(256, base), low)
assert.deepEqual(after.subarray(top, top + high.length), high)
