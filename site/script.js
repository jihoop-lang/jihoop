// Add Script examples to the shared Folio editors before folio.js runs.
// The same highlighter serves the homepage and the two manuals.
;(() => {
  for (const block of document.querySelectorAll('.folio-block[data-lang="jhps"]')) {
    block.dataset.mode = 'run'
    block.dataset.project = 'script'
  }

  const keywords = new Set([
    'import', 'pub', 'as', 'fn', 'let', 'var', 'if', 'else', 'while', 'for', 'in',
    'break', 'continue', 'return', 'yield', 'try', 'catch', 'throw'
  ])
  const tokens = new RegExp([
    /(?<comment>^#![^\n]*|\/\/[^\n]*|\/\*[\s\S]*?\*\/)/,
    /(?<str>`[^`]*`?|b?"(?:\\.|[^"\\\n])*"?|b?'(?:\\.|[^'\\\n])*'?)/,
    /(?<num>0[xX][\da-fA-F_]+|0[bB][01_]+|0[oO][0-7_]+|(?:\d[\d_]*(?:\.\d[\d_]*)?|\.\d[\d_]*)(?:[eE][+-]?\d[\d_]*)?)/,
    /(?<name>[_\p{XID_Start}]\p{XID_Continue}*)/u
  ].map(pattern => pattern.source).join('|'), 'gu')

  const native = FolioJihoop.highlight
  FolioJihoop.highlight = (text, target) => {
    if (!target.closest('[data-lang="jhps"]')) return native(text, target)
    const fragment = document.createDocumentFragment()
    let start = 0
    let previous
    for (const match of text.matchAll(tokens)) {
      const {name} = match.groups
      let kind
      if (name === undefined) kind = match.groups.comment ? 'comment' : match.groups.str ? 'str' : 'num'
      else if (keywords.has(name) || (name === 'from' && previous === 'yield' &&
               /^[ \t]+$/.test(text.slice(start, match.index)))) kind = 'kw'
      else if (name === 'true' || name === 'false' || name === 'null') kind = 'num'
      else if (text[match.index + name.length] === '(') kind = 'fn'
      else continue
      const span = document.createElement('span')
      span.className = kind
      previous = match[0]
      span.textContent = match[0]
      fragment.append(text.slice(start, match.index), span)
      start = match.index + match[0].length
    }
    fragment.append(text.slice(start))
    target.replaceChildren(fragment)
  }
})()
