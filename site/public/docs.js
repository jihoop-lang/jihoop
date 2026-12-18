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
