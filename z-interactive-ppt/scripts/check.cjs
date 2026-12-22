#!/usr/bin/env node
// Run on a trusted, self-contained presentation. Never navigate to outside URLs.
const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')
const { pathToFileURL } = require('node:url')
const review = require('./review.cjs')

async function main() {
  const [file, dir, ...args] = process.argv.slice(2)
  if (!file || !dir) throw Error('用法：node check.cjs 成品.html 截图目录 [--compare 路径.json]')
  const plan = review.readPlan(args)
  const url = pathToFileURL(fs.realpathSync(file)).href
  let playwright
  try {
    playwright = require(require.resolve('playwright', { paths: [process.cwd(), __dirname] }))
  } catch {
    throw Error('未找到 Playwright，请在已安装 Playwright 的项目中运行，或配置 NODE_PATH')
  }
  fs.mkdirSync(dir, { recursive: true })
  const browser = await playwright.chromium.launch({
    headless: true,
    executablePath: process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH || undefined
  })
  const errors = new Set()
  try {
    for (const [label, width, height] of [['desktop', 1440, 810], ['phone', 390, 844]]) {
      const context = await browser.newContext({
        viewport: { width, height }, hasTouch: label === 'phone',
        offline: true, serviceWorkers: 'block'
      })
      const page = await context.newPage()
      page.setDefaultTimeout(15000)
      page.on('pageerror', e => errors.add(label + ' ' + e.message))
      page.on('console', m => {
        if (m.type() === 'error') errors.add(label + ' ' + m.text().slice(0, 200))
      })
      page.on('request', r => {
        if (!/^(data|blob|about):/.test(r.url()) && r.url().split('#')[0] !== url)
          errors.add(label + ' 外部依赖 ' + r.url().split('?')[0].slice(0, 160))
      })
      await page.goto(url)
      await page.evaluate(async () => {
        await document.fonts.ready
        await Promise.all([...document.images].map(img => img.decode()))
      })
      async function shot(name) {
        await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => r()))))
        await page.evaluate(async () => {
          const transitions = document.getAnimations().filter(a => a instanceof CSSTransition)
          if (transitions.length) await Promise.race([
            Promise.allSettled(transitions.map(a => a.finished)), new Promise(r => setTimeout(r, 800))
          ])
        })
        if (await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 2))
          errors.add(label + '/' + name + ' 页面横向溢出')
        return page.screenshot({ path: path.join(dir, label + '-' + name + '.png') })
      }
      await shot('open')
      const count = await page.evaluate(() => {
        const s = window.show
        if (!['read','seek','go','reset','play','pause'].every(k => typeof s?.[k] === 'function')) return 0
        s.reset()
        s.seek(s.read().duration)
        const n = s.read().index + 1
        s.reset()
        return n
      })
      const frames = [], rows = []
      if (count) {
        const initial = await page.evaluate(() => window.show.read().values)
        for (let i = 0; i < count; i++) {
          await page.evaluate(n => window.show.go(n), i)
          await shot('enter-' + (i + 1))
          const info = await page.evaluate(() => {
            const s = window.show
            const f = s.read()
            s.seek(f.time + f.seconds / 2)
            const { index, p, playing } = s.read()
            return { index, p, playing, nearEnd: f.time + f.seconds - Math.min(.28, f.seconds * .1) }
          })
          assert(info.index === i && Math.abs(info.p - .5) < 1e-5 && !info.playing)
          await shot('scene-' + (i + 1))
          frames.push({scene: i + 1, ...await page.evaluate(review.inspectLayout)})
          await page.evaluate(t => window.show.seek(t), info.nearEnd)
          await shot('exit-' + (i + 1))
          rows.push(['enter-', 'scene-', 'exit-'].map(prefix => prefix + (i + 1)))
        }
        await page.evaluate(() => window.show.seek(window.show.read().duration))
        assert(await page.evaluate(() => window.show.read().ended))
        await shot('end')
        await page.evaluate(() => { window.show.reset(); window.show.play() })
        await page.waitForFunction(() => window.show.read().time > 0)
        const paused = await page.evaluate(() => { window.show.pause(); return window.show.read().time })
        await page.waitForTimeout(100)
        assert.equal(await page.evaluate(() => window.show.read().time), paused)
        await page.evaluate(() => window.show.reset())
        assert.deepEqual(await page.evaluate(() => window.show.read().values), initial)
        await review.sheet(context, dir, label, 'overview', rows, ['开头','中段','换场前'])
        const warnings = review.warnings(frames)
        for (const message of warnings) console.warn(label, '需复查', message)
        if (plan) {
          try {
            const result = await review.compare(page, plan, label, shot)
            const times = ['操作后', ...plan.later.map(t => t + ' 秒')]
            await review.sheet(context, dir, label, 'choices', result.rows, ['A','B'], times)
            if (result.identical.length) {
              const msg = '两条路径后续画面完全相同（秒）' + result.identical.join('、')
              if (result.identical.length === plan.later.length) errors.add(label + ' ' + msg)
              else console.warn(label, msg)
            }
          } catch (err) { errors.add(label + ' ' + err.message) }
        }
      } else {
        const first = {scene: 1, ...await page.evaluate(review.inspectLayout)}
        for (const message of review.warnings([first])) console.warn(label, '首屏需复查', message)
        if (plan) errors.add(label + ' 自定义播放器不支持 --compare，请手动对照')
      }
      console.log(label, count ? count + ' 幕，播放和定位已查' : '已截首屏，需手动检查自定义播放')
      await context.close()
    }
  } finally { await browser.close() }
  if (errors.size) throw Error([...errors].join('\n'))
  console.log('离线检查结束。' + (plan
    ? '请打开 overview 和 choices 对照图，核实差异是否改变了内容。'
    : '尚未验证选择的后果。请查看截图并用 --compare 或手动测试两条路径。'))
}
main().catch(e => { console.error(e.message); process.exitCode = 1 })
