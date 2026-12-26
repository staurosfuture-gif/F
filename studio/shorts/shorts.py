"""python3 shorts.py config.json : cut vertical Shorts out of a finished 16:9 video, with burnt-in captions."""
import json, sys, subprocess, re, os
def ts(t): t=max(0,t); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
for s in json.load(open(sys.argv[1])):
    T=json.load(open(s['timeline']))['paras']; name=s['name']; segs=[]
    for a,b in s['segments']: segs.append((max(0,T[a]['start']-.12+s.get('trim',{}).get(str(a),0)), T[b]['start']+T[b]['dur']+min(s.get('hold',.22),T[b]['pause']), a, b))
    off=0; cues=[]
    for t0,t1,a,b in segs:
        for p in T[a:b+1]:
            toks=p['text'].split(); W=p['words']; out=[]; k=0
            for tok in toks:   # a hyphenated token covers several aligned words
                n=len([x for x in re.split(r"[^A-Za-z0-9']+",tok) if x]) or 1
                grp=W[k:k+n] or [W[-1]]; k+=n; out.append((tok,grp[0]['t'],grp[-1]['e']))
            assert abs(k-len(W))<=1,(p['text'],k,len(W))
            g=[]
            for i,w in enumerate(out):
                if w[1] < t0-.05: continue
                g.append(w)
                if len(' '.join(x[0] for x in g))>=17 or w[0][-1] in '.,?!:' or i==len(out)-1: cues.append((g,off-t0)); g=[]
        off+=t1-t0
    if cues: g0=cues[0][0]; g0[0]=(g0[0][0][:1].upper()+g0[0][0][1:],)+tuple(g0[0][1:])   # a trimmed first sentence still starts with a capital
    end=off; tail=1.7; total=end+tail; ev=[]
    for j,(g,d) in enumerate(cues):
        nxt=cues[j+1][0][0][1]+cues[j+1][1] if j+1<len(cues) else end
        for i,w in enumerate(g):
            a=w[1]+d; b=(g[i+1][1]+d) if i+1<len(g) else min(nxt, w[2]+d+.6)
            line=' '.join(('{\\c&H2FB9F2&}'+x[0]+'{\\c&HE3F6FF&}') if q==i else x[0] for q,x in enumerate(g)); ev.append(f"Dialogue: 0,{ts(a)},{ts(b)},C,,0,0,0,,{line}")
    ev.append(f"Dialogue: 0,{ts(end+.1)},{ts(total)},C,,0,0,0,,"+s.get('cta','Full story\\Non the channel'))
    open(name+'.ass','w').write("[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: C,"+s.get('font','Archivo')+",100,&H00E3F6FF,&H00E3F6FF,&H00181D1D,&H00000000,1,0,0,0,100,100,0,0,1,7,0,8,60,60,1290,1\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"+'\n'.join(ev)+'\n')
    subprocess.run(['node','shortbg.js',name+'.png',s['headline'],s.get('bg','#0F5B4A')],check=True)
    f=''; v=''
    for i,(t0,t1,_,_) in enumerate(segs):
        f+=f"[0:v]trim={t0:.3f}:{t1:.3f},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={t0:.3f}:{t1:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st={t1-t0-.18:.3f}:d=0.18[a{i}];"; v+=f"[v{i}][a{i}]"
    f+=f"{v}concat=n={len(segs)}:v=1:a=1[vc][ac];[vc]scale=1080:-2,tpad=stop_mode=clone:stop_duration={tail}[vs];[ac]apad=pad_dur={tail},loudnorm=I=-14.5:TP=-1.5:LRA=11,aresample=48000[ao];[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709:range=tv[bg];[bg][vs]overlay=0:630:shortest=1:format=yuv420,ass={name}.ass:fontsdir=fonts,format=yuv420p[vo]"
    subprocess.run(['ffmpeg','-y','-v','error','-i',s['video'],'-loop','1','-framerate','30','-i',name+'.png','-filter_complex',f,'-map','[vo]','-map','[ao]','-t',f'{total:.3f}','-r','30','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',name+'.part.mp4'],check=True); os.replace(name+'.part.mp4',name+'.mp4'); print(name,round(total,1),'s')
