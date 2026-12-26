import json, subprocess, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import resample_poly, butter, sosfilt, lfilter, fftconvolve
SR = 48000; rng = np.random.default_rng(1974)
TL = json.load(open('audio/timeline.json')); TOTAL = TL['total']; N = int(TOTAL * SR) + SR // 2
cues = json.loads(subprocess.check_output(['node', '-e', "const F=require('./film.js');console.log(JSON.stringify({sfx:F.sfx,start:F.start}))"]))
db = lambda x: 10 ** (x / 20)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo / (SR / 2), min(hi, SR * .49) / (SR / 2)], 'band', output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), 'high', output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), 'low', output='sos'), x)
T = lambda d: np.arange(int(d * SR)) / SR
nz = lambda d: rng.standard_normal(int(d * SR))
def add(buf, x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), len(buf) - i)
    if n <= 0: return
    l, r = np.cos((pan + 1) * np.pi / 4) * 1.414, np.sin((pan + 1) * np.pi / 4) * 1.414
    buf[i:i + n, 0] += x[:n] * g * l; buf[i:i + n, 1] += x[:n] * g * r
# ---------------- narration ----------------
voice = np.zeros((N, 2))
for m in TL['paras']:
    a, sr = sf.read(m['file']); a = resample_poly(a, SR, sr); f = int(.008 * SR); a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f); add(voice, a, m['start'])
v = hp(voice[:, 0], 75); v = v + .22 * bp(v, 2600, 5200) - .10 * bp(v, 220, 420)
env = np.sqrt(np.maximum(1e-9, lp(v ** 2, 12))); thr = np.percentile(env[env > 1e-3], 60); gain = np.where(env > thr, (thr / env) ** .38, 1.0); v = v * lp(gain, 18)
meter = pyln.Meter(SR); v *= db(-16.5 - meter.integrated_loudness(v)); voice = np.stack([v, v], 1)
# ---------------- sound effects ----------------
def e(d, a=.002, k=5): t = T(d); return np.minimum(1, t / a) * np.exp(-k * t / d)
def cat(*xs): return np.concatenate(xs)
def gap(d): return np.zeros(int(d * SR))
def mixat(d, parts):
    o = np.zeros(int(d * SR))
    for t0, x, g in parts: i = int(t0 * SR); n = min(len(x), len(o) - i); o[i:i + n] += x[:n] * g
    return o
def thump(f0=120, f1=62, d=.14, n=.5): t = T(d); ph = 2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t * 32)) / SR; return np.sin(ph) * e(d) + n * bp(nz(d), 250, 2600) * e(d, .001, 16)
def click(f=2100, d=.03): t = T(d); return np.sin(2 * np.pi * f * t) * e(d, .0006, 9) + .4 * hp(nz(d), 2500) * e(d, .0005, 16)
def whoosh(d=.55, lo=350, hi=2400): x = nz(d); t = T(d) / d; return (bp(x, lo, lo * 3) * (1 - t) + bp(x, hi * .4, hi) * t * .7) * np.sin(np.pi * t) ** 2
def flick(): d = .022; return bp(nz(d), 1500, 7000) * e(d, .0006, 7)
def seq(n, step, fn, jit=.004):
    L = int((n * step + .5) * SR); o = np.zeros(L)
    for i in range(n): x = fn(i); p = int(max(0, i * step + rng.normal(0, jit)) * SR); o[p:p + len(x)] += x[:max(0, L - p)] * (.75 + .25 * rng.random())
    return o
def bell(f=1046, d=1.3): t = T(d); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in [(1, 1, 3.4), (2.0, .35, 5), (2.99, .18, 8), (4.1, .08, 12)]) * np.minimum(1, t / .003)
def rustle(d, dens=70):
    o = np.zeros(int(d * SR)); w = np.sin(np.pi * np.linspace(0, 1, len(o))) ** .5
    for _ in range(int(dens * d)): k = .012 + .03 * rng.random(); g = bp(nz(k), 1100 + 1800 * rng.random(), 7200) * np.hanning(int(k * SR)); p = int(rng.random() * (len(o) - len(g))); o[p:p + len(g)] += g * (.3 + .7 * rng.random())
    return o * w
def marker(d=.3): t = T(d) / d; return bp(nz(d), 2200, 7500) * np.sin(np.pi * np.clip(t, 0, 1)) ** .6 * (1 + .35 * np.sin(2 * np.pi * 31 * T(d)))
def flapclack(): d = .045; return bp(nz(d), 900, 5200) * e(d, .0006, 8) + .5 * thump(420, 240, d, .3)          # one flap of the board
def flaps(n=30, span=.62):   # a clatter that thins out, like the real boards
    o = np.zeros(int((span + .3) * SR))
    for i in range(n): p = int(span * (1 - (1 - rng.random()) ** .72) * SR); x = flapclack(); o[p:p + len(x)] += x * (.35 + .65 * rng.random())
    return o
def cabin(f1, f2): # soft two-tone cabin chime
    t = T(1.5); w = lambda f: (np.sin(2 * np.pi * f * t) + .22 * np.sin(4 * np.pi * f * t)) * np.minimum(1, t / .012) * np.exp(-t * 3.1); return mixat(2.3, [(0, w(f1), 1), (.42, w(f2), 1)])
def gliss(f0, f1, d, k=1.0): t = T(d); f = f0 * (f1 / f0) ** (t / d) ** k; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** .5
def creak(): d = .55; t = T(d); f = 210 + 90 * np.sin(2 * np.pi * 1.7 * t) + 30 * np.sin(2 * np.pi * 9 * t); return lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 1900) * np.sin(np.pi * t / d) ** .7 * (.6 + .4 * np.sin(2 * np.pi * 23 * t))
def fly(d=1.5): t = T(d) / d; w = np.exp(-((t - .5) / .2) ** 2); return (lp(nz(d), 900) * .9 + bp(nz(d), 700, 2600) * .35) * w + .10 * np.sin(2 * np.pi * np.cumsum(330 - 120 * t) / SR) * w
def slidey(d=.3, lo=500, hi=3200, end=1): t = T(d) / d; return mixat(d + .12, [(0, bp(nz(d), lo, hi) * np.sin(np.pi * np.clip(t, 0, 1)) ** .7 * (1 + .3 * np.sin(2 * np.pi * 47 * T(d))), .8), (d - .02, thump(230, 120, .08, 1.0), end)])
def metal(fs, d, k): t = T(d); return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k * (1 + i * .5)) for i, (f, a) in enumerate(fs)) * np.minimum(1, t / .001)
FX = {
 'beep': lambda: (mixat(.4, [(0, np.sin(2 * np.pi * 1568 * T(.09)) * np.hanning(int(.09 * SR)), 1), (.12, np.sin(2 * np.pi * 2093 * T(.13)) * np.hanning(int(.13 * SR)), 1)]), -27), 'bin': lambda: (mixat(.6, [(0, click(900, .05), .7), (.03, thump(210, 110, .12, .9), 1), (.05, whoosh(.4, 300, 1800), .5)]), -20),
 'buckle': lambda: (mixat(.35, [(0, click(1500, .04), .8), (.0, bp(nz(.03), 1500, 7000) * e(.03, .0004, 8), .8), (.075, click(2350, .05), 1), (.075, thump(300, 170, .05, .8), .7)]), -18), 'unbuckle': lambda: (mixat(.3, [(0, click(2500, .04), 1), (.05, bp(nz(.05), 1200, 6000) * e(.05, .0006, 7), .7)]), -21),
 'cardin': lambda: (mixat(.7, [(0, whoosh(.3, 500, 3000), .6), (.20, thump(170, 78, .15, .9), 1), (.33, thump(150, 80, .1, .4), .35)]), -17), 'carousel': lambda: ((lambda d: (lp(nz(d), 240) * 1.4 + .22 * bp(nz(d), 700, 1800) * (.5 + .5 * np.sin(2 * np.pi * 1.37 * T(d))) ** 3) * np.minimum(1, T(d) / .5) * np.minimum(1, (d - T(d)) / .8))(5.0), -31),
 'chime': lambda: (cabin(740, 587), -23), 'final': lambda: (cabin(587, 740), -25), 'clang': lambda: (mixat(1.1, [(0, metal([(523, 1), (1187, .7), (1963, .45), (2741, .25)], 1.0, 7), 1), (0, thump(190, 90, .12, .7), .8)]), -20), 'creak': lambda: (creak(), -34),
 'dial': lambda: (seq(7, .036, lambda i: click(1300 + 60 * i, .025), .002), -25), 'ding': lambda: (bell(1319, 1.4), -27), 'fall': lambda: (mixat(1.7, [(0, gliss(1250, 260, 1.05, 1.2), .55), (0, whoosh(1.0, 300, 1700), .5), (1.12, thump(80, 38, .4, .5), .8)]), -24), 'flaps': lambda: (flaps(), -25),
 'flip': lambda: (mixat(.4, [(0, whoosh(.24, 700, 4600), 1), (.15, bp(nz(.05), 700, 4200) * e(.05, .001, 7), 1.1)]), -25), 'flyby': lambda: (fly(1.5), -24), 'glide': lambda: (mixat(1.6, [(0, whoosh(1.5, 260, 1500), 1), (0, gliss(620, 300, 1.4), .12)]), -28), 'kachunk': lambda: (mixat(.42, [(0, thump(210, 100, .09, 1.2), .9), (.012, click(1250, .04), .7), (.13, thump(320, 180, .06, 1.2), .8), (.15, bp(nz(.09), 1200, 5200) * e(.09, .001, 6), .6)]), -18),
 'land': lambda: (mixat(.4, [(0, thump(185, 92, .13, .9), 1), (.17, thump(170, 90, .08, .5), .25)]), -20), 'machine': lambda: ((lambda d: np.tile(cat(thump(95, 60, .11, .4), .35 * bp(nz(.13), 900, 4200) * e(.13, .02, 4), gap(.08), .5 * thump(140, 90, .08, .5), .3 * bp(nz(.06), 1500, 5000) * e(.06, .002, 5), gap(.06)), int(d / .52)) * np.minimum(1, np.linspace(0, 6, int(d / .52) * int(.52 * SR) + 99)[:int(d / .52) * (int(.11 * SR) + int(.13 * SR) + int(.08 * SR) + int(.08 * SR) + int(.06 * SR) + int(.06 * SR))]))(6.6), -34),
 'mark': lambda: (marker(.42), -29), 'pop': lambda: ((lambda t: np.sin(2 * np.pi * np.cumsum(320 + 620 * np.minimum(1, t / .06)) / SR) * e(.11, .003, 5))(T(.11)), -25), 'popmany': lambda: (seq(13, .042, lambda i: (lambda t: np.sin(2 * np.pi * np.cumsum(420 + 30 * (i % 5) + 560 * np.minimum(1, t / .04)) / SR) * e(.07, .002, 5))(T(.07)), .006), -29), 'pour': lambda: (mixat(1.9, [(0, rustle(1.8, 190), 1), (.1, seq(40, .036, lambda i: flick(), .01), .5)]), -24),
 'print': lambda: ((lambda d: bp(nz(d), 1300, 5200) * lp((np.sin(2 * np.pi * 27 * T(d)) > -.1).astype(float), 300) * np.minimum(1, T(d) / .02) * np.minimum(1, (d - T(d)) / .05))(.6), -30), 'riffle': lambda: (seq(62, .021, lambda i: flick(), .004), -29), 'rise': lambda: (mixat(1.6, [(i * .09, bell(f, 1.0), .5) for i, f in enumerate((587, 659, 740, 880, 988, 1175))]), -29),
 'rings': lambda: (mixat(1.5, [(0, whoosh(.95, 260, 2600), 1)] + [(.10 + i * .085, bell(f, .9), .16) for i, f in enumerate((587, 740, 880, 1109))]), -25), 'roll': lambda: (lp(nz(1.0), 420) * np.sin(np.pi * T(1.0)) + .16 * seq(16, .055, lambda i: click(900, .02))[:SR], -28), 'shade': lambda: (slidey(.26, 420, 2600, 1.1), -23), 'shadeup': lambda: (slidey(.30, 600, 3600, .5), -27),
 'shopbell': lambda: (mixat(1.6, [(0, bell(2349, 1.2), 1), (.13, bell(1865, 1.3), .9), (.30, bell(2349, 1.1), .35)]), -29), 'slice': lambda: (mixat(.4, [(0, bp(nz(.16), 1800, 8000) * np.hanning(int(.16 * SR)), 1), (.13, thump(260, 150, .06, 1), .7)]), -24), 'slide': lambda: (mixat(1.0, [(0, bp(nz(.8), 260, 1500) * np.sin(np.pi * T(.8) / .8), 1), (.78, thump(180, 100, .08, .9), .9)]), -25),
 'snap': lambda: (mixat(.9, [(0, bp(nz(.03), 1200, 8000) * e(.03, .0003, 9), 1.5), (.01, thump(320, 180, .05, 1.0), .8), (.16, metal([(830, 1), (1720, .5)], .4, 12), .4), (.22, click(2300, .035), .4)]), -17), 'snore': lambda: ((lambda d: (bp(nz(d), 180, 700) * (.5 + .5 * np.sin(2 * np.pi * .55 * T(d) - 1.2)) ** 2) * np.minimum(1, T(d) / .3) * np.minimum(1, (d - T(d)) / .5))(2.9), -32), 'squash': lambda: (mixat(.8, [(0, thump(120, 48, .26, .8), 1), (.05, gliss(420, 130, .34), .35), (.3, thump(140, 80, .08, .5), .3)]), -17),
 'stack': lambda: (seq(26, .036, lambda i: thump(300 + i * 8, 170 + i * 5, .05, .9), .003), -26), 'stamp': lambda: (thump(170, 70, .16, 1.0) * 1.15, -16), 'steps': lambda: (seq(34, .155, lambda i: thump(190 + 50 * rng.random(), 95, .06, .9) * (.4 + .6 * rng.random()), .045), -32), 'sticker': lambda: (mixat(.25, [(0, thump(230, 120, .07, 1.3), 1), (.004, flick(), .8)]), -20), 'strike': lambda: (marker(.2), -27),
 'takeoff': lambda: ((lambda d: (lp(nz(d), 700) + .5 * bp(nz(d), 500, 2400)) * np.clip(T(d) / d, 0, 1) ** .8 * np.minimum(1, (d - T(d)) / .9) + .06 * gliss(180, 420, d))(2.6), -24), 'thud': lambda: (mixat(.6, [(0, thump(115, 50, .24, .6), 1), (.24, thump(120, 60, .12, .5), .3)]), -18), 'tick': lambda: (click(1700, .04), -26), 'ticketpop': lambda: (mixat(.4, [(0, (lambda t: np.sin(2 * np.pi * np.cumsum(380 + 760 * np.minimum(1, t / .07)) / SR) * e(.13, .003, 5))(T(.13)), 1), (.03, rustle(.22, 90), .7)]), -24),
 'ticks': lambda: (seq(24, .03, lambda i: click(1500 + 24 * i, .02), .002), -31), 'till': lambda: (mixat(1.3, [(0, thump(260, 150, .07, 1.0), .7), (.07, bell(2093, 1.1), .55), (.12, bp(nz(.22), 800, 3600) * e(.22, .01, 4), .35)] + [(.2 + .05 * i, bell(3100 + 160 * (i % 4), .16), .12) for i in range(6)]), -26), 'trolley': lambda: ((lambda d: (seq(52, .05, lambda i: click(700 + 500 * rng.random(), .03) * (.3 + .7 * rng.random()), .012)[:int(d * SR)] + .5 * lp(nz(d), 500)) * np.sin(np.pi * T(d) / d) ** .8)(2.7), -28),
 'whoosh': lambda: (whoosh(.5, 420, 3200), -27), 'zip': lambda: (mixat(.5, [(0, whoosh(.36, 700, 5200), 1), (0, gliss(500, 1500, .3), .10)]), -27),
}
def peak_db(x, d): p = np.abs(x).max(); return x if p < 1e-6 else x * db(d) / p
fx = np.zeros((N, 2))
for q in cues['sfx']: x, lvl = FX[q['k']](); add(fx, peak_db(x, lvl + 6), q['t'], q['g'], float(rng.uniform(-.15, .15)))
ir = np.exp(-T(.25) * 24) * nz(.25) * .05; ir[0] = 1; fx = np.stack([fftconvolve(fx[:, i], ir)[:N] for i in (0, 1)], 1)
# ---------------- music: an airport lounge. nylon guitar, upright bass, vibraphone, soft bossa drums; written for this film ----------------
BPM = 126; B = 60 / BPM; bed = np.zeros((N, 2)); hz = lambda m: 440 * 2 ** ((m - 69) / 12); _pc = {}
def nylon(m, vel):   # plucked string: a short burst of noise in a tuned loop
    if m not in _pc:
        f = hz(m); D = SR / f - .5; n = int(D); fr = D - n; g = .9962 if m < 60 else .9945; a = np.zeros(n + 3); a[0] = 1; a[n] -= g * .5 * (1 - fr); a[n + 1] -= g * .5; a[n + 2] -= g * .5 * fr
        x = np.zeros(int(1.5 * SR)); x[:n] = lp(rng.standard_normal(n * 3), 2600)[-n:]; y = lfilter([1], a, x); y = y + .35 * bp(y, 95, 260); y *= np.minimum(1, T(1.5) / .002); _pc[m] = y / np.abs(y).max()
    return _pc[m] * vel
def damp(x, d): n = min(len(x), int(d * SR)); y = x[:n].copy(); k = min(n, int(.05 * SR)); y[-k:] *= np.linspace(1, 0, k); return y
def bass(m, d, vel): t = T(d); f = hz(m); return (np.sin(2 * np.pi * f * t) + .30 * np.sin(4 * np.pi * f * t) + .10 * np.sin(6 * np.pi * f * t)) * np.minimum(1, t / .010) * np.exp(-t * 2.3) * np.minimum(1, np.maximum(0, d - t) / .06) * vel
def vibe(m, d, vel): t = T(d); f = hz(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 1.5) + .20 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 7) + .05 * np.sin(2 * np.pi * f * 10 * t) * np.exp(-t * 18)) * (1 + .16 * np.sin(2 * np.pi * 5.1 * t)) * np.minimum(1, t / .002) * np.minimum(1, np.maximum(0, d - t) / .15) * vel
def flute(m, d, vel): t = T(d); f = hz(m) * (1 + .004 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / .35)); ph = 2 * np.pi * np.cumsum(f) / SR; en = np.minimum(1, t / .07) * np.minimum(1, np.maximum(0, d - t) / .12); return (np.sin(ph) + .16 * np.sin(2 * ph) + .05 * np.sin(3 * ph) + .05 * bp(nz(d), 1500, 5000)) * en * vel
def shaker(vel): d = .06; return hp(nz(d), 5600) * np.sin(np.pi * T(d) / d) ** 1.4 * vel
def rim(vel): d = .05; return (np.sin(2 * np.pi * 1720 * T(d)) + .5 * np.sin(2 * np.pi * 2480 * T(d))) * e(d, .0006, 9) * vel
def kick(vel): d = .2; t = T(d); return np.sin(2 * np.pi * np.cumsum(47 + 50 * np.exp(-t * 42)) / SR) * np.exp(-t * 17) * vel
MAJ = [(43, [59, 62, 66, 69]), (43, [58, 62, 64, 69]), (42, [57, 61, 64, 68]), (47, [57, 60, 63, 66]), (40, [55, 59, 62, 66]), (45, [55, 61, 66, 71]), (38, [54, 57, 61, 64]), (38, [54, 59, 64, 69])]   # Gmaj9 Gm6/9 F#m9 B7b9 Em9 A13 Dmaj9 D6/9
MIN = [(47, [57, 61, 62, 66]), (43, [57, 59, 62, 66]), (40, [55, 59, 62, 66]), (42, [58, 61, 64, 67])]                                                                                                 # Bm9 Gmaj7 Em9 F#7b9
st = cues['start']; w = lambda sc, k, n=1: [x for p in TL['paras'] if p['scene'] == sc for x in p['words'] if x['w'] == k][n - 1]['t']
def level(t):   # 0 silence, 1 guitar, 2 plus bass, 3 plus drums, 4 plus vibraphone
    if w('s1', 'it', 3) - .25 < t < w('s1', 'miles') + 1.0: return 0
    if w('s2', 'was') - .15 < t < w('s2', 'bigger') + .55: return 0
    if w('s3', 'you', 3) - .3 < t < w('s3', 'paid') + .35: return 1 if t < w('s3', 'delta', 3) - .15 else 0
    if w('s5', 'delta') - .2 < t < w('s5', 'but') - .1: return 1
    if w('s5', 'the', 4) - .2 < t < st['s6'] + .1: return 0
    if w('s6', 'borrowing') - .3 < t < st['s7'] + .1: return 1
    if st['s7'] <= t < w('s7', 'people', 2) - .2: return 1
    if w('s8', 'for') - .15 < t < st['s9'] + .1: return 0
    if st['s9'] <= t < w('s9', 'air') - .1: return 0
    if w('s9', 'lost') - .2 < t < st['s10'] + .1: return 0
    if st['s10'] <= t < w('s10', 'in') - .2: return 1
    if w('s11', 'they') - .2 < t < st['s12'] + .1: return 1 if t < w('s11', 'are') - .1 else 0
    if w('s12', 'somewhere') - .2 < t < st['s13'] + .1: return 2
    if w('s13', 'close') - .2 < t < w('s13', "that's") - .1: return 0
    if t > w('s13', 'will') - .05: return 0
    if t > w('s13', "that's") - .2: return 2
    if t < 1.0: return 1
    if st['s5'] <= t < st['s6'] or st['s8'] <= t < st['s9']: return 2
    if st['s4'] <= t < st['s5'] or st['s12'] <= t or st['s2'] <= t < st['s3'] or t > w('s10', 'in') and t < st['s11']: return 4
    return 3
bar = 4 * B; nb = int(TOTAL / bar) + 1; G1 = (0, 3, 6); G2 = (2, 5)          # 3-2 bossa pattern over two bars, in eighths
dark = lambda t: st['s7'] <= t < w('s7', 'people', 2) or st['s9'] <= t < w('s10', 'in')
for b in range(nb):
    t0 = b * bar; root, ch = MIN[b % 4] if dark(t0) else MAJ[b % 8]; hu = lambda: rng.normal(0, .005)
    for h in (G1 if b % 2 == 0 else G2):
        t = t0 + h * B / 2
        if level(t): [add(bed, damp(nylon(m, .8 + .2 * rng.random()), (1.35 if h in (0, 6) else .95) * B), t + hu() + i * .011, .15, (-.32, -.16, -.02, .10)[i]) for i, m in enumerate(ch)]
    if level(t0): add(bed, damp(nylon(root, .9), 1.7 * B), t0 + hu(), .12, -.2)
    fif = root + 7 if root < 42 else root - 5
    for h, m, d, ve in [(0, root, 1.35, 1), (3, fif, .45, .55), (4, fif, 1.35, .9), (7, root, .45, .5)]:
        t = t0 + h * B / 2
        if level(t) >= 2: add(bed, bass(m, d * B, ve), t + hu() * .5, .22)
    for h in range(16):
        t = t0 + h * B / 4
        if level(t) >= 3: add(bed, shaker((.9, .35, .6, .4)[h % 4]), t + hu() * .4, .050, .25)
    for h in (G1 if b % 2 == 0 else G2):
        t = t0 + h * B / 2
        if level(t) >= 3: add(bed, rim(1), t + hu() * .3, .045, -.28)
    for h in (0, 3, 4, 7):
        t = t0 + h * B / 2
        if level(t) >= 3: add(bed, kick(1 if h in (0, 4) else .5), t, .16)
    ph = b % 8   # a sparse vibraphone line that leaves two bars of air
    for h, i, d in {0: [(2, 3, 1.6), (5, 2, 1.0)], 1: [(0, 3, 2.4)], 4: [(1, 1, .9), (3, 2, .9), (5, 3, 2.0)], 5: [(4, 2, 1.8)], 6: [(2, 3, 1.4), (6, 1, 1.4)]}.get(ph, []):
        t = t0 + h * B / 2
        if level(t) >= 4: add(bed, vibe(ch[i] + 12, d * B + .8, .8), t + hu(), .085, .34)
for i, m in enumerate((66, 69, 73, 76, 81)): add(bed, vibe(m, 2.2, .7), .12 + i * .10, .07, -.3 + i * .15)                                           # opening
for t, m, d in [(w('s7', 'people') + .2, 78, 1.4), (w('s7', 'flying') + .1, 74, 1.8), (w('s7', 'seventy') + .9, 71, 2.4), (st['s10'] + .55, 74, 1.2), (st['s10'] + 1.5, 73, 1.2), (st['s10'] + 2.4, 71, 2.6)]: add(bed, flute(m, d, .55), t, .075, .2)   # lonely notes: parked planes, unclaimed suitcase
tc = w('s13', 'will') + .28   # the last cadence
for i, m in enumerate((55, 61, 66, 71)): add(bed, damp(nylon(m, 1), .5), tc - .02 + i * .012, .16, -.2 + i * .1)
add(bed, bass(45, .5, .9), tc, .22)
for i, m in enumerate((38, 54, 57, 61, 64, 66)): add(bed, bass(38, 2.0, 1) if i == 0 else nylon(m, 1), tc + .62 + i * .022, .24 if i == 0 else .17, (i - 3) * .09)
for i, m in enumerate((74, 78, 81, 85, 88)): add(bed, vibe(m, 1.9, .8), tc + .80 + i * .085, .085, .35 - i * .12)
bed = np.stack([lp(hp(bed[:, i], 40), 8500) for i in (0, 1)], 1); ir2 = nz(1.0) * np.exp(-T(1.0) * 6.5) * .012; wet = np.stack([fftconvolve(bed[:, i], np.roll(ir2, i * 97))[:N] for i in (0, 1)], 1); bed = bed + wet * .6
bed *= db(-31.5 - meter.integrated_loudness(bed))
act = lp((np.abs(voice[:, 0]) > .012).astype(float), 3.0); act = np.clip(act * 1.6, 0, 1); bed *= (1 + .75 * (1 - act))[:, None]
fade = np.ones(N); k = int(.35 * SR); endi = int(TOTAL * SR); fade[endi - k:endi] = np.linspace(1, 0, k); fade[endi:] = 0; bed *= fade[:, None]; fx *= fade[:, None]
mix = voice + fx * .8 + bed
mix *= db(-15.0 - meter.integrated_loudness(mix)); pk = np.abs(resample_poly(mix, 4, 1, axis=0)).max(); lim = db(-2.8)   # room for the overshoot of the AAC encoder
if pk > lim:
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    a = np.abs(mix).max(1); g = np.minimum(1, lim * .96 / np.maximum(a, 1e-6)); g = uniform_filter1d(minimum_filter1d(g, 481), 481); mix *= g[:, None]
mix = mix[:int(TOTAL * SR)]; sf.write('audio/mix.wav', mix, SR, subtype='PCM_16')
seg = lambda x: round(meter.integrated_loudness(x[:len(mix)]), 1)
print('mix LUFS', seg(mix), 'peak dB', round(20 * np.log10(np.abs(mix).max()), 2), '| voice', seg(voice), 'bed', seg(bed), 'fx', seg(fx * .8), '| fx cues', len(cues['sfx']), '| secs', round(len(mix) / SR, 2))
r = lambda x, t, d=.25: 20 * np.log10(np.sqrt(np.mean(x[int(t * SR):int((t + d) * SR), 0] ** 2)) + 1e-9)
bad = [(q['k'], q['t'], round(r(fx * .8, q['t']) - r(voice, q['t']), 1)) for q in cues['sfx'] if q['t'] + .3 < TOTAL and r(voice, q['t']) > -30 and r(fx * .8, q['t']) - r(voice, q['t']) > -5]
print('effects within 5 dB of the voice:', bad)
rb = [(round(t, 1), round(r(bed, t, 1.0) - r(voice, t, 1.0), 1)) for t in np.arange(2, TOTAL - 3, 4) if r(voice, t, 1.0) > -28]; print('bed against voice, dB, worst five:', sorted(rb, key=lambda x: -x[1])[:5])
