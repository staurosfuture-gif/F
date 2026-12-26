const X=require('./xkit.js'), fs=require('fs'); const {createCanvas,C,txt}=X; const cv=createCanvas(1920,1080), c=cv.getContext('2d');
X.wrapBg(c,C.berry,'star','rgba(255,255,255,.10)',2.8);

X.tagAt(c,790,520,1,-.035,1300,760,{edge:C.gold},(g,w,h)=>{ txt(g,'To:',-w/2+84,350,'CaveatB',224,C.ink); txt(g,'the store',-w/2+352,350,'CaveatB',256,C.berry); txt(g,'From:',-w/2+84,640,'CaveatB',224,C.ink); txt(g,'you',-w/2+596,640,'CaveatB',256,C.ink); });
X.gift(c,1655,1010,400,620,{col:C.firL,pat:'tree',pc:'rgba(255,255,255,.18)',bs:1.1,rot:.04,lh:84});
X.gcard(c,1540,800,1.10,-.07,{col:C.nightLL});
X.grain(c); const o=createCanvas(1280,720), g=o.getContext('2d'); g.imageSmoothingQuality='high'; g.drawImage(cv,0,0,1280,720); fs.writeFileSync('out/christmas-gift-card-thumbnail.png',o.encodeSync('png')); fs.writeFileSync('stills/thumb.jpg',o.encodeSync('jpeg',92));
