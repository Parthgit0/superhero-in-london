"""The clip's tune, written here and made from scratch, and the joining of picture, game sound and tune: python3 tools/clip_music.py -> night-courier-clip.mp4"""
import numpy as np, subprocess, os
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; B = 60 / 112; D = 'work/clip/'; OUT = 'night-courier-clip.mp4'; rng = np.random.default_rng(5)
CUT = [('gold', 8), ('roof', 5), ('hall', 10), ('front', 7), ('ben', 13)]; FR = [round(b * B * 60) for _, b in CUT]; AT = np.cumsum([0] + FR) / 60; TOTAL = AT[-1]; N = int(TOTAL * SR)
T = lambda s: np.arange(int(s * SR)) / SR; hz = lambda m: 440 * 2 ** ((m - 69) / 12); flt = lambda x, k, f, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x)
bus = {k: np.zeros((N + SR * 6, 2)) for k in ('dry', 'wet')}
def put(b, t, x, g=1., pan=0.):
    i = max(0, int(t * SR)); x = x[:max(0, len(bus[b]) - i)]; bus[b][i:i + len(x), 0] += x * g * np.sqrt((1 - pan) / 2) * 1.41; bus[b][i:i + len(x), 1] += x * g * np.sqrt((1 + pan) / 2) * 1.41
def pluck(m, sec=1.1, cut=2600):
    t = T(sec); f = hz(m); x = sum(np.sin(2 * np.pi * f * k * t * (1 + .0004 * k * k)) / k ** 1.25 * np.exp(-t * (3 + 1.8 * k)) for k in range(1, 9)); return flt(x, 'low', cut) * np.minimum(1, t * 500) * .5
def strings(ms, sec, lo, att=.5): t = T(sec); x = sum(sum(np.sin(2 * np.pi * hz(m) * k * (1 + d) * t + k * m + d * 900) / k ** 1.2 for k in range(1, 9)) for m in ms for d in (-.003, .0002, .0034)); return flt(x, 'low', lo) / (len(ms) * 3) * np.minimum(1, t / att) * np.minimum(1, (sec - t) / .35)
def bass(m, sec=.24): t = T(sec); f = hz(m); return np.tanh(1.8 * (np.sin(2 * np.pi * f * t) + .5 * np.sin(4 * np.pi * f * t) + .2 * np.sin(6 * np.pi * f * t))) * np.minimum(1, t * 220) * np.exp(-t * 7) * np.minimum(1, (sec - t) * 60)
def drum(): t = T(.9); return (np.sin(2 * np.pi * np.cumsum(52 + 60 * np.exp(-t * 26)) / SR) * np.exp(-t * 5) + .25 * flt(rng.standard_normal(len(t)), 'band', [120, 900]) * np.exp(-t * 22)) * np.minimum(1, t * 900)
def tick(d=.05): t = T(d); return flt(rng.standard_normal(len(t)), 'high', 7000) * np.exp(-t * 70)
def bell(m, sec=4.5): t = T(sec); f = hz(m); return sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * q) for r, a, q in ((.5, .35, .7), (1, 1, 1.0), (1.19, .45, 1.5), (1.5, .3, 1.9), (2, .5, 2.0), (2.74, .25, 3.2), (4.1, .12, 5))) * np.minimum(1, t * 700) * .4
def rise(sec): t = T(sec); return flt(rng.standard_normal(len(t)), 'band', [500, 4200]) * (t / sec) ** 2.6
beats = [0, 8, 13, 23, 30, 43]; q = lambda b: float(np.interp(b, beats, AT))   # beats meet the cuts
CH = [(0, 4, 'D'), (4, 4, 'Bb'), (8, 5, 'G'), (13, 4, 'Dm'), (17, 3, 'Bb'), (20, 3, 'C'), (23, 4, 'Dm'), (27, 3, 'C'), (30, 4, 'Bb'), (34, 4, 'F'), (38, 5, 'D')]
V = {'D': (38, [62, 66, 69, 74]), 'Bb': (34, [62, 65, 70, 74]), 'G': (31, [62, 67, 70, 74]), 'Dm': (38, [62, 65, 69, 74]), 'C': (36, [60, 64, 67, 72]), 'F': (41, [60, 65, 69, 72])}
for b, n, c in CH:
    r, v = V[c]; soft = 8 <= b < 13; put('wet', q(b), strings([r + 12, r + 19] + v[:3], q(b + n) - q(b) + .4, 1100 if soft else 1900, .5), .36 if soft else .42)
    for i in range(n * 4):
        x = b + i / 4
        if x >= 41: break
        if not soft and i % 2 == 0: put('dry', q(x), bass(r if i % 8 else r + 12 * (i % 16 == 8)), .30 if i % 4 else .42)
        a = v[[0, 2, 1, 3, 2, 0, 3, 1][i % 8]] + (12 if i % 8 in (3, 6) else 0)
        if not soft or i % 2 == 0: put('wet', q(x), pluck(a, 1.1, 1500 if soft else 3000), (.16 if soft else .20) * (1 if i % 4 == 0 else .68), .55 * (-1) ** i)
        if not soft and x < 38: put('dry', q(x), tick(), .05 if i % 4 != 2 else .11, .2)
for b in (0, 3, 4, 6, 7, 13, 14.5, 16, 17, 18.5, 20, 21.5, 22.5, 23, 24.5, 26, 27, 28.5, 29.5, 30, 32, 34, 36, 38): put('dry', q(b), drum(), .62 if b in beats else .40)
for t0, n in ((13, 1.5), (30, 1.2)): put('wet', q(t0) - n, rise(n), .13)
for i, m in enumerate([74, 72, 70, 65]): put('wet', q(30 + i * 1.0), bell(m), .22)          # a falling peal of my own, not the clock's
for m in (50, 62): put('wet', q(38), bell(m, 6), .34)
ir = rng.standard_normal((int(2.4 * SR), 2)) * np.exp(-np.arange(int(2.4 * SR)) / SR * 2.6)[:, None]; ir = np.stack([flt(ir[:, k], 'low', 5200) for k in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([fftconvolve(bus['wet'][:, k], ir[:, k])[:len(bus['wet'])] for k in (0, 1)], 1); mus = (bus['dry'] + bus['wet'] + wet * .42)[:N]; mus /= np.abs(mus).max()
game = np.zeros((N + SR * 3, 2))
for (n, _), t0, f in zip(CUT, AT, FR):
    x = np.frombuffer(open(D + n + '.pcm', 'rb').read(), '<i2').reshape(-1, 2) / 32768; k = min(len(x), int(f / 60 * SR) + SR // 6); x = x[:k].copy(); a = SR // 60; x[:a] *= np.linspace(0, 1, a)[:, None]; x[-SR // 6:] *= np.linspace(1, 0, SR // 6)[:, None]; i = int(t0 * SR); game[i:i + k] += x
game = game[:N]; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); game *= 10 ** ((-23 - db(game)) / 20); mus *= 10 ** ((-19 - db(mus)) / 20); mix = np.tanh((game + mus) * 1.15); e = int(1.3 * SR); mix[-e:] *= np.linspace(1, 0, e)[:, None] ** 1.4
print('game %.1f dB, tune %.1f dB, peak %.2f, length %.2f s' % (db(game), db(mus), np.abs(mix).max(), TOTAL)); (np.clip(mix, -.98, .98) * 32767).astype('<i2').tofile(D + 'mix.pcm')
open(D + 'list.txt', 'w').write(''.join(f"file '{n}.mp4'\n" for n, _ in CUT))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', D + 'list.txt', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', D + 'mix.pcm', '-vf', f'fade=t=in:d=0.2,fade=t=out:st={TOTAL - .9:.2f}:d=0.9', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-maxrate', '14M', '-bufsize', '24M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', '-map_metadata', '-1', OUT], check=True); print(OUT, round(os.path.getsize(OUT) / 1e6, 1), 'MB')
