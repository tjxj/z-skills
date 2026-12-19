/* 可选的播放时钟。不给作品添加 DOM、配色、字体或动画。 */
(function (global) {
  "use strict";
  global.createShow = function createShow({ scenes, initial = {}, draw, keys = true }) {
    if (!Array.isArray(scenes) || !scenes.length || typeof draw !== "function") {
      throw new TypeError("需要场景列表和 draw 函数");
    }
    const byId = new Map();
    let duration = 0;
    const cues = scenes.map(({ id, seconds }, index) => {
      if (typeof id !== "string" || !id.trim() || byId.has(id) ||
          !Number.isFinite(seconds) || seconds <= 0) {
        throw new TypeError("每幕需要唯一的 id 和正数秒数");
      }
      byId.set(id, index);
      const start = duration;
      duration += seconds;
      return { id, start, seconds };
    });
    const original = structuredClone(initial);
    let values = structuredClone(original);
    const motion = global.matchMedia("(prefers-reduced-motion: reduce)");
    let time = 0, running = false, raf = null, origin = 0;
    const clamp = (n, lo, hi) => Math.min(hi, Math.max(lo, n));

    function read() {
      let index = 0;
      while (index + 1 < cues.length && cues[index + 1].start <= time) index++;
      const { id, start, seconds } = cues[index];
      return { id, index, seconds, time, duration, t: time - start,
        p: time === duration ? 1 : clamp((time - start) / seconds, 0, 1),
        playing: running, ended: time === duration, reduced: motion.matches,
        values: structuredClone(values) };
    }
    function render() { draw(read()); }
    function stop() {
      if (raf !== null) cancelAnimationFrame(raf);
      raf = null;
      running = false;
    }
    function tick(now) {
      raf = null;
      if (!running) return;
      time = clamp((now - origin) / 1000, time, duration);
      if (time >= duration) stop();
      render();
      if (running && raf === null) raf = requestAnimationFrame(tick);
    }
    function play() {
      if (running) return;
      if (time >= duration) time = 0;
      origin = performance.now() - time * 1000;
      running = true;
      raf = requestAnimationFrame(tick);
      render();
    }
    function pause() { stop(); render(); }
    function seek(second) {
      if (!Number.isFinite(second)) throw new TypeError("时间必须是有限数字");
      stop();
      time = clamp(second, 0, duration);
      render();
    }
    function go(target) {
      const i = typeof target === "string" ? byId.get(target) : target;
      if (!Number.isInteger(i) || !cues[i]) throw new RangeError("没有这个场景");
      seek(cues[i].start);
    }
    function prev() { go(Math.max(0, read().index - 1)); }
    function next() {
      const i = read().index + 1;
      if (i < cues.length) go(i);
      else seek(duration);
    }
    function set(patch) {
      const update = structuredClone(patch);
      stop();
      values = { ...values, ...update };
      render();
    }
    function reset() { values = structuredClone(original); seek(0); }
    function onKey(e) {
      if (e.defaultPrevented || e.isComposing || e.repeat || e.altKey || e.metaKey || e.ctrlKey ||
          e.shiftKey || e.target.isContentEditable ||
          e.target.closest?.("input,textarea,select,audio,video,[role=slider],[data-own-keys]") ||
          (e.key === " " && e.target.closest?.("button,a,[role=button]")) ||
          document.querySelector("dialog[open]")) return;
      if (!["ArrowLeft", "ArrowRight", " ", "Home", "End"].includes(e.key)) return;
      const action = ({ ArrowLeft: prev, ArrowRight: next,
        " ": running ? pause : play, Home: () => seek(0), End: () => seek(duration) })[e.key];
      if (typeof action === "function") { e.preventDefault(); action(); }
    }
    function visibility() { if (document.hidden && running) pause(); }
    function dispose() {
      stop();
      document.removeEventListener("keydown", onKey);
      document.removeEventListener("visibilitychange", visibility);
      motion.removeEventListener("change", render);
    }
    render();
    if (keys) document.addEventListener("keydown", onKey);
    document.addEventListener("visibilitychange", visibility);
    motion.addEventListener("change", render);
    return { play, pause, seek, go, prev, next, set, reset, render, read, dispose };
  };
})(window);
