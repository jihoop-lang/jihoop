// Minimal WASI Preview 1 host for jihoop. Each run has its own in-memory files.
const encoder = new TextEncoder()
const decoder = new TextDecoder()
const exited = Symbol('exit')

function execute(module, args, files, write) {
  const argv = args.map(arg => encoder.encode(arg + '\0'))
  const handles = new Map()
  const inodes = new Map()
  let next = 4, status = 0
  const memory = () => instance.exports.memory.buffer
  const bytes = (at, n) => new Uint8Array(memory(), at, n)
  const set = (at, value) => new DataView(memory()).setUint32(at, value, true)
  const get = at => new DataView(memory()).getUint32(at, true)
  const path = (at, n) => {
    const parts = []
    for (const part of decoder.decode(bytes(at, n)).split('/')) {
      if (part === '..') parts.pop()
      else if (part && part !== '.') parts.push(part)
    }
    return parts.join('/')
  }
  const wasi = {
    proc_exit(code) { status = code; throw exited },
    args_sizes_get(count, size) {
      set(count, argv.length)
      set(size, argv.reduce((n, arg) => n + arg.length, 0))
      return 0
    },
    args_get(table, buf) {
      for (const arg of argv) {
        set(table, buf)
        bytes(buf, arg.length).set(arg)
        table += 4
        buf += arg.length
      }
      return 0
    },
    random_get(at, n) { crypto.getRandomValues(bytes(at, n)); return 0 },
    path_open(dir, lookup, at, n, flags, rights, inherit, fdflags, dest) {
      const name = path(at, n)
      if (flags & 1) files.set(name, new Uint8Array())
      if (!files.has(name)) return 44
      handles.set(next, {name, offset: 0})
      set(dest, next++)
      return 0
    },
    path_filestat_get(dir, flags, at, n, dest) {
      const file = files.get(path(at, n))
      if (!file) return 44
      // The compiler can reach one source via @std and several relative paths.
      // Give each in-memory file a nonzero WASI inode for include deduplication.
      if (!inodes.has(file)) inodes.set(file, inodes.size + 1)
      bytes(dest, 64).fill(0)
      set(dest + 8, inodes.get(file))
      set(dest + 16, 4)
      set(dest + 32, file.length)
      return 0
    },
    path_rename(dir, at, n, destDir, dest, size) {
      const key = path(at, n)
      if (!files.has(key)) return 44
      const data = files.get(key)
      files.delete(key)
      files.set(path(dest, size), data)
      return 0
    },
    path_unlink_file(dir, at, n) { return files.delete(path(at, n)) ? 0 : 44 },
    fd_close(fd) { handles.delete(fd); return 0 },
    fd_read(fd, vec, count, dest) {
      const handle = handles.get(fd)
      if (!handle && fd !== 0) return 8
      let total = 0
      for (let i = 0; handle && i < count; i++, vec += 8) {
        const source = files.get(handle.name)
        const chunk = source.subarray(handle.offset, handle.offset + get(vec + 4))
        bytes(get(vec), chunk.length).set(chunk)
        handle.offset += chunk.length
        total += chunk.length
      }
      set(dest, total)
      return 0
    },
    fd_write(fd, vec, count, dest) {
      let total = 0
      for (let i = 0; i < count; i++, vec += 8) {
        const chunk = bytes(get(vec), get(vec + 4))
        if (fd === 1 || fd === 2) write(chunk)
        else {
          const handle = handles.get(fd)
          if (!handle) return 8
          const prev = files.get(handle.name)
          if (prev.length + chunk.length > 8388608) throw Error("File exceeded 8 MiB.")
          const data = new Uint8Array(prev.length + chunk.length)
          data.set(prev)
          data.set(chunk, prev.length)
          files.set(handle.name, data)
        }
        total += chunk.length
      }
      set(dest, total)
      return 0
    }
  }
  const instance = new WebAssembly.Instance(module, {wasi_snapshot_preview1: wasi})
  try { instance.exports._start() }
  catch (e) { if (e !== exited) throw e }
  return status
}

self.onmessage = async ({data: {name, source}}) => {
  const output = new Uint8Array(65536)
  let used = 0
  function write(chunk) {
    if (used + chunk.length > output.length) throw Error('Output exceeded 64 KiB.')
    output.set(chunk, used)
    used += chunk.length
  }
  try {
    const [binary, lib] = await Promise.all([
      fetch('jihoop.wasm').then(r => r.arrayBuffer()),
      fetch('lib.json').then(r => r.json())
    ])
    const files = new Map(Object.entries(lib).map(([k, v]) => [k, encoder.encode(v)]))
    files.set(name, encoder.encode(source))
    const compiler = await WebAssembly.compile(binary)
    const error = execute(compiler, ['jihoop', 'build', name, '-o', 'program.wasm'], files, write)
    let status = null
    if (!error) {
      const program = await WebAssembly.compile(files.get('program.wasm'))
      status = execute(program, ['program.wasm'], new Map(), write)
    }
    postMessage({output: decoder.decode(output.subarray(0, used)), status, error})
  } catch (e) {
    postMessage({output: e.message, error: true})
  }
}
