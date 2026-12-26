import json, sys, time, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
M="../tts_test/model_full.onnx"; V="../tts_test/voices.bin"
VOICE="af_heart"; SPEED=0.885
# (scene, paragraph text, pause after in seconds)
P=[
("s1","This hot dog costs a dollar fifty, and it comes with a drink. In nineteen eighty-five, it cost a dollar fifty too.",0.45),
("s1","If the price had kept up with inflation, you'd be paying four dollars and sixty-eight cents.",0.45),
("s1","Costco sold two hundred and forty-five million of these in a single year. And it still closed its latest fiscal year with nine point two billion dollars in profit.",0.5),
("s1","So somebody is paying for this hot dog. Let's find out who.",0.9),
("s2","Start with a hundred dollars of shopping at Costco. Here it is, in singles.",0.55),
("s2","Eighty-nine of them go to buying the products, and getting them to the warehouse.",0.55),
("s2","Nine more keep the place running. Wages, electricity, the person who checks your receipt at the door.",0.55),
("s2","What's left for Costco is a dollar ninety-four.",0.9),
("s3","That's tiny. Walmart isn't exactly known for being expensive, and out of the same hundred dollars, it keeps twenty-four to run its stores and turn a profit. Costco keeps eleven.",0.55),
("s3","It does this on purpose. For decades, the house rule has been a ceiling. No brand-name product gets marked up more than fourteen percent. For Costco's own label, it's fifteen.",0.8),
("s4","Now do it for the whole company. Last year, Costco sold two hundred and ninety-seven billion dollars' worth of goods.",0.35),
("s4","After paying for the goods, the buildings, and everyone working in them, it had five point eight billion left.",0.9),
("s5","Then there's the card you need to get in. It starts at sixty-five dollars a year in the US, and there are eighty-four million paid memberships worldwide.",0.45),
("s5","Last year, those cards brought in five point nine billion dollars.",0.7),
("s5","So selling everything in the building made five point eight. Selling the right to walk in made five point nine.",1.0),
("s6","It's easier to see with one member. The average membership spends about thirty-six hundred dollars a year. Out of all that shopping, Costco ends up with around seventy dollars. And the fee brings in about seventy-two.",0.5),
("s6","One year of full carts, and one plastic card. Worth about the same.",0.9),
("s7","You may have heard that Costco makes all its money from memberships. That used to be closer to the truth. In twenty nineteen, fees were equal to seventy-one percent of operating profit. Last year, fifty-one.",0.55),
("s7","The fees kept growing. The store just grew faster. Since twenty nineteen, sales have doubled, and the cost of running the place has slipped from ten cents on the dollar to nine.",0.9),
("s8","So why not raise prices a little, and drop the card? It would only take about two percent. You'd hardly notice.",0.5),
("s8","But the card does something a price increase can't. You've already paid, so you want your money's worth. You go there first. You fill the cart.",0.45),
("s8","And when the year is up, ninety-two percent of members in the US and Canada pay again.",0.8),
("s8b","That's the loop. Low prices make the card worth buying. The card earns what the prices don't. So the prices can stay low.",0.9),
("s9","It only works if the building is cheap to run, so Costco strips it down. The average American supermarket carries about thirty-three thousand different items. A Costco warehouse carries fewer than four thousand.",0.55),
("s9","That means fewer things to order, unpack and shelve, and a much bigger order for each one. And it all moves so fast that Costco often sells a product before its own bill for it is due.",0.9),
("s10","Which brings us back to lunch. In twenty eighteen, Costco's chief executive told a story. Years earlier, he'd gone to one of the founders and said, we're losing money on the hot dog, we have to raise the price.",0.4),
("s10","The founder said: If you raise the hot dog, I will kill you. Figure it out.",0.7),
("s10","So they did. Costco started making its own hot dogs, and the price never moved.",0.6),
("s10","He was protecting the card. You pass the food court on your way out, right after you've paid, and the sign still says a dollar fifty. It's an ad you can eat.",1.0),
("s11","So who pays for the dollar-fifty hot dog? If there's a Costco card in your wallet, you do.",0.45),
("s11","You paid for it the day you renewed.",2.2),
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
