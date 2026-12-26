import json, sys, time, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
M="../tts_test/model_full.onnx"; V="../tts_test/voices.bin"
VOICE="af_heart"; SPEED=0.885
# (scene, paragraph text, pause after in seconds)
P=[
("s1","In twenty twenty-five, Ferrari shipped thirteen thousand, six hundred and forty cars. The Volkswagen Group delivers that many in about thirteen hours.",0.5),
("s1","Ferrari could sell more. People ask it to all the time. It says no.",0.55),
("s1","This is a story about what that no is worth.",0.95),
("s2","Start with one car. Take all of Ferrari's operating profit for twenty twenty-five, and share it out over every car it shipped. You get about a hundred and fifty-five thousand euros each.",0.45),
("s2","That counts everything, including the racing sponsors and the baseball caps.",0.55),
("s2","Do the same for the Volkswagen Group, and you get about a thousand. It was a rough year. The year before, it was closer to two thousand.",0.5),
("s2","So in twenty twenty-five, matching one Ferrari took a parking lot with a hundred and fifty-seven cars in it.",0.95),
("s3","The rule behind this goes back to the founder. Enzo Ferrari is said to have put it like this. Ferrari will always deliver one car less than the market demands.",0.6),
("s3","One car less. It sounds like a joke, until you see it in practice.",0.85),
("s4","In twenty twenty-four, Ferrari showed a new supercar, called the F eighty. The price was three point six million euros. It planned to build seven hundred and ninety-nine.",0.5),
("s4","It got about three requests for every car. So roughly sixteen hundred times, somebody was ready to spend three point six million euros, and Ferrari turned them down.",1.0),
("s5","So who gets a yes? Mostly, people who have heard it before. In twenty twenty-five, eighty-four percent of new Ferraris went to someone who already owned one.",0.5),
("s5","The most loyal buyers get first call on the rarest cars. So if you want the one everybody wants, you start by buying the ones you're offered.",0.9),
("s6","And once you've waited that long for a car, you don't want it to look like anybody else's. Special paint. Carbon fiber. Your own stitching.",0.5),
("s6","Ferrari calls this personalization, and it's about a fifth of the money it makes from cars. Spread over every car, that's about eighty-eight thousand euros. Just for the extras.",0.95),
("s7","Now watch what happens when you stop chasing volume. Since twenty twenty-two, the number of cars has gone up three percent. Operating profit has gone up seventy-two.",0.5),
("s7","Nearly the same number of cars. Almost nine hundred million euros more.",0.95),
("s8","So how do you keep a line that long? You race. Most carmakers pay for advertising. Ferrari runs a Formula One team, and sponsors, prize money and merchandise brought in eight hundred and twenty million euros in twenty twenty-five.",0.5),
("s8","The team costs a fortune to run. But it means millions of people spend their Sundays watching a car they will never be sold.",0.95),
("s9","There is a hole in the founder's rule, though. In twenty thirteen, Ferrari said it would hold sales at about seven thousand cars a year, to keep them rare. In twenty twenty-five, it shipped nearly twice that.",0.5),
("s9","It got away with it, because the line kept growing too. The order book now runs into twenty twenty-eight.",0.95),
("s10","Most carmakers can't copy this. A big factory is only cheap if it keeps running, so it needs a buyer for every car it can make. When there aren't enough buyers, the price comes down.",0.5),
("s10","Ferrari starts from the other end. It counts the buyers first, and then builds a little less.",0.95),
("s11","That also tells you where the danger is. The extras lose most of their value when a car is sold on. If used Ferraris get cheap, waiting stops making sense, and the line goes home.",0.5),
("s11","So if you want to know how Ferrari is doing, don't count the cars. Ask how long you'd have to wait.",0.95),
("s12","And what is a no worth? About a hundred and fifty-five thousand euros.",0.5),
("s12","That's what Ferrari makes, each time somebody finally hears yes.",2.4),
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
