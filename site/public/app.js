const $ = selector => document.querySelector(selector)
const editor = $('#editor')
const output = $('#output')
const run = $('#run')
const examples = document.querySelectorAll('#examples button')
const moreExamples = $('#more-examples')
const inputs = $('#script-inputs')
const argumentsField = $('#script-args')
const stdin = $('#script-stdin')
const samples = {
  'script/count.jhps': {args: '봄 여름 봄'},
  'script/top.jhps': {args: '2', stdin: 'Blue 봄 BLUE\n봄 봄 여름'},
  'script/jsonl.jhps': {stdin: '{"quantity": 12}\n{"quantity": 30}'}
}
const drafts = new Map()
const runner = FolioJihoop.runner('worker.js')
const guides = [...document.querySelectorAll('a[href^="docs/"]')].map(link => [link, link.getAttribute('href')])
let sources, current, running, korean

const t = (en, ko) => korean ? ko : en

function controls() {
  $('#run use').setAttribute('href', running ? '#stop' : '#play')
  $('#run span').textContent = running ? t('Stop', '중지') : t('Run', '실행')
}

function translate(language) {
  korean = language === 'ko'
  document.documentElement.lang = language
  for (const [link, path] of guides) {
    link.href = t(path, link.dataset.koHref || path.replace('docs/', 'docs/ko/'))
  }
  document.querySelectorAll('[data-ko]').forEach(el => {
    el.dataset.en ??= el.textContent
    el.textContent = t(el.dataset.en, el.dataset.ko)
  })
  $('#language span').textContent = t('EN', 'KO')
  $('#language').ariaLabel = t('EN · 한국어로 전환', 'KO · Switch to English')
  for (const [selector, en, ko] of [
    ['#restore', 'Reset example', '예제 초기화'],
    ['[data-copy=editor]', 'Copy code', '코드 복사'],
    ['[data-copy=commands]', 'Copy install command', '설치 명령어 복사'],
    ['#menu', 'Menu', '메뉴']
  ]) {
    const el = $(selector)
    el.title = el.ariaLabel = t(en, ko)
  }
  editor.ariaLabel = t('jihoop source code', 'jihoop 소스 코드')
  $('#examples').ariaLabel = t('Examples', '예제')
  moreExamples.ariaLabel = t('More examples', '예제 더 보기')
  controls()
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

function highlight() {
  const text = editor.value
  FolioJihoop.highlight(text + '\n', $('#colors'))
  $('#lines').textContent = text.split('\n').map((_, i) => i + 1).join('\n')
  scrollSource()
}
editor.onscroll = scrollSource

function finish(message, status = '', error = false) {
  running = false
  controls()
  output.textContent = message
  output.classList.toggle('error', Boolean(error))
  $('#status').textContent = status
}

// Split into literal arguments locally. No shell or variable expansion.
function parseArguments(text) {
  const args = []
  let word = null, quote = '', escaped = false
  for (const ch of text) {
    if (escaped) {
      word += ch
      escaped = false
    } else if (ch === '\\' && quote !== "'") {
      word ??= ''
      escaped = true
    } else if (quote) {
      if (ch === quote) quote = ''
      else word += ch
    } else if (ch === '"' || ch === "'") {
      word ??= ''
      quote = ch
    } else if (/\s/.test(ch)) {
      if (word !== null) args.push(word)
      word = null
    } else word = (word ?? '') + ch
  }
  if (quote || escaped) return null
  if (word !== null) args.push(word)
  return args
}

function execute() {
  if (running) return runner.stop()
  const argv = parseArguments(argumentsField.value)
  if (!argv) {
    inputs.open = true
    argumentsField.focus()
    return finish(t('Check quotes and backslashes in arguments.', '실행 인자의 따옴표와 역슬래시를 확인하세요.'), '', true)
  }
  finish(t('Compiling…', '컴파일 중…'))
  running = true
  controls()
  runner.start({source: editor.value, name: current, argv, stdin: stdin.value}, data => {
    if (data.stopped) return finish(t('Stopped.', '중지했습니다.'))
    if (data.timeout) return finish(t('Stopped after 10 seconds.', '10초가 지나 중지했습니다.'), '', true)
    const status = data.status == null ? '' : 'exit ' + data.status
    finish(data.output || (data.error ? t('Could not start the compiler.', '컴파일러를 시작할 수 없어요.') : ''), status, data.error || data.status)
  })
}
run.onclick = execute
editor.onkeydown = argumentsField.onkeydown = stdin.onkeydown = e => {
  if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
    e.preventDefault()
    execute()
  }
}
editor.oninput = argumentsField.oninput = stdin.oninput = e => {
  runner.stop()
  drafts.set(current, {source: editor.value, args: argumentsField.value, stdin: stdin.value, open: inputs.open})
  if (e.target === editor) highlight()
  finish(t('Run to see the new output.', '실행하면 결과가 표시됩니다.'))
}

function select(button) {
  if (!sources) return
  runner.stop()
  examples.forEach(el => el.setAttribute('aria-pressed', String(el === button)))
  if (button) moreExamples.value = ''
  const name = button?.dataset.file ?? moreExamples.value
  const filename = name.endsWith('.jhps') ? name : name + '.jhp'
  current = 'examples/' + filename
  $('#colors').dataset.lang = filename.endsWith('.jhps') ? 'jhps' : 'jihoop'
  $('#filename').textContent = filename.split('/').pop()
  const state = drafts.get(current) ?? samples[filename] ?? {}
  editor.value = state.source ?? sources[current].trimEnd()
  inputs.hidden = !filename.endsWith('.jhps')
  inputs.open = state.open ?? Boolean(state.args || state.stdin)
  argumentsField.value = state.args ?? ''
  stdin.value = state.stdin ?? ''
  $('#sales-hint').hidden = filename !== 'script/sales.jhps'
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
  const requested = new URLSearchParams(location.search).get('example')
  const option = [...moreExamples.options].find(o => o.value === requested && !o.disabled)
  if (option) {
    moreExamples.value = option.value
    select()
  } else {
    select([...examples].find(b => b.dataset.file === requested) || examples[0])
  }
}).catch(() => finish(t('Could not load examples. Reload to retry.', '예제를 불러올 수 없어요. 새로고침해 주세요.'), '', true))
