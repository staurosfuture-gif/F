import json, re, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from pocketsphinx import Decoder
meta=json.load(open("audio/meta.json"))
dec=Decoder(loglevel="FATAL", lm=None)
extra={"joann":"JH OW AE N","starbucks":"S T AA R B AH K S","envelope":"EH N V AH L OW P","breakage":"B R EY K IH JH","ferrari":"F ER AA R IY","ferraris":"F ER AA R IY Z","ferrari's":"F ER AA R IY Z","volkswagen":"V OW K S W AA G AH N","enzo":"EH N Z OW","carmakers":"K AA R M EY K ER Z","supercar":"S UW P ER K AA R","personalization":"P ER S AH N AH L AH Z EY SH AH N","costco's":"K AO S T K OW Z","costco":"K AO S T K OW","walmart":"W AO L M AA R T","unpack":"AH N P AE K","warehouse":"W EH R HH AW S","memberships":"M EH M B ER SH IH P S"}
for w,p in extra.items():
    if dec.lookup_word(w) is None: dec.add_word(w,p,True)
t=0.35; out=[]; missing=set()
for m in meta:
    a,sr=sf.read(m["file"]); x=resample_poly(a,16000,sr); x=(np.clip(x*0.95/max(1e-6,np.abs(x).max()),-1,1)*32767).astype(np.int16)
    toks=[w for w in re.sub(r"[^a-z' ]"," ",m["text"].lower().replace("-"," ")).split()]
    for w in toks:
        if dec.lookup_word(w) is None: missing.add(w)
    m["start"]=round(t,3); words=[]
    try:
        dec.set_align_text(" ".join(toks)); dec.start_utt(); dec.process_raw(x.tobytes(),full_utt=True); dec.end_utt()
        segs=[(s.word,s.start_frame/100,(s.end_frame+1)/100) for s in dec.seg() if not s.word.startswith(("<","["))]
        words=[dict(w=re.sub(r"\(\d+\)","",w),t=round(t+a0,3),e=round(t+b0,3)) for w,a0,b0 in segs]
    except Exception as e: print("align fail",m["i"],e)
    m["words"]=words; m["ok"]=len(words)==len(toks)
    t+=m["dur"]+m["pause"]
print("missing",missing,"| aligned",sum(m["ok"] for m in meta),"/",len(meta),"| total",round(t,2))
json.dump(dict(total=t,paras=meta),open("audio/timeline.json","w"),indent=1)
sc={}
for m in meta: sc.setdefault(m["scene"],[m["start"],0]); sc[m["scene"]][1]=m["start"]+m["dur"]+m["pause"]
for k,v in sc.items(): print(k,[round(x,2) for x in v],round(v[1]-v[0],2))
