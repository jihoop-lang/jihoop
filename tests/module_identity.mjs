// Some WASI hosts have no meaningful inode numbers. This client reaches
// the same constructors via "./left.jhp", bare paths and "../" paths.
import { readFileSync } from 'node:fs'
import { WASI } from 'node:wasi'

const wasi = new WASI({
  version: 'preview1',
  args: ['jihoop', 'check', '--offline', 'tests/modules.jhp'],
  preopens: {'.': process.cwd()},
  returnOnExit: true
})
const imports = wasi.wasiImport
const stat = imports.path_filestat_get
imports.path_filestat_get = (dir, flags, path, size, dest) => {
  const status = stat(dir, flags, path, size, dest)
  if (!status) new DataView(app.exports.memory.buffer).setBigUint64(dest + 8, 0n, true)
  return status
}
const mod = new WebAssembly.Module(readFileSync(process.argv[2]))
const app = new WebAssembly.Instance(mod, {wasi_snapshot_preview1: imports})
process.exitCode = wasi.start(app)
