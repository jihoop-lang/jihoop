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
  assert.equal(await find('.folio-flow').evaluate(el => getComputedStyle(el).flexDirection), 'row')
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

  await visit('docs/cardinal/')
  assert.equal(await activate(first), '10')
  assert.match(await activate(find('[data-mode=check]').last()), /Type check passed/)
  await visit('?example=cardinal#playground')
  await p.waitForFunction(() => document.querySelector('#status')?.textContent === 'exit 0')
  assert.match(await find('#output').innerText(), /missing +1011/)
  console.log('Cardinal diagonal, iterated limit and playground example passed')

  await visit('docs/start/#check-every-starting-color')
  await find('.theme').click()
  await find('.folio-locale').click()
  await p.waitForURL(url => decodeURIComponent(url.href).endsWith('/docs/ko/start/#모든-출발-색에서-확인하기'))
  assert.equal(await find('html').getAttribute('data-theme'), 'dark')
  assert.equal(await find('html').getAttribute('lang'), 'ko')
  assert.match(await activate(proof), /통과/)
  await p.keyboard.press('/')
  const search = find('.folio-query input')
  await search.fill('요네다 보조정리')
  const selected = find('.folio-results .selected')
  await selected.waitFor()
  assert.match(await selected.getAttribute('href'), /yoneda\//)
  await p.keyboard.press('ArrowDown')
  await p.keyboard.press('ArrowUp')
  await p.keyboard.press('Enter')
  await p.waitForURL('**/docs/ko/yoneda/**')
  await p.keyboard.press('Control+k')
  await search.fill('yonedaBeta')
  await selected.waitFor()
  await p.waitForFunction(() => document.querySelector('.folio-results .selected strong')?.textContent === 'yonedaBeta')
  await p.keyboard.press('Enter')
  await p.waitForURL('**/docs/ko/api/libmath/category/yoneda/#yonedabeta')
  await p.waitForFunction(() => document.querySelector('.folio-rail [aria-current]')?.textContent === 'yonedaBeta')
  assert.match(await find('#yonedabeta .folio-source').getAttribute('href'), /lib\/libmath\/category\/yoneda.jhp#L\d+$/)
  await find('.folio-locale').click()
  await p.waitForURL('**/docs/api/libmath/category/yoneda/#yonedabeta')
  await find('.folio-search').click()
  await search.fill('noSuchDocument839564')
  await p.waitForFunction(() => document.querySelector('dialog p').textContent.startsWith('No matches'))
  await p.keyboard.press('Escape')
  await find('dialog').waitFor({state: 'hidden'})
  console.log('Locale, translated anchors, theme, keyboard search, API and source links passed')

  await p.setViewportSize({width: 390, height: 844})
  await visit('docs/ko/derived/')
  assert(await find('.folio-menu nav').isHidden())
  assert(await find('span.folio-math').first().evaluate(node => node.getBoundingClientRect().height < 45))
  await find('.folio-menu summary').click()
  await find('.folio-menu a[href="../packages/"]').click()
  await p.waitForURL('**/docs/ko/packages/')
  for (const project of ['local', 'release']) {
    const block = find('[data-project=' + project + ']')
    assert.equal(await activate(block), '42')
  }
  await visit('docs/ko/derived/')
  assert.match(await activate(proof), /통과/)
  await find('.folio-brand').click()
  await p.waitForURL(base)
  assert.equal(await find('html').getAttribute('lang'), 'ko')
  await find('#language').click()
  await visit('?example=yoneda#playground')
  await p.waitForFunction(() => document.querySelector('#status')?.textContent === 'exit 0')
  assert.equal(await find('#filename').innerText(), 'yoneda.jhp')
  assert.match(await find('#output').innerText(), /^identity +on +off/)
  await find('#language').click()
  assert((await find('.hero .primary').getAttribute('href')).includes('docs/ko/start/'))
  await find('[data-ko-href]').click()
  await p.waitForURL(url => decodeURIComponent(url.href).endsWith('/docs/ko/packages/#애플리케이션-만들기'))
  await p.goBack()
  await find('.hero .primary').click()
  await p.waitForURL('**/docs/ko/start/')
  console.log('Mobile navigation, local and pinned Git projects, derived proof and homepage playground passed')

  const plain = await browser.newPage({javaScriptEnabled: false, viewport: {width: 375, height: 810}})
  await plain.goto(base + 'docs/ko/yoneda/')
  assert.equal(await plain.locator('.katex math').count(), 9)
  assert.equal(await plain.locator('textarea').count(), 0)
  assert.equal(await plain.locator('.folio-block[data-mode=check] code').count(), 5)
  assert(await plain.locator('.folio-menu nav').isVisible())
  assert(await plain.locator('.theme').isHidden())
  for (const [chapter, kind] of [['start', 'flow'], ['cardinal', 'flow'], ['monad', 'square'],
                                 ['hit', 'square'], ['nested', 'tree']]) {
    await plain.goto(base + 'docs/ko/' + chapter + '/')
    await plain.evaluate(() => document.fonts.ready)
    const diagram = plain.locator('.folio-diagram')
    assert(await diagram.locator('.folio-' + kind).isVisible(), chapter)
    assert(await diagram.evaluate(el => el.scrollWidth <= el.clientWidth), chapter)
    if (kind === 'flow') {
      assert.equal(await diagram.locator('.folio-flow').evaluate(el => getComputedStyle(el).flexDirection), 'column')
    } else if (kind === 'square') {
      assert.match(await diagram.getAttribute('aria-label'), /시작점/)
      assert.equal(await diagram.locator('.folio-arrow').count(), 4)
    } else {
      assert.equal(await diagram.locator('li').count(), 4)
      assert.equal(await diagram.locator('li li li > span').innerText(), 'bit')
    }
  }
  assert.deepEqual(errors, [])
  console.log('Static reading, diagrams, proofs, math and navigation work without JavaScript')
} finally {
  if (errors.length) console.log('Browser errors', errors)
  await browser.close()
}
