// Film 04: Delta's Best Customer Never Flies. Look: a 1970s airline brochure. Every figure sits on a split-flap board.
const K = require('./bkit.js'); const fs = require('fs');
const { createCanvas, W, H, E, P, clamp, lerp, rr, fillRR, txt, tw, at, alpha, C, ST, SHA, hash, poly, dots, shade, bg, grain, mk, pos, stripes, flaps, flapW, board, planeIcon, ticket, tk, card, clipd, head, person, seat, sitter, lap, plane, suitcase, sticker, milk, bananas, bread, cheese, apple, bag, trolley, cabin, SEAT, cloud, sun } = K;
const TL = JSON.parse(fs.readFileSync(__dirname + '/audio/timeline.json')); const TOTAL = TL.total;
const sfx = []; const S = (t, k, g = 1) => sfx.push({ t: +t.toFixed(3), k, g });
const Q = sc => { const ws = TL.paras.filter(p => p.scene === sc).flatMap(p => p.words); return (w, n = 1) => { let i = 0; for (const x of ws) if (x.w === w && ++i === n) return x.t; throw new Error(`cue ${sc} ${w} ${n}`); }; };
const order = [...new Set(TL.paras.map(p => p.scene))];
const start = Object.fromEntries(order.map(k => [k, Math.max(0, TL.paras.find(p => p.scene === k).start - 0.5)])); start.s1 = 0;
const endOf = k => { const i = order.indexOf(k); return i < order.length - 1 ? start[order[i + 1]] : TOTAL; };
const SC = {};
const pop = (t, t0, d = .42) => t < t0 ? 0 : E.back(clamp((t - t0) / d));
const slap = (t, t0, d = .3) => t < t0 ? 0 : lerp(1.7, 1, E.back(clamp((t - t0) / d))) * clamp((t - t0) / .06);
const drop = (t, t0, h = 700, d = .55) => t < t0 ? -h : -h * (1 - E.bounce(clamp((t - t0) / d)));      // falls and bounces, returns the offset
const wig = (t, t0, a = .04, d = .7, w = 26) => t < t0 || t > t0 + d ? 0 : Math.sin((t - t0) * w) * a * (1 - (t - t0) / d);
const note = (c, s, col = 'rgba(42,21,64,.78)', y = 1044, x = 64) => txt(c, s, x, y, 'B6', 28, col);
const label = (c, s, x, y, z = 44, col = C.ink, al = 'left', f = 'UB7') => txt(c, s, x, y, f, z, col, al);
// ---- inside a scene the window shade comes down and goes up again on the next picture
function shadeDraw(c, k) { if (k <= 0) return; const y = (H + 110) * k; c.save(); fillRR(c, -40, -200, W + 80, y + 210, 60, C.ink); fillRR(c, -40, -200, W + 80, y + 196, 56, C.creamD); c.beginPath(); c.rect(0, 0, W, y - 4); c.clip(); c.drawImage(dots(C.butterD, W, H, 'down', { z: 22, max: .34 }), 0, y - H); c.fillStyle = 'rgba(255,255,255,.35)'; for (let i = 1; i < 9; i++) c.fillRect(0, y - i * 130, W, 3); fillRR(c, W / 2 - 130, y - 82, 260, 30, 15, C.ink); fillRR(c, W / 2 - 122, y - 78, 244, 10, 5, C.plum); c.restore(); }
function panels(c, t, list) { let i = list.length - 1; while (i > 0 && t < list[i][0]) i--; const [t0, fn, ty = 'shade'] = list[i]; const nx = list[i + 1]; if (i > 0 && ty === 'push') { const k = E.io(clamp((t - t0) / .7)); if (k < 1) { c.save(); c.translate(-W * k, 0); c.beginPath(); c.rect(0, 0, W, H); c.clip(); list[i - 1][1](c, t); c.restore(); c.save(); c.translate(W * (1 - k), 0); c.beginPath(); c.rect(0, 0, W, H); c.clip(); fn(c, t); c.restore(); return; } } fn(c, t); if (i > 0 && ty === 'shade') shadeDraw(c, 1 - E.io(clamp((t - t0 - .04) / .36))); if (nx && (nx[2] || 'shade') === 'shade') shadeDraw(c, E.in(clamp((t - nx[0] + .26) / .26))); }
const shadeAt = t0 => { S(t0 - .26, 'shade'); S(t0 + .06, 'shadeup'); };
module.exports = { K, S, Q, SC, start, order, endOf, TOTAL, sfx, pop, slap, drop, wig, note, label, panels, shadeAt, shadeDraw, W, H, FPS: 30 };
require('./sc1.js'); for (const f of ['./sc2.js', './sc3.js', './sc4.js']) if (fs.existsSync(__dirname + '/' + f)) require(f);
// ---- between scenes rings of ink grow out of a corner
const TR = 1.0, FROM = { s2: [1920, 1080], s3: [960, 1080], s4: [0, 1080], s5: [1920, 0], s6: [960, 0], s7: [0, 0], s8: [1920, 1080], s9: [0, 540], s10: [960, 1080], s11: [1920, 540], s12: [0, 1080], s13: [960, 1080] };
order.slice(1).forEach(k => S(start[k] + .02, 'rings')); const CLEAN = (process.env.CLEAN || '').split(',');   // CLEAN=s3,s7 leaves out the rings, for the opening of a Short
function frame(c, t) { let i = order.length - 1; while (i > 0 && t < start[order[i]]) i--; const k = order[i]; const f = i && !CLEAN.includes(k) ? clamp((t - start[k]) / TR) : 1; c.save(); c.beginPath(); c.rect(0, 0, W, H); c.clip(); if (f < 1) { SC[order[i - 1]](c, t); const [cx, cy] = FROM[k], far = Math.max(Math.hypot(cx, cy), Math.hypot(W - cx, cy), Math.hypot(cx, H - cy), Math.hypot(W - cx, H - cy)); const R = (far + 520) * E.io(f); [C.ink, C.coral, C.orange, C.butter].forEach((q, j) => { const r = R - j * 130; if (r > 0) { c.fillStyle = q; c.beginPath(); c.arc(cx, cy, r, 0, 7); c.fill(); } }); const r = R - 520; if (r > 0) { c.save(); c.beginPath(); c.arc(cx, cy, r, 0, 7); c.clip(); SC[k](c, t); c.restore(); } } else SC[k](c, t); grain(c); c.restore(); }
module.exports.frame = frame;
