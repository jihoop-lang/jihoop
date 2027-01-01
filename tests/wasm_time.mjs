// Exercise exact Preview 1 layouts and clock failures with a virtual clock.
// The real Node WASI bindings are exercised separately by cross/wasm_time.
import { strict as assert } from 'node:assert'
import { readFileSync } from 'node:fs'

const mod = new WebAssembly.Module(readFileSync(process.argv[2]))
let now = 1000n
let failed = false
const waits = []
const view = () => new DataView(app.exports.memory.buffer)
const exit = Symbol('exit')
const app = new WebAssembly.Instance(mod, { wasi_snapshot_preview1: {
  proc_exit(code) {
    assert.equal(code, 42)
    throw exit
  },
  clock_time_get(id, precision, at) {
    assert.equal(precision, 1n)
    if (id === 0) {
      view().setBigUint64(at, 1n << 63n, true)
      return 0
    }
    assert.equal(id, 1)
    if (!failed) { failed = true; return 29 } // IO
    view().setBigUint64(at, now * 1000000n, true)
    return 0
  },
  poll_oneoff(sub, event, count, received) {
    const data = view()
    assert.equal(count, 1)
    assert.equal(data.getUint8(sub + 8), 0) // CLOCK
    assert.equal(data.getUint32(sub + 16, true), 1) // MONOTONIC
    assert.equal(data.getBigUint64(sub + 32, true), 1n)
    assert.equal(data.getUint16(sub + 40, true), 0) // relative
    waits.push(data.getBigUint64(sub + 24, true))
    assert.ok(waits.length <= 6)
    if (waits.length === 1) { now += 2n; return 27 } // INTR on the call
    data.setBigUint64(event, data.getBigUint64(sub, true), true)
    data.setUint32(received, waits.length === 4 ? 0 : 1, true)
    data.setUint16(event + 8, waits.length === 2 ? 27 : waits.length === 5 ? 29 : 0, true)
    data.setUint8(event + 10, waits.length === 6 ? 1 : 0)
    now += waits.length === 2 ? 3n : 5n
    return 0
  }
} })
assert.throws(() => app.exports._start(), error => error === exit)
assert.deepEqual(waits, [10n, 8n, 5n, 1n, 1n, 1n].map(ms => ms * 1000000n))
