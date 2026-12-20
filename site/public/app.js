// Old shared playground links keep their example, language preference and anchor.
const example = new URLSearchParams(location.search).get('example') || ''
const mathExamples = new Set(['circle', 'winding', 'torus', 'eight', 'grove', 'sheets',
  'orientation', 'f2', 'modtwo', 'cardinal', 'scheme', 'node', 'differential', 'plane',
  'projective', 'derived', 'shift', 'yoneda', 'monad', 'rose', 'context'])
if (example.startsWith('script/') || mathExamples.has(example)) {
  const project = mathExamples.has(example) ? 'libmath' : 'jihoop-script'
  location.replace('https://jihoop-lang.github.io/' + project + '/' + location.search + location.hash)
}

const $ = selector => document.querySelector(selector)
const editor = $('#editor')
const output = $('#output')
const run = $('#run')
const examples = document.querySelectorAll('#examples button')
const moreExamples = $('#more-examples')
const drafts = new Map()
const runner = FolioJihoop.runner('worker.js')
const guides = [...document.querySelectorAll('a[href^="docs/"]')].map(link => [link, link.getAttribute('href')])
let sources, current, running, korean

const t = (en, ko) => korean ? ko : en

function controls() {
  $('#run use').setAttribute('href', running ? '#stop' : '#play')
  $('#run span').textContent = running ? t('Stop', '중지') :
    current === 'examples/kernel.jhp' ? t('Check', '검사') : t('Run', '실행')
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

function execute() {
  if (running) return runner.stop()
  const check = current === 'examples/kernel.jhp'
  finish(check ? t('Checking…', '검사 중…') : t('Compiling…', '컴파일 중…'))
  running = true
  controls()
  runner.start({source: editor.value, name: current, mode: check ? 'check' : 'run'}, data => {
    if (data.stopped) return finish(t('Stopped.', '중지했습니다.'))
    if (data.timeout) return finish(t('Stopped after 10 seconds.', '10초가 지나 중지했습니다.'), '', true)
    if (check && !data.error) return finish(t('✓ Type check passed.', '✓ 타입 검사를 통과했습니다.'))
    const status = data.status == null ? '' : 'exit ' + data.status
    finish(data.output || (data.error ? t('Could not start the compiler.', '컴파일러를 시작할 수 없어요.') : ''), status, data.error || data.status)
  })
}
run.onclick = execute
editor.onkeydown = e => {
  if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
    e.preventDefault()
    execute()
  }
}
editor.oninput = () => {
  runner.stop()
  drafts.set(current, editor.value)
  highlight()
  finish(t('Run to see the new output.', '실행하면 결과가 표시됩니다.'))
}

function select(button) {
  if (!sources) return
  runner.stop()
  examples.forEach(el => el.setAttribute('aria-pressed', String(el === button)))
  if (button) moreExamples.value = ''
  const filename = (button?.dataset.file ?? moreExamples.value) + '.jhp'
  current = 'examples/' + filename
  $('#filename').textContent = filename.split('/').pop()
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
  const requested = new URLSearchParams(location.search).get('example')
  const option = [...moreExamples.options].find(o => o.value === requested && !o.disabled)
  if (option) {
    moreExamples.value = option.value
    select()
  } else {
    select([...examples].find(b => b.dataset.file === requested) || examples[0])
  }
}).catch(() => finish(t('Could not load examples. Reload to retry.', '예제를 불러올 수 없어요. 새로고침해 주세요.'), '', true))
