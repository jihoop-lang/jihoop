// Read a single structured suggestion from an actual compiler error. The
// diagnostic and edit columns count UTF-8 bytes. Textarea offsets count
// UTF-16 code units. Decline edits at a partial scalar or outside the draft.
function suggestedEdit(source, output, code, row, column) {
  const matches = [...output.matchAll(/^  \+ ([1-9]\d{0,7}):([1-9]\d{0,7}) \| (.{1,520})$/gm)]
  if (matches.length !== 1 || source.length > 1048576) return
  const [raw, lineText, columnText, label] = matches[0]
  const line = Number(lineText), col = Number(columnText)
  const lines = source.split('\n')
  if (row < 1 || row > lines.length || line > lines.length) return
  const offset = (line, col, canAppend = false) => {
    const text = lines[line - 1].replace(/\r$/, '')
    const bytes = new TextEncoder().encode(text)
    if (col < 1 || col > bytes.length + Number(canAppend) || (bytes[col - 1] & 192) === 128) return -1
    const prefix = new TextDecoder('utf-8', {ignoreBOM: true}).decode(bytes.subarray(0, col - 1))
    return lines.slice(0, line - 1).reduce((n, s) => n + s.length + 1, 0) + prefix.length
  }
  const insert = code === 'JH1018' && label.startsWith('insert ')
  const start = offset(line, col, insert || code === 'JH1010')
  const error = offset(row, column)
  if (start < 0 || error < 0) return

  // Only allow the compiler's small edit vocabulary. Never turn a prose
  // message, a quoted source line or an arbitrary insertion into an edit.
  const first = source.startsWith('#!') ? 2 : 1
  if (code === 'JH1010' && line === first && col === 1 && label.length <= 256) {
    const members = label.match(/^import std\.[a-z_][a-z0-9_]* \{ ([A-Za-z_]\w*)(?:, [A-Za-z_]\w*){0,7} \}$/)
    if (members && source.startsWith(members[1], error)) {
      const newline = lines[0].endsWith('\r') ? '\r\n' : '\n'
      return {raw, line, label, start, before: '', after: label + newline}
    }
  }
  if (insert) {
    const after = {'(': ')', '[': ']', '{': '}'}[source[error]]
    if (after && start > error && label === 'insert ' + after) {
      return {raw, line, label, start, before: '', after}
    }
    return
  }
  if (start !== error && !(code === 'JH1002' && start < error)) return
  const parts = label.split(' → ')
  if (parts.length !== 2) return
  const [before, after] = parts
  if (!source.startsWith(before, start) || before === after) return
  const name = s => /^[_\p{XID_Start}][_\p{XID_Continue}]*$/u.test(s)
  const closer = c => c?.length === 1 && ')]}'.includes(c)
  const valid = {
    JH1001: name(before) && name(after),
    JH1002: before === 'let' && after === 'var',
    JH1004: before === '=' && after === '==',
    JH1005: (before === '&' || before === '|') && after === before + before,
    JH1009: before === '?' && (name(after) || after === 'exact?' || after === '{ exact? }'),
    JH1010: name(before) && (name(after) ||
      (after.endsWith('.' + before) && name(after.slice(0, -before.length - 1)))),
    JH1018: closer(before) && closer(after[0]) && before !== after[0] &&
      (after.length === 1 || after.slice(1) === before),
    JH1035: name(before) && after.startsWith(before + ': []') && name(after.slice(before.length + 4)),
    JH1039: ['length', 'size', 'length()', 'size()', 'len()'].includes(before) && after === 'len',
    JH1045: name(after) && before === after + '()'
  }
  if (valid[code] === true) return {raw, line, label, start, before, after}
}

function createCorrections({editor, t, goToLine}) {
  const region = document.querySelector('.repairs')
  const apply = document.querySelector('#fix')
  const undo = document.querySelector('#undo-fix')
  const reviewer = FolioJihoop.runner('worker.js')
  let pending, offered, previous

  function render() {
    region.setAttribute('aria-busy', pending ? 'true' : 'false')
    apply.hidden = !offered
    undo.hidden = !previous
    if (!offered) return
    apply.querySelector('span').textContent = t('Apply', '적용')
    apply.querySelector('code').textContent = offered.label
    apply.title = t('This edit passed the checker. Run the program separately.',
      '수정한 코드가 검사를 통과했어요. 실행은 직접 할 수 있어요.')
  }

  function clear(discardUndo = false) {
    pending = offered = null
    reviewer.stop()
    if (discardUndo) previous = null
    render()
  }

  // Keep the original error visible during the check. Only the user may
  // apply or run the result. Include the exercise's hidden checks, if any.
  function review(name, program, output, code, row, column) {
    const source = editor.value
    if (!program.startsWith(source)) return output
    const edit = suggestedEdit(source, output, code, row, column)
    if (!edit) return output
    const {start, before, after} = edit
    const draft = source.slice(0, start) + after + source.slice(start + before.length)
    pending = edit
    render()
    reviewer.start({name, mode: 'check', source: draft + program.slice(source.length)}, result => {
      if (pending !== edit) return
      pending = null
      if (result.error === 0 && result.status === null && editor.value === source) {
        offered = {...edit, source, draft}
      }
      render()
    })
    return output.replace(edit.raw + '\n', '')
  }

  function change(edit, reverting) {
    if (!edit || editor.value !== (reverting ? edit.draft : edit.source)) return clear(true)
    const from = reverting ? edit.after : edit.before
    const to = reverting ? edit.before : edit.after
    editor.setRangeText(to, edit.start, edit.start + from.length)
    editor.dispatchEvent(new Event('input', {bubbles: true}))
    goToLine(edit.line)
    editor.setSelectionRange(edit.start, edit.start + to.trimEnd().length)
    if (!reverting) previous = edit
    render()
  }

  apply.onclick = () => change(offered, false)
  undo.onclick = () => change(previous, true)
  return {clear, render, review}
}
