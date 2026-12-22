// 这些信号用于定位需要看图的地方，不能推断画面有没有美感。
const fs = require('node:fs')
const path = require('node:path')

function readPlan(args) {
  if (!args.length) return null
  if (args.length !== 2 || args[0] !== '--compare') throw Error('可选参数 --compare 路径.json')
  const plan = JSON.parse(fs.readFileSync(args[1], 'utf8'))
  const { at, a, b, later } = plan
  const clicks = list => Array.isArray(list) && list.every(v => typeof v === 'string' && v.trim())
  if (!Number.isFinite(at) || at < 0 || !clicks(a) || !clicks(b) ||
      JSON.stringify(a) === JSON.stringify(b) || !Array.isArray(later) || !later.length ||
      !later.every((t, i) => Number.isFinite(t) && t > (i ? later[i - 1] : at)))
    throw Error('对照需要起始秒 at、两组不同的点击选择器 a 和 b，以及递增的后续秒数 later')
  return plan
}

// 在作品页面执行。按真实投影大小统计文字，忽略隐藏场景与折叠内容。
function inspectLayout() {
  const screen = innerWidth * innerHeight
  let boxes = 0, chars = 0, small = 0
  function visible(r) {
    return r.width && r.height && r.bottom > 0 && r.right > 0 && r.left < innerWidth && r.top < innerHeight
  }
  for (const el of document.body.querySelectorAll('*')) {
    if (!(el instanceof HTMLElement) || !el.offsetWidth || !el.offsetHeight) continue
    const r = el.getBoundingClientRect()
    if (!visible(r) || (el.checkVisibility && !el.checkVisibility({opacityProperty:true, visibilityProperty:true}))) continue
    const s = getComputedStyle(el)
    const area = r.width * r.height / screen
    if (area > .018 && area < .65 && parseFloat(s.borderTopLeftRadius) > 0 &&
        (s.boxShadow !== 'none' || parseFloat(s.borderTopWidth) > 0)) boxes++
    const size = parseFloat(s.fontSize) * r.height / el.offsetHeight
    for (const node of el.childNodes) {
      if (node.nodeType !== Node.TEXT_NODE) continue
      const n = node.data.replace(/\s/g, '').length
      chars += n
      if (size < 11) small += n
    }
  }
  return { boxes, chars, small }
}

function warnings(frames) {
  const results = []
  const panels = frames.filter(f => f.boxes >= 3)
  if (panels.length >= 2 && panels.length >= frames.length / 2)
    results.push('第 ' + panels.map(f => f.scene).join('、') + ' 幕密集使用独立面板。缩小总览，检查是否反复用卡片排版代替场景。')
  const small = frames.filter(f => f.small >= 30 && f.small > f.chars * .35)
  if (small.length)
    results.push('第 ' + small.map(f => f.scene).join('、') + ' 幕较多文字显示不足 11px。检查实机可读性，尤其是整页缩放。')
  return results
}

// 在独立空白页拼图，每一行对应同一幕或同一后续时刻。
async function sheet(context, dir, label, name, rows, titles, rowNames) {
  const page = await context.newPage()
  const w = label === 'phone' ? 210 : 404
  const h = Math.round(w * page.viewportSize().height / page.viewportSize().width)
  const cols = titles.length
  const perPage = Math.max(1, Math.floor(2500 / (h + 28)))
  try {
    for (let start = 0; start < rows.length; start += perPage) {
      const group = rows.slice(start, start + perPage)
      const files = group.flatMap(row => row.map(key => {
        const file = path.join(dir, label + '-' + key + '.png')
        return 'data:image/png;base64,' + fs.readFileSync(file, 'base64')
      }))
      const image = await page.evaluate(async ({files,w,h,cols,start,titles,rowNames}) => {
        const canvas = document.createElement('canvas')
        canvas.width = cols * (w + 4)
        canvas.height = (h + 28) * files.length / cols
        const ctx = canvas.getContext('2d')
        ctx.fillStyle = '#17191e'
        ctx.fillRect(0, 0, canvas.width, canvas.height)
        ctx.font = '14px sans-serif'
        ctx.fillStyle = '#fff'
        ctx.imageSmoothingQuality = 'high'
        for (let i = 0; i < files.length; i++) {
          const img = new Image()
          img.src = files[i]
          await img.decode()
          const col = i % cols, row = Math.floor(i / cols)
          const x = col * (w + 4) + 2, y = row * (h + 28)
          const tag = rowNames?.[start + row] ?? ('第 ' + (start + row + 1) + ' 幕')
          ctx.fillText(tag + '  ' + titles[col], x + 4, y + 18)
          ctx.drawImage(img, x, y + 25, w, h)
        }
        return canvas.toDataURL('image/jpeg', .91).split(',')[1]
      }, { files, w, h, cols, start, titles, rowNames })
      const suffix = start ? '-' + (1 + start / perPage) : ''
      fs.writeFileSync(path.join(dir, label + '-' + name + suffix + '.jpg'), Buffer.from(image,'base64'))
    }
  } finally { await page.close() }
}

async function compare(page, plan, label, shot) {
  if (plan.later.at(-1) > await page.evaluate(() => window.show.read().duration))
    throw Error('对照时刻超出片长，请用全片秒数')
  const paths = []
  for (const branch of ['a', 'b']) {
    await page.evaluate(t => { window.show.reset(); window.show.seek(t) }, plan.at)
    for (const selector of plan[branch]) {
      const target = page.locator(selector)
      try {
        if (label === 'phone') await target.tap({timeout:5000})
        else await target.click({timeout:5000})
      } catch (err) {
        const message = err.message.split('\n')
        const blocker = message.find(line => line.includes('intercepts pointer events'))
        throw Error('路径 ' + branch.toUpperCase() + ' 未能操作 ' + selector + '，' +
          (blocker ? '请检查遮挡 ' + blocker.trim() : message[0]))
      }
    }
    if (await page.evaluate(() => window.show.read().playing))
      throw Error('操作后仍在自动推进，请检查接手逻辑')
    const images = []
    for (const [i, time] of [plan.at, ...plan.later].entries()) {
      if (i) await page.evaluate(t => window.show.seek(t), time)
      const key = 'choice-' + branch + '-' + i
      images.push({key, bytes: await shot(key)})
    }
    paths.push(images)
  }
  return {
    rows: paths[0].map((a,i) => [a.key, paths[1][i].key]),
    identical: plan.later.filter((_,i) => paths[0][i+1].bytes.equals(paths[1][i+1].bytes))
  }
}

module.exports = { readPlan, inspectLayout, warnings, sheet, compare }
