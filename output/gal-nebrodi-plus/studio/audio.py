"""Original ambient score for the GAL Nebrodi Plus video (synthesised, royalty-free)."""
import numpy as np, wave, sys

SR = 48000
DUR = 111.0
N = int(SR * DUR)
rng = np.random.default_rng(2004)
L = np.zeros(N); R = np.zeros(N)

def midi(m): return 440.0 * 2 ** ((m - 69) / 12)
def env_adsr(n, a, r, sr=SR):
    e = np.ones(n); na = min(n, int(a * sr)); nr = min(n, int(r * sr))
    if na: e[:na] = np.linspace(0, 1, na) ** 1.5
    if nr: e[-nr:] *= np.linspace(1, 0, nr) ** 1.5
    return e
def add(buf, start, sig, gain=1.0):
    i = int(start * SR)
    if i >= N: return
    j = min(N, i + len(sig)); buf[i:j] += sig[: j - i] * gain
def addst(start, sig, gain, pan):
    add(L, start, sig, gain * np.cos((pan + 1) * np.pi / 4))
    add(R, start, sig, gain * np.sin((pan + 1) * np.pi / 4))

BPM = 90; BEAT = 60 / BPM; BAR = 4 * BEAT; CH = 2 * BAR  # chord every 2 bars
# D major, uplifting: Dmaj9 – Bm7 – Gmaj7 – Asus/A  (voicings as midi)
PROG = [
    (50, [62, 66, 69, 73, 76]),   # Dmaj9
    (47, [62, 66, 69, 71, 74]),   # Bm7(add11)
    (43, [62, 67, 71, 74, 78]),   # Gmaj7
    (45, [61, 64, 69, 71, 76]),   # A(add9)
]
nchords = int(np.ceil(DUR / CH)) + 1

# ---- pads ----
for c in range(nchords):
    t0 = c * CH - 0.6
    if t0 > DUR: break
    root, notes = PROG[c % 4]
    n = int((CH + 1.8) * SR); t = np.arange(n) / SR
    pad = np.zeros(n)
    for k, m in enumerate(notes):
        f = midi(m)
        for det in (-0.0018, 0.0021):
            ph = rng.random() * 6.28
            for h in range(1, 7):
                pad += (1 / h ** 1.7) * np.sin(2 * np.pi * f * (1 + det) * h * t + ph * h)
    pad *= env_adsr(n, 1.4, 1.9) * (1 + 0.08 * np.sin(2 * np.pi * 0.23 * t))
    addst(max(t0, 0), pad, 0.012, (-0.35 if c % 2 else 0.35))
    # sub bass from 8s
    if c * CH >= 7.9:
        b = np.sin(2 * np.pi * midi(root - 12 + 12) * t) + 0.3 * np.sin(2 * np.pi * midi(root) * 2 * t)
        addst(max(t0, 0), b * env_adsr(n, 0.6, 1.4), 0.05, 0)

# ---- piano-like arpeggio ----
def pluck(f, dur=2.2):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for h, a in ((1, 1), (2, .45), (3, .22), (4, .12), (5, .06)):
        s += a * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (2.2 + h * 1.4))
    s *= np.minimum(1, t / 0.004)
    return s
ARP = [0, 2, 1, 3, 4, 3, 1, 2]
t = 8.0
while t < 106:
    c = int((t + 0.6) // CH); root, notes = PROG[c % 4]
    step = int(round((t - 8.0) / (BEAT / 2)))
    m = notes[ARP[step % 8]] + (12 if (step // 16) % 2 and t > 30 else 0)
    vel = 0.75 + 0.25 * (step % 2 == 0)
    build = 0.55 if t < 30 else (0.8 if t < 91 else 1.0)
    addst(t, pluck(midi(m)), 0.055 * vel * build, 0.5 * np.sin(step * 0.7))
    t += BEAT / 2

# ---- soft percussion ----
def kick():
    n = int(0.5 * SR); t = np.arange(n) / SR
    f = 52 + 70 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
def shaker():
    n = int(0.09 * SR); s = rng.standard_normal(n)
    s = np.diff(np.concatenate([[0], s]))  # crude high-pass
    return s * np.exp(-np.arange(n) / SR * 45)
b = 30.0
while b < 102:
    beat = int(round((b - 30) / BEAT))
    if beat % 2 == 0: addst(b, kick(), 0.16, 0)
    if b >= 54: addst(b + BEAT / 2, shaker(), 0.035, 0.3 if beat % 2 else -0.3)
    b += BEAT

# ---- transitions: whoosh peaking at wipe time + soft hits ----
def whoosh(dur=1.1):
    n = int(dur * SR); t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    # sweep a one-pole low-pass cutoff up then down
    x = t / dur; cut = 300 + 5500 * np.sin(np.pi * np.clip(x, 0, 1)) ** 2
    a = np.exp(-2 * np.pi * cut / SR); y = np.zeros(n); acc = 0.0
    for i in range(n):
        acc = a[i] * acc + (1 - a[i]) * noise[i]; y[i] = acc
    return y * np.sin(np.pi * x) ** 2
for w in (8, 20, 30, 54, 67, 79, 91, 103):
    wh = whoosh(); addst(w - 0.75, wh, 0.07, -0.4)
def boom():
    n = int(3.0 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 41 * t) + 0.4 * np.sin(2 * np.pi * 82 * t)) * np.exp(-t * 1.4) * np.minimum(1, t / 0.01)
addst(2.3, boom(), 0.07, 0)
addst(103.8, boom(), 0.06, 0)

# ---- reverb (convolution with decaying noise IR) ----
def reverb(x, secs=2.6, mix=0.28):
    n = int(secs * SR); t = np.arange(n) / SR
    ir = rng.standard_normal(n) * np.exp(-t * 3.2); ir[0] = 0; ir /= np.sqrt((ir ** 2).sum())
    size = 1 << int(np.ceil(np.log2(len(x) + n)))
    y = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[: len(x)]
    return x * (1 - mix) + y * mix * 1.6
L = reverb(L); R = reverb(R)

# master fade + normalise
tt = np.arange(N) / SR
fade = np.clip(tt / 1.5, 0, 1) * np.clip((DUR - tt) / 3.0, 0, 1)
L *= fade; R *= fade
peak = max(np.abs(L).max(), np.abs(R).max())
L = np.tanh(L / peak * 1.1) * 0.89; R = np.tanh(R / peak * 1.1) * 0.89
out = (np.stack([L, R], 1) * 32767).astype('<i2')
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(out.tobytes())
print('wrote', sys.argv[1], DUR, 's')
