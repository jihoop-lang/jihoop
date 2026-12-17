// Exercise the playground's in-memory WASI filesystem using the built assets.
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'

const read = name => readFileSync('out/jihoop-site/dist/' + name)
globalThis.self = globalThis
globalThis.fetch = async name => new Response(read(name))
await import('../out/jihoop-site/dist/worker.js')

const examples = JSON.parse(read('examples.json'))
// The category modules also reach sets.jhp via ../foundations/.
examples['mixed.jhp'] = 'include "@std/math/foundations/sets.jhp"\n' + examples['examples/yoneda.jhp']
for (const [name, source] of Object.entries(examples)) {
  let result
  globalThis.postMessage = message => { result = message }
  await self.onmessage({ data: { name, source } })
  assert.equal(result.error, 0, name + '\n' + result.output)
  assert.equal(result.status, name === 'examples/choice.jhp' ? 40 : 0, name)
  if (name === 'mixed.jhp') assert.match(result.output, /^identity    on   off\n/)
  if (name === 'examples/derived.jhp') assert.match(result.output, /2 +e +0 +0 +1\n$/)
  if (name === 'examples/shift.jhp') assert.match(result.output, /\(1,0\) +0 +1\n\(0,1\) +0 +0\n/)
  if (name === 'examples/scheme.jhp') assert.match(result.output, /\(1,1\)   \{L, R\}  \(1,1\)\n$/)
}
console.log('Playground examples and mixed library paths passed')
