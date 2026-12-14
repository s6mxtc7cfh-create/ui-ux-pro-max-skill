// usage: node render.cjs <startFrame> <endFrame> <out.mp4> [fps] [fmt]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
(async () => {
  const [s, e, out, fpsA, fmtA] = process.argv.slice(2);
  const fps = +(fpsA || 30), fmt = fmtA || 'png';
  const b = await chromium.launch({ args: ['--disable-gpu-vsync', '--force-color-profile=srgb'] });
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2 });
  p.on('pageerror', er => console.error('PAGEERROR', er.message));
  await p.goto('file://' + path.resolve(__dirname, 'index.html'));
  await p.evaluate(() => window.READY);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', fmt === 'png' ? 'png' : 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '14', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
    '-x264-params', 'keyint=60:min-keyint=60', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const t0 = Date.now();
  for (let f = +s; f < +e; f++) {
    await p.evaluate(t => window.renderAt(t), f / fps);
    const buf = await p.screenshot(fmt === 'png' ? { type: 'png' } : { type: 'jpeg', quality: 95 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if ((f - s) % 100 === 0) console.log(`[${s}-${e}] frame ${f} ${((Date.now() - t0) / 1000 / (f - s + 1)).toFixed(2)}s/f`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await b.close();
  console.log('done', out, ((Date.now() - t0) / 1000).toFixed(0) + 's');
})();
