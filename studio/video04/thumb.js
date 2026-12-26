const K = require('./bkit.js'); const fs = require('fs'); const { createCanvas, W, H, C, ST, bg, stripes, mk, seat, card, txt, tw, at, dots, shade, rr } = K;
const draw = v => { const cv = createCanvas(W, H), c = cv.getContext('2d'); const dark = v === 'b';
  bg(c, dark ? C.plum : C.aqua, dark ? C.ink : C.aquaD, 'down', { z: 30, max: .55, pow: 1.3 }); stripes(c, mk([[-60, 905], [1960, 905]], 10), [C.violet, C.coral, C.orange, C.butter].slice(dark ? 1 : 0), 52);
  seat(c, 1400, 1235, 1.62, 0, { belt: 1, by: -262, occ: g => card(g, 0, -396, .74, .035, { sh: 0 }) });
  const col = dark ? C.butter : C.ink; let z = 380; while (tw(c, '$8.2', 'UB8', z) > 900) z -= 4; let z2 = 260; while (tw(c, 'BILLION', 'UB8', z2) > 900) z2 -= 2; txt(c, '$8.2', 70, 430, 'UB8', z, col); txt(c, 'BILLION', 76, 430 + z2 * 1.18, 'UB8', z2, dark ? C.cream : C.ink); return cv; };
fs.mkdirSync('out', { recursive: true }); const o = createCanvas(1280, 720), g = o.getContext('2d'); g.imageSmoothingQuality = 'high';
const pv = createCanvas(1300, 1000), p = pv.getContext('2d'); p.fillStyle = '#fff'; p.fillRect(0, 0, 1300, 1000); ['a', 'b'].forEach((v, i) => { const cv = draw(v); p.imageSmoothingQuality = 'high'; p.drawImage(cv, 10 + i * 645, 10, 635, 357); p.drawImage(cv, 10 + i * 645, 380, 160, 90); p.drawImage(cv, 190 + i * 645, 380, 246, 138); });
fs.writeFileSync('stills/thumbs.jpg', pv.encodeSync('jpeg', 90)); g.drawImage(draw(process.argv[2] || 'a'), 0, 0, 1280, 720); fs.writeFileSync('out/thumb.png', o.encodeSync('png')); console.log(fs.statSync('out/thumb.png').size);
