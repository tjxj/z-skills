# 可选工具

`assets/stage.js` 只提供时钟和选择记录。它不创建按钮、不接管视觉设计、不联网。已有时钟的项目可跳过。下文用 `SKILL` 代表本技能目录的路径，命令按实际位置填写。

## 一份源稿

在可写的项目目录新建 UTF-8 HTML。在主脚本前独占一行写 `<!-- z-stage -->`，打包后它会被替换成普通内联脚本。声明语言、字符集、视口和标题，先创建场景对象及控件，再启动时钟。以下只是接线示意，场景名称、时间和控件都随项目设计。

```html
<!-- z-stage -->
<script>
const show = createShow({
  scenes: [{ id: "compare", seconds: 8 }, { id: "result", seconds: 5 }],
  initial: { offset: null },
  draw(frame) {
    const { id, p, values, reduced } = frame
    const demo = id === "compare" ? 12 * (1 - p) : 0
    const offset = values.offset ?? demo
    // 用同一个 offset 绘制操作对象和后续对比，保留零值。
    paint(id, offset, reduced)
    updateControls(frame)
  }
})
playButton.onclick = () => show.read().playing ? show.pause() : show.play()
slider.oninput = () => show.set({ offset: slider.valueAsNumber })
window.show = show
</script>
```

- `draw` 在创建时就调用一次。此时不要访问还没赋值的 `show`，也不要在绘图函数里再次调用 `set`。按传入的当前时间直接画，不依赖上一帧。需要回放的随机细节用固定种子。
- `read()` 和 `draw` 的参数相同。含当前幕的 `id`、从 0 起的 `index`、秒数 `seconds`、幕内秒 `t`、幕内进度 `p`（0 到 1）、全局秒 `time`、总秒数 `duration`、`playing`、`ended`、`reduced` 和本次选择的副本 `values`。减少动态效果时收起旋转、闪烁和大幅推拉，保留关键信息。
- `play()` 继续播放，播完再按会保留选择从头播放。`pause()` 停住。`go(id)`、`go(index)`、`prev()`、`next()` 和 `seek(全局秒)` 都定位并暂停。场景区间左闭右开，片尾保留最后一幕。`render()` 可在窗口改变大小后重画。`dispose()` 释放监听和时钟。
- `set({字段: 值})` 会暂停并浅合并选择，`reset()` 恢复最初值并回到开场。仅存少量可复制的数值、枚举、文字和标记，媒体放在外面。按下即接手时先暂停，拖动期间捕获指针，松手和取消都清理。把屏幕坐标换算到作品坐标并限制范围。读数、几何、保存的结果都取同一份值。
- 默认左右方向键切幕、空格播放暂停、Home 和 End 到首尾。点击按钮后方向键仍能切幕，空格保留按钮本身的功能。输入框、滑杆、对话框和 `data-own-keys` 内保留原生操作。也可传 `keys: false` 自行处理。用真实按钮提供同等触控操作。切到后台时会暂停。音轨需要自行跟随播放、暂停与定位。
- 手动切幕会停在该幕第 0 秒。第一帧就要能看清这一幕的主要内容。如果想让演讲者每次都停在揭晓答案的位置，把按钮接到对应的 `seek` 时间，或把揭晓动作放在上一幕的尾部。
- 选择默认只在本次打开有效。需要保存时提供清晰的主动导出动作。导出 HTML 时把必要数据当 JSON 嵌入干净的原稿，转义小于号，重开后还原画面。不要复制输入表单、临时路径、令牌或整段交互记录。

## 离线打包

把样式和程序直接写入源稿。需要嵌入资源时，在属性或 CSS 中写 `src="{{asset:media/封面.webp}}"` 或 `url("{{asset:fonts/title.woff2}}")`。只能引用源稿所在目录或其子目录中的普通媒体文件。只打包核对过、允许分发的资源。矢量图可用内联 SVG。第三方库需预先本地打包并保留授权声明。

```bash
python3 "$SKILL/scripts/pack.py" src/show.html output/show.html
```

使用 Python 3.9+ 标准库。脚本只处理上述两类标记，不会替你下载库、识别所有外链或改写模块导入。总是预览打包后的文件。需要更新已有成品可用 `--replace`，保留原稿。

## 实际检查

1. 把成品单独放在空目录，断网打开。在桌面和窄屏分别检查开头、中段、结尾。打开浏览器控制台确认没有报错。自动检查可在已安装 Playwright 和 Chromium 的环境运行下面的命令。
2. 用真实按钮或拖动改变值，检查中途暂停、跨幕变化以及重置。自动检查不会判断审美、语义正确性或自定义操作，须另外操作和看图。
3. 要录制影片时，隐藏操控层，固定画幅并等字体、图片和模型就绪。每次按 `show.seek(帧号 / 帧率)` 跳到该帧，等画面完成后取图。独立的 CSS 动画和音视频也要同步到该时刻。合成后检查时长、总帧数和音轨。

```bash
node "$SKILL/scripts/check.cjs" output/show.html checks
```

检查工具从当前工作目录、脚本位置或 NODE_PATH 解析 Playwright。它在禁止联网的浏览器中打开作品，生成桌面和手机截图。使用了 `window.show` 时还会检查每幕定位、播放、暂停、首尾和重置。仅对可信的本地作品运行。
