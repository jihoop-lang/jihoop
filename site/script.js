// Add Script examples to the shared Folio editors before folio.js runs.
// The same highlighter serves the homepage and the two manuals.
;(() => {
  for (const block of document.querySelectorAll('.folio-block[data-lang="jhps"]')) {
    block.dataset.mode = 'run'
    block.dataset.project = 'script'
  }

  const tokens = new RegExp([
    /(?<comment>^#![^\n]*|\/\/[^\n]*|\/\*[\s\S]*?\*\/)/,
    /(?<str>`[^`]*`?|b?"(?:\\.|[^"\\\n])*"?|b?'(?:\\.|[^'\\\n])*'?)/,
    /(?<kw>\b(?:import|pub|as|fn|let|var|if|else|while|for|in|break|continue|return|try|catch|throw)\b)/,
    /(?<num>\b(?:true|false|null|0[xX][\da-fA-F_]+|0[bB][01_]+|0[oO][0-7_]+)\b|(?:\b\d[\d_]*(?:\.\d[\d_]*)?|\.\d[\d_]*)(?:[eE][+-]?\d[\d_]*)?)/,
    /(?<fn>\b[A-Za-z_]\w*(?=\())/
  ].map(pattern => pattern.source).join('|'), 'g')

  const native = FolioJihoop.highlight
  FolioJihoop.highlight = (text, target) => {
    if (!target.closest('[data-lang="jhps"]')) return native(text, target)
    const fragment = document.createDocumentFragment()
    let start = 0
    for (const match of text.matchAll(tokens)) {
      const span = document.createElement('span')
      span.className = Object.keys(match.groups).find(name => match.groups[name] !== undefined)
      span.textContent = match[0]
      fragment.append(text.slice(start, match.index), span)
      start = match.index + match[0].length
    }
    fragment.append(text.slice(start))
    target.replaceChildren(fragment)
  }
})()
