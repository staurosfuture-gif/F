const K=require('./kit.js'); const fs=require('fs'); const {createCanvas,C}=K; const cv=createCanvas(1920,1080), c=cv.getContext('2d');
c.fillStyle=C.mustard; c.fillRect(0,0,1920,1080); c.fillStyle=C.mustardD; c.fillRect(0,850,1920,230);
let z=420; while(K.tw(c,'WHO PAYS?','ArchivoSign',z)>1745) z-=4; K.txt(c,'WHO PAYS?',960,86+z*.70,'ArchivoSign',z,C.ink,'center');
K.hotdog(c,690,730,1.42,-.03); K.sign(c,1530,700,{w:640,h:500,rot:.07,label:'SINCE 1985',ls:64,d:'1',c:'50'}); K.grain(c);
const o=createCanvas(1280,720), g=o.getContext('2d'); g.imageSmoothingQuality='high'; g.drawImage(cv,0,0,1280,720); fs.mkdirSync('out',{recursive:true}); fs.writeFileSync('out/costco-hot-dog-thumbnail.png',o.encodeSync('png')); fs.writeFileSync('stills/thumb.jpg',o.encodeSync('jpeg',92));
