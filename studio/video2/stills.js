const F=require('./film.js'); const {createCanvas}=require('@napi-rs/canvas'); const fs=require('fs');
const ts=process.argv.slice(3).map(Number); const out=process.argv[2]; const cols=3, w=640,h=360; const rows=Math.ceil(ts.length/cols);
const sheet=createCanvas(cols*w,rows*h), g=sheet.getContext('2d'); const cv=createCanvas(1920,1080), c=cv.getContext('2d'); let ms=0;
ts.forEach((t,i)=>{const a=Date.now(); c.clearRect(0,0,1920,1080); F.frame(c,t); ms+=Date.now()-a; g.drawImage(cv,(i%cols)*w,Math.floor(i/cols)*h,w,h); g.fillStyle='#000'; g.fillRect((i%cols)*w,Math.floor(i/cols)*h,70,22); g.fillStyle='#fff'; g.font='16px ArchivoText'; g.fillText(t.toFixed(1),(i%cols)*w+6,Math.floor(i/cols)*h+17);});
fs.writeFileSync(out,sheet.encodeSync('jpeg',88)); console.log('ms/frame',(ms/ts.length).toFixed(0));
