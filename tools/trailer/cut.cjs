// joins the recorded frames in order, with the Tagalog titles on top. node cut.cjs framesdir outdir [every=1] [scale=1.5]
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'); const [, , F, O, every = '1', dpr = '1.5'] = process.argv, C = require('./cut.json'), font = n => 'data:font/woff2;base64,' + fs.readFileSync(path.join(__dirname, '../../game/fonts', n)).toString('base64');
(async () => {
  fs.mkdirSync(O, { recursive: true }); const b = await chromium.launch(), p = await (await b.newContext({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: +dpr })).newPage();
  await p.setContent(`<style>@font-face{font-family:K;font-weight:800;font-style:italic;src:url(${font('kanit-800i.woff2')})}@font-face{font-family:K;font-weight:600;src:url(${font('kanit-600.woff2')})}
  *{box-sizing:border-box}body{margin:0;width:1280px;height:720px;overflow:hidden;background:#000;color:#fff;font-family:K}img{position:absolute;inset:0;width:100%;height:100%}
  #sh{position:absolute;inset:auto 0 0;height:300px;background:linear-gradient(#0000,#000a)}#cap{position:absolute;left:64px;bottom:50px}.m{overflow:hidden;padding:2px 14px 4px 0}#end .m{padding:2px 14px 4px 12px}
  #ck{font:600 25px/1.15 K;color:#ffc629;font-variant-numeric:tabular-nums}#tx{font:italic 800 58px/1.12 K;text-shadow:0 2px 18px #0008}
  #end{position:absolute;left:690px;top:34px;width:560px;text-shadow:0 2px 22px #0007;display:none}#end h1{font:italic 800 142px/.9 K;margin:0;letter-spacing:-2px}#end h2{font:italic 800 44px/1.1 K;margin:0;color:#ffd75c}#end p{font:600 27px/1.3 K;margin:4px 0 0}#cr{position:absolute;right:76px;bottom:30px;font:600 15px/1.4 K;text-align:right;display:none;text-shadow:0 1px 6px #000a}#fd{position:absolute;inset:0;background:#000;opacity:0}</style>
  <img id="im"><div id="sh"></div><div id="cap"><div class="m"><div id="ck"></div></div><div class="m"><div id="tx"></div></div></div><div id="end"><div class="m"><h1>BROOM</h1></div><div class="m"><h2>Buhay Rider</h2></div><div class="m"><p>Libre. Laruin sa browser<br>ng phone, tablet, o laptop.</p></div></div><div id="cr">Kuha mula mismo sa laro. Mapa © OpenStreetMap contributors.</div><div id="fd"></div>`);
  await p.evaluate(() => document.fonts.ready); await p.evaluate(() => Promise.all(['italic 800 20px K', '600 20px K'].map(f => document.fonts.load(f)))); let n = 0, k = 0;
  for (const s of C) {
    const L = fs.existsSync(`${F}/${s.id}`) ? fs.readdirSync(`${F}/${s.id}`).filter(f => /jpg$/.test(f)).sort() : []; for (let i = 0; i < L.length; i++, n++) {
      if (n % +every) continue; const src = 'data:image/jpeg;base64,' + fs.readFileSync(`${F}/${s.id}/${L[i]}`).toString('base64');
      await p.evaluate(async ([src, s, i, N]) => {
        const $ = q => document.getElementById(q), im = $('im'), o = t => t <= 0 ? 0 : t >= 1 ? 1 : 1 - (1 - t) ** 4, up = (e, t) => e.style.transform = `translateY(${(1 - o(t)) * 105}%)`; im.src = src; await im.decode();
        const E = !!s.end; $('end').style.display = $('cr').style.display = E ? 'block' : 'none'; $('cap').style.display = E ? 'none' : 'block'; $('sh').style.opacity = E ? .35 : 1; $('ck').textContent = s.clock || ''; $('tx').textContent = s.text || ''; up($('ck'), (i + 1) / 7); up($('tx'), (i - 1) / 8);
        if (E) { const q = $('end'); up(q.querySelector('h1'), (i - 1) / 12); up(q.querySelector('h2'), (i - 13) / 10); up(q.querySelector('p'), (i - 26) / 10); $('cr').style.opacity = o((i - 36) / 10); } $('fd').style.opacity = !E && s.id[0] === 'a' ? Math.max(0, 1 - i / 8) : E ? Math.max(0, (i - N + 8) / 8) : 0;
      }, [src, s, i, L.length]); await p.screenshot({ path: `${O}/${String(k++).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 96 });
    }
  } console.log('frames', n, 'written', k); await b.close();
})().catch(e => { console.log('FAIL', e.message.slice(0, 500)); process.exit(1); });
