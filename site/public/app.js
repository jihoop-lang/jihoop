// A shared link can override the saved choice for this visit. Both the
// homepage and redirects use the same language when loading a bookmark.
const query = () => new URLSearchParams(location.search)
function initialLanguage() {
  const requested = query().get('lang')
  if (requested === 'en' || requested === 'ko') return requested
  try {
    const saved = localStorage.getItem('jihoop-lang')
    if (saved === 'en' || saved === 'ko') return saved
  } catch {}
  return navigator.language.startsWith('ko') ? 'ko' : 'en'
}
const language = initialLanguage()
const example = query().get('example') || ''
const mathExamples = new Set(['circle', 'winding', 'torus', 'eight', 'grove', 'sheets',
  'orientation', 'f2', 'modtwo', 'cardinal', 'scheme', 'node', 'differential', 'plane',
  'projective', 'derived', 'shift', 'yoneda', 'monad', 'rose', 'context'])
if (mathExamples.has(example)) {
  location.replace('https://jihoop-lang.github.io/libmath/' + location.search + location.hash)
} else if (example.startsWith('script/') && example !== 'script/top') {
  const url = new URL(location.href)
  const name = example.replace(/\.jhps?$/, '')
  if (name === 'script/top' || name === 'script/pipeline') {
    url.searchParams.set('example', name === 'script/top' ? name : 'learn/pipeline')
  } else {
    url.pathname += language === 'ko' ? 'docs/ko/script/' : 'docs/script/'
  }
  location.replace(url)
}

const $ = selector => document.querySelector(selector)
const editor = $('#editor')
const output = $('#output')
const inputPanel = $('#program-input')
const stdin = $('#stdin')
const inputLimit = 65536
const run = $('#run')
const goals = $('#goals')
const examples = document.querySelectorAll('#examples button')
const moreExamples = $('#more-examples')
const drafts = new Map()
const runner = FolioJihoop.runner('worker.js')
const guides = [...document.querySelectorAll('a[href^="docs/"]')].map(link => [link, link.getAttribute('href')])
let sources, current, running, korean

const t = (en, ko) => korean ? ko : en

// Line links are an editor outline. Only the worker decides whether a
// check passed. Certificates belong to the exact, shipped example.
const contracts = {
  'examples/verified_increment.jhp': {
    change: text => text.replace(/^    requires .*\n/m, ''),
    action: ['Remove the guard', '전제 조건 지우기'],
    repair: ['Restore the guard', '전제 조건 복원']
  },
  'examples/lower_bound.jhp': {
    change: text => text.replace('a[mid] < key', 'a[mid] <= key'),
    action: ['Try a[mid] <= key', 'a[mid] <= key로 바꾸기'],
    repair: ['Restore a[mid] < key', 'a[mid] < key 복원']
  },
  'examples/binary_search.jhp': {
    change: text => text.replace('lo = mid + 1', 'lo = mid'),
    action: ['Try lo = mid', 'lo = mid로 바꾸기'],
    repair: ['Restore lo = mid + 1', 'lo = mid + 1 복원']
  }
}
const experiments = {
  ...contracts,
  'examples/checked/header.jihoop': {
    change: text => text.replace('byte - 32', 'byte - 1'),
    action: ['Subtract one instead', '1만 빼기'],
    repair: ['Use the ASCII offset', 'ASCII 간격 사용하기']
  },
  'examples/checked/counter.jihoop': {
    change: text => text.replace('IO, State, Div', 'IO, State'),
    action: ['Remove Div', 'Div 빼기'],
    repair: ['Allow the while loop', 'while 반복 허용하기']
  },
  'examples/learn/switch.jhp': {
    change: text => text.replace('flip(flip(on))', 'flip(on)'),
    action: ['Try just one flip', '한 번만 누르기'],
    repair: ['Flip twice again', '다시 두 번 누르기']
  },
  'examples/learn/light.jhp': {
    change: text => text.replace('Amber => Red', 'Amber => Green'),
    action: ['Skip red', '빨간불 건너뛰기'],
    repair: ['Restore red', '빨간불 복원']
  },
  'examples/learn/price.jhp': {
    change: text => text.replace('count * 7', 'count * 8'),
    action: ['Charge 8 per ticket', '한 장에 8로 올리기'],
    repair: ['Restore the price of 7', '한 장에 7로 복원']
  },
  'examples/learn/reverse.jhp': {
    change: text => text.replace('a[2 - i]', 'a[i]'),
    action: ['Keep the original order', '원래 순서 유지'],
    repair: ['Reverse again', '다시 뒤집기']
  },
  'examples/dependent_indices.jhp': {
    change: text => text.replace('get(xs.len, xs, 0)', 'get(xs.len, xs, xs.len)'),
    action: ['Read one past the end', '마지막 원소 다음 칸 읽기'],
    repair: ['Read the first element', '첫 원소 읽기']
  },
  'examples/dependent_results.jhp': {
    change: text => text.replace('else { n - 1 }', 'else { n }'),
    action: ['Return n as the last index', '마지막 인덱스로 n 반환하기'],
    repair: ['Return n − 1', 'n − 1 반환하기']
  },
  'examples/cubical_runtime.jhp': {
    change: text => text.replace('[xs[1], xs[0]]', 'xs'),
    action: ['Skip the swap', '두 값 바꾸기 생략'],
    repair: ['Restore the swap', '두 값 바꾸기 복원']
  },
  'examples/dependent_sort.jhp': {
    change: text => text.replace('a[1] = x }', 'a[1] = a[0] }'),
    action: ['Duplicate the smaller value', '작은 값 복제하기'],
    repair: ['Keep both values', '두 값 모두 보존하기']
  },
  'examples/indexed_slide.jhp': {
    change: text => text.replace('p, i) => p(i)', 'p, i) => p(~i)'),
    action: ['Reverse the slide', '경로 방향 뒤집기'],
    repair: ['Restore the slide', '경로 방향 복원']
  },
  'examples/inductive_boxes.jhp': {
    change: text => text.replace('turn(i) => p(i)', 'turn(i) => p(~i)'),
    action: ['Reverse one turn', '한 회전만 뒤집기'],
    repair: ['Restore the turn', '회전 방향 복원']
  },
  'examples/glue_transport.jhp': {
    change: text => text.replace('fst(snd(snd(e)))', 'fst(fst(snd(e)))'),
    action: ['Try the left inverse', '왼쪽 역함수로 바꾸기'],
    repair: ['Restore the right inverse', '오른쪽 역함수 복원']
  },
  'examples/w_types.jhp': {
    change: text => text.replace('sup(a, _) with (ih) => step(a, ih)', 'sup(a, f) with (ih) => step(a, f)'),
    action: ['Pass subtrees to the fold step', '접기 단계에 하위 트리 넘기기'],
    repair: ['Use the folded results', '접은 결과 사용하기']
  },
  'examples/branch_transport.jhp': {
    change: text => text.replace('ih(back(b))', 'ih(shift(b))'),
    action: ['Move a key forward', '키를 정방향으로 옮기기'],
    repair: ['Look up the old key', '원래 키로 조회하기']
  },
  'examples/branch_lists.jhp': {
    change: text => text.replace('point(b, i)', 'point(!b, i)'),
    action: ['Choose the opposite branch', '반대쪽 가지 고르기'],
    repair: ['Use the original key', '원래 키 사용하기']
  },
  'examples/nested_induction.jhp': {
    change: text => text.replace('head(i), tail(i)', 'tail(i), head(i)'),
    action: ['Swap the tree and forest', '트리와 자식 목록 바꾸기'],
    repair: ['Restore the arguments', '인수 순서 복원']
  },
  'examples/verified_ranges.jhp': {
    change: text => text.replace('else { r[1] - 1 }', 'else { r[0] }'),
    action: ['Return the first match', '첫 번째 위치 반환'],
    repair: ['Return the last match', '마지막 위치 반환']
  },
  'examples/verified_insertion.jhp': {
    change: text => text.replace('output(a, n)(i) <= output(a, n)(j)', 'output(a, n)(i) >= output(a, n)(j)'),
    action: ['Claim descending order', '내림차순이라고 주장하기'],
    repair: ['Restore ascending order', '오름차순 복원']
  },
  'examples/verified_matches.jhp': {
    change: text => text.replace('j < snd(r)', 'j <= snd(r)'),
    action: ['Include the upper endpoint', '끝점도 포함하기'],
    repair: ['Exclude the upper endpoint', '끝점 제외하기']
  },
  'examples/verified_agreement.jhp': {
    change: text => text.replace('int_model(equal_range)(n, inserted(n, a), key)', 'int_model(equal_range)(n, inserted(n, a), 0)'),
    action: ['Search for zero in the separate call', '따로 검색할 때 키를 0으로 고정'],
    repair: ['Use the same key', '같은 키로 복원']
  },
  'examples/verified_locations.jhp': {
    change: text => text.replace('int_model(next_start)(firstHit(n, a, key))', 'firstHit(n, a, key)'),
    action: ['Repeat the first hit', '첫 위치 다시 읽기'],
    repair: ['Resume after the hit', '다음 위치에서 재개']
  },
  'examples/verified_interval.jhp': {
    change: text => text.replace('f(i) < f(j)', 'f(i) <= f(j)'),
    action: ['Allow equal neighbors', '이웃한 값의 일치 허용'],
    repair: ['Restore strict increase', '엄격한 증가 조건 복원']
  },
  'examples/verified_halves.jhp': {
    change: text => text.replace('decreases n, 1', 'decreases n, 0'),
    action: ['Give both calls the same rank', '두 호출의 순위를 같게 하기'],
    repair: ['Restore the second rank', '두 번째 순위 복원']
  },
  'examples/word_laws.jhp': {
    change: text => text.replace('bv_decide only [l, h]', 'bv_decide only [l]'),
    action: ['Ignore the high byte', '상위 바이트 무시하기'],
    repair: ['Use both bytes', '두 바이트 모두 사용']
  }
}
// Existing bookmarks use a bare stem. A checked example carries its
// extension all the way to the compiler in the worker.
const exampleFile = name => name.endsWith('.jihoop') ? name : name + '.jhp'
const proofs = new Set([...$('#examples').querySelectorAll('[data-mode=check]')]
  .map(el => 'examples/' + exampleFile(el.dataset.file || el.value)))
const projects = new Map([...$('#examples').querySelectorAll('[data-project]')]
  .map(el => ['examples/' + exampleFile(el.dataset.file || el.value), el.dataset.project]))
const course = createCourse({editor, t, showSource})
const corrections = createCorrections({editor, t, goToLine})
const checking = () => course.checking || proofs.has(current)
let reports, checked = false, failedLine = 0, hintCode = ''
let hints, loadingHints

function goToLine(line) {
  const lines = editor.value.split('\n')
  if (line < 1 || line > lines.length) return
  const start = lines.slice(0, line - 1).reduce((n, s) => n + s.length + 1, 0)
  editor.focus({preventScroll: true})
  editor.setSelectionRange(start, start + lines[line - 1].length)
  editor.scrollTop = (line - 1) * parseFloat(getComputedStyle(editor).lineHeight) - editor.clientHeight / 3
  editor.scrollLeft = 0
  scrollSource()
}

// Show a location and a hint. Only compiler diagnostics can propose an edit.
function showFailure() {
  const failure = $('#failure')
  failure.hidden = !failedLine
  failure.textContent = t('Go to error on line ' + failedLine, failedLine + '행의 오류로 이동')
  const tip = $('#tip')
  const topic = hintCode && hints?.[hintCode]
  tip.hidden = !topic
  tip.textContent = topic ? t(...topic) : ''
  if (hintCode && !loadingHints) {
    loadingHints = fetch('hints.json').then(r => r.json()).then(data => {
      hints = data
      // A different file or language might be active by now.
      showFailure()
    }).catch(() => { loadingHints = null })
  }
}
$('#failure').onclick = () => goToLine(failedLine)

function proofPanel() {
  // Ignore comments and quoted text, preserving line numbers in the outline.
  const text = editor.value.replace(/\/\/[^\n]*|\/\*[\s\S]*?(?:\*\/|$)|"(?:\\.|[^"\\\n])*"/g,
    token => token.replace(/[^\n]/g, ' '))
  // A checked def can prove a path. Use the exported theorem names for
  // the outline so ordinary definitions do not appear as proofs.
  const report = reports?.[current]
  const exported = new Set(report?.rules?.map(([name]) => name))
  const show = checking() || exported.size > 0 || /^\s*(?:pub\s+)?theorem\s/m.test(text)
  $('#contract').hidden = !show
  $('.ide').classList.toggle('proof', show)
  const rules = $('#proof-rules')
  rules.hidden = true
  const list = rules.querySelector('dl')
  list.replaceChildren()
  const download = $('#certificate')
  const core = $('#vc-core')
  const command = $('#replay-command')
  for (const link of [download, core]) {
    link.hidden = true
    link.removeAttribute('href')
  }
  command.hidden = true
  if (!show) return
  const theorem = !contracts[current]
  $('#contract-title').textContent = theorem ? t('Theorems', '정리') : t('Contract', '검증 조건')
  const lesson = experiments[current]
  const experiment = $('#experiment')
  experiment.hidden = true
  experiment.onclick = null
  if (lesson) {
    const original = sources[current].trimEnd()
    const modified = lesson.change(original)
    const pristine = editor.value === original
    experiment.hidden = !pristine && editor.value !== modified
    experiment.textContent = t(...(pristine ? lesson.action : lesson.repair))
    experiment.onclick = () => {
      editor.value = pristine ? modified : original
      editor.oninput()
      if (!pristine) drafts.delete(current)
      execute()
    }
  }

  const links = $('#clauses')
  links.replaceChildren()
  text.split('\n').forEach((s, index) => {
    const definition = exported.size && s.trim().match(/^(?:pub\s+)?def\s+([^\s.:[(]+)/)
    const clause = theorem ? (definition && exported.has(definition[1]) ? definition :
      s.trim().match(/^(?:pub\s+)?theorem\s+([^\s.:[(]+)/)) :
      s.trim().match(/^(requires|invariant|decreases|ensures)\b/)
    if (!clause || links.childElementCount >= 32) return
    const line = index + 1
    const link = document.createElement('button')
    link.dataset.line = line
    link.textContent = clause[1] + ' · ' + line
    link.title = s.trim()
    link.ariaLabel = t('Go to line ' + line, line + '행으로 이동') + ', ' + link.title
    link.classList.toggle('failed', line === failedLine)
    link.onclick = () => goToLine(line)
    links.append(link)
  })
  if (!checked || !report || sources[current] !== report.source || editor.value !== report.source.trimEnd()) return
  if (report.rules) {
    for (const [name, uses] of report.rules) {
      const term = document.createElement('dt')
      const description = document.createElement('dd')
      term.textContent = name
      description.textContent = uses === 'none' ? t('No additional rules', '추가 규칙 없음') : uses.split(',').join(', ')
      list.append(term, description)
    }
    rules.hidden = false
  }
  download.href = report.file
  download.hidden = false
  const label = download.querySelector('span')
  const reference = report.goals || report.core
  if (reference) {
    if (report.goals) {
      label.textContent = t('Download proof · ' + report.count + (report.count === 1 ? ' theorem' : ' theorems'),
        '증명서 다운로드 · 정리 ' + report.count + '개')
      core.querySelector('span').textContent = t('Download expected goals', '기준 목표 다운로드')
    } else {
      label.textContent = t('Download proof · ' + report.count + ' obligations',
        '증명서 다운로드 · 필수 조건 ' + report.count + '개')
      core.querySelector('span').textContent = t('Download expected Core', '기준 Core 다운로드')
    }
    core.href = reference
    core.hidden = false
    command.textContent = 'jproof ' + report.file.split('/').pop() + ' ' + reference.split('/').pop()
    command.hidden = false
  } else {
    label.textContent = t('Download proof · ' + report.count + ' linear checks',
      '증명서 다운로드 · 선형 검증 ' + report.count + '개')
  }
}

function clearCheck(discardUndo = false) {
  corrections.clear(discardUndo)
  checked = false
  failedLine = 0
  hintCode = ''
  showFailure()
  proofPanel()
}

function edited() {
  return checking() ? t('Check the edited code.', '수정한 코드를 검사해 보세요.') :
    t('Run to see the new output.', '실행하면 결과가 표시됩니다.')
}

function controls() {
  $('#undo-fix').disabled = Boolean(running)
  goals.hidden = !/\bby\b\s*(?:\{|\?|[a-z])/.test(editor.value)
  goals.disabled = Boolean(running)
  goals.title = t('Show goals at the cursor. Shift-click for all steps.',
    '커서 위치의 목표를 확인합니다. Shift를 누르고 클릭하면 모든 단계가 보입니다.')
  $('#run use').setAttribute('href', running ? '#stop' : '#play')
  $('#run span').textContent = running ? t('Stop', '중지') :
    checking() ? t('Check', '검사') : t('Run', '실행')
}

// Only the active example has input. Each Run reads it again from
// the beginning. Do not put it in drafts, browser storage or links.
function describeInput() {
  if (inputPanel.hidden) return true
  const raw = stdin.value
  const bytes = raw.length > inputLimit ? raw.length : new TextEncoder().encode(raw).length
  const over = bytes > inputLimit
  inputPanel.classList.toggle('over', over)
  stdin.setAttribute('aria-invalid', String(over))
  $('#input-size').textContent = over ? '> 64 KiB' :
    bytes ? bytes + (bytes === 1 ? t(' byte', '바이트') : t(' bytes', '바이트')) : t('Empty', '비어 있음')
  $('#input-help').textContent = over ?
    t('Use at most 65,536 UTF-8 bytes.', 'UTF-8 기준 65,536바이트 이내로 줄여 주세요.') :
    current === 'examples/learn/total.jhp' ?
      t('Enter one number per line. The first blank or invalid line ends the sum.',
        '한 줄에 숫자 하나씩 입력하세요. 빈 줄이나 숫자가 아닌 줄에서 덧셈을 멈춥니다.') :
    current === 'examples/learn/input.jhp' ?
      t('Try 42, then 4.2. Clear the box to see the end of input.',
        '42 다음엔 4.2를 넣어 보세요. 칸을 비우면 입력이 끝난 경우도 볼 수 있어요.') :
      t('Run reads this text from the start. Switching examples clears it.',
        '실행할 때마다 처음부터 읽습니다. 예제를 바꾸면 입력한 내용은 지워집니다.')
  return !over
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
  moreExamples.querySelectorAll('[data-ko-label]').forEach(el => {
    el.dataset.enLabel ??= el.label
    el.label = t(el.dataset.enLabel, el.dataset.koLabel)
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
  describeInput()
  course.render()
  corrections.render()
  showFailure()
  proofPanel()
  controls()
}

// Keep the button directly before its links so Tab follows the document order.
const menu = $('#menu')
const nav = $('#nav')
const expanded = () => menu.getAttribute('aria-expanded') === 'true'
const closeMenu = () => menu.setAttribute('aria-expanded', 'false')
menu.onclick = () => menu.setAttribute('aria-expanded', String(!expanded()))
document.addEventListener('click', e => {
  if (expanded() && !menu.contains(e.target)) closeMenu()
})
document.addEventListener('focusin', e => {
  if (expanded() && !menu.contains(e.target) && !nav.contains(e.target)) closeMenu()
})
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && expanded()) {
    closeMenu()
    menu.focus()
  }
})
matchMedia('(max-width: 800px)').addEventListener('change', closeMenu)
menu.hidden = false
$('#language').hidden = false

let currentSearch = location.search
$('#language').onclick = () => {
  const next = t('ko', 'en')
  translate(next)
  try { localStorage.setItem('jihoop-lang', next) } catch {}
  const url = new URL(location.href)
  if (url.searchParams.has('lang')) {
    url.searchParams.set('lang', next)
    history.replaceState(history.state, '', url)
    currentSearch = location.search
  }
}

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

function goalPosition(all) {
  if (all || !editor.selectionStart) return true
  const prefix = editor.value.slice(0, editor.selectionStart).split('\n')
  return {line: prefix.length, column: new TextEncoder().encode(prefix.at(-1)).length + 1}
}

function execute(view = false) {
  if (running) return runner.stop()
  clearCheck()
  const check = Boolean(view) || checking()
  if (!check && !describeInput()) {
    inputPanel.open = true
    stdin.focus()
    return finish($('#input-help').textContent, '', true)
  }
  finish(check ? t('Checking…', '검사 중…') : t('Compiling…', '컴파일 중…'))
  running = true
  controls()
  const source = course.active && !view ? course.start() : editor.value
  const request = {source, name: current, mode: check ? 'check' : 'run', goals: view}
  if (projects.has(current)) request.project = projects.get(current)
  if (!check && !inputPanel.hidden && stdin.value) request.stdin = stdin.value
  runner.start(request, data => {
    if (data.stopped) return finish(t('Stopped.', '중지했습니다.'))
    if (data.timeout) return finish(t('Stopped after 10 seconds.', '10초가 지나 중지했습니다.'), '', true)
    checked = !data.error && !data.status
    let column
    if (data.error === 1) {
      const header = data.output.match(/^([^\n]+):(\d+):(\d+): error: /m)
      if (header) {
        // Look up the compiler's code beside the caret, independent of the wording.
        hintCode = data.output.match(/^  \| .*\n  \| [ \t]*\^ \[(JH\d{4})\]$/m)?.[1] || ''
        if (header[1] === current) {
          failedLine = Number(header[2])
          column = Number(header[3])
        } else {
          const notes = data.output.matchAll(/^([^\n]+):(\d+):\d+: note: while checking /gm)
          for (const [, file, line] of notes) {
            if (file === current) { failedLine = Number(line); break }
          }
        }
      }
    }
    if (course.active && !view) {
      data.output = course.grade(data, failedLine, hintCode)
      if (failedLine > editor.value.split('\n').length) {
        failedLine = 0
        hintCode = ''
      }
    }
    if (column && failedLine && hintCode) {
      data.output = corrections.review(current, course.program(), data.output, hintCode, failedLine, column)
    }
    showFailure()
    proofPanel()
    if (view) {
      const empty = t('Place the cursor on a tactic or Shift-click Goals for all steps.',
        '전술에 커서를 놓거나 Shift를 누른 채 목표를 클릭해 모든 단계를 확인하세요.')
      return finish(data.output || empty, data.error ? '' : t('Checked', '검사 통과'), data.error)
    }
    if (checked && contracts[current]) return finish(t('✓ Check passed.', '✓ 검사를 통과했습니다.'))
    if (check && !data.error) return finish(t('✓ Type check passed.', '✓ 타입 검사를 통과했습니다.'))
    const status = data.status == null ? '' : 'exit ' + data.status
    finish(data.output || (data.error ? t('Could not start the compiler.', '컴파일러를 시작할 수 없어요.') : ''), status, data.error || data.status)
  })
}
run.onclick = () => execute()
goals.onclick = event => execute(goalPosition(event.shiftKey))
editor.onkeydown = e => {
  if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
    e.preventDefault()
    execute(e.shiftKey && !goals.hidden ? goalPosition(false) : false)
  }
}
stdin.onkeydown = editor.onkeydown
stdin.oninput = () => {
  runner.stop()
  clearCheck()
  if (describeInput()) finish(edited())
  else finish($('#input-help').textContent, '', true)
}
editor.oninput = () => {
  runner.stop()
  if (course.active) course.edit()
  else drafts.set(current, editor.value)
  highlight()
  clearCheck(true)
  finish(edited())
}

function showSource(filename, source, sample = '') {
  runner.stop()
  current = 'examples/' + filename
  inputPanel.hidden = course.active || checking()
  inputPanel.open = !inputPanel.hidden && Boolean(sample)
  stdin.value = inputPanel.hidden ? '' : sample
  describeInput()
  $('#filename').textContent = filename.split('/').pop()
  editor.value = source
  editor.disabled = run.disabled = false
  editor.setSelectionRange(0, 0)
  editor.scrollTop = editor.scrollLeft = 0
  highlight()
  clearCheck(true)
  finish(edited())
}

function select(button) {
  if (!sources) return
  if (course.active) course.close()
  examples.forEach(el => el.setAttribute('aria-pressed', String(el === button)))
  if (button) moreExamples.value = ''
  const filename = exampleFile(button?.dataset.file ?? moreExamples.value)
  const path = 'examples/' + filename
  const sample = button ? '' : moreExamples.selectedOptions[0].dataset.stdin
  showSource(filename, drafts.get(path) ?? sources[path].trimEnd(), sample)
  if (sample && !drafts.has(current)) {
    finish(t('Change the input or press Run to try the sample.', '입력값을 바꾸거나 바로 실행을 눌러 보세요.'))
  } else if (!drafts.has(current)) execute()
}

// Resolve bookmarks against the menu, including on Back and Forward. Never
// rerun the current file or reset its input for a language-only change.
function openExample() {
  if (!sources) return
  const name = query().get('example')
  const option = [...moreExamples.options].find(o => o.value === name && !o.disabled)
  const button = option ? null : [...examples].find(b => b.dataset.file === name) || examples[0]
  if (current === 'examples/' + exampleFile(button?.dataset.file ?? option.value)) return
  if (option) moreExamples.value = option.value
  select(button)
}

function chooseExample(name) {
  if (!sources) return
  const url = new URL(location.href)
  url.searchParams.set('lang', document.documentElement.lang)
  url.searchParams.set('example', name)
  url.hash = 'playground'
  if (location.href !== url.href) history.pushState(history.state, '', url)
  currentSearch = location.search
  openExample()
}
examples.forEach(button => { button.onclick = () => chooseExample(button.dataset.file) })
moreExamples.onchange = () => chooseExample(moreExamples.value)
$('#restore').onclick = () => {
  if (course.active) return course.edit(true)
  drafts.delete(current)
  select($('#examples [aria-pressed=true]'))
}

function navigate() {
  if (course.requested) {
    const hash = location.hash
    course.open().catch(() => {
      if (location.hash !== hash) return
      runner.stop()
      finish(t('Could not load the exercises. Try the examples or reload.', '실습을 불러올 수 없어요. 예제를 선택하거나 새로고침해 주세요.'), '', true)
    })
  } else if (location.hash === '#playground' || !location.hash) {
    openExample()
  }
}
// A history entry with a different query can change both the active language
// and the lesson number without dispatching hashchange.
window.addEventListener('popstate', () => {
  if (location.search === currentSearch) return
  currentSearch = location.search
  const next = initialLanguage()
  if (document.documentElement.lang !== next) translate(next)
  if (course.requested) navigate()
  else openExample()
})
window.addEventListener('hashchange', navigate)
navigate()
fetch('examples.json').then(r => r.json()).then(files => {
  sources = files
  moreExamples.disabled = false
  if (!course.requested) openExample()
}).catch(() => {
  if (!course.active) finish(t('Could not load examples. Reload to retry.', '예제를 불러올 수 없어요. 새로고침해 주세요.'), '', true)
})

// A failed download must leave live checks usable.
fetch('proofs.json').then(r => r.json()).then(data => {
  reports = data
  proofPanel()
}).catch(() => {})
