import os, sys

SRC_ARG = sys.argv[1] if len(sys.argv) > 1 else "BTC_时光机_单文件.html"
OUT_ARG = sys.argv[2] if len(sys.argv) > 2 else "bench_btc_real.html"

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, SRC_ARG)
OUT = os.path.join(ROOT, OUT_ARG)

html = open(SRC, encoding="utf-8").read()

INIT = """<script>
window.__perf0 = performance.now();
window.__long = [];
try {
  new PerformanceObserver(l => { for (const e of l.getEntries()) window.__long.push(e.duration); })
    .observe({ entryTypes: ['longtask'] });
} catch (e) {}
window.__dp0 = performance.now();
</script>
"""
html = html.replace('<script>window.BTCFUT_DATA=', INIT + '<script>window.BTCFUT_DATA=', 1)

END_DATA = """</script>
<script>
window.__dp1 = performance.now();
</script>
<script>
const SYMBOLS"""
html = html.replace('</script>\n<script>\nconst SYMBOLS', END_DATA, 1)

MAIN = """<script>
let __drawCalls = 0;
try {
  const proto = CanvasRenderingContext2D.prototype;
  for (const m of ['fillRect', 'strokeRect', 'stroke', 'fill', 'fillText', 'moveTo', 'lineTo', 'beginPath', 'setTransform', 'clearRect', 'arc', 'drawImage', 'createLinearGradient', 'createRadialGradient']) {
    if (typeof proto[m] === 'function') {
      const orig = proto[m];
      proto[m] = function (...a) { __drawCalls++; return orig.apply(this, a); };
    }
  }
} catch (e) {}
async function benchReport() {
  const R = { size_mb: (document.documentElement.outerHTML.length / 1048576).toFixed(1) };
  R.data_parse_ms = (window.__dp1 - window.__dp0).toFixed(1);
  R.long_total_ms = window.__long.reduce((a, b) => a + b, 0).toFixed(1);
  R.long_count = window.__long.length;
  R.to_setup_ms = (performance.now() - window.__perf0).toFixed(1);
  try {
    const reps = 60;
    let t0 = performance.now();
    for (let k = 0; k < reps; k++) { viewStart = Math.max(0, viewStart - 1); draw(); }
    R.step_draw_avg_ms = ((performance.now() - t0) / reps).toFixed(3);
    t0 = performance.now(); draw();
    R.full_draw_one_ms = (performance.now() - t0).toFixed(3);
    const saved = viewStart;
    viewCount = Math.min(2600, DS.len); viewStart = DS.len - viewCount;
    t0 = performance.now(); draw();
    R.wide_2600_draw_ms = (performance.now() - t0).toFixed(3);
    viewCount = Math.min(50000, DS.len); viewStart = DS.len - viewCount;
    t0 = performance.now(); draw();
    R.wide_50k_draw_ms = (performance.now() - t0).toFixed(3);
    viewCount = Math.min(100000, DS.len); viewStart = DS.len - viewCount;
    t0 = performance.now(); draw();
    R.wide_100k_draw_ms = (performance.now() - t0).toFixed(3);
    viewCount = DS.len; viewStart = 0;
    __drawCalls = 0;
    t0 = performance.now(); draw();
    R.wide_all_draw_ms = (performance.now() - t0).toFixed(3);
    R.wide_all_canvas_calls = __drawCalls;
    viewCount = Math.min(260, DS.len); viewStart = DS.len - viewCount;
    __drawCalls = 0;
    t0 = performance.now(); draw();
    R.default_view_canvas_calls = __drawCalls;
    viewStart = saved;
    // 15m 全量 24 万根（真实卡顿场景）
    await setView(curSym, '15m');
    const len15 = DS.len;
    viewCount = len15; viewStart = 0;
    __drawCalls = 0;
    t0 = performance.now(); draw();
    R.wide_15m_all_draw_ms = (performance.now() - t0).toFixed(3);
    R.wide_15m_all_canvas_calls = __drawCalls;
    R.len15 = len15;
    viewCount = Math.min(260, len15); viewStart = len15 - viewCount;
    __drawCalls = 0;
    t0 = performance.now(); draw();
    R.view15_260_canvas_calls = __drawCalls;
    R.view15_260_draw_ms = (performance.now() - t0).toFixed(3);
    t0 = performance.now(); draw();
    R.restore_draw_ms = (performance.now() - t0).toFixed(3);
  } catch (e) { R.bench_err = String(e); }
  console.log('BENCH size_mb=' + R.size_mb);
  console.log('BENCH data_parse_ms=' + R.data_parse_ms);
  console.log('BENCH long_total_ms=' + R.long_total_ms);
  console.log('BENCH long_count=' + R.long_count);
  console.log('BENCH to_setup_ms=' + R.to_setup_ms);
  console.log('BENCH step_draw_avg_ms=' + R.step_draw_avg_ms);
  console.log('BENCH full_draw_one_ms=' + R.full_draw_one_ms);
  console.log('BENCH wide_2600_draw_ms=' + R.wide_2600_draw_ms);
  console.log('BENCH wide_50k_draw_ms=' + R.wide_50k_draw_ms);
  console.log('BENCH wide_100k_draw_ms=' + R.wide_100k_draw_ms);
  console.log('BENCH wide_all_draw_ms=' + R.wide_all_draw_ms);
  console.log('BENCH wide_all_canvas_calls=' + R.wide_all_canvas_calls);
  console.log('BENCH default_view_canvas_calls=' + R.default_view_canvas_calls);
  console.log('BENCH restore_draw_ms=' + R.restore_draw_ms);
  console.log('BENCH len15=' + R.len15);
  console.log('BENCH wide_15m_all_draw_ms=' + R.wide_15m_all_draw_ms);
  console.log('BENCH wide_15m_all_canvas_calls=' + R.wide_15m_all_canvas_calls);
  console.log('BENCH view15_260_draw_ms=' + R.view15_260_draw_ms);
  console.log('BENCH view15_260_canvas_calls=' + R.view15_260_canvas_calls);
  if (R.bench_err) console.log('BENCH err=' + R.bench_err);
}
window.addEventListener('load', () => { setTimeout(benchReport, 1500); });
</script>
"""
i = html.rfind('</body>')
assert i != -1
html = html[:i] + MAIN + '</body>' + html[i + len('</body>'):]
open(OUT, "w", encoding="utf-8").write(html)
print("bench written:", OUT, "%.1f MB" % (os.path.getsize(OUT) / 1048576))
