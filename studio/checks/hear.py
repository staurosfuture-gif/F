"""python3 hear.py <video folder> [file.wav|mp4]: what two speech models hear, against the script.
Without a file it checks the paragraphs one by one, with a file the finished mix."""
import sys, json, re, subprocess, difflib, numpy as np, soundfile as sf, sherpa_onnx
from scipy.signal import resample_poly
D=sys.argv[1]; R='/home/claude/asr/'
def parakeet():
    p=R+'sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8/'
    return sherpa_onnx.OfflineRecognizer.from_transducer(encoder=p+'encoder.int8.onnx',decoder=p+'decoder.int8.onnx',joiner=p+'joiner.int8.onnx',tokens=p+'tokens.txt',num_threads=2,model_type='nemo_transducer')
def whisper():
    p=R+'sherpa-onnx-whisper-small.en/'
    return sherpa_onnx.OfflineRecognizer.from_whisper(encoder=p+'small.en-encoder.int8.onnx',decoder=p+'small.en-decoder.int8.onnx',tokens=p+'small.en-tokens.txt',num_threads=2,language='en',task='transcribe')
def hear(rec,x):
    s=rec.create_stream(); s.accept_waveform(16000,x.astype(np.float32)); rec.decode_stream(s); return s.result.text.strip()
paras=json.load(open(D+'/audio/timeline.json'))['paras']
if len(sys.argv)>2:
    subprocess.run(['ffmpeg','-y','-v','error','-i',sys.argv[2],'-ac','1','-ar','16000','/tmp/_h.wav'],check=True); full,_=sf.read('/tmp/_h.wav')
    clip=lambda m: full[max(0,int((m['start']-.15)*16000)):int((m['start']+m['dur']+.2)*16000)]
else:
    def clip(m): a,sr=sf.read(D+'/'+m['file']); return resample_poly(a,16000,sr)
W=whisper(); K=parakeet()
for m in paras:
    x=np.concatenate([np.zeros(3200),clip(m),np.zeros(3200)]); print(f"{m['i']:02d} SAY {m['text']}\n   WHI {hear(W,x)}\n   PAR {hear(K,x)}")
