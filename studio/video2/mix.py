import json, subprocess, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import resample_poly, butter, sosfilt, sosfiltfilt, fftconvolve
SR = 48000; rng = np.random.default_rng(29)
TL = json.load(open('audio/timeline.json')); TOTAL = TL['total']; N = int(TOTAL * SR) + SR // 2
cues = json.loads(subprocess.check_output(['node', '-e', "const F=require('./film.js');console.log(JSON.stringify({sfx:F.sfx,start:F.start}))"]))
db = lambda x: 10 ** (x / 20)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo / (SR / 2), min(hi, SR * .49) / (SR / 2)], 'band', output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), 'high', output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f / (SR / 2), 'low', output='sos'), x)
T = lambda d: np.arange(int(d * SR)) / SR
nz = lambda d: rng.standard_normal(int(d * SR))
def add(buf, x, t, g=1.0, pan=0.0):
    i = int(t * SR);
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), len(buf) - i)
    if n <= 0: return
    l, r = np.cos((pan + 1) * np.pi / 4) * 1.414, np.sin((pan + 1) * np.pi / 4) * 1.414
    buf[i:i + n, 0] += x[:n] * g * l; buf[i:i + n, 1] += x[:n] * g * r
# ---------------- narration ----------------
voice = np.zeros((N, 2))
for m in TL['paras']:
    a, sr = sf.read(m['file']); a = resample_poly(a, SR, sr); f = int(.008 * SR); a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
    add(voice, a, m['start'])
v = hp(voice[:, 0], 75); v = v + .22 * bp(v, 2600, 5200) - .10 * bp(v, 220, 420)
env = np.sqrt(np.maximum(1e-9, lp(v ** 2, 12))); thr = np.percentile(env[env > 1e-3], 60); gain = np.where(env > thr, (thr / env) ** .38, 1.0); gain = lp(gain, 18); v = v * gain
meter = pyln.Meter(SR); v *= db(-16.5 - meter.integrated_loudness(v)); voice = np.stack([v, v], 1)
# ---------------- sound effects ----------------
def e(d, a=.002, k=5): t = T(d); return np.minimum(1, t / a) * np.exp(-k * t / d)
def thump(f0=120, f1=62, d=.14, n=.5): t = T(d); ph = 2 * np.pi * np.cumsum(f1 + (f0 - f1) * np.exp(-t * 32)) / SR; return np.sin(ph) * e(d) + n * bp(nz(d), 250, 2600) * e(d, .001, 16)
def click(f=2100, d=.03): t = T(d); return np.sin(2 * np.pi * f * t) * e(d, .0006, 9) + .4 * hp(nz(d), 2500) * e(d, .0005, 16)
def whoosh(d=.55, lo=350, hi=2400, g=1): x = nz(d); t = T(d) / d; w = np.sin(np.pi * t) ** 2; return (bp(x, lo, lo * 3) * (1 - t) + bp(x, hi * .4, hi) * t * .7) * w * g
def flick(): d = .022; return bp(nz(d), 1500, 7000) * e(d, .0006, 7)
def seq(n, step, fn, jit=.004, dur=None):
    L = int((n * step + .5) * SR); o = np.zeros(L)
    for i in range(n): x = fn(i); p = int(max(0, i * step + rng.normal(0, jit)) * SR); o[p:p + len(x)] += x[:max(0, L - p)] * (0.75 + .25 * rng.random())
    return o
def bell(f=1046, d=1.3): t = T(d); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in [(1, 1, 3.4), (2.0, .35, 5), (2.99, .18, 8), (4.1, .08, 12)]) * np.minimum(1, t / .003)
def marker(d=.32): t = T(d) / d; return bp(nz(d), 2200, 7500) * np.sin(np.pi * np.clip(t, 0, 1)) ** .6 * (1 + .35 * np.sin(2 * np.pi * 31 * T(d)))
def printer(d=1.12): t = T(d); g = (np.sin(2 * np.pi * 27 * t) > -.1).astype(float); g = lp(g, 300); return bp(nz(d), 1300, 5200) * g * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .05)
def stamp(): return np.concatenate([thump(170, 70, .16, 1.0), np.zeros(200)]) * 1.15
FX = {
 'slap': lambda: (thump(150, 68, .15, .9), -17), 'pop': lambda: ((lambda t: np.sin(2 * np.pi * np.cumsum(320 + 620 * np.minimum(1, t / .06)) / SR) * e(.11, .003, 5))(T(.11)), -25),
 'pan': lambda: (whoosh(.6, 300, 1900), -31), 'sheet': lambda: (whoosh(.66, 260, 2600), -27), 'whoosh': lambda: (whoosh(.5, 420, 3200), -28), 'sweep': lambda: (whoosh(1.0, 500, 3600), -30),
 'ticks': lambda: (seq(26, .058, lambda i: click(1500 + 22 * i, .02)), -31), 'tick': lambda: (click(1700, .04), -26), 'riffle': lambda: (seq(80, .0118, lambda i: flick(), .002), -28),
 'stack': lambda: (seq(24, .032, lambda i: thump(300 + i * 9, 170 + i * 6, .05, .8), .002), -25), 'stack2': lambda: (seq(11, .045, lambda i: thump(330 + i * 12, 190 + i * 7, .05, .8), .002), -25),
 'thud': lambda: (np.concatenate([thump(95, 44, .34, .5)]), -17), 'bonk': lambda: ((lambda t: (np.sin(2 * np.pi * 415 * t) + .5 * np.sin(2 * np.pi * 1090 * t)) * np.exp(-t * 34) * np.minimum(1, t / .001))(T(.22)), -20),
 'boxes': lambda: (seq(27, .048, lambda i: thump(170, 95, .07, .7), .003), -25), 'boxdrop': lambda: (seq(10, .05, lambda i: thump(150, 78, .1, .7), .008), -21), 'boxhit': lambda: (thump(160, 84, .1, .7), -22),
 'print': lambda: (printer(), -32), 'swipe': lambda: (marker(), -30), 'scratch': lambda: (np.concatenate([marker(.24), marker(.22)]), -28), 'stamp': lambda: (stamp(), -15.5), 'ding': lambda: (bell(1174, 1.2), -28),
 'roll': lambda: (lp(nz(.95), 420) * np.sin(np.pi * T(.95) / .95) + .16 * seq(16, .055, lambda i: click(900, .02))[:int(.95 * SR)], -27),
 'coins': lambda: (seq(10, .05, lambda i: bell(3100 + 140 * (i % 4), .16), .004), -30), 'coin1': lambda: (np.concatenate([bell(3300, .3)[:int(.16 * SR)], bell(3500, .4)]), -28),
 'machine': lambda: (np.tile(np.concatenate([thump(95, 60, .12, .4), .35 * bp(nz(.16), 900, 4200) * e(.16, .02, 4), np.zeros(int(.12 * SR))]), 6), -30),
 'lamps': lambda: (np.concatenate([click(900, .05), np.zeros(int(.05 * SR)), click(1200, .05)]), -23), 'fall': lambda: (np.concatenate([np.zeros(int(.38 * SR)), seq(9, .1, lambda i: thump(140 - i * 5, 60, .16, .9), .02)]), -21), 'final': lambda: (np.zeros(10), -60),
}
def passby(d=1.0): t = T(d); w = np.exp(-((t - d * .5) / (d * .17)) ** 2); f = 118 - 34 / (1 + np.exp(-(t - d * .5) * 14)); ph = 2 * np.pi * np.cumsum(f) / SR; eng = sum(np.sin(ph * k) / k ** 1.25 for k in (1, 2, 3, 4, 5)); return (lp(eng, 900) * .55 + bp(nz(d), 260, 1900) * .75) * w
FX.update({
 'pass': lambda: (passby(), -24), 'rise': lambda: ((lambda t: np.sin(2 * np.pi * np.cumsum(180 + 420 * t / .9) / SR) * np.sin(np.pi * t / .9) ** .7)(T(.9)), -31), 'riffle2': lambda: (seq(140, .0105, lambda i: flick(), .002), -29),
 'type': lambda: (np.concatenate([np.zeros(10), seq(3, .3, lambda i: click(1300, .03))]), -28), 'cloth': lambda: (whoosh(.8, 700, 5200), -24), 'spray': lambda: (hp(nz(.8), 3200) * np.sin(np.pi * T(.8) / .8) ** .5, -33),
 'fall2': lambda: ((lambda t: np.sin(2 * np.pi * np.cumsum(620 - 420 * t / .8) / SR) * np.exp(-t * 2.2) * np.minimum(1, t / .01))(T(.8)), -29), 'steps': lambda: (seq(14, .13, lambda i: thump(190, 110, .06, .8), .012), -25),
})
def peak_db(x, d): p = np.abs(x).max(); return x if p < 1e-6 else x * db(d) / p
fx = np.zeros((N, 2))
for q in cues['sfx']:
    x, lvl = FX[q['k']](); add(fx, peak_db(x, lvl + 6), q['t'], q['g'], float(rng.uniform(-.12, .12)))
ir = np.exp(-T(.22) * 26) * nz(.22) * .05; ir[0] = 1; fx = np.stack([fftconvolve(fx[:, i], ir)[:N] for i in (0, 1)], 1)
# ---------------- music bed: soft electric piano, round bass, brushes ----------------
BPM = 104; B = 60 / BPM; bed = np.zeros((N, 2)); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def ep(m, d, vel):
    t = T(d); f = hz(m); idx = 1.1 * vel * np.exp(-t * 5.5); x = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t)) * np.exp(-t * 1.55) + .10 * vel * np.sin(2 * np.pi * f * 6.98 * t) * np.exp(-t * 16)
    return x * np.minimum(1, t / .006) * np.minimum(1, np.maximum(0, d - t) / .12) * (1 + .05 * np.sin(2 * np.pi * 4.6 * t)) * vel
def bass(m, d, vel): t = T(d); f = hz(m); return (np.sin(2 * np.pi * f * t) + .28 * np.sin(4 * np.pi * f * t) + .07 * np.sin(6 * np.pi * f * t)) * np.minimum(1, t / .008) * np.exp(-t * 2.1) * np.minimum(1, np.maximum(0, d - t) / .06) * vel
def shaker(vel): d = .075; return hp(nz(d), 5200) * np.sin(np.pi * T(d) / d) ** 1.4 * vel
def kick(vel): d = .2; t = T(d); return np.sin(2 * np.pi * np.cumsum(47 + 62 * np.exp(-t * 42)) / SR) * np.exp(-t * 17) * vel
CH = [(41, [60, 63, 67, 68]), (37, [60, 63, 65, 68]), (44, [58, 60, 63, 67]), (39, [58, 60, 65, 67])]          # Fm9, Dbmaj9, Abmaj9, Eb6/9
DK = [(41, [60, 63, 68]), (40, [58, 60, 64, 67]), (39, [58, 60, 63, 67]), (37, [56, 60, 63, 65])]              # Fm, C7/E, Cm7/Eb, Dbmaj7: line walks down
st = cues['start']; w = lambda sc, k, n=1: [x for p in TL['paras'] if p['scene'] == sc for x in p['words'] if x['w'] == k][n - 1]['t']
dark = lambda t: st['s3'] <= t < st['s4'] or st['s11'] <= t < st['s12']
def level(t):
    if w('s1', 'no') - .35 < t < w('s1', 'this') - .3: return 0
    if w('s4', 'ferrari', 2) - .2 < t < st['s5'] + .1: return 0
    if t > w('s12', 'yes') - .15: return 0
    if t < .9: return 1
    if st['s3'] <= t < w('s3', 'one', 2) - .4 or st['s11'] <= t < w('s11', 'so') - .4: return 1
    if st['s4'] <= t < w('s4', 'showed') or st['s12'] <= t < w('s12', 'about'): return 2
    return 3
bar = 4 * B; n = int(TOTAL / bar) + 1
for b in range(n):
    t0 = b * bar; root, ch = (DK if dark(t0) else CH)[b % 4]; hu = lambda: rng.normal(0, .006)
    for bt, dur, vel in [(0, 1.6, .75), (1.5, 1.2, .5), (3, 1.0, .5)]:
        t = t0 + bt * B; L = level(t)
        if L: [add(bed, ep(m, dur * B, vel * (.9 + .15 * rng.random())), t + hu() + i * .009, .13, (-.25, -.08, .1, .25)[i % 4]) for i, m in enumerate(ch)]
    for bt, m, vel in [(0, root, 1), (.75, root, .5), (1.5, root + 12, .55), (2, root, .8), (2.75, root, .5), (3.5, root + 7, .55)]:
        t = t0 + bt * B; L = level(t)
        if L >= 2: add(bed, bass(m, .62 * B, vel), t + hu() * .5, .20)
    for h in range(8):  # brushes
        t = t0 + (h * .5 + (.06 if h % 2 else 0)) * B
        if level(t) >= 3: add(bed, shaker(.55 if h % 2 else .9), t + hu() * .5, .05, .2)
    for bt in (0, 2):
        if level(t0 + bt * B) >= 3: add(bed, kick(1), t0 + bt * B, .22)
te = w('s12', 'yes') + .12   # closing chord under the stamp
for i, m in enumerate([44, 51, 60, 63, 67, 68, 72]): add(bed, ep(m, 2.6, .85) if m > 50 else bass(m, 2.6, .9), te + i * .016, .15 if m > 50 else .2, (i - 3) * .09)
bed = np.stack([lp(hp(bed[:, i], 38), 5200) for i in (0, 1)], 1); ir2 = nz(.9) * np.exp(-T(.9) * 7) * .012; wet = np.stack([fftconvolve(bed[:, i], np.roll(ir2, i * 97))[:N] for i in (0, 1)], 1); bed = bed + wet * .5
bed *= db(-33.0 - meter.integrated_loudness(bed)) if True else 1
act = lp((np.abs(voice[:, 0]) > .012).astype(float), 3.0); act = np.clip(act * 1.6, 0, 1); bed *= (1 + .55 * (1 - act))[:, None]
fade = np.ones(N); k = int(.7 * SR); endi = int(TOTAL * SR); fade[endi - k:endi] = np.linspace(1, 0, k); fade[endi:] = 0; bed *= fade[:, None]
mix = voice + fx * .8 + bed
mix *= db(-15.0 - meter.integrated_loudness(mix)); pk = np.abs(resample_poly(mix, 4, 1, axis=0)).max(); lim = db(-1.5)
if pk > lim:  # gentle look-ahead limiter
    a = np.abs(mix).max(1); g = np.minimum(1, lim * .96 / np.maximum(a, 1e-6)); from scipy.ndimage import minimum_filter1d, uniform_filter1d; g = uniform_filter1d(minimum_filter1d(g, 481), 481); mix *= g[:, None]
mix = mix[:int(TOTAL * SR)]; sf.write('audio/mix.wav', mix, SR, subtype='PCM_16')
seg = lambda x: round(meter.integrated_loudness(x[:len(mix)]), 1)
print('mix LUFS', seg(mix), 'peak dB', round(20 * np.log10(np.abs(mix).max()), 2), '| voice', seg(voice), 'bed', seg(bed), 'fx', seg(fx * .8), '| fx cues', len(cues['sfx']), '| secs', round(len(mix) / SR, 2))
