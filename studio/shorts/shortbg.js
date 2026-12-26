// node shortbg.js out.png "LINE ONE|LINE TWO" bgcolour : background of a vertical Short
const X = require('../video3/xkit.js'); const { B, coin, nonsense } = require('../brand/mascot.js'); const fs = require('fs'); const { createCanvas, txt, tw, at } = X;
const [, , out, head, bg = B.pine] = process.argv; const cv = createCanvas(1080, 1920), g = cv.getContext('2d'); g.fillStyle = bg; g.fillRect(0, 0, 1080, 1920);
const gl = ['$', '%', '¢', '?', '€']; let r = 0; for (let y = 60; y < 1960; y += 118, r++) for (let x = (r % 2) * 80; x < 1160; x += 160) at(g, x, y, 1, ((x + y) % 7 - 3) * .08, h => txt(h, gl[(Math.round(x / 160) + r * 2) % 5], 0, 20, 'Capra', 58, 'rgba(255,255,255,.05)', 'center'));
const L = head.split('|'); let z = 150; while (Math.max(...L.map(l => tw(g, l, 'ArchivoSign', z))) > 960) z -= 2; const lh = z * 1.0; const y0 = 560 - (L.length - 1) * lh;
L.forEach((l, i) => txt(g, l, 540, y0 + i * lh, 'ArchivoSign', z, i === L.length - 1 ? B.gold : B.cream, 'center'));
g.fillStyle = 'rgba(10,8,6,.30)'; g.fillRect(0, 622, 1080, 624); coin(g, 540, 1650, .30, {});
fs.writeFileSync(out, cv.encodeSync('png'));
