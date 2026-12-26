import json, sys, time, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
M="../tts_test/model_full.onnx"; V="../tts_test/voices.bin"
VOICE="af_heart"; SPEED=0.885
# (scene, paragraph text, pause after in seconds)
P=[
("s1","Delta's best customer has never taken a flight. It has never asked for the window seat, or a second bag of pretzels.",0.45),
("s1","In twenty twenty-five, it paid Delta eight point two billion dollars.",0.55),
("s1","The customer is American Express, the credit card company. It came for the miles.",0.9),
("s2","How much is that, for an airline? The same year, Delta carried more than two hundred million people. After paying for fuel, crews and planes, it made five point eight billion dollars in operating profit.",0.45),
("s2","The check from the card company was bigger. For twenty twenty-six, Delta expected nine.",0.9),
("s3","So let's follow one mile. This one is born in a supermarket, somewhere between the milk and the bananas.",0.5),
("s3","You spend a hundred dollars on a Delta card. The store gives up a little over two dollars of it to the card company. The card company buys miles from Delta, and sends you two hundred of them.",0.5),
("s3","You went nowhere. Delta got paid anyway.",0.9),
("s4","Look at it from Delta's side. It just sold something that didn't exist a minute ago. No fuel, no crew, no plane. The cost comes later, if you ever ask for a seat.",0.7),
("s5","What does a mile sell for? Delta keeps that to itself. But in twenty twenty, United walked its lenders through an example.",0.4),
("s5","Somebody earns fifteen thousand miles with a partner. The partner pays three hundred dollars for them. Later, that person takes a trip, and the miles program buys the seat from United for a hundred and fifty.",0.45),
("s5","The other half is profit.",0.9),
("s6","Why would a card company pay for that? Because people who want a free trip put everything on one card. The groceries, the plumber, the dentist.",0.45),
("s6","Delta cards are about thirteen percent of everything spent on American Express. And about twenty-one percent of everything borrowed on it.",0.4),
("s6","Borrowing comes with interest.",0.9),
("s7","In twenty twenty, people stopped flying. Delta's money from passengers fell by seventy percent.",0.45),
("s7","The money from selling miles fell by a third. The planes were parked. People still had to eat.",0.8),
("s8","That summer, United needed cash, and offered its miles program as collateral. By United's own math, the program was worth almost twenty-two billion dollars.",0.5),
("s8","On the stock market, you could have bought all of United, planes and miles together, for about ten.",1.0),
("s9","So why keep the planes?",0.55),
("s9","Air Canada once sold its miles program, and kept the planes. By two thousand eight, that program was a separate company. It had the members, the contracts with the banks, and shareholders of its own.",0.45),
("s9","Then, in twenty seventeen, Air Canada said it would leave and start a new program. The miles company lost sixty-three percent of its value in one day.",0.6),
("s10","It still had the members, the cards and the miles. It just didn't have a plane.",0.55),
("s10","In twenty nineteen, Air Canada bought the program back, for about half a billion Canadian dollars. And two banks whose cards earn its miles paid Air Canada eight hundred and twenty-two million.",0.9),
("s11","A mile is only worth the seat at the end of it. And the airline decides what that seat costs. Delta's rules say award prices can change at any time, without notice.",0.45),
("s11","They also say the miles in your account are not your property.",0.9),
("s12","But the seat has to be real. Picture an average Delta plane with a hundred seats. Sixteen are empty. About ten are taken by people travelling on miles.",0.45),
("s12","They look like they're flying for free. But those miles were paid for long ago, somewhere between the milk and the bananas.",0.9),
("s13","So is Delta a bank with wings? Close. But without the wings, nobody wants the money.",0.6),
("s13","That's why its best customer never flies. It pays for the day you will.",2.4),
]
if __name__=="__main__":
    import hashlib, os; os.makedirs("audio/cache",exist_ok=True)
    k=None; t0=time.time(); SR=24000; meta=[]; words=0
    for i,(sc,tx,pa) in enumerate(P):
        h="audio/cache/"+hashlib.md5(f"{VOICE}|{SPEED}|{tx}".encode()).hexdigest()+".npy"   # a sentence that did not change is not made again
        if os.path.exists(h): a=np.load(h); sr=SR
        else:
            k=k or Kokoro(M,V); a,sr=k.create(tx,voice=VOICE,speed=SPEED,lang="en-us",trim=True); a=np.asarray(a,dtype=np.float32); np.save(h,a)
        e=np.abs(a); th=0.006; idx=np.where(e>th)[0]; s0=max(0,idx[0]-int(.04*sr)); s1=min(len(a),idx[-1]+int(.09*sr)); a=a[s0:s1]
        f=f"audio/p{i:02d}.wav"; sf.write(f,a,sr); words+=len(tx.split())
        meta.append(dict(i=i,scene=sc,text=tx,pause=pa,file=f,dur=len(a)/sr))
    json.dump(meta,open("audio/meta.json","w"),indent=1)
    tot=sum(m["dur"]+m["pause"] for m in meta)
    print("paragraphs",len(P),"words",words,"speech",round(sum(m["dur"] for m in meta),1),"total",round(tot,1),"synth",round(time.time()-t0,1),"s")
