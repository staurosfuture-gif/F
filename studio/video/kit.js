// Drawing kit: flat cut-paper warehouse look, all shapes original and drawn in code.
const { createCanvas, GlobalFonts, Path2D } = require('@napi-rs/canvas');
const path = require('path');
for (const f of ['ArchivoSign', 'ArchivoHead', 'ArchivoWide', 'ArchivoText', 'ArchivoNote', 'Mono400', 'Mono500'])
  GlobalFonts.registerFromPath(path.join(__dirname, 'fonts', f + '.ttf'), f);

const W = 1920, H = 1080, FPS = 30;
const C = {
  ink: '#1D1814', paper: '#FFFAF0', mustard: '#F6BB2E', mustardD: '#D79A10', tomato: '#E7502C', tomatoD: '#BE3A1B',
  pine: '#0F5B4A', pineD: '#0A4336', mint: '#BDE4CF', mintD: '#93C7AC', kraft: '#CE9E5F', kraftD: '#A87840', kraftL: '#E3C08A',
  conc: '#E2DCCD', concD: '#C6BEAB', grey: '#8C8375', bun: '#E9B565', bunD: '#CE9142', saus: '#B8391C', sausL: '#D9593A',
};
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, k) => a + (b - a) * k;
const E = {
  lin: x => x, out: x => 1 - Math.pow(1 - x, 3), io: x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2,
  expo: x => x >= 1 ? 1 : 1 - Math.pow(2, -10 * x), in: x => x * x * x,
  back: x => { const c = 1.9; return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2); },
  bounce: x => { const n = 7.5625, d = 2.75; if (x < 1 / d) return n * x * x; if (x < 2 / d) return n * (x -= 1.5 / d) * x + .75; if (x < 2.5 / d) return n * (x -= 2.25 / d) * x + .9375; return n * (x -= 2.625 / d) * x + .984375; },
};
const P = (t, a, d, e = 'out') => E[e](clamp((t - a) / d));

function rr(c, x, y, w, h, r) { r = Math.min(r, Math.abs(w) / 2, Math.abs(h) / 2); c.beginPath(); c.roundRect(x, y, w, h, r); }
function fillRR(c, x, y, w, h, r, col) { rr(c, x, y, w, h, r); c.fillStyle = col; c.fill(); }
function txt(c, s, x, y, font, size, col, al = 'left', base = 'alphabetic', ls = 0) {
  c.font = `${size}px ${font}`; c.letterSpacing = ls + 'px'; c.fillStyle = col; c.textAlign = al; c.textBaseline = base; c.fillText(s, x, y); c.letterSpacing = '0px';
}
function tw(c, s, font, size, ls = 0) { c.font = `${size}px ${font}`; c.letterSpacing = ls + 'px'; const w = c.measureText(s).width; c.letterSpacing = '0px'; return w; }
function wrap(c, s, font, size, max) {
  const out = []; let l = ''; for (const w of s.split(' ')) { const n = l ? l + ' ' + w : w; if (tw(c, n, font, size) > max && l) { out.push(l); l = w; } else l = n; } out.push(l); return out;
}
function at(c, x, y, s, rot, fn) { c.save(); c.translate(x, y); if (rot) c.rotate(rot); c.scale(s, s); fn(c); c.restore(); }
function alpha(c, a, fn) { if (a <= 0) return; c.save(); c.globalAlpha *= clamp(a); fn(c); c.restore(); }

// ---------- price signs ----------
// value: {d:'1', c:'50'} for dollars and cents, or {v:'$5.8', u:'BILLION'} for plain values
function sign(c, x, y, o) {
  const s = o.s ?? 1; if (s <= 0.001) return;
  at(c, x, y, s, o.rot || 0, () => {
    const w = o.w, h = o.h; const sh = o.sh || 'rgba(20,14,8,.22)';
    fillRR(c, -w / 2 + 13, -h / 2 + 15, w, h, 16, sh); fillRR(c, -w / 2, -h / 2, w, h, 16, o.bg || C.paper);
    const ink = o.ink || C.ink; const top = -h / 2;
    let yTop = top + 26;
    if (o.label) {
      const ls = o.ls || 38; txt(c, o.label, 0, top + 30 + ls * .8, 'ArchivoHead', ls, ink, 'center'); yTop = top + 30 + ls * 1.12;
      c.fillStyle = o.rule || C.tomato; c.fillRect(-w / 2 + 34, yTop + 4, w - 68, 7); yTop += 20;
    }
    const bot = h / 2 - (o.sub ? 34 + (o.ss || 30) * 1.05 : 26); const mid = (yTop + bot) / 2, room = bot - yTop;
    if (o.d !== undefined) {
      let size = room / .74 * (String(o.d).includes(',') ? .84 : 1); const width = k => tw(c, '$', 'ArchivoSign', k * .46) + tw(c, o.d, 'ArchivoSign', k) + (o.c ? tw(c, o.c, 'ArchivoSign', k * .46) + k * .05 : 0) + k * .04;
      while (width(size) > w - 70) size *= .97;
      const tot = width(size); let px = -tot / 2; const capY = mid + size * .345; const topY = mid - size * .345;
      txt(c, '$', px, topY + size * .46 * .70, 'ArchivoSign', size * .46, ink); px += tw(c, '$', 'ArchivoSign', size * .46) + size * .04;
      txt(c, o.d, px, capY, 'ArchivoSign', size, ink); px += tw(c, o.d, 'ArchivoSign', size) + size * .05;
      if (o.c) { txt(c, o.c, px, topY + size * .46 * .70, 'ArchivoSign', size * .46, ink); }
    } else if (o.v) {
      let size = (o.u ? room * .70 : room) / .74 * (o.v.includes(',') && !o.sub ? .80 : 1); while (tw(c, o.v, 'ArchivoSign', size) > w - 70) size *= .97;
      const uh = o.u ? (o.us || size * .30) : 0; const block = size * .69 + (o.u ? uh * 1.12 : 0); const y0 = mid - block / 2 + size * .69 - (o.v.includes(',') && !o.sub ? size * .045 : 0);
      txt(c, o.v, 0, y0, 'ArchivoSign', size, ink, 'center'); if (o.u) txt(c, o.u, 0, y0 + uh * 1.08, 'ArchivoHead', uh, ink, 'center');
    }
    if (o.sub) txt(c, o.sub, 0, h / 2 - 34, 'ArchivoText', o.ss || 30, o.subc || '#5E5548', 'center');
  });
}
// ---------- objects ----------
function hotdog(c, x, y, s, rot = 0, tray = true) {
  at(c, x, y, s, rot, () => {
    if (tray) {
      c.fillStyle = 'rgba(20,14,8,.18)'; c.beginPath(); c.moveTo(-392, 42); c.lineTo(418, 42); c.lineTo(352, 178); c.lineTo(-318, 178); c.closePath(); c.fill();
    }
    fillRR(c, -340, -112, 680, 190, 95, C.bunD);                     // back bun
    fillRR(c, -340, -118, 680, 170, 85, C.bun);
    fillRR(c, -420, -76, 840, 128, 64, C.saus);                      // sausage
    fillRR(c, -392, -62, 784, 34, 17, C.sausL);
    fillRR(c, -340, 0, 680, 118, 59, C.bunD); fillRR(c, -340, -8, 680, 112, 56, C.bun); // front bun
    c.lineCap = 'round'; c.lineJoin = 'round';
    for (const [dy, col, lw] of [[7, 'rgba(90,20,6,.35)', 30], [0, '#FFD53F', 28]]) {
      c.beginPath(); for (let i = 0; i <= 120; i++) { const k = i / 120, xx = -345 + 690 * k, yy = -36 + Math.sin(k * Math.PI * 11) * 24 + dy; i ? c.lineTo(xx, yy) : c.moveTo(xx, yy); } c.strokeStyle = col; c.lineWidth = lw; c.stroke();
    }
    if (tray) {
      c.save(); c.beginPath(); c.moveTo(-405, 34); c.lineTo(405, 34); c.lineTo(338, 168); c.lineTo(-338, 168); c.closePath(); c.fillStyle = C.paper; c.fill(); c.clip();
      c.fillStyle = C.pine; for (let i = -9; i < 10; i++) { c.beginPath(); c.moveTo(i * 92, 34); c.lineTo(i * 92 + 42, 34); c.lineTo(i * 92 + 22, 168); c.lineTo(i * 92 - 20, 168); c.closePath(); c.fill(); }
      c.fillStyle = 'rgba(29,24,20,.12)'; c.fillRect(-420, 34, 840, 12); c.restore();
    }
  });
}
function hotdogMini(c, x, y, s) { // cheap version for patterns
  at(c, x, y, s, 0, () => { fillRR(c, -50, -20, 100, 34, 17, C.bun); fillRR(c, -60, -12, 120, 20, 10, C.saus); fillRR(c, -50, 1, 100, 20, 10, C.bunD);
    c.strokeStyle = '#FFD53F'; c.lineWidth = 5; c.lineCap = 'round'; c.beginPath(); for (let i = 0; i <= 24; i++) { const k = i / 24; const xx = -48 + 96 * k, yy = -4 + Math.sin(k * Math.PI * 7) * 4; i ? c.lineTo(xx, yy) : c.moveTo(xx, yy); } c.stroke(); });
}
function cup(c, x, y, s, rot = 0) {
  at(c, x, y, s, rot, () => {
    c.fillStyle = 'rgba(20,14,8,.18)'; c.beginPath(); c.moveTo(-98, -150); c.lineTo(134, -150); c.lineTo(104, 184); c.lineTo(-70, 184); c.closePath(); c.fill();
    c.strokeStyle = C.tomato; c.lineWidth = 20; c.lineCap = 'butt'; c.beginPath(); c.moveTo(20, -150); c.lineTo(44, -290); c.lineTo(112, -318); c.stroke();
    c.save(); c.beginPath(); c.moveTo(-116, -150); c.lineTo(116, -150); c.lineTo(86, 170); c.lineTo(-86, 170); c.closePath(); c.fillStyle = C.paper; c.fill(); c.clip();
    c.fillStyle = C.pine; c.fillRect(-130, -70, 260, 128); c.fillStyle = C.mint; c.fillRect(-130, -42, 260, 14); c.fillRect(-130, 16, 260, 14); c.restore();
    fillRR(c, -132, -176, 264, 36, 12, C.ink);
  });
}
function bill(c, x, y, w, h, col = C.mint, dark = C.pineD, a = 1) {
  c.globalAlpha = a; fillRR(c, x, y, w, h, 5, col); c.strokeStyle = dark; c.lineWidth = Math.max(1.5, h * .05); rr(c, x + h * .11, y + h * .11, w - h * .22, h - h * .22, 3); c.stroke();
  c.beginPath(); c.arc(x + w / 2, y + h / 2, h * .27, 0, 7); c.stroke(); txt(c, '1', x + w / 2, y + h / 2 + h * .15, 'ArchivoSign', h * .42, dark, 'center'); c.globalAlpha = 1;
}
function box(c, x, y, s, o = {}) { // top-left, size
  const col = o.col || C.kraft, d = o.dark || C.kraftD, l = o.light || C.kraftL;
  c.fillStyle = col; c.fillRect(x, y, s, s); c.fillStyle = l; c.fillRect(x + s * .40, y, s * .20, s * .52); c.fillStyle = d; c.fillRect(x, y + s * .93, s, s * .07); c.fillRect(x + s * .12, y + s * .70, s * .24, s * .05);
}
function mcard(c, x, y, s, rot = 0, o = {}) {
  at(c, x, y, s, rot, () => {
    const w = 640, h = 404; fillRR(c, -w / 2 + 14, -h / 2 + 18, w, h, 34, 'rgba(20,14,8,.22)');
    c.save(); rr(c, -w / 2, -h / 2, w, h, 34); c.fillStyle = o.bg || C.pine; c.fill(); c.clip();
    c.fillStyle = o.band || C.mint; c.beginPath(); c.moveTo(-w / 2, 40); c.lineTo(w / 2, -70); c.lineTo(w / 2, 14); c.lineTo(-w / 2, 124); c.closePath(); c.fill();
    c.restore();
    txt(c, 'MEMBER', -w / 2 + 44, -h / 2 + 92, 'ArchivoWide', 58, C.paper);
    fillRR(c, w / 2 - 178, -h / 2 + 40, 134, 156, 14, C.paper); c.save(); rr(c, w / 2 - 178, -h / 2 + 40, 134, 156, 14); c.clip(); c.fillStyle = C.kraft; c.beginPath(); c.arc(w / 2 - 111, -h / 2 + 100, 32, 0, 7); c.fill(); c.beginPath(); c.ellipse(w / 2 - 111, -h / 2 + 208, 60, 62, 0, 0, 7); c.fill(); c.restore();
    c.fillStyle = C.paper; let bx = -w / 2 + 44; const seq = [7, 3, 10, 4, 5, 9, 3, 6, 12, 4, 3, 8, 5, 3, 10, 6, 3, 4, 9, 5, 3, 7, 4, 11, 3, 6]; seq.forEach((q, i) => { if (i % 2 === 0) c.fillRect(bx, h / 2 - 104, q * 1.55, 62); bx += q * 1.55 + 1; });
    txt(c, '0427 1985 0150', w / 2 - 44, h / 2 - 52, 'Mono500', 30, C.paper, 'right');
  });
}
function mcardMini(c, x, y, w, col = C.pine, band = C.mint, a = 1) { // top-left
  const h = w * .63; c.globalAlpha = a; fillRR(c, x, y, w, h, w * .07, col); c.fillStyle = band; c.beginPath(); c.moveTo(x, y + h * .62); c.lineTo(x + w, y + h * .36); c.lineTo(x + w, y + h * .55); c.lineTo(x, y + h * .81); c.closePath(); c.fill(); fillRR(c, x + w * .70, y + h * .12, w * .2, h * .3, 3, C.paper); c.globalAlpha = 1;
}
function cart(c, x, y, s, n = 5, o = {}) { // n items visible (float), basket front centre at x,y
  at(c, x, y, s, o.rot || 0, () => {
    c.fillStyle = 'rgba(20,14,8,.16)'; c.beginPath(); c.ellipse(10, 262, 330, 24, 0, 0, 7); c.fill();
    const items = [[-150, -20, 150, C.kraft], [30, -34, 170, C.tomato], [-190, -150, 120, C.pine], [-50, -176, 150, C.kraftL], [120, -186, 130, C.paper], [-120, -292, 130, C.tomato], [40, -306, 120, C.kraft]];
    items.forEach(([ix, iy, sz, col], i) => { const k = clamp(n - i); if (k <= 0) return; const fall = E.bounce(k); c.save(); c.globalAlpha *= clamp(k * 4); c.translate(ix, iy - (1 - fall) * 420);
      fillRR(c, 0, 0, sz, sz * .92, 10, col); c.fillStyle = 'rgba(255,255,255,.35)'; c.fillRect(sz * .38, 0, sz * .24, sz * .4); c.fillStyle = 'rgba(29,24,20,.18)'; c.fillRect(0, sz * .8, sz, sz * .12); c.restore(); });
    c.strokeStyle = o.line || C.ink; c.lineJoin = 'round'; c.lineCap = 'round';
    c.save(); c.beginPath(); c.moveTo(-250, -80); c.lineTo(270, -80); c.lineTo(215, 130); c.lineTo(-190, 130); c.closePath(); c.fillStyle = o.fill || 'rgba(255,250,240,.72)'; c.fill(); c.clip();
    c.lineWidth = 7; for (let i = -6; i < 7; i++) { c.beginPath(); c.moveTo(i * 48, -90); c.lineTo(i * 42, 140); c.stroke(); } for (let j = 0; j < 4; j++) { c.beginPath(); c.moveTo(-280, -34 + j * 48); c.lineTo(290, -34 + j * 48); c.stroke(); } c.restore();
    c.lineWidth = 16; c.beginPath(); c.moveTo(-250, -80); c.lineTo(270, -80); c.lineTo(215, 130); c.lineTo(-190, 130); c.closePath(); c.stroke();
    c.beginPath(); c.moveTo(-250, -80); c.lineTo(-300, -170); c.lineTo(-372, -170); c.stroke(); c.beginPath(); c.moveTo(-190, 130); c.lineTo(-226, 200); c.lineTo(226, 200); c.stroke();
    for (const wx of [-170, 176]) { c.fillStyle = o.line || C.ink; c.beginPath(); c.arc(wx, 234, 32, 0, 7); c.fill(); c.fillStyle = C.conc; c.beginPath(); c.arc(wx, 234, 12, 0, 7); c.fill(); }
  });
}
function receipt(c, x, y, w, h, rows, o = {}) { // top centre x, top y; h visible height
  if (h <= 4) return; c.save(); c.translate(x, y); if (o.rot) c.rotate(o.rot);
  const z = 16, n = Math.round(w / 32), step = w / n; const shape = (dx, dy) => { c.beginPath(); c.moveTo(-w / 2 + dx, dy); c.lineTo(w / 2 + dx, dy); c.lineTo(w / 2 + dx, h + dy); for (let i = 0; i < n; i++) { const xx = w / 2 - i * step; c.lineTo(xx - step / 2 + dx, h - z + dy); c.lineTo(xx - step + dx, h + dy); } c.closePath(); };
  shape(14, 14); c.fillStyle = 'rgba(20,14,8,.2)'; c.fill(); shape(0, 0); c.fillStyle = '#FFFDF7'; c.fill(); c.clip();
  const off = h - (o.full || h); // printed from the slot: content slides down
  c.translate(0, off); for (const r of rows) r(c, w); c.restore();
}
function bubble(c, x, y, w, h, lines, o = {}) {
  const s = o.s ?? 1; if (s <= .001) return; at(c, x, y, s, 0, () => {
    const tail = o.tail ?? -1; const draw = (dx, dy, col) => { c.fillStyle = col; rr(c, -w / 2 + dx, -h / 2 + dy, w, h, 40); c.fill(); if (!tail) return; c.beginPath(); c.moveTo(tail * w * .30 + dx, h / 2 - 6 + dy); c.lineTo(tail * w * .30 + tail * 34 + dx, h / 2 + 74 + dy); c.lineTo(tail * w * .30 - tail * 78 + dx, h / 2 - 6 + dy); c.closePath(); c.fill(); };
    draw(13, 15, 'rgba(20,14,8,.22)'); draw(0, 0, o.bg || C.paper); const sz = o.size || 64, lh = sz * 1.1; lines.forEach((l, i) => txt(c, l, 0, -((lines.length - 1) * lh) / 2 + i * lh + sz * .35, 'ArchivoHead', sz, o.ink || C.ink, 'center'));
  });
}
function coin(c, x, y, r, col = '#C9763B', d = '#8E4A1D') { c.fillStyle = d; c.beginPath(); c.arc(x + 4, y + 6, r, 0, 7); c.fill(); c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); c.strokeStyle = d; c.lineWidth = r * .07; c.beginPath(); c.arc(x, y, r * .8, 0, 7); c.stroke(); txt(c, '1¢', x, y + r * .29, 'ArchivoSign', r * .84, d, 'center'); }
function note(c, s, col = 'rgba(29,24,20,.62)', y = H - 44) { txt(c, s, 72, y, 'ArchivoNote', 27, col); }
function burst(c, x, y, k, col) { if (k <= 0 || k >= 1) return; c.save(); c.strokeStyle = col; c.lineWidth = 9; c.lineCap = 'round'; c.globalAlpha = 1 - k; for (let i = 0; i < 9; i++) { const a = Math.PI + (i / 8) * Math.PI; const r0 = 70 + 60 * k, r1 = r0 + 46 * (1 - k * .4); c.beginPath(); c.moveTo(x + Math.cos(a) * r0 * 1.7, y - Math.sin(a) * r0 * .55); c.lineTo(x + Math.cos(a) * r1 * 1.7, y - Math.sin(a) * r1 * .55); c.stroke(); } c.restore(); }

let _grain; function grain(c) {
  if (!_grain) { _grain = createCanvas(W, H); const g = _grain.getContext('2d'); const im = g.createImageData(W, H); let s = 7; for (let i = 0; i < im.data.length; i += 4) { s = (s * 16807) % 2147483647; const v = s % 256; im.data[i] = im.data[i + 1] = im.data[i + 2] = v < 128 ? 0 : 255; im.data[i + 3] = 7; } g.putImageData(im, 0, 0); }
  c.drawImage(_grain, 0, 0);
}
module.exports = { createCanvas, Path2D, W, H, FPS, C, E, P, clamp, lerp, rr, fillRR, txt, tw, wrap, at, alpha, sign, hotdog, hotdogMini, cup, bill, box, mcard, mcardMini, cart, receipt, bubble, coin, note, burst, grain };
