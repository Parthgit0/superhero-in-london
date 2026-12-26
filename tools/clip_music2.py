"""The clip's tune, written here and made from scratch, and the joining of picture, game sound and tune: python3 tools/clip_music.py -> courier-day-clip.mp4"""
import numpy as np, subprocess, os
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; B = 60 / 112; D = 'work/clip2/'; OUT = 'courier-day-clip.mp4'; rng = np.random.default_rng(5)
CUT = [('perch', 7), ('jump', 5), ('river', 8), ('fleet', 7), ('pauls', 7), ('bridge', 10)]; FR = [round(b * B * 60) for _, b in CUT]; AT = np.cumsum([0] + FR) / 60; TOTAL = AT[-1]; N = int(TOTAL * SR)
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
beats = [0, 7, 12, 20, 27, 34, 44]; q = lambda b: float(np.interp(b, beats, AT))   # beats meet the cuts
CH = [(0, 4, 'D'), (4, 3, 'G'), (7, 2.5, 'Bm'), (9.5, 2.5, 'A'), (12, 4, 'D'), (16, 4, 'G'), (20, 4, 'Bm'), (24, 3, 'A'), (27, 4, 'G'), (31, 3, 'A'), (34, 4, 'D'), (38, 2, 'G'), (40, 4, 'D')]
V = {'D': (38, [62, 66, 69, 74]), 'G': (43, [62, 67, 71, 74]), 'Bm': (35, [62, 66, 71, 74]), 'A': (33, [61, 64, 69, 76])}
def clap(): t = T(.2); return flt(rng.standard_normal(len(t)), 'band', [1100, 5600]) * (np.exp(-t * 30) + .5 * np.exp(-np.abs(t - .013) * 320)) * .55
for b, n, c in CH:
    r, v = V[c]; calm = b < 7; soft = calm or 12 <= b < 16; put('wet', q(b), strings([r + 12, r + 19] + v[:3], q(b + n) - q(b) + .4, 1500 if soft else 2600, .5), .34 if soft else .36)
    for i in range(int(n * 4)):
        x = b + i / 4
        if x >= 41: break
        if not calm and i % 2 == 0: put('dry', q(x), bass(r if r > 36 else r + 12, .22), (.20 if soft else .28) * (1 if i % 4 == 0 else .8))
        a = v[[0, 2, 1, 3, 2, 3, 1, 2][i % 8]] + 12
        if not calm or i % 2 == 0: put('wet', q(x), pluck(a, 1.2, 2600 if calm else 4600), (.19 if calm else .20) * (1 if i % 4 == 0 else .7), .55 * (-1) ** i)
        if not soft: put('dry', q(x), tick(), .045 if i % 4 != 2 else .10, .2)
for i, (b, m, n) in enumerate([(16, 78, 1.5), (17.5, 76, .5), (18, 74, 2), (20, 78, 1.5), (21.5, 81, .5), (22, 78, 2), (24, 76, 1.5), (25.5, 73, 1.5), (27, 74, 1.5), (28.5, 76, .5), (29, 78, 2), (31, 76, 1), (32, 81, 2), (34, 78, 1.5), (35.5, 76, .5), (36, 74, 2), (38, 79, 1), (39, 78, 1), (40, 74, 4)]): put('wet', q(b), pluck(m, 1.9, 5200) + .35 * bell(m, 1.9)[:int(1.9 * SR)], .30)
for b in (7, 9.5, 12, 20, 22, 23.5, 24, 26, 27, 29, 30.5, 31, 33, 34, 36, 38, 40): put('dry', q(b), drum(), .55 if b in beats else .36)
for b in (21, 23, 25, 28, 30, 32, 33, 35, 37, 39): put('dry', q(b), clap(), .22, .1)
for t0, n in ((7, 1.6), (20, 1.4), (34, 1.4)): put('wet', q(t0) - n, rise(n), .12)
for m in (50, 62, 74): put('wet', q(40), bell(m, 5), .22)
ir = rng.standard_normal((int(2.4 * SR), 2)) * np.exp(-np.arange(int(2.4 * SR)) / SR * 2.6)[:, None]; ir = np.stack([flt(ir[:, k], 'low', 5200) for k in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([fftconvolve(bus['wet'][:, k], ir[:, k])[:len(bus['wet'])] for k in (0, 1)], 1); mus = (bus['dry'] + bus['wet'] + wet * .42)[:N]; mus /= np.abs(mus).max()
game = np.zeros((N + SR * 3, 2))
for (n, _), t0, f in zip(CUT, AT, FR):
    x = np.frombuffer(open(D + n + '.pcm', 'rb').read(), '<i2').reshape(-1, 2) / 32768; k = min(len(x), int(f / 60 * SR) + SR // 6); x = x[:k].copy(); a = SR // 60; x[:a] *= np.linspace(0, 1, a)[:, None]; x[-SR // 6:] *= np.linspace(1, 0, SR // 6)[:, None]; i = int(t0 * SR); game[i:i + k] += x
game = game[:N]; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); game *= 10 ** ((-23 - db(game)) / 20); mus *= 10 ** ((-19 - db(mus)) / 20); mix = np.tanh((game + mus) * 1.15); e = int(1.3 * SR); mix[-e:] *= np.linspace(1, 0, e)[:, None] ** 1.4
print('game %.1f dB, tune %.1f dB, peak %.2f, length %.2f s' % (db(game), db(mus), np.abs(mix).max(), TOTAL)); (np.clip(mix, -.98, .98) * 32767).astype('<i2').tofile(D + 'mix.pcm')
open(D + 'list.txt', 'w').write(''.join(f"file '{n}.mp4'\n" for n, _ in CUT))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', D + 'list.txt', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', D + 'mix.pcm', '-vf', f'fade=t=in:d=0.2,fade=t=out:st={TOTAL - .9:.2f}:d=0.9', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-maxrate', '14M', '-bufsize', '24M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', '-map_metadata', '-1', OUT], check=True); print(OUT, round(os.path.getsize(OUT) / 1e6, 1), 'MB')
