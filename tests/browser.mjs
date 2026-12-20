// Browser smoke test against a local preview or the published Pages site.
import assert from 'node:assert/strict'
import { createRequire } from 'node:module'

const { chromium } = createRequire(import.meta.url)('playwright-core')

const base = process.env.BASE || 'http://127.0.0.1:4177/'
const browser = await chromium.launch(process.env.CHROME ? {executablePath: process.env.CHROME} : {channel: 'chrome'})
const errors = []
try {
  const p = await browser.newPage({
    locale: 'en-US', colorScheme: 'light', viewport: {width: 1440, height: 960},
    permissions: ['clipboard-write', 'clipboard-read']
  })
  p.setDefaultTimeout(30000)
  const find = sel => p.locator(sel)
  const requests = []
  p.on('pageerror', e => errors.push(e.message))
  p.on('response', r => { if (r.status() >= 400) errors.push(r.url() + ' ' + r.status()) })
  p.on('request', r => requests.push(r.url()))
  async function visit(path) {
    const r = await p.goto(base + path)
    if (r) assert.equal(r.status(), 200, path)
    await p.evaluate(() => document.fonts.ready)
    assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), path)
  }
  async function activate(block, result = 'success') {
    await block.locator('.folio-go').click()
    const el = block.locator('.folio-output[aria-busy="false"]')
    await el.waitFor({state: 'visible'})
    const out = await el.innerText()
    assert.equal(await el.getAttribute('data-state'), result, out)
    return out
  }

  await visit('docs/start/')
  assert.equal(await find('.katex').count(), 2)
  assert.equal(await find('textarea').count(), 3)
  assert(!requests.some(path => /jihoop\.wasm|lib\.json|worker\.js|katex\.min\.js|search\.json/.test(path)))
  const first = find('[data-mode=run]').first()
  const code = first.locator('textarea')
  const saved = await code.inputValue()
  assert.equal(await activate(first), 'green')
  assert(requests.some(url => url.endsWith('worker.js')))
  await code.fill(saved.replace('tick(Red)', 'tick(Amber)'))
  await p.keyboard.press('Control+Enter')
  await first.locator('[data-state=success]').waitFor()
  assert.equal(await first.locator('.folio-output').innerText(), 'red')
  await first.locator('[aria-label="Copy code"]').click()
  assert.equal(await p.evaluate(() => navigator.clipboard.readText()), await code.inputValue())
  await first.locator('.folio-reset').click()
  assert.equal(await code.inputValue(), saved)
  assert(await first.locator('.folio-output').isHidden())

  const proof = find('[data-mode=check]').first()
  assert.match(await activate(proof), /Type check passed/)
  const statement = await proof.locator('textarea').inputValue()
  await proof.locator('textarea').fill(statement.replace('    refl', ''))
  assert.match(await activate(proof, 'error'), /unsolved goal/)
  await proof.locator('.folio-reset').click()
  assert.match(await activate(proof), /passed/)
  await code.fill('fn main() { while true {} }')
  await first.locator('.folio-go').click()
  await first.locator('button.busy').click()
  assert.equal(await first.locator('.folio-output').innerText(), 'Stopped.')
  console.log('Lazy loading, edit, run, reset, copy, check, diagnostics and stop passed')

  await visit('docs/modules/')
  const switches = find('[data-mode=run]').last()
  const keywords = await switches.locator('.kw').allTextContents()
  for (const word of ['pub', 'module', 'import', 'open']) assert(keywords.includes(word), word)
  assert.equal(await activate(switches), 'red\non')
  const pointed = proof.locator('textarea')
  assert.match(await activate(proof), /Type check passed/)
  await pointed.fill((await pointed.inputValue()).replace('Pointed[Bool](true)', 'Pointed(false)'))
  assert.match(await activate(proof, 'error'), /refl endpoints differ/)
  console.log('Module highlighting, module instances and opaque member identity passed')


  await visit('?example=kernel#playground')
  await p.waitForFunction(() => document.querySelector('#output').textContent.includes('Type check passed'))
  assert.equal(await find('#run span').innerText(), 'Check')
  await find('#editor').fill((await find('#editor').inputValue()).replace(', false)', ', true)'))
  await find('#run').click()
  await find('#output.error').waitFor()
  await find('#restore').click()
  await p.waitForFunction(() => document.querySelector('#output').textContent.includes('Type check passed'))
  console.log('Kernel playground, proof failure and reset passed')

  await visit('docs/start/#check-every-starting-color')
  await find('.theme').click()
  await find('.folio-locale').click()
  await p.waitForURL(url => decodeURIComponent(url.href).endsWith('/docs/ko/start/#모든-출발-색에서-확인하기'))
  assert.equal(await find('html').getAttribute('data-theme'), 'dark')
  assert.equal(await find('html').getAttribute('lang'), 'ko')
  assert.match(await activate(proof), /통과/)
  await p.keyboard.press('/')
  const search = find('.folio-query input')
  await search.fill('커널 문법')
  const selected = find('.folio-results .selected')
  await selected.waitFor()
  assert.match(await selected.getAttribute('href'), /kernel\//)
  await p.keyboard.press('ArrowDown')
  await p.keyboard.press('ArrowUp')
  await p.keyboard.press('Enter')
  await p.waitForURL('**/docs/ko/kernel/**')
  await p.keyboard.press('Control+k')
  await search.fill('copy_bytes')
  await selected.waitFor()
  await p.waitForFunction(() => document.querySelector('.folio-results .selected strong')?.textContent === 'copy_bytes')
  await p.keyboard.press('Enter')
  await p.waitForURL('**/docs/ko/api/std/bytes/#copy_bytes')
  await p.waitForFunction(() => document.querySelector('.folio-rail [aria-current]')?.textContent === 'copy_bytes')
  assert.match(await find('#copy_bytes .folio-source').getAttribute('href'), /lib\/std\/bytes.jhp#L\d+$/)
  await find('.folio-locale').click()
  await p.waitForURL('**/docs/api/std/bytes/#copy_bytes')
  await find('.folio-search').click()
  await search.fill('noSuchDocument839564')
  await p.waitForFunction(() => document.querySelector('dialog p').textContent.startsWith('No matches'))
  await p.keyboard.press('Escape')
  await find('dialog').waitFor({state: 'hidden'})
  console.log('Locale, translated anchors, theme, keyboard search, API and source links passed')

  await p.setViewportSize({width: 390, height: 844})

  await visit('docs/ko/api/std/mod/')
  const io = find('.folio-imports li').filter({hasText: '@std/io.jhp'})
  assert(await io.isVisible())
  assert.deepEqual(await io.locator('code').allTextContents(), ['pub', 'as io'])
  await io.locator('a').click()
  await p.waitForURL('**/docs/ko/api/std/io/')
  assert.equal(await find('.folio-block code').first().textContent(), 'import "@std/io.jhp" *')
  await visit('docs/ko/start/')
  assert(await find('.folio-menu nav').isHidden())
  await find('.folio-menu summary').click()
  await find('.folio-menu a[href="../packages/"]').click()
  await p.waitForURL('**/docs/ko/packages/')
  for (const project of ['local', 'release']) {
    const block = find('[data-project=' + project + ']')
    assert.equal(await activate(block), '42')
  }
  await visit('docs/ko/kernel/')
  assert.match(await activate(proof), /통과/)
  await find('.folio-brand').click()
  await p.waitForURL(base)
  assert.equal(await find('html').getAttribute('lang'), 'ko')
  await find('#language').click()
  await visit('?example=modules/switch#playground')
  await p.waitForFunction(() => document.querySelector('#status')?.textContent === 'exit 0')
  assert.equal(await find('#filename').innerText(), 'switch.jhp')
  assert.equal(await find('#output').innerText(), 'red\non\n')
  await find('#language').click()
  assert((await find('.hero .primary').getAttribute('href')).includes('docs/ko/start/'))
  await find('[data-ko-href]').click()
  await p.waitForURL(url => decodeURIComponent(url.href).endsWith('/docs/ko/packages/#애플리케이션-만들기'))
  await p.goBack()
  await find('.hero .primary').click()
  await p.waitForURL('**/docs/ko/start/')
  console.log('Mobile navigation, local and pinned Git projects, kernel proof and homepage playground passed')

  // Intercept the other projects so a preview can check bookmarks offline.
  const bookmarks = await browser.newPage()
  await bookmarks.route(/^https:\/\/jihoop-lang\.github\.io\/(libmath|jihoop-script)\//, route =>
    route.fulfill({status: 200, contentType: 'text/html', body: 'Moved'}))
  for (const [obsolete, target] of [
    ['docs/#mathematics', 'libmath/docs/#mathematics'],
    ['docs/ko/api/#증명-찾기', 'libmath/docs/ko/api/#증명-찾기'],
    ['docs/api/#stdscript', 'jihoop-script/docs/api/#stdscript'],
    ['docs/ko/api/#libmathgeometry', 'libmath/docs/ko/api/#libmathgeometry'],
    ['docs/bootstrap/#independent-mathematical-checks', 'libmath/docs/tests/#independent-mathematical-checks'],
    ['docs/ko/hit/#감김수', 'libmath/docs/ko/hit/#감김수'],
    ['docs/cubical/#what-the-proof-establishes', 'libmath/docs/univalence/#what-the-proof-establishes'],
    ['docs/ko/script/?from=old#스크립트-실행하기', 'jihoop-script/docs/ko/script/?from=old#스크립트-실행하기'],
    ['docs/api/libmath/category/yoneda/#yonedabeta', 'libmath/docs/api/libmath/category/yoneda/#yonedabeta'],
    ['?example=script/top.jhps#playground', 'jihoop-script/?example=script/top.jhps#playground'],
    ['?example=yoneda#playground', 'libmath/?example=yoneda#playground']
  ]) {
    await bookmarks.goto(base + obsolete, {waitUntil: 'commit'})
    await bookmarks.waitForURL(url => decodeURIComponent(url.href) === 'https://jihoop-lang.github.io/' + target)
  }
  await bookmarks.goto(base + 'docs/ko/#타입과-증명')
  await bookmarks.waitForURL(url => decodeURIComponent(url.hash) === '#jihoop-커널')
  assert(await bookmarks.locator('#jihoop-커널').isVisible())
  console.log('Moved chapters, sections, API pages and playground bookmarks passed')

  const plain = await browser.newPage({javaScriptEnabled: false, viewport: {width: 375, height: 810}})
  await plain.goto(base + 'docs/ko/start/')
  assert.equal(await plain.locator('.katex math').count(), 2)
  assert.equal(await plain.locator('textarea').count(), 0)
  assert.equal(await plain.locator('.folio-block[data-mode=check] code').count(), 1)
  assert(await plain.locator('.folio-menu nav').isVisible())
  assert(await plain.locator('.theme').isHidden())
  for (const chapter of ['start', 'kernel', 'cubical', 'hit', 'nested']) {
    await plain.goto(base + 'docs/ko/' + chapter + '/')
    assert(await plain.locator('article .folio-block').first().isVisible(), chapter)
    assert.equal(await plain.locator('.folio-diagram, [data-lang="diagram"]').count(), 0, chapter)
  }
  assert.deepEqual(errors, [])
  console.log('Static reading, proofs, math and navigation work without JavaScript')
} finally {
  if (errors.length) console.log('Browser errors', errors)
  await browser.close()
}
