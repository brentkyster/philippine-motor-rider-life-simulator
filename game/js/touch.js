// Scrolling by finger, worked out here instead of by the browser: on an upright phone the game is turned a quarter,
// and browsers then read an up-and-down swipe as a sideways one and refuse to scroll. Also a tap arrow as a second way.
const canY = e => e.scrollHeight > e.clientHeight + 2 && /auto|scroll/.test(getComputedStyle(e).overflowY), canX = e => e.scrollWidth > e.clientWidth + 2 && /auto|scroll/.test(getComputedStyle(e).overflowX);
const up = (e, f) => { for (; e && e.nodeType === 1 && e !== document.body; e = e.parentElement) if (f(e)) return e; return null; };
let g = null, raf = 0, block = 0; const now = () => performance.now();
addEventListener('touchstart', e => { cancelAnimationFrame(raf); if (e.touches.length !== 1) { g = null; return; } const t = e.touches[0]; g = { x: t.clientX, y: t.clientY, px: t.clientX, py: t.clientY, el: e.target, ax: 0, v: 0, t: now() }; }, { passive: true });
addEventListener('touchmove', e => {
  if (!g || e.touches.length !== 1) return; const t = e.touches[0], dx = t.clientX - g.x, dy = t.clientY - g.y;
  if (!g.ax) { if (Math.hypot(dx, dy) < 7) return; const Y = up(g.el, canY), X = up(g.el, canX); g.s = Math.abs(dy) >= Math.abs(dx) ? Y : X; g.ax = g.s ? (g.s === Y && Math.abs(dy) >= Math.abs(dx) ? 'y' : 'x') : '-'; g.px = t.clientX; g.py = t.clientY; }
  if (g.ax === '-') return; if (e.cancelable) e.preventDefault(); const d = g.ax === 'y' ? g.py - t.clientY : g.px - t.clientX, n = now(), dt = Math.max(1, n - g.t); g.s[g.ax === 'y' ? 'scrollTop' : 'scrollLeft'] += d; g.v = g.v * .6 + d / dt * .4; g.t = n; g.px = t.clientX; g.py = t.clientY; block = n + 350;
}, { passive: false });
const end = () => { if (!g || !g.s) { g = null; return; } const { s, ax } = g; let v = now() - g.t > 90 ? 0 : g.v, l = now(), acc = 0; block = now() + 350; g = null; const go = () => { const n = now(), dt = Math.min(40, n - l); l = n; acc += v * dt; const w = Math.trunc(acc); acc -= w; s[ax === 'y' ? 'scrollTop' : 'scrollLeft'] += w; v *= Math.pow(.996, dt); if (Math.abs(v) > .03) raf = requestAnimationFrame(go); }; if (Math.abs(v) > .05) raf = requestAnimationFrame(go); };
addEventListener('touchend', end, { passive: true }); addEventListener('touchcancel', end, { passive: true });
addEventListener('click', e => { if (now() < block) { e.stopPropagation(); e.preventDefault(); } }, true); // a swipe is not a tap

const b = document.createElement('button'); b.id = 'more'; b.hidden = true; b.innerHTML = '<svg viewBox="0 0 24 24"><path d="M5 9l7 7 7-7"/></svg>'; document.body.append(b); let cur = null;
b.onclick = () => { if (!cur) return; const e = b.classList.contains('up'); cur.scrollBy({ top: e ? -cur.scrollHeight : cur.clientHeight * .7, behavior: 'smooth' }); };
const look = () => { if (!document.body.classList.contains('touch')) return; cur = ['.crd', '#pz .bd', '.dlg .bd', '#phone .body', '#full .step'].map(s => document.querySelector(s)).find(e => e && e.offsetParent !== null && e.clientHeight || e && getComputedStyle(e).position === 'fixed') || null; if (!cur || cur.scrollHeight - cur.clientHeight < 30) { b.hidden = true; return; } const r = cur.getBoundingClientRect(), left = cur.scrollHeight - cur.clientHeight - cur.scrollTop, mid = cur.matches('#phone .body,#pz .bd,.dlg .bd'); b.hidden = false; b.classList.toggle('up', left < 16); b.setAttribute('aria-label', left < 16 ? 'Pataas' : 'Pababa'); b.style.left = (mid ? r.left + r.width / 2 - 23 : r.right - 58) + 'px'; b.style.top = Math.min(innerHeight - 50, r.bottom - (mid ? 26 : 58)) + 'px'; };
setInterval(look, 200);
