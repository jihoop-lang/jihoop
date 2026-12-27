// The terminal and the browser use compiler/learn/course.jhp. Only the
// worker evaluates code. Returning to a draft never runs it automatically.
function createCourse({editor, t, showSource}) {
  const $ = selector => document.querySelector(selector)
  const steps = $('#steps')
  const feedback = $('#feedback')
  const next = $('#next')
  let lessons, current, index, result, following, mismatch
  const sets = new Map()
  let chapter, prefix, passed, drafts

  function requested() {
    return location.hash === '#learn' || location.hash === '#challenges'
  }

  function save(key, value) {
    try {
      if (value == null) sessionStorage.removeItem(prefix + key)
      else sessionStorage.setItem(prefix + key, value)
    } catch {}
  }

  function read(key) {
    try { return sessionStorage.getItem(prefix + key) } catch { return null }
  }

  function initialize(hash) {
    chapter = hash
    prefix = chapter === '#learn' ? 'jihoop-lesson-v1-' : 'jihoop-festival-v1-'
    const set = sets.get(hash)
    lessons = set.lessons
    if (!set.drafts) {
      set.passed = new Set()
      set.drafts = new Map()
      lessons.forEach((lesson, i) => {
        const code = read(i)
        if (code != null) set.drafts.set(i, code)
        if (read('done-' + i) === 'yes') set.passed.add(i)
      })
      const saved = Number(read('step'))
      set.index = Number.isInteger(saved) && lessons[saved] ? saved : 0
    }
    passed = set.passed
    drafts = set.drafts
    index = set.index
    steps.replaceChildren()
    lessons.forEach((lesson, i) => {
      const button = document.createElement('button')
      button.textContent = i + 1
      button.onclick = () => choose(i)
      steps.append(button)
    })
  }

  function progress() {
    steps.ariaLabel = t('Steps · completed ', '실습 · 완료 ') + passed.size + '/' + lessons.length
    lessons.forEach((lesson, i) => {
      const step = steps.children[i]
      step.title = step.ariaLabel = (i + 1) + '. ' + t(...lesson.title) +
        (passed.has(i) ? t(' · completed', ' · 완료') : '')
      step.classList.toggle('done', passed.has(i))
      step.setAttribute('aria-current', i === index ? 'step' : 'false')
    })
  }

  function renderFeedback() {
    feedback.hidden = !result
    if (!result) return
    const success = result === 'success'
    feedback.classList.toggle('success', success)
    const complete = passed.size === lessons.length
    $('#verdict').textContent = success
      ? complete ? t('All steps complete!', '모든 단계를 마쳤어요!') : t('You got it!', '맞았어요!')
      : t('Try again.', '다시 해 볼까요?')
    $('#explanation').textContent = {
      success: t(...current.why),
      mismatch: t('Compare line ' + mismatch + ' with the target output.', '실행 결과의 ' + mismatch + '번째 줄을 목표 출력과 비교해 보세요.'),
      probe: t('Check this extra case too.', '이 경우에도 같은 규칙이 적용되는지 확인하세요.') +
        ' ' + current.probe + (current.extra ? ' → ' + current.extra.trimEnd() : ''),
      error: t('Fix the first error above, then try again.', '위에 나온 첫 오류를 고친 뒤 다시 시도해 보세요.'),
      hole: t('Change the ? to a tactic, then check again.', '?를 전술로 바꾸고 다시 검사해 보세요.')
    }[result]
    next.hidden = !success || complete
    $('#next-set').hidden = !success || !complete || chapter !== '#learn'
    $('#graduate').hidden = !success || !complete
    if (!next.hidden) {
      following = (index + 1) % lessons.length
      while (passed.has(following)) following = (following + 1) % lessons.length
      next.textContent = t('Step ' + (following + 1), (following + 1) + '단계') + ' · ' + t(...lessons[following].title) + ' →'
    }
  }

  function render() {
    if (!current) return
    progress()
    $('#lesson-title').textContent = t(...current.title)
    $('#task').textContent = t(...current.task)
    $('#hint p').textContent = t(...current.hint)
    $('#answer pre').textContent = current.before + current.answer + current.after
    $('#lesson-edit code').textContent = current.start
    $('#target-label').textContent = current.proof ? t('Goal', '목표') : t('Target output', '목표 출력')
    $('#target').textContent = current.proof ? t('Proof accepted', '증명 통과') : current.expected.trimEnd()
    renderFeedback()
  }

  function mode(active) {
    $('#lesson').hidden = !active
    $('#catalog').hidden = active
    $('#practice').setAttribute('aria-current', active && chapter === '#learn' ? 'location' : 'false')
    $('#challenges').setAttribute('aria-current', active && chapter === '#challenges' ? 'location' : 'false')
    $('#browse').setAttribute('aria-current', active ? 'false' : 'location')
    $('#playground').classList.toggle('learning', active)
    feedback.hidden = true
    result = null
  }

  function choose(i) {
    current = lessons[i]
    index = i
    sets.get(chapter).index = i
    save('step', i)
    $('#hint').open = $('#answer').open = false
    mode(true)
    render()
    const name = chapter === '#learn' ? 'step-' : 'challenge-'
    showSource(name + (i + 1) + '.jhp', drafts.get(i) ?? current.before + current.start + current.after)
  }

  next.onclick = () => {
    choose(following)
    $('#lesson-title').focus()
  }

  $('#lesson-edit').onclick = () => {
    const {before, after, start} = current
    const text = editor.value
    editor.focus()
    // Select the edited expression as long as the surrounding code still fits.
    if (text.startsWith(before) && text.endsWith(after) && text.length >= before.length + after.length) {
      editor.setSelectionRange(before.length, text.length - after.length)
    } else {
      const at = text.indexOf(start)
      if (at !== -1) editor.setSelectionRange(at, at + start.length)
    }
    editor.scrollIntoView({block: 'nearest'})
  }

  function mark(ok) {
    if (ok) passed.add(index)
    else passed.delete(index)
    save('done-' + index, ok ? 'yes' : null)
    progress()
  }

  function edit(reset = false) {
    mark(false)
    result = null
    feedback.hidden = true
    if (reset) {
      drafts.delete(index)
      save(index, null)
      choose(index)
    } else {
      drafts.set(index, editor.value)
      save(index, editor.value.length <= 65536 ? editor.value : null)
    }
  }

  // The extra calls check a different input. Hide their output on the
  // happy path and explain the appended source if it fails.
  function grade(data, errorLine, code) {
    const ok = !data.error && data.status === (current.proof ? null : 0)
    const expected = current.expected + current.extra
    const output = data.output || ''
    if (ok && output === expected) result = 'success'
    else if (errorLine > editor.value.split('\n').length) result = 'probe'
    else if (!ok) result = current.proof && code === 'JH1009' ? 'hole' : 'error'
    else if (current.extra && output.startsWith(current.expected)) result = 'probe'
    else result = 'mismatch'
    let shown = output
    if (ok && current.extra && result !== 'probe') {
      const last = output.lastIndexOf('\n', output.length - 2)
      if (last >= 0) shown = output.slice(0, last + 1)
    }
    if (result === 'mismatch') {
      const actual = shown.split('\n')
      const target = current.expected.split('\n')
      mismatch = 1
      while (mismatch < target.length && actual[mismatch - 1] === target[mismatch - 1]) mismatch++
    }
    mark(result === 'success')
    renderFeedback()
    return shown
  }

  function program() {
    return current?.probe ? editor.value + '\n' + current.probe : editor.value
  }

  return {
    get active() { return Boolean(current) },
    get checking() { return current?.proof },
    get requested() { return requested() },
    async open() {
      const hash = location.hash
      if (!sets.has(hash)) {
        const file = hash === '#challenges' ? 'challenges.json' : 'lessons.json'
        const data = await fetch(file).then(r => r.json())
        if (!sets.has(hash)) sets.set(hash, {lessons: data})
      }
      if (location.hash !== hash || (current && chapter === hash)) return
      if (chapter !== hash) initialize(hash)
      choose(index)
    },
    close() {
      current = null
      mode(false)
    },
    start() {
      result = null
      feedback.hidden = true
      return program()
    },
    program, edit, grade, render
  }
}
