"""The clip's tune, written here and made from scratch, and the joining of picture, game sound and tune: python3 tools/clip_music3.py -> web-to-web-clip.mp4"""
import numpy as np, subprocess, os
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; B = 60 / 112; D = 'work/clip3/'; OUT = 'web-to-web-clip.mp4'; rng = np.random.default_rng(5)
CUT = [('leap', 5), ('web', 10), ('face', 6), ('climb', 10)]; FR = [round(b * B * 60) for _, b in CUT]; AT = np.cumsum([0] + FR) / 60; TOTAL = AT[-1]; N = int(TOTAL * SR)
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
beats = [0, 5, 15, 21, 31]; q = lambda b: float(np.interp(b, beats, AT))   # beats meet the cuts
CH = [(0, 2.5, 'G'), (2.5, 2.5, 'A'), (5, 4, 'D'), (9, 3, 'Bm'), (12, 3, 'G'), (15, 3, 'D'), (18, 3, 'A'), (21, 3, 'Bm'), (24, 2, 'G'), (26, 2, 'A'), (28, 3, 'D')]
V = {'D': (38, [62, 66, 69, 74]), 'G': (43, [62, 67, 71, 74]), 'Bm': (35, [62, 66, 71, 74]), 'A': (33, [61, 64, 69, 76])}
def clap(): t = T(.2); return flt(rng.standard_normal(len(t)), 'band', [1100, 5600]) * (np.exp(-t * 30) + .5 * np.exp(-np.abs(t - .013) * 320)) * .55
for b, n, c in CH:
    r, v = V[c]; calm = b < 5; soft = calm or b >= 28; put('wet', q(b), strings([r + 12, r + 19] + v[:3], q(b + n) - q(b) + .4, 1500 if soft else 2600, .5), .34 if soft else .36)
    for i in range(int(n * 4)):
        x = b + i / 4
        if x >= 28.5: break
        if not calm and i % 2 == 0: put('dry', q(x), bass(r if r > 36 else r + 12, .22), (.20 if soft else .28) * (1 if i % 4 == 0 else .8))
        a = v[[0, 2, 1, 3, 2, 3, 1, 2][i % 8]] + 12
        if not calm or i % 2 == 0: put('wet', q(x), pluck(a, 1.2, 2600 if calm else 4600), (.19 if calm else .20) * (1 if i % 4 == 0 else .7), .55 * (-1) ** i)
        if not soft: put('dry', q(x), tick(), .045 if i % 4 != 2 else .10, .2)
for i, (b, m, n) in enumerate([(5, 78, 1.5), (6.5, 81, .5), (7, 78, 2), (9, 74, 1.5), (10.5, 76, .5), (11, 78, 1), (12, 79, 1.5), (13.5, 78, .5), (14, 74, 1), (15, 78, 1.5), (16.5, 81, .5), (17, 86, 1), (18, 85, 1.5), (19.5, 81, .5), (20, 76, 1), (21, 78, 1.5), (22.5, 74, .5), (23, 71, 1), (24, 74, 1), (25, 79, 1), (26, 76, 1), (27, 81, 1), (28, 78, 3)]): put('wet', q(b), pluck(m, 1.9, 5200) + .35 * bell(m, 1.9)[:int(1.9 * SR)], .30)
for b in (0, 5, 7, 8.5, 9, 11, 12, 14, 15, 17, 17.5, 18, 20, 21, 23, 24, 25.5, 26, 27.5, 28): put('dry', q(b), drum(), .55 if b in beats or b == 28 else .36)
for b in (6, 8, 10, 13, 16, 19, 22, 25, 27): put('dry', q(b), clap(), .22, .1)
for t0, n in ((5, 2.0), (15, 1.0), (28, 1.4)): put('wet', q(t0) - n, rise(n), .12)
for m in (50, 62, 74): put('wet', q(28), bell(m, 5), .22)
ir = rng.standard_normal((int(2.4 * SR), 2)) * np.exp(-np.arange(int(2.4 * SR)) / SR * 2.6)[:, None]; ir = np.stack([flt(ir[:, k], 'low', 5200) for k in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
wet = np.stack([fftconvolve(bus['wet'][:, k], ir[:, k])[:len(bus['wet'])] for k in (0, 1)], 1); mus = (bus['dry'] + bus['wet'] + wet * .42)[:N]; mus /= np.abs(mus).max()
game = np.zeros((N + SR * 3, 2))
for (n, _), t0, f in zip(CUT, AT, FR):
    x = np.frombuffer(open(D + n + '.pcm', 'rb').read(), '<i2').reshape(-1, 2) / 32768; k = min(len(x), int(f / 60 * SR) + SR // 6); x = x[:k].copy(); a = SR // 60; x[:a] *= np.linspace(0, 1, a)[:, None]; x[-SR // 6:] *= np.linspace(1, 0, SR // 6)[:, None]; i = int(t0 * SR); game[i:i + k] += x
game = game[:N]; db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9); game *= 10 ** ((-23 - db(game)) / 20); mus *= 10 ** ((-19 - db(mus)) / 20); mix = np.tanh((game + mus) * 1.15); e = int(1.3 * SR); mix[-e:] *= np.linspace(1, 0, e)[:, None] ** 1.4
print('game %.1f dB, tune %.1f dB, peak %.2f, length %.2f s' % (db(game), db(mus), np.abs(mix).max(), TOTAL)); (np.clip(mix, -.98, .98) * 32767).astype('<i2').tofile(D + 'mix.pcm')
open(D + 'list.txt', 'w').write(''.join(f"file '{n}.mp4'\n" for n, _ in CUT))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', D + 'list.txt', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', D + 'mix.pcm', '-vf', f'fade=t=in:d=0.2,fade=t=out:st={TOTAL - .9:.2f}:d=0.9', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-maxrate', '14M', '-bufsize', '24M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', '-map_metadata', '-1', OUT], check=True); print(OUT, round(os.path.getsize(OUT) / 1e6, 1), 'MB')
