const root = document.documentElement
const button = document.querySelector('.theme')
const ko = root.lang === 'ko'
function theme(dark) {
  root.dataset.theme = dark ? 'dark' : 'light'
  button.setAttribute('aria-label', dark ? (ko ? '밝은 테마' : 'Light theme') : (ko ? '어두운 테마' : 'Dark theme'))
}
theme(root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches)
button.hidden = false
button.onclick = () => {
  theme(root.dataset.theme !== 'dark')
  try { localStorage.setItem('jihoop-theme', root.dataset.theme) } catch {}
}

for (const link of document.querySelectorAll('.folio-locale, .folio-brand, .try, a[href^="https://jihoop-lang.github.io/jihoop/?"]')) {
  if (link.search.startsWith('?example=') || link.search.startsWith('?lang=')) {
    const target = new URL(document.querySelector('.try').href)
    target.search = link.search
    if (link.hash) target.hash = link.hash
    link.href = target.href
    // Explicit language links apply to this visit without saving a preference.
    if (target.searchParams.has('lang')) continue
  }
  link.addEventListener('click', () => {
    // The homepage has one URL for both languages, including its playground.
    try { localStorage.setItem('jihoop-lang', link.hreflang || root.lang) } catch {}
  })
}

// Published bookmarks into chapters shared with the old combined manual.
function followBookmark() {
  let id
  try { id = decodeURIComponent(location.hash.slice(1)) } catch { return }
  if (!id || document.getElementById(id)) return
  const page = document.body.dataset.page
  const book = project => 'https://jihoop-lang.github.io/' + project + '/docs/' + (ko ? 'ko/' : '')
  function move(chapter, project = 'libmath') {
    location.replace(book(project) + chapter + location.search + location.hash)
  }
  if (page === 'README.md') {
    if (id === (ko ? '타입과-증명' : 'types-and-proofs')) {
      location.replace(ko ? '#jihoop-커널' : '#jihoop-kernel')
    } else if (id === (ko ? '수학' : 'mathematics')) move('')
  } else if (page === 'api.md') {
    if (id === 'stdscript') location.replace('../script/' + location.search + location.hash)
    if (id.startsWith('libmath') || id === (ko ? '증명-찾기' : 'finding-proofs')) move('api/')
  } else if (page === 'bootstrap.md' && id === (ko ? '독립적인-수학-검증' : 'independent-mathematical-checks')) {
    move('tests/')
  } else if (page === 'cubical.md') {
    move('univalence/')
  } else if (['families.md', 'hit.md', 'nested.md', 'inductive.md'].includes(page)) {
    move(page.slice(0, -3) + '/')
  }
}
followBookmark()
