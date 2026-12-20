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

for (const link of document.querySelectorAll('.folio-locale, .folio-brand, .try')) {
  link.addEventListener('click', () => {
    // The homepage has one URL for both languages, including its playground.
    try { localStorage.setItem('jihoop-lang', link.hreflang || root.lang) } catch {}
  })
}

// A few chapters now cover the syntax here and the worked proofs in libmath.
const chapter = document.body.dataset.page
const moved = new Set(['families.md', 'hit.md', 'nested.md', 'inductive.md'])
if (location.hash && (moved.has(chapter) || chapter === 'cubical.md')) {
  let id
  try { id = decodeURIComponent(location.hash.slice(1)) } catch {}
  if (id && !document.getElementById(id)) {
    const destination = chapter === 'cubical.md' ? 'univalence' : chapter.slice(0, -3)
    location.replace('https://jihoop-lang.github.io/libmath/docs/' + (ko ? 'ko/' : '') +
      destination + '/' + location.search + location.hash)
  }
}
