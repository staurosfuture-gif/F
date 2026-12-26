import json, subprocess, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import resample_poly, butter, sosfilt, fftconvolve
SR = 48000; rng = np.random.default_rng(1225)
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
def sleigh(d=.16):   # one shake of small bells: many bright, slightly detuned partials
    t = T(d); x = np.zeros_like(t)
    for f in (4180, 4730, 5390, 6120, 7050, 8240, 9310): x += np.sin(2 * np.pi * f * (1 + rng.normal(0, .006)) * t + rng.random() * 6.28) * (.6 + .4 * rng.random())
    return (x * .16 + .5 * bp(nz(d), 4800, 11000)) * e(d, .003, 6.5)
def rustle(d, dens=70):  # paper: short random grains
    o = np.zeros(int(d * SR)); w = np.sin(np.pi * np.linspace(0, 1, len(o))) ** .5
    for _ in range(int(dens * d)): k = .012 + .03 * rng.random(); g = bp(nz(k), 1100 + 1800 * rng.random(), 7200) * np.hanning(int(k * SR)); p = int(rng.random() * (len(o) - len(g))); o[p:p + len(g)] += g * (.3 + .7 * rng.random())
    return o * w
def marker(d=.3): t = T(d) / d; return bp(nz(d), 2200, 7500) * np.sin(np.pi * np.clip(t, 0, 1)) ** .6 * (1 + .35 * np.sin(2 * np.pi * 31 * T(d)))
def pencil(): return seq(5, .062, lambda i: bp(nz(.05), 1700 + 250 * (i % 2), 5200) * np.hanning(int(.05 * SR)), .006)
def shake(n=4, step=.13): return seq(n, step, lambda i: sleigh(.2), .008)
def creak(): d = .55; t = T(d); f = 210 + 90 * np.sin(2 * np.pi * 1.7 * t) + 30 * np.sin(2 * np.pi * 9 * t); return lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 1900) * np.sin(np.pi * t / d) ** .7 * (.6 + .4 * np.sin(2 * np.pi * 23 * t))
def wind(d=2.6): t = T(d); return (bp(nz(d), 240, 700) * (.6 + .4 * np.sin(2 * np.pi * .7 * t)) + .5 * bp(nz(d), 700, 1300) * (.5 + .5 * np.sin(2 * np.pi * 1.1 * t + 1))) * np.sin(np.pi * t / d) ** .8
def washer(d=1.7): t = T(d); return (lp(nz(d), 520) * (.55 + .45 * np.sin(2 * np.pi * 1.5 * t)) + .35 * bp(nz(d), 900, 2600) * np.maximum(0, np.sin(2 * np.pi * 1.5 * t + 1)) ** 2) * np.sin(np.pi * t / d) ** .5
FX = {
 'jingle': lambda: (shake(5, .125), -25), 'paper': lambda: (rustle(.55), -25), 'flip': lambda: (mixat(.4, [(0, whoosh(.24, 700, 4600), 1), (.15, bp(nz(.05), 700, 4200) * e(.05, .001, 7), 1.1)]), -24), 'swish': lambda: (whoosh(.5, 420, 3200), -28), 'slap': lambda: (thump(150, 68, .15, .9), -17.5),
 'pop': lambda: ((lambda t: np.sin(2 * np.pi * np.cumsum(320 + 620 * np.minimum(1, t / .06)) / SR) * e(.11, .003, 5))(T(.11)), -25), 'pan': lambda: (whoosh(.6, 300, 1900), -31), 'lid': lambda: (mixat(.7, [(0, thump(240, 120, .1, .9), 1), (.03, whoosh(.45, 500, 3600), .8)]), -20),
 'drop': lambda: (mixat(.55, [(0, whoosh(.2, 500, 2600), .4), (.15, thump(190, 96, .12, .9), 1), (.17, bell(1760, .3), .10)]), -18.5), 'tick': lambda: (click(1700, .04), -26), 'write': lambda: (pencil(), -30), 'stamp': lambda: (thump(170, 70, .16, 1.0) * 1.15, -15.5), 'ding': lambda: (bell(1319, 1.4), -26),
 'shower': lambda: (seq(60, .032, lambda i: flick() * (.5 + .5 * rng.random()), .012), -31), 'thud': lambda: (mixat(.75, [(.13, thump(110, 52, .22, .6), 1), (.38, thump(120, 60, .14, .5), .35), (.52, thump(120, 62, .1, .4), .14)]), -18), 'flipall': lambda: (seq(4, .06, lambda i: cat(whoosh(.18, 700, 4200), bp(nz(.03), 900, 4200) * e(.03, .001, 7)), .004), -26),
 'unroll': lambda: (mixat(1.1, [(0, rustle(1.0, 130), 1), (.92, thump(150, 80, .1, .6), .9)]), -25), 'swipe': lambda: (marker(), -30), 'riffle': lambda: (seq(70, .0225, lambda i: flick(), .004), -29), 'moth': lambda: (seq(26, .05, lambda i: bp(nz(.024), 400, 2200) * np.hanning(int(.024 * SR)), .004), -33), 'door': lambda: (mixat(.6, [(0, click(900, .03), .5), (.02, creak() * .35, .6), (.3, whoosh(.25, 400, 2000), .4)]), -26),
 'washer': lambda: (washer(), -27), 'slide': lambda: (mixat(.75, [(0, bp(nz(.55), 260, 1500) * np.sin(np.pi * T(.55) / .55), 1), (.52, thump(180, 100, .08, .9), 1.1)]), -25), 'crack': lambda: (mixat(.5, [(0, bp(nz(.05), 900, 6500) * e(.05, .0004, 9), 1.3), (.028, bp(nz(.09), 500, 5200) * e(.09, .0006, 8), 1), (.07, thump(140, 70, .16, .6), .8), (.13, flick(), .5), (.19, flick(), .35)]), -19),
 'till': lambda: (mixat(1.3, [(0, thump(260, 150, .07, 1.0), .7), (.07, bell(2093, 1.1), .55), (.12, bp(nz(.22), 800, 3600) * e(.22, .01, 4), .35)] + [(.2 + .05 * i, bell(3100 + 160 * (i % 4), .16), .12) for i in range(6)]), -25), 'zoom': lambda: ((lambda t: np.sin(2 * np.pi * np.cumsum(520 - 330 * t / 1.4) / SR) * np.sin(np.pi * t / 1.4) ** .8 * .5 + bp(nz(1.4), 300, 2200) * np.sin(np.pi * t / 1.4) ** 2 * .6)(T(1.4)), -29),
 'poof': lambda: (whoosh(.45, 900, 6000), -28), 'snap': lambda: (mixat(.9, [(0, bp(nz(.03), 1200, 8000) * e(.03, .0003, 9), 1.5), (.01, thump(320, 180, .05, 1.0), .8), (.50, click(2300, .035), .45), (.60, click(2500, .03), .22), (.66, click(2600, .03), .12)]), -16.5), 'crunch': lambda: (seq(7, .24, lambda i: bp(nz(.11), 500, 3400) * np.hanning(int(.11 * SR)) * (1 if i % 2 else .8), .012), -29),
 'shopbell': lambda: (mixat(1.6, [(0, bell(2349, 1.2), 1), (.13, bell(1865, 1.3), .9), (.30, bell(2349, 1.1), .35)]), -28), 'wind': lambda: (wind(), -28), 'lightsoff': lambda: (mixat(1.0, [(0, click(900, .05), .5), (.09, click(1100, .05), .5), (.2, click(900, .05), .6), (.5, thump(90, 42, .4, .6), 1.2)]), -18), 'creak': lambda: (creak(), -36),
 'ticks': lambda: (seq(22, .058, lambda i: click(1500 + 24 * i, .02)), -31), 'reveal': lambda: (mixat(2.4, [(0, thump(130, 62, .2, .5), .8)] + [(i * .055, bell(f, 1.7), .55) for i, f in enumerate((698, 880, 1047, 1319, 1760))]), -20), 'rollpaper': lambda: (mixat(.95, [(0, bp(nz(.85), 500, 3400) * np.sin(np.pi * T(.85) / .85) * (1 + .4 * np.sin(2 * np.pi * 17 * T(.85))), .7), (.05, rustle(.75, 90), .8)]), -27),
}
for i, fq in enumerate((1047, 1175, 1319, 1568, 1760)): FX[f'chime{i}'] = (lambda fq: (lambda: (bell(fq, 1.2), -29)))(fq)
def peak_db(x, d): p = np.abs(x).max(); return x if p < 1e-6 else x * db(d) / p
fx = np.zeros((N, 2))
for q in cues['sfx']: x, lvl = FX[q['k']](); add(fx, peak_db(x, lvl + 6), q['t'], q['g'], float(rng.uniform(-.12, .12)))
ir = np.exp(-T(.25) * 24) * nz(.25) * .05; ir[0] = 1; fx = np.stack([fftconvolve(fx[:, i], ir)[:N] for i in (0, 1)], 1)
# ---------------- music bed: celesta, soft piano, bass, sleigh bells; written for this film ----------------
BPM = 96; B = 60 / BPM; SW = .60; bed = np.zeros((N, 2)); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def piano(m, d, vel): t = T(d); f = hz(m); x = sum(a * np.sin(2 * np.pi * f * h * (1 + .0004 * h * h) * t) * np.exp(-t * (1.5 + .9 * h)) for h, a in ((1, 1), (2, .42), (3, .20), (4, .09), (5, .05))); return x * np.minimum(1, t / .005) * np.minimum(1, np.maximum(0, d - t) / .12) * vel
def celesta(m, d, vel): t = T(d); f = hz(m); return (np.sin(2 * np.pi * f * t) * np.exp(-t * 2.6) + .28 * np.sin(2 * np.pi * f * 4.0 * t) * np.exp(-t * 9) + .10 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 4)) * np.minimum(1, t / .002) * np.minimum(1, np.maximum(0, d - t) / .1) * vel
def bass(m, d, vel): t = T(d); f = hz(m); return (np.sin(2 * np.pi * f * t) + .28 * np.sin(4 * np.pi * f * t) + .07 * np.sin(6 * np.pi * f * t)) * np.minimum(1, t / .008) * np.exp(-t * 2.1) * np.minimum(1, np.maximum(0, d - t) / .06) * vel
def brush(vel): d = .09; return hp(nz(d), 4200) * np.sin(np.pi * T(d) / d) ** 1.4 * vel
MAJ = [(41, [57, 60, 62, 67]), (38, [57, 60, 64, 65]), (43, [58, 62, 65, 69]), (36, [58, 64, 69]), (46, [57, 62, 65]), (46, [58, 61, 65, 67]), (45, [60, 65, 69]), (36, [58, 62, 65])]
MIN = [(38, [57, 62, 65]), (36, [57, 62, 65]), (34, [57, 62, 65]), (33, [55, 61, 64])]
st = cues['start']; w = lambda sc, k, n=1: [x for p in TL['paras'] if p['scene'] == sc for x in p['words'] if x['w'] == k][n - 1]['t']
def level(t):   # 0 silence, 1 piano only, 2 plus bass, 3 plus brushes and sleigh bells
    if w('s2', "it's") - .30 < t < w('s2', 'loan') + .9: return 0
    if w('s4', 'paid', 2) - .35 < t < st['s5'] + .1: return 0
    if w('s5', 'paid') - .1 < t < st['s6'] + .1: return 1
    if w('s7', 'customer') - .2 < t < st['s8'] + .1: return 1
    if w('s10', "it's") - .45 < t: return 0
    if st['s7'] <= t < st['s8']: return 2
    if st['s10'] <= t: return 2
    return 3
bar = 4 * B; nb = int(TOTAL / bar) + 1; mel = [(0, 0), (1.5, 1), (2, 2), (3.5, 1)]
sect = {}
for b in range(nb):
    t0 = b * bar; dark = st['s7'] <= t0 < st['s8']; root, ch = (MIN[b % 4] if dark else MAJ[b % 8]); hu = lambda: rng.normal(0, .006)
    for bt, dur, vel in [(0, 2.2, .75), (1.5, 1.2, .45), (2.5, 1.4, .5)]:
        t = t0 + (int(bt) + (SW if bt % 1 else 0)) * B
        if level(t): [add(bed, piano(m, dur * B, vel * (.88 + .16 * rng.random())), t + hu() + i * .008, .115, (-.25, -.08, .1, .25)[i % 4]) for i, m in enumerate(ch)]
    for bt, m, vel in [(0, root, 1), (1, root + 12 if root < 40 else root, .45), (2, root + 7, .8), (3, root + 12 if root < 44 else root + 5, .55)]:
        t = t0 + bt * B
        if level(t) >= 2: add(bed, bass(m, .85 * B, vel), t + hu() * .5, .20)
    for h in range(8):
        t = t0 + (h // 2 + (SW if h % 2 else 0)) * B
        if level(t) >= 3 and not dark:
            add(bed, sleigh(.15), t + hu() * .4, .060 if h % 2 == 0 else .034, .28)
            if h in (2, 6): add(bed, brush(1), t, .055, -.2)
    if b % 2 == 0 and not dark:   # a small celesta answer every other bar
        for bt, i in mel:
            t = t0 + (int(bt) + (SW if bt % 1 else 0)) * B
            if level(t) >= 3: add(bed, celesta(ch[-1 - (i % len(ch))] + 24, 1.5, .8 - .12 * i), t + hu(), .055, .32)
for i, m in enumerate((77, 81, 84, 88, 93)): add(bed, celesta(m, 2.2, .9), .10 + i * .11, .075, -.3 + i * .15)      # opening sparkle
tc = w('s10', 'cash') + .10
for i, m in enumerate((41, 53, 57, 60, 64, 67, 69)): add(bed, bass(m, 3.2, .9) if m == 41 else piano(m, 3.2, .8), tc + i * .014, .2 if m == 41 else .15, (i - 3) * .09)
for i, m in enumerate((81, 84, 89, 88, 84, 86, 89, 93)): add(bed, celesta(m, 2.0, .85), tc + .45 + i * B * .5, .085, .25 - i * .06)
for i in range(6): add(bed, sleigh(.18), tc + .45 + i * B * .5, .07 if i % 2 == 0 else .045, .3)
bed = np.stack([lp(hp(bed[:, i], 38), 9000) for i in (0, 1)], 1); ir2 = nz(1.1) * np.exp(-T(1.1) * 6) * .012; wet = np.stack([fftconvolve(bed[:, i], np.roll(ir2, i * 97))[:N] for i in (0, 1)], 1); bed = bed + wet * .6
bed *= db(-32.5 - meter.integrated_loudness(bed))
act = lp((np.abs(voice[:, 0]) > .012).astype(float), 3.0); act = np.clip(act * 1.6, 0, 1); bed *= (1 + .65 * (1 - act))[:, None]
fade = np.ones(N); k = int(.7 * SR); endi = int(TOTAL * SR); fade[endi - k:endi] = np.linspace(1, 0, k); fade[endi:] = 0; bed *= fade[:, None]; fx *= fade[:, None]
mix = voice + fx * .8 + bed
mix *= db(-15.0 - meter.integrated_loudness(mix)); pk = np.abs(resample_poly(mix, 4, 1, axis=0)).max(); lim = db(-1.5)
if pk > lim:
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    a = np.abs(mix).max(1); g = np.minimum(1, lim * .96 / np.maximum(a, 1e-6)); g = uniform_filter1d(minimum_filter1d(g, 481), 481); mix *= g[:, None]
mix = mix[:int(TOTAL * SR)]; sf.write('audio/mix.wav', mix, SR, subtype='PCM_16')
seg = lambda x: round(meter.integrated_loudness(x[:len(mix)]), 1)
print('mix LUFS', seg(mix), 'peak dB', round(20 * np.log10(np.abs(mix).max()), 2), '| voice', seg(voice), 'bed', seg(bed), 'fx', seg(fx * .8), '| fx cues', len(cues['sfx']), '| secs', round(len(mix) / SR, 2))
# loudest effect moments against the voice, to catch anything that would bury a word
r = lambda x, t, d=.25: 20 * np.log10(np.sqrt(np.mean(x[int(t * SR):int((t + d) * SR), 0] ** 2)) + 1e-9)
bad = [(q['k'], q['t'], round(r(fx * .8, q['t']) - r(voice, q['t']), 1)) for q in cues['sfx'] if r(voice, q['t']) > -30 and r(fx * .8, q['t']) - r(voice, q['t']) > -5]
print('effects within 5 dB of the voice:', bad)
