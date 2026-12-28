// Exercise the playground's in-memory WASI filesystem using the built assets.
import assert from 'node:assert/strict'
import { readFileSync, readdirSync } from 'node:fs'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const root = resolve(process.argv[2] || 'out/jihoop-site/dist')
const read = name => readFileSync(resolve(root, name))
globalThis.self = globalThis
globalThis.fetch = async name => new Response(read(name))
await import(pathToFileURL(resolve(root, 'worker.js')))

async function compile(data) {
  let result
  globalThis.postMessage = message => { result = message }
  await self.onmessage({data})
  return result
}

const guidance = JSON.parse(read('hints.json'))
for (const [code, [en, ko]] of Object.entries(guidance)) {
  assert.match(code, /^JH\d{4}$/)
  assert(en && ko)
}
for (const [source, code, en, ko] of [
  ['println(sum([14, 28]))', 'JH1010', 'import', 'import'],
  ['println(f"{}")', 'JH1032', 'literal {', '중괄호'],
  ['fn square(n: i64) { n * n; }\nprintln(square(3))', 'JH1033', 'trailing semicolon', '세미콜론'],
  ['println("item " + 3)', 'JH1034', 'text[n..]', '같이 출력'],
  ['fn tail(xs) = xs[1..]\nprintln(tail([1,2]))', 'JH1035', 'xs: []i64', '배열 자체'],
  ['println([for i in 0..2 => [i][..]])', 'JH1036', 'grid[i][..]', '같은 저장 공간'],
  ['println([1, 2].length)', 'JH1039', 'xs.len', '괄호 없이'],
  ['println([4, 2].map(fn n => n * n))', 'JH1040', '[for n', '배열이라면'],
  ['let a = 3\na += 1', 'JH1002', 'declaration line', '처음 선언한 줄'],
  ['if 1 { println(2) }', 'JH1007', 'n != 0', 'n != 0'],
  ['println(true + 1)', 'JH1006', 'both operands', '연산자 양쪽'],
  ['let score = 42\nprintln(scroe)', 'JH1001', 'spelling', '대소문자'],
  ['theorem twice(b: Bool) -> !(!b) == b by ?', 'JH1009', 'remains to prove', '증명할 내용']
]) {
  const result = await compile({source, mode: 'check'})
  assert.equal(result.error, 1, source)
  assert.equal(result.output.match(/^  \| [ \t]*\^ \[(JH\d{4})\]$/m)?.[1], code, result.output)
  const topic = guidance[code]
  assert(topic && topic[0].includes(en) && topic[1].includes(ko), code)
}
{
  const source = 'println(Some(21) |> map(fn n => n * 2) |> value_or(0))'
  const missing = await compile({source, mode: 'check'})
  const suggested = 'import std.option { Some, map, value_or }'
  assert.equal(missing.error, 1)
  assert(missing.output.includes(suggested), missing.output)
  const fixed = await compile({source: suggested + '\n' + source, mode: 'run'})
  assert.equal(fixed.error, 0, fixed.output)
  assert.equal(fixed.output, '42\n')
}
for (const [source, id, detail] of [
  ['print("first")\nlet i = 3\nprintln([42][i])', 'JH1013', 'index 3 is out of bounds for length 1'],
  ['print("first")\nlet i = 0\nprintln(42 / i)', 'JH1037', 'integer division or remainder by zero'],
  ['print("first")\nlet i = 4\nprintln([42][..i])', 'JH1038', 'slice endpoint 4 must be between 0 and 1']
]) {
  const result = await compile({source, mode: 'run', runtimeErrors: true})
  assert.equal(result.error, 0, result.output)
  assert.equal(result.status, 1, result.output)
  assert.match(result.stderr, /^demo\.jhp:3:\d+: runtime error: /)
  assert.equal(result.output, 'first' + result.stderr)
  assert(result.stderr.includes(detail) && result.stderr.includes('^ [' + id + ']') && guidance[id])
}
const exercises = JSON.parse(read('lessons.json'))
assert.equal(exercises.length, 6)
for (const [i, e] of exercises.entries()) {
  for (const words of [e.title, e.task, e.hint, e.why]) {
    assert(words[0] && words[1] && words[0] !== words[1])
  }
  const mode = e.proof ? 'check' : 'run'
  const name = 'examples/step-' + (i + 1) + '.jhp'
  const attempt = source => compile({name, mode, source: source + '\n' + e.probe})
  const completed = e.before + e.answer + e.after
  const solution = await attempt(completed)
  assert.deepEqual(solution, {output: e.expected + e.extra, error: 0, status: e.proof ? null : 0}, name)
  const starter = await attempt(e.before + e.start + e.after)
  assert.notDeepEqual(starter, solution, name)
  if (e.proof) {
    assert.ok(completed.includes('flip(flip(on)) == on by decide'))
    assert.match(starter.output, /unsolved goal \(try by decide/)
    for (const incorrect of [
      'def flip(on: Bool) = !on',
      completed.replace('!on', 'on'),
      completed.replace('flip(flip(on))', 'on')
    ]) {
      const invalid = await attempt(incorrect)
      assert(invalid.error, incorrect)
    }
  } else {
    assert.equal(starter.error, 0, starter.output)
    assert.equal(starter.status, 0)
  }
}
const challenges = JSON.parse(read('challenges.json'))
assert.equal(challenges.length, 6)
for (const [i, e] of challenges.entries()) {
  for (const words of [e.title, e.task, e.hint, e.why]) {
    assert(words[0] && words[1] && words[0] !== words[1])
  }
  const mode = e.proof ? 'check' : 'run'
  const name = 'examples/challenge-' + (i + 1) + '.jhp'
  const attempt = text => compile({name, mode, source: text + '\n' + e.probe})
  const completed = e.before + e.answer + e.after
  const solution = await attempt(completed)
  assert.deepEqual(solution, {output: e.expected + e.extra, error: 0, status: e.proof ? null : 0}, name)
  const starter = await attempt(e.before + e.start + e.after)
  assert.notDeepEqual(starter, solution, name)
  if (i < 3) {
    assert.equal(starter.error, 0, name)
    assert.equal(starter.status, 0, name)
    assert(!starter.output.startsWith(e.expected), name)
  } else {
    assert.equal(starter.error, 1, name)
    if (i === 3) assert.match(starter.output, /counterexample: price\(count = 6\)\n  result = 48/)
    if (i === 4) assert.match(starter.output, /counterexample: flip\(a = \[/)
    if (i === 5) {
      assert(e.proof)
      assert.match(starter.output, /try by contract/)
      assert.match(starter.output, /\[JH1009\]/)
      for (const incorrect of [
        completed.split('theorem twice')[0],
        completed.replace('flip(flip(a)) == a', 'a == a').replace('by contract', 'by refl'),
        completed.replace('[a[2], a[1], a[0]]', 'a').replace('a[2 - i]', 'a[i]')
      ]) {
        assert((await attempt(incorrect)).error, incorrect)
      }
    } else {
      // A plausible printed result cannot replace a checked contract.
      const ordinary = i === 3 ? 'fn price(n) = n * 7\nprintln(7, 42)' :
        'fn flip(a) = [a[2], a[1], a[0]]\nprintln(flip([1, 2, 3]))'
      assert((await attempt(ordinary)).error, name)
    }
  }
}
console.log('Practice exercises, additional inputs and theorem guards passed')

const examples = JSON.parse(read('examples.json'))
const homepage = read('index.html').toString()
const menu = new Set(Array.from(homepage.matchAll(/<(?:option value|button data-file)="([^"]+)"/g),
  ([, name]) => 'examples/' + name + '.jhp'))
for (const name of menu) assert(name in examples, name)
const checkOnly = new Set(Array.from(homepage
  .matchAll(/<(?:option value|button data-file)="([^"]+)" data-mode="check"/g),
  ([, name]) => 'examples/' + name + '.jhp'))
for (const name of checkOnly) {
  assert(name in examples, name)
  // The increment lesson edits a contract and also has a runnable main.
  if (name !== 'examples/verified_increment.jhp') assert.doesNotMatch(examples[name], /\bfn main\s*\(/, name)
}
const firstPrograms = {
  first: '[1, 4, 9]',
  moves: '42',
  pipeline: '20',
  triangles: '[1, 3, 6, 10, 15]',
  message: '[Hello, Ada!, Hello, Lin!]\ntrue',
  input: 'Err(EndOfInput)',
  total: 'Total: 0',
  parse: '42',
  readings: 'Ok(0.125)\nOk(-2.5)\nOk(0.03)\nErr(InvalidFloat)',
  records: 'city count\nSeoul, KR 42',
  filter: '[4, 16, 36]\n[14, 28] 42',
  scoreboard: 'Ada: 42\nLin: 37\nMax: 42',
  receipt: 'Item 1: $12\nItem 2: $11\nItem 3: $19\nTotal: $42',
  scores: '4\nno score',
  half: '2 2.5',
  alerts: '[10, 8]\n[2, 5, 1, 4]',
  gardens: '14\n2\n36',
  double: '42',
  lanterns: 'Some(Lamp { name: Pine, charge: 5 })\nNone',
  tickets: 'Ok(42)\nErr(choose at least one seat)\nErr(not enough seats)',
  lanes: '[21.0, 42.0, 63.0, 84.0]\n[7.0, 14.0, 21.0, 28.0]',
  switch: 'true false true',
  light: 'Red -> Green -> Amber -> Red',
  price: '7 42',
  reverse: '[3, 2, 1]'
}
for (const file of Object.keys(firstPrograms)) {
  const name = 'examples/learn/' + file + '.jhp'
  assert(menu.has(name), name)
  assert.equal(examples[name], readFileSync(name, 'utf8'))
}
const exampleStatuses = new Map([
  ['examples/choice.jhp', 40],
  // With no additional arguments, argc includes only the program name.
  ['examples/pcc_flow.jhp', 3],
  ['examples/pcc_induction.jhp', 20],
  ['examples/pcc_helpers.jhp', 18],
  ['examples/pcc_array.jhp', 68],
])
for (const [name, source] of Object.entries(examples)) {
  if (checkOnly.has(name)) {
    const proof = await compile({name, source, mode: 'check'})
    assert.deepEqual(proof, {output: '', error: 0, status: null}, name + '\n' + proof.output)
    if (name !== 'examples/verified_increment.jhp') continue
  }
  const result = await compile({name, source})
  assert.equal(result.error, 0, name + '\n' + result.output)
  assert.equal(result.status, exampleStatuses.get(name) ?? 0, name)
  if (name === 'examples/verified_agreement.jhp') assert.equal(result.output, '1 2 3 3  [2, 4)\n')
  if (name === 'examples/verified_interval.jhp') assert.equal(result.output, '-1\n')
  if (name === 'examples/verified_locations.jhp') assert.equal(result.output, '0 2 5\n')
  if (name.startsWith('examples/learn/')) {
    const expected = firstPrograms[name.slice('examples/learn/'.length, -4)]
    assert.notEqual(expected, undefined, 'Missing expected output for ' + name)
    assert.equal(result.output, expected + '\n', name)
  }
  if (name === 'examples/c_import.jhp') assert.equal(result.output, '42 ms\n')
}
{
  const name = 'examples/script/top.jhp'
  assert(menu.has(name), name)
  assert.equal(examples[name], readFileSync(name, 'utf8'))
  const result = await compile({name, source: examples[name], stdin: 'Straße STRASSE straße\nΟΣ ος'})
  assert.deepEqual(result, {output: 'strasse 3\nοσ 2\n', error: 0, status: 0})
}
// Each example receives a fresh stream. No trailing LF is added for the reader.
for (const [file, stdin, expected] of [
  ['input', '42', 'Ok(42)'], ['input', '4.2', 'Err(InvalidInteger)'],
  ['input', '12\0x', 'Err(EmbeddedNul)'], ['input', '', 'Err(EndOfInput)'],
  ['total', '12\r\n14\n16', 'Total: 42'], ['total', '3\nx\n8', 'Total: 3']
]) {
  const name = 'examples/learn/' + file + '.jhp'
  const result = await compile({name, source: examples[name], stdin})
  assert.deepEqual(result, {output: expected + '\n', error: 0, status: 0})
}
const search = 'examples/proof_search.jhp'
const view = await compile({mode: 'check', name: search, source: examples[search], goals: {line: 13, column: 5}})
assert.equal(view.error, 0, view.output)
assert.match(view.output, /apply mapped[(]x, y[)]/)
assert.doesNotMatch(view.output, /exact h/)
console.log('Language, kernel and goal inspection examples passed')

const reports = JSON.parse(read('proofs.json'))
for (const [file, before, after, diagnostic] of [
  ['verified_increment', '    requires x < 9223372036854775807\n', '', 'counterexample: increment(x = 9223372036854775807)'],
  ['binary_search', 'lo = mid + 1', 'lo = mid', 'loop measure does not strictly decrease'],
]) {
  const name = 'examples/' + file + '.jhp'
  const report = reports[name]
  assert.equal(report.source, examples[name])
  assert.equal(report.file, 'proofs/' + file + '.jpc')
  const witness = read(report.file).toString()
  assert(witness.startsWith('JPROOF 1\n'))
  assert.equal([...witness.matchAll(/^linear /gm)].length, report.count)
  const source = examples[name].replace(before, after)
  const failure = await compile({name, source, mode: 'check'})
  assert.equal(failure.error, 1, failure.output)
  assert(failure.output.includes(diagnostic), failure.output)
}
for (const [name, source] of Object.entries(examples)) {
  if (/^\s*(?:pub\s+)?theorem\s/m.test(source)) assert(reports[name]?.goals, name)
}
for (const [name, report] of Object.entries(reports)) {
  if (!report.goals) continue
  assert(menu.has(name), name)
  assert.equal(report.source, examples[name], name)
  const prefix = name.startsWith('examples/learn/') ? 'learn-' : ''
  const stem = 'proofs/' + prefix + name.split('/').pop().replace(/\.jhp$/, '')
  assert.equal(report.file, stem + '.jcube')
  assert.equal(report.goals, stem + '.jgoals')
  const goals = read(report.goals).toString()
  const proof = read(report.file).toString()
  assert.match(goals, /^JGOALS 1\n/)
  assert.match(proof, /^JCUBE 1\n/)
  const theoremNames = [...goals.matchAll(/^theorem ([^ ]+) /gm)].map(m => m[1])
  assert.equal(theoremNames.length, report.count, name)
  assert.deepEqual(report.rules.map(([theorem]) => theorem), theoremNames, name)
  assert.equal([...proof.matchAll(/^proof /gm)].length, report.count, name)
}
for (const [file, before, after, diagnostic] of [
  ['learn/switch', 'flip(flip(on))', 'flip(on)', 'on : Bool = true'],
  ['learn/light', 'Amber => Red', 'Amber => Green', 'x : Light = Amber'],
  ['learn/price', 'count * 7', 'count * 8', 'counterexample: price(count = 6)\n  result = 48'],
  ['learn/reverse', 'a[2 - i]', 'a[i]', 'counterexample: flip(a = ['],
  ['indexed_slide', 'p, i) => p(i)', 'p, i) => p(~i)', 'constructor boundary mismatch at i0'],
  ['inductive_boxes', 'turn(i) => p(i)', 'turn(i) => p(~i)', 'first difference at base / argument'],
  ['glue_transport', 'fst(snd(snd(e)))', 'fst(fst(snd(e)))', 'refl endpoints differ'],
  ['branch_lists', 'point(b, i)', 'point(!b, i)', 'path boundary mismatch at i0'],
  ['nested_induction', 'head(i), tail(i)', 'tail(i), head(i)', 'cubical type mismatch (List(Tree) != Tree)'],
  ['verified_ranges', 'else { r[1] - 1 }', 'else { r[0] }', 'could not prove integer postcondition'],
  ['verified_insertion', 'output(a, n)(i) <= output(a, n)(j)', 'output(a, n)(i) >= output(a, n)(j)', 'first difference at endpoint i0'],
  ['verified_matches', 'j < snd(r)', 'j <= snd(r)', 'no linear refutation'],
  ['verified_agreement', 'int_model(equal_range)(n, inserted(n, a), key)', 'int_model(equal_range)(n, inserted(n, a), 0)', 'path boundary mismatch at i1'],
  ['verified_locations', 'int_model(next_start)(firstHit(n, a, key))', 'firstHit(n, a, key)', 'cubical type mismatch'],
  ['verified_interval', 'f(i) < f(j)', 'f(i) <= f(j)', 'no linear refutation'],
  ['verified_halves', 'decreases n, 1', 'decreases n, 0', 'recursive measure does not strictly decrease'],
  ['word_laws', 'bv_decide only [l, h]', 'bv_decide only [l]', 'bit-vector counterexample']
]) {
  const name = 'examples/' + file + '.jhp'
  assert(reports[name].goals, name)
  const source = examples[name].replace(before, after)
  const failure = await compile({name, source, mode: checkOnly.has(name) ? 'check' : 'run'})
  assert.equal(failure.error, 1, name)
  assert(failure.output.includes(diagnostic), failure.output)
}
const bound = 'examples/lower_bound.jhp'
const report = reports[bound]
assert.equal(report.source, examples[bound])
assert.equal(report.file, 'proofs/lower_bound.jvc')
assert.equal(report.core, 'proofs/lower_bound.jvir')
const core = read(report.core).toString()
const boundProof = read(report.file).toString()
assert(core.startsWith('JVC 1\nword 4\nfunctions 1\n'))
assert(boundProof.startsWith(core + 'obligations\n'))
assert.equal(report.count, 341)
const changed = examples[bound].replace('a[mid] < key', 'a[mid] <= key')
const broken = await compile({name: bound, source: changed, mode: 'check'})
assert.equal(broken.error, 1)
assert.match(broken.output, /loop invariant not preserved/)
const signed = 'examples/signed_certificate.jhp'
const hints = await compile({name: signed, source: examples[signed], mode: 'check', goals: true})
assert.equal(hints.error, 0, hints.output)
assert.match(hints.output, /apply certificate[(]next[)][(]n[)]/)
assert.match(hints.output, /exact safe/)
console.log('Downloadable proofs, lower bound, signed goals and failing contracts passed')

// Feed the actual page contents to the same worker as a reader. An example
// should keep its mode, project and exact source in both translations.
const entities = {'&amp;': '&', '&quot;': '"', '&#39;': "'", '&lt;': '<', '&gt;': '>'}
const decode = html => html.replace(/&(?:amp|quot|#39|lt|gt);/g, key => entities[key])
function lessons(dir, file) {
  const url = dir + (file === 'README.md' ? '' : file.slice(0, -3) + '/') + 'index.html'
  const markup = read(url).toString()
  const blocks = /<div class="folio-block" data-lang="jihoop"(?: data-project="(\w+)")?( data-stdin)? data-mode="(run|check)"><pre><code class="language-jihoop">([^<]*)<\/code><\/pre><\/div>/g
  return Array.from(markup.matchAll(blocks), ([,project,input,mode,html]) => ({
    project, input: Boolean(input), mode, source: decode(html)
  }))
}

const outputs = {
  'c.md': ['42 ms'],
  'script.md': [firstPrograms.pipeline],
  'compiler.md': ['36 2.25'],
  'symbolic.md': [firstPrograms.price],
  'start.md': ['42', 'Green', 'Red -> Green -> Amber -> Red'],
  'language.md': JSON.parse(readFileSync('testing/language-output.json', 'utf8')),
  'api.md': [firstPrograms.input, firstPrograms.parse, firstPrograms.readings, 'EndOfInput',
    firstPrograms.scoreboard, '1 13 trailing comma', firstPrograms.records, '42', 'yes'],
  'modules.md': ['42', '3\n42', 'red\non'],
  'packages.md': ['42', '42']
}
let runs = 0, checks = 0
for (const file of readdirSync('docs').filter(name => name.endsWith('.md'))) {
  const markdown = readFileSync('docs/' + file, 'utf8')
  const blocks = lessons('docs/', file)
  const fences = /^```jihoop (run|check)(?: project=(\w+))?( stdin)?\n([\s\S]*?)^```$/gm
  assert.equal((markdown.match(/^```jihoop/gm) || []).length, blocks.length, file)
  assert.deepEqual(blocks, Array.from(markdown.matchAll(fences),
    ([,mode,project,input,source]) => ({mode, project, input: Boolean(input), source})), file)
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
const proof = lessons('docs/', 'start.md').find(b => b.mode === 'check')
const unfinished = await compile({...proof, source: proof.source.replace('by decide', 'by ?')})
assert.ok(unfinished.error)
assert.match(unfinished.output, /unsolved goal/)
const excessive = await compile({source: 'import "@std/io.jhp" *\nfn main() { while true { println("a lot of output") } }'})
assert.match(excessive.output, /Output exceeded 64 KiB/)
console.log(runs, 'programs and', checks, 'proof blocks passed in both manuals')
