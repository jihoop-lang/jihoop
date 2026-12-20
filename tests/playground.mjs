// Exercise the playground's in-memory WASI filesystem using the built assets.
import assert from 'node:assert/strict'
import { readFileSync, readdirSync } from 'node:fs'

const read = name => readFileSync('out/jihoop-site/dist/' + name)
globalThis.self = globalThis
globalThis.fetch = async name => new Response(read(name))
await import('../out/jihoop-site/dist/worker.js')

async function compile(data) {
  let result
  globalThis.postMessage = message => { result = message }
  await self.onmessage({data})
  return result
}

const examples = JSON.parse(read('examples.json'))
const script = 'examples/script/pipeline.jhps'
const averages = 'examples/script/averages.jhps'
const sales = 'examples/script/sales.jhps'
const logs = 'examples/script/logs.jhps'
const count = 'examples/script/count.jhps'
const top = 'examples/script/top.jhps'
const jsonl = 'examples/script/jsonl.jhps'
assert.equal(examples[script], readFileSync(script, 'utf8'))
assert.equal(examples[averages], readFileSync(averages, 'utf8'))
assert.equal(examples[sales], readFileSync(sales, 'utf8'))
assert.equal(examples[logs], readFileSync(logs, 'utf8'))
for (const path of [count, top, jsonl]) assert.equal(examples[path], readFileSync(path, 'utf8'))
// The category modules also reach sets.jhp via ../foundations/.
examples['mixed.jhp'] = 'import "@libmath/foundations/sets.jhp" *\n' + examples['examples/yoneda.jhp']
for (const [name, source] of Object.entries(examples)) {
  const result = await compile({name, source})
  assert.equal(result.error, 0, name + '\n' + result.output)
  assert.equal(result.status, name === 'examples/choice.jhp' ? 40 : 0, name)
  if (name === 'mixed.jhp') assert.match(result.output, /^identity    on   off\n/)
  if (name === script) assert.equal(result.output, '20\n')
  if (name === averages) assert.deepEqual(JSON.parse(result.output), {서울: 19.75, 부산: 21.75, 제주: null})
  if (name === sales) assert.equal(result.output, '노트, A5  10,500원\n연필  2,400원\n합계  12,900원\n')
  if (name === logs) assert.equal(result.output, '/검색  2건  평균 36.0ms\n/  2건  평균 50.0ms\n오류  503 /\n')
  if (name === 'examples/derived.jhp') assert.match(result.output, /2 +e +0 +0 +1\n$/)
  if (name === 'examples/shift.jhp') assert.match(result.output, /\(1,0\) +0 +1\n\(0,1\) +0 +0\n/)
  if (name === 'examples/scheme.jhp') assert.match(result.output, /\(1,1\)   \{L, R\}  \(1,1\)\n$/)
  if (name === 'examples/cardinal.jhp') assert.match(result.output, /diagonal  0100\nmissing   1011\n$/)
}
console.log('Playground examples and mixed library paths passed')

// Arguments belong to the program. They must never be compiler options.
for (const [name, argv, stdin, expected] of [
  [sales, ['--json', '-n1', '-'], 'product,quantity,price\r\n봄,4,5\r\n가을,2,3\r\n',
    '{"products":{"봄":20},"total":26}\n'],
  [count, ['-o', '지 후', '-o'], '', '-o 2\n지 후 1\n'],
  [top, ['2'], '봄 봄 BLUE\nBlue 봄 여름', '봄 3\nblue 2\n'],
  [top, [], 'Straße STRASSE straße\nΟΣ ος', 'strasse 3\nοσ 2\n'],
  [jsonl, [], '{"quantity": 2}\n{"quantity": 40}', '{"total":42,"skipped":0}\n']
]) {
  const result = await compile({name, source: examples[name], argv, stdin})
  assert.deepEqual(result, {output: expected, status: 0, error: 0}, name)
}
const readTwo = {name: 'stdin.jhps', source: 'println(input(), len(read_stdin()))'}
assert.equal((await compile({...readTwo, stdin: '가\r\n' + '🎈'.repeat(4096)})).output, '가 16384\n')
assert.equal((await compile(readTwo)).output, 'null 0\n')
assert.match((await compile({...readTwo, argv: ['a\0b']})).output, /NUL/)
const streamed = await compile({name: 'output.jhps', source: `import "@std/csv.jhps" as csv
write_text("out.csv", csv.csv_lines(([i, "지후"] for i in range(1000))))
fn broken() { yield "partial"; throw "failed" }
try { write_text("out.csv", broken()) } catch e { println(e.message) }
let first, ..._, last = csv.csv_rows(lines("out.csv"))
println(first, last)`})
assert.deepEqual(streamed, {output: 'failed\n["0", "지후"] ["999", "지후"]\n', status: 0, error: 0})
console.log('Playground arguments, UTF-8 input and isolated runs passed')

// Feed the actual page contents to the same worker as a reader. An example
// should keep its mode, project and exact source in both translations.
const entities = {'&amp;': '&', '&quot;': '"', '&#39;': "'", '&lt;': '<', '&gt;': '>'}
const decode = html => html.replace(/&(?:amp|quot|#39|lt|gt);/g, key => entities[key])
function scriptLessons(dir) {
  const html = read(dir + 'script/index.html').toString()
  return Array.from(html.matchAll(/<code class="language-jhps">([^<]*)<\/code>/g), m => decode(m[1]))
}
const scripts = scriptLessons('docs/')
const answers = JSON.parse(readFileSync('tests/script_examples.json', 'utf8'))
assert.deepEqual(scriptLessons('docs/ko/'), scripts)
assert.deepEqual(scripts, Array.from(readFileSync('docs/script.md', 'utf8')
  .matchAll(/^```jhps\n([\s\S]*?)^```$/gm), m => m[1]))
assert.equal(scripts.length, answers.length)
for (const [i, source] of scripts.entries()) {
  const result = await compile({source, mode: 'run', project: 'script'})
  assert.deepEqual(result, {output: answers[i], status: 0, error: 0}, 'Script #' + (i + 1))
}
console.log(scripts.length, 'Jihoop Script lessons passed in both manuals')

function lessons(dir, file) {
  const url = dir + (file === 'README.md' ? '' : file.slice(0, -3) + '/') + 'index.html'
  const markup = read(url).toString()
  const blocks = /<div class="folio-block" data-lang="jihoop"(?: data-project="(\w+)")? data-mode="(run|check)"><pre><code class="language-jihoop">([^<]*)<\/code><\/pre><\/div>/g
  return Array.from(markup.matchAll(blocks), ([,project,mode,html]) => ({
    project, mode, source: decode(html)
  }))
}

const outputs = {
  'start.md': ['green', 'red -> green -> amber -> red'],
  'language.md': ['42', '45', '42', '42', '42', '42', '42', '42'],
  'cardinal.md': ['10'],
  'api.md': ['yes'],
  'modules.md': ['42', '1 + 1 = 0\n1 + 1 + 1 = 1'],
  'packages.md': ['42', '42']
}
let runs = 0, checks = 0
for (const file of readdirSync('docs').filter(name => name.endsWith('.md'))) {
  const markdown = readFileSync('docs/' + file, 'utf8')
  const blocks = lessons('docs/', file)
  const fences = /^```jihoop (run|check)(?: project=(\w+))?\n([\s\S]*?)^```$/gm
  assert.equal((markdown.match(/^```jihoop/gm) || []).length, blocks.length, file)
  assert.deepEqual(blocks, Array.from(markdown.matchAll(fences),
    ([,mode,project,source]) => ({mode,project,source})), file)
  assert.deepEqual(lessons('docs/ko/', file), blocks, 'ko/' + file)
  const actual = []
  for (const [i, block] of blocks.entries()) {
    const result = await compile(block)
    const label = file + ' #' + (i + 1) + '\n' + result.output
    assert.equal(result.error, 0, label)
    if (block.mode === 'run') {
      runs++
      assert.equal(result.status, 0, label)
      actual.push(result.output.trimEnd())
    } else {
      checks++
      assert.equal(result.status, null, label)
      assert.equal(result.output, '', label)
    }
  }
  assert.deepEqual(actual, outputs[file] || [], file)
}
const proof = lessons('docs/', 'start.md')[1]
const unfinished = await compile({...proof, source: proof.source.replace('    refl', '')})
assert.ok(unfinished.error)
assert.match(unfinished.output, /unsolved goal/)
const excessive = await compile({source: 'import "@std/io.jhp" *\nfn main() { while true { println("a lot of output") } }'})
assert.match(excessive.output, /Output exceeded 64 KiB/)
console.log(runs, 'programs and', checks, 'proof blocks passed in both manuals')
