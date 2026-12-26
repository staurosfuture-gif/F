"""python3 check.py file.mp4 [seconds expected] : decode, length, loudness, true peak, longest silence, size"""
import sys, subprocess, json, re, numpy as np, os
f=sys.argv[1]; want=float(sys.argv[2]) if len(sys.argv)>2 else None; ok=True
def say(n,v,good): global ok; ok&=bool(good); print(('OK  ' if good else 'BAD ')+n, v)
r=subprocess.run(['ffmpeg','-v','error','-xerror','-i',f,'-f','null','-'],capture_output=True,text=True); say('full decode', r.stderr.strip()[:200] or 'no errors', r.returncode==0 and not r.stderr.strip())
p=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_packets','-show_streams','-show_format','-of','json',f])); v=[s for s in p['streams'] if s['codec_type']=='video'][0]; a=[s for s in p['streams'] if s['codec_type']=='audio'][0]; D=float(p['format']['duration'])
say('picture', f"{v['width']}x{v['height']} {v['r_frame_rate']} {v['pix_fmt']} {v['nb_read_packets']} frames", v['pix_fmt']=='yuv420p' and v['r_frame_rate']=='30/1')
if want: say('length', f'{D:.2f} s, timeline {want:.2f} s', abs(D-want)<.15)
else: print('    length', round(D,2))
say('picture and sound end together', f"{float(v['duration']):.2f} / {float(a['duration']):.2f}", abs(float(v['duration'])-float(a['duration']))<.2)
e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',f,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; s=e[e.rindex('Summary:'):]; I=float(re.search(r'I:\s+(-?[\d.]+) LUFS',s)[1]); TP=float(re.search(r'Peak:\s+(-?[\d.]+) dBFS',s)[1]); say('loudness LUFS', I, -16<=I<=-14); say('true peak dB', TP, TP<-1)
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,dtype=np.float32); n=1600; q=np.array([np.sqrt(np.mean(x[i:i+n]**2)) for i in range(0,len(x)-n,n)]); quiet=20*np.log10(q+1e-9)<-50; best=run=0; at=0
for i,b in enumerate(quiet): run=run+1 if b else 0; best,at=(run,i) if run>best else (best,at)
say('longest silence', f'{best*.1:.1f} s, ending at {at*.1:.1f} s', best*.1<=2.5)
z=os.path.getsize(f)/1e6; say('size MB', round(z,1), z<95); print('ALL GOOD' if ok else 'NOT GOOD')
