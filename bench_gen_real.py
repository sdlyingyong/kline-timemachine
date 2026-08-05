import os, re, gzip, io, json

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "BTC_时光机_单文件.html")
OUT = os.path.join(ROOT, "bench_btc_real.html")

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
function benchReport() {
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
    viewStart = saved;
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
  console.log('BENCH restore_draw_ms=' + R.restore_draw_ms);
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

for label, path in (("BEFORE", "BTC_时光机_单文件_old.html"), ("AFTER", "BTC_时光机_单文件.html")):
    if not os.path.exists(path):
        continue
    data = open(path, "rb").read()
    gz = gzip.compress(data, 9)
    print("%s raw=%.1fMB gzip=%.1fMB" % (label, len(data) / 1048576, len(gz) / 1048576))
    for mbps in (10, 50):
        sec = len(gz) * 8 / (mbps * 1e6)
        print("   gzip @%dMbps 下载约 %.1fs" % (mbps, sec))
