import io, os
base = r'c:\Users\Administrator\WorkBuddy\20260728022756'
html = open(os.path.join(base, 'BTC_时光机_单文件.html'), encoding='utf-8').read()
inj = """<script>
setTimeout(() => {
  const proto = CanvasRenderingContext2D.prototype;
  const origFR = proto.fillRect;
  let maxVH = 0, volRects = 0, maxY = 0;
  proto.fillRect = function (x, y, w, h) {
    if (w === 1 && h > 0) { // VOL 桶模式柱子宽度为1
      volRects++;
      if (h > maxVH) maxVH = h;
      if (y + h > maxY) maxY = y + h;
    }
    return origFR.apply(this, arguments);
  };
  try {
    setView('BTC', '15m').then(() => {
      viewCount = DS.len; viewStart = 0;
      draw();
      const H = canvas.clientHeight;
      const volTop = mainBot + 8;
      const volBot = H - PAD_B;
      const volH = volBot - volTop;
      console.log('VERIFY volRects=' + volRects + ' maxVH=' + maxVH.toFixed(1) + ' volH=' + volH + ' maxY=' + maxY.toFixed(1) + ' canvasH=' + H + ' ok=' + (maxVH <= volH + 2 && maxY <= volBot + 2));
    }).catch(e => console.log('VERIFY_ERR ' + e));
  } catch (e) { console.log('VERIFY_ERR ' + e); }
}, 1500);
</script>"""
i = html.rfind('</body>')
assert i != -1
out = os.path.join(base, '_vol_test.html')
open(out, 'w', encoding='utf-8').write(html[:i] + inj + html[i:])
print('written', os.path.getsize(out))