import json, sys, time, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
M="../tts_test/model_full.onnx"; V="../tts_test/voices.bin"
VOICE="af_heart"; SPEED=0.885
# (scene, paragraph text, pause after in seconds)
P=[
("s1","It's Christmas morning. You open an envelope, and inside there's a gift card. Twenty-five dollars, from your aunt.",0.55),
("s1","But somebody else got their present first. Your aunt gave a store twenty-five dollars. And the store gave her a piece of plastic.",0.5),
("s1","So who was this gift really for?",0.95),
("s2","Look at it from the store's side. It has the cash. It hasn't given anybody anything yet. It just owes you twenty-five dollars' worth of stuff, whenever you turn up.",0.5),
("s2","There's a word for that. It's a loan. And the bank is you.",0.7),
("s2","This season, Americans were expected to put twenty-six point eight billion dollars on gift cards.",0.95),
("s3","And some stores are borrowing a lot. At last count, Target was holding one point two billion dollars that people hadn't spent yet. Starbucks, one point seven. Walmart, two point nine. And Amazon, five point six.",0.6),
("s3","None of that counts as sales yet. On the books, it's a debt.",0.95),
("s4","Starbucks lists it right above the money it owes its lenders. There's one difference. In its latest year, it paid those lenders about five hundred and thirty million dollars in interest.",0.55),
("s4","It paid you nothing.",1.05),
("s5","And some of that money never gets collected. Cards go through the wash. They sink to the bottom of a drawer. Or there's a dollar twelve left, and nobody makes a special trip for a dollar twelve.",0.6),
("s5","Stores call this breakage. They know roughly how much will never be spent. So, little by little, they count it as sales.",0.55),
("s5","At Starbucks, that came to two hundred and twenty-two million dollars in a year. At six dollars a cup, that's a hundred thousand coffees a day, paid for, and never made.",1.05),
("s6","So is that the trick? Sell you a card, and hope you forget? Not really. It's about a cent and a half of every dollar that goes in.",0.55),
("s6","What they really want is the rest of it. Because almost nothing costs exactly twenty-five dollars. Spend twenty-one, and four dollars stay with the store. Spend thirty, and five come out of your own pocket.",0.55),
("s6","Either way, the card did its job. It picked the store for you.",0.95),
("s7","But a loan can go bad. In January twenty twenty-five, three weeks after Christmas, a craft chain called Joann filed for bankruptcy. About fifty-five million dollars of its gift cards were still out there, and it told the court it had no idea who was holding them.",0.6),
("s7","At the end of February, its stores stopped taking them. If you still had one, you weren't a customer anymore. You were a creditor. In line, behind the banks.",1.0),
("s8","The law does help a little. In the US, the money on a gift card can't expire for at least five years. And in California, if there's less than fifteen dollars left, you can now ask for it in cash.",0.95),
("s9","But the best protection is simpler. That card on your table is money somebody owes you. So go and collect it. This week. All of it. And if there's a little left, put it toward the next thing you buy, and pay the rest yourself.",0.95),
("s10","And next Christmas, if you want to give somebody twenty-five dollars, there's a gift card that works in almost every store. It never expires. It can't go bankrupt.",0.75),
("s10","It's called cash.",3.4),
]
k=Kokoro(M,V); t0=time.time(); SR=24000; meta=[]; words=0
for i,(sc,tx,pa) in enumerate(P):
    a,sr=k.create(tx,voice=VOICE,speed=SPEED,lang="en-us",trim=True)
    a=np.asarray(a,dtype=np.float32)
    # trim silence at both ends to a known 40 ms
    e=np.abs(a); th=0.006; idx=np.where(e>th)[0]; s0=max(0,idx[0]-int(.04*sr)); s1=min(len(a),idx[-1]+int(.09*sr)); a=a[s0:s1]
    f=f"audio/p{i:02d}.wav"; sf.write(f,a,sr); words+=len(tx.split())
    meta.append(dict(i=i,scene=sc,text=tx,pause=pa,file=f,dur=len(a)/sr))
json.dump(meta,open("audio/meta.json","w"),indent=1)
tot=sum(m["dur"]+m["pause"] for m in meta)
print("paragraphs",len(P),"words",words,"speech",round(sum(m["dur"] for m in meta),1),"total",round(tot,1),"synth",round(time.time()-t0,1),"s")
