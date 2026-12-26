const K=require('../video/kit.js'); const F=require('./film.js'); const fs=require('fs'); const {createCanvas}=K;
const cv=createCanvas(1920,1080), c=cv.getContext('2d'); F.thumb(c); K.grain(c);
const o=createCanvas(1280,720), g=o.getContext('2d'); g.imageSmoothingQuality='high'; g.drawImage(cv,0,0,1280,720); fs.writeFileSync('out/ferrari-says-no-thumbnail.png',o.encodeSync('png')); fs.writeFileSync('stills/thumb.jpg',o.encodeSync('jpeg',92));
