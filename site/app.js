const $ = selector => document.querySelector(selector)
const editor = $('#editor')
const output = $('#output')
const run = $('#run')
const examples = document.querySelectorAll('#examples button')
const moreExamples = $('#more-examples')
const drafts = new Map()
let sources, current, worker, timeout, korean

const t = (en, ko) => korean ? ko : en

function controls() {
  $('#run use').setAttribute('href', worker ? '#stop' : '#play')
  $('#run span').textContent = worker ? t('Stop', '중지') : t('Run', '실행')
}

function translate(language) {
  korean = language === 'ko'
  document.documentElement.lang = language
  document.querySelectorAll('[data-ko]').forEach(el => {
    el.dataset.en ??= el.textContent
    el.textContent = t(el.dataset.en, el.dataset.ko)
  })
  $('#language span').textContent = t('EN', 'KO')
  $('#language').ariaLabel = t('EN · 한국어로 전환', 'KO · Switch to English')
  for (const [selector, en, ko] of [
    ['#restore', 'Reset example', '예제 초기화'],
    ['[data-copy=editor]', 'Copy code', '코드 복사'],
    ['[data-copy=commands]', 'Copy commands', '명령어 복사'],
    ['#menu', 'Menu', '메뉴']
  ]) {
    const el = $(selector)
    el.title = el.ariaLabel = t(en, ko)
  }
  editor.ariaLabel = t('jihoop source code', 'jihoop 소스 코드')
  $('#examples').ariaLabel = t('Examples', '예제')
  moreExamples.ariaLabel = t('More examples', '예제 더 보기')
  controls()
  install()
}

function menu(open) {
  $('#menu').setAttribute('aria-expanded', String(open))
  $('#nav').classList.toggle('open', open)
}
$('#menu').onclick = () => menu(!$('#nav').classList.contains('open'))
document.addEventListener('click', e => {
  if (!e.target.closest('#menu')) menu(false)
})
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && $('#nav').classList.contains('open')) {
    menu(false)
    $('#menu').focus()
  }
})
$('#language').onclick = () => {
  const language = t('ko', 'en')
  translate(language)
  try { localStorage.setItem('jihoop-lang', language) } catch {}
}

function install() {
  const host = $('#host').value
  const name = 'jihoop-' + $('.version').textContent + '-' + host
  const archive = $('#archive')
  archive.href = new URL(name + '.tar.gz', archive.href)
  const commands = [
    'sha256sum --ignore-missing -c SHA256SUMS',
    'tar -xzf ' + name + '.tar.gz',
    'cd ' + name
  ]
  if (host === 'wasm32-wasi') {
    commands.push('node scripts/wasi.cjs --dir . bin/jihoop.wasm build -O3 examples/option.jp -o option.wasm',
      'node scripts/wasi.cjs option.wasm')
  } else {
    commands.push('bin/jihoop --version', 'bin/jihoop run -O3 examples/option.jp')
  }
  $('#commands').textContent = commands.join('\n')
}
$('#host').onchange = install
let language = navigator.language.startsWith('ko') ? 'ko' : 'en'
try { language = localStorage.getItem('jihoop-lang') || language } catch {}
translate(language)

for (const button of document.querySelectorAll('[data-copy]')) {
  button.onclick = async () => {
    const value = button.dataset.copy === 'editor' ? editor.value : $('#commands').textContent
    try {
      await navigator.clipboard.writeText(value)
      const icon = button.querySelector('use')
      icon.setAttribute('href', '#tick')
      setTimeout(() => icon.setAttribute('href', '#copy'), 1500)
    } catch {
      window.prompt(t('Copy the following text', '다음 내용을 복사하세요'), value)
    }
  }
}

function scrollSource() {
  $('#lines').scrollTop = $('#colors').scrollTop = editor.scrollTop
  $('#colors').scrollLeft = editor.scrollLeft
}

// Match tactics only at the start of a step. The separator belongs to
// the source text, so only the named part of a match gets a color.
const tokens = new RegExp([
  /(?<comment>\/\/[^\n]*|\/\*[\s\S]*?\*\/)/,
  /(?<str>"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*')/,
  /(?<kw>\b(?:include|type|fn|def|theorem|opaque|hit|mutual|with|path|let|var|const|struct|if|else|match|while|return|comptime|as|break|continue|by(?=\s*\{)|via(?=\s+\w+\s*=>))\b)/,
  /[{;\n][ \t]*(?<step>intro|exact|assumption|apply|split|constructor|exists|cases|decide|symm|trans|funext|rw)\b/,
  /(?<num>\b(?:[0-9][\w]*|i64|bool|u8|true|false|null|Bool|Type\d*|i0|i1|refl|rfl)\b)/,
  /(?<fn>\b\w+(?=\())/
].map(pattern => pattern.source).join('|'), 'g')

function highlight() {
  const text = editor.value
  const colors = $('#colors')
  colors.replaceChildren()
  let last = 0
  for (const match of text.matchAll(tokens)) {
    const kind = Object.keys(match.groups).find(name => match.groups[name] !== undefined)
    const token = match.groups[kind]
    const span = document.createElement('span')
    span.className = kind === 'step' ? 'kw' : kind
    span.textContent = token
    const end = match.index + match[0].length
    colors.append(text.slice(last, end - token.length), span)
    last = end
  }
  colors.append(text.slice(last) + '\n')
  $('#lines').textContent = text.split('\n').map((_, i) => i + 1).join('\n')
  scrollSource()
}
editor.onscroll = scrollSource

function finish(message, status = '', error = false) {
  clearTimeout(timeout)
  worker?.terminate()
  worker = null
  controls()
  output.textContent = message
  output.classList.toggle('error', Boolean(error))
  $('#status').textContent = status
}

function execute() {
  if (worker) return finish(t('Stopped.', '중지했습니다.'))
  finish(t('Compiling…', '컴파일 중…'))
  const job = worker = new Worker('worker.js')
  controls()
  job.onmessage = ({data}) => {
    if (worker !== job) return
    const status = data.status == null ? '' : 'exit ' + data.status
    finish(data.output, status, data.error || data.status)
  }
  job.onerror = e => finish(e.message || t('Could not start the compiler.', '컴파일러를 시작할 수 없어요.'), '', true)
  timeout = setTimeout(() => finish(t('Stopped after 10 seconds.', '10초가 지나 중지했습니다.'), '', true), 10000)
  job.postMessage({source: editor.value, name: current})
}
run.onclick = execute
editor.onkeydown = e => {
  if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
    e.preventDefault()
    execute()
  }
}
editor.oninput = () => {
  drafts.set(current, editor.value)
  highlight()
  finish(t('Run to see the new output.', '실행하면 결과가 표시됩니다.'))
}

function select(button) {
  if (!sources) return
  examples.forEach(el => el.setAttribute('aria-pressed', String(el === button)))
  if (button) moreExamples.value = ''
  const filename = (button?.dataset.file ?? moreExamples.value) + '.jp'
  current = 'examples/' + filename
  $('#filename').textContent = filename
  editor.value = drafts.get(current) ?? sources[current].trimEnd()
  editor.scrollTop = editor.scrollLeft = 0
  highlight()
  finish('')
  if (!drafts.has(current)) execute()
  else finish(t('Run to see the new output.', '실행하면 결과가 표시됩니다.'))
}
examples.forEach(button => { button.onclick = () => select(button) })
moreExamples.onchange = () => select()
$('#restore').onclick = () => {
  drafts.delete(current)
  select($('#examples [aria-pressed=true]'))
}
fetch('examples.json').then(r => r.json()).then(files => {
  sources = files
  editor.disabled = run.disabled = moreExamples.disabled = false
  select(examples[0])
}).catch(() => finish(t('Could not load examples. Reload to retry.', '예제를 불러올 수 없어요. 새로고침해 주세요.'), '', true))
