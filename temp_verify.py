import os
base = r'c:\Users\Administrator\WorkBuddy\20260728022756'
html = open(os.path.join(base, 'BTC_时光机_单文件.html'), encoding='utf-8').read()
# Inject verification script that will console.log VOL bar stats
inj = """<script>
window.addEventListener('load', () => {
  setTimeout(async () => {
    try {
      await setView('BTC', '15m');
      viewCount = DS.len; viewStart = 0;
      // Wrap fillRect to measure VOL bar heights
      const orig = ctx.fillRect.bind(ctx);
      let maxVolH = 0, volH = 0, totalBars = 0;
      ctx.fillRect = (x, y, w, h) => {
        if (h > 0) {
          totalBars++;
          if (h > maxVolH) maxVolH = h;
        }
        return orig(x, y, w, h);
      };
      draw();
      ctx.fillRect = orig; // restore
      const H = canvas.clientHeight;
      console.log('RESULT totalBars=' + totalBars + ' maxVolH=' + maxVolH.toFixed(1) + ' canvasH=' + H + ' PASS=' + (maxVolH <= H));
    } catch(e) {
      console.log('ERROR ' + e.message);
    }
  }, 2000);
});
</script>"""
i = html.rfind('</body>')
out = os.path.join(base, '_verify.html')
open(out, 'w', encoding='utf-8').write(html[:i] + inj + html[i:])
print('written', os.path.getsize(out))
