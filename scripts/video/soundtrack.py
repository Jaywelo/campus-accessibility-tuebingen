#!/usr/bin/env python3
"""Original cinematic soundtrack, 60 s, 120 bpm, D minor. Synthesised from scratch (no samples)."""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
import wave

SR = 44100
DUR = 60.0
N = int(SR * DUR)
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)
BEAT = 0.5

def hz(midi): return 440.0 * 2 ** ((midi - 69) / 12)
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], "band", fs=SR, output="sos"), x)

def saw(f, n, phase=0.0, harmonics=24):
    t = np.arange(n) / SR
    y = np.zeros(n)
    for k in range(1, harmonics + 1):
        if f * k > 9000: break
        y += np.sin(2 * np.pi * f * k * t + phase * k) / k
    return y * 0.6

def add(sig, start, gain=1.0, pan=0.0):
    i = int(start * SR)
    if i >= N: return
    n = min(len(sig), N - i)
    gl, gr = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    L[i:i + n] += sig[:n] * gain * gl * 1.414
    R[i:i + n] += sig[:n] * gain * gr * 1.414

def env_adsr(n, a, d, s, r):
    e = np.ones(n) * s
    na, nd, nr = int(a * SR), int(d * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na)
    e[na:na + nd] = np.linspace(1, s, nd)[:max(0, min(nd, n - na))]
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e

# ------------------------------------------------------------------ harmony
# 4-s chords: Dm, Bb, F, C (i - VI - III - VII)
CHORDS = [(50, [50, 53, 57]), (46, [46, 50, 53]), (41, [45, 48, 53]), (48, [48, 52, 55])]
def chord_at(t): return CHORDS[int(t // 4) % 4]

def intensity(t):
    """0..1 arrangement curve."""
    pts = [(0, .15), (5, .3), (11, .42), (19, .55), (24, .72), (30, .8), (36, .9), (40, 1.0), (48, .9), (52, .72), (56, .95), (60, .5)]
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t0 <= t <= t1:
            return v0 + (v1 - v0) * (t - t0) / (t1 - t0)
    return pts[-1][1]

# ------------------------------------------------------------------ pad (strings / choir)
for k in range(15):
    t0 = k * 4.0
    if t0 >= 58: break
    root, notes = chord_at(t0)
    n = int(4.6 * SR)
    sig = np.zeros(n)
    for m in notes + [notes[0] + 12]:
        for det in (-0.12, 0.0, 0.11):
            sig += saw(hz(m) * 2 ** (det / 12), n, phase=rng.uniform(0, 6))
    sig = lp(sig, 1400 + 1800 * intensity(t0))
    sig *= env_adsr(n, 0.9, 0.5, 0.85, 1.2)
    g = 0.035 + 0.04 * intensity(t0)
    add(sig, t0, g, pan=-0.3); add(sig[::-1][::-1], t0 + 0.01, g, pan=0.3)

# ------------------------------------------------------------------ sub drone
for k in range(15):
    t0 = k * 4.0
    if t0 >= 58: break
    root, _ = chord_at(t0)
    n = int(4.2 * SR)
    tt = np.arange(n) / SR
    sig = np.sin(2 * np.pi * hz(root - 12) * tt) * env_adsr(n, 0.3, 0.2, 0.9, 0.6)
    add(sig, t0, 0.10 + 0.08 * intensity(t0))

# ------------------------------------------------------------------ ostinato (from 6 s)
PATTERN = [0, 0, 7, 0, 12, 0, 7, 10]  # relative to chord root, 8ths
for i in range(int((58 - 5) / (BEAT / 2))):
    t0 = 5 + i * BEAT / 2
    root, _ = chord_at(t0)
    m = root + PATTERN[i % 8] + 12
    n = int(0.24 * SR)
    sig = saw(hz(m), n, phase=rng.uniform(0, 6), harmonics=16)
    sig = lp(sig, 900 + 2600 * intensity(t0)) * env_adsr(n, 0.004, 0.09, 0.45, 0.05)
    acc = 1.25 if i % 4 == 0 else 0.9
    add(sig, t0, (0.05 + 0.07 * intensity(t0)) * acc, pan=0.25 if i % 2 else -0.25)
    if t0 >= 40 and t0 < 52:  # octave doubling at the climax
        sig2 = lp(saw(hz(m + 12), n, harmonics=10), 3500) * env_adsr(n, 0.004, 0.08, 0.4, 0.05)
        add(sig2, t0, 0.045 * acc, pan=-0.4 if i % 2 else 0.4)

# ------------------------------------------------------------------ drums
def taiko(f0=110, f1=48, dec=0.55, n_s=0.9):
    n = int(n_s * SR); tt = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-tt * 18)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-tt / dec)
    skin = lp(rng.standard_normal(n), 1800) * np.exp(-tt / 0.05) * 0.6
    return np.tanh((body + skin) * 1.6)

def rim():
    n = int(0.25 * SR); tt = np.arange(n) / SR
    return bp(rng.standard_normal(n), 900, 5000) * np.exp(-tt / 0.06) * 0.7

DR = [taiko(), taiko(140, 60, 0.4), taiko(90, 40, 0.8, 1.2)]
for b in range(int(5 / BEAT), int(56 / BEAT)):
    t0 = b * BEAT
    it = intensity(t0)
    beat_in_bar = b % 4
    if t0 < 11 or 52 <= t0:
        if beat_in_bar in (0, 2): add(DR[2] if beat_in_bar == 0 else DR[0], t0, 0.35 * it)
    elif t0 < 24:
        if beat_in_bar in (0, 2, 3): add(DR[0], t0, 0.45 * it, pan=-0.1)
        if beat_in_bar == 3: add(DR[1], t0 + BEAT / 2, 0.35 * it, pan=0.2)
    else:
        add(DR[2] if beat_in_bar == 0 else DR[0], t0, 0.55 * it, pan=-0.1)
        if beat_in_bar in (1, 3):
            add(DR[1], t0 + BEAT / 2, 0.42 * it, pan=0.25)
            add(rim(), t0, 0.22 * it, pan=0.3)
        if 40 <= t0 < 48 and beat_in_bar == 3:
            for s in range(4):
                add(DR[1], t0 + s * BEAT / 4, 0.25 + 0.1 * s, pan=-0.2 + 0.13 * s)

# ------------------------------------------------------------------ brass stabs on chord changes (22-56)
for k in range(int(24 / 4), int(52 / 4)):
    t0 = k * 4.0
    if t0 < 24: continue
    root, notes = chord_at(t0)
    n = int(1.1 * SR)
    sig = np.zeros(n)
    for m in [notes[0] - 12] + notes:
        sig += saw(hz(m), n, phase=rng.uniform(0, 6), harmonics=20)
    tt = np.arange(n) / SR
    cutoff_env = 500 + 3500 * np.exp(-tt * 5)
    # time-varying lowpass approximated by blending two filters
    a = lp(sig, 4000); b = lp(sig, 600)
    w = (cutoff_env - 600) / 3400
    sig = (a * w + b * (1 - w)) * env_adsr(n, 0.02, 0.3, 0.5, 0.5)
    add(sig, t0, 0.07 + 0.04 * (40 <= t0 < 48))

# ------------------------------------------------------------------ impacts & risers
def impact(size=1.0):
    n = int(3.5 * SR); tt = np.arange(n) / SR
    f = 32 + 60 * np.exp(-tt * 7)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / (0.9 * size))
    crash = hp(rng.standard_normal(n), 2500) * np.exp(-tt / (0.7 * size)) * 0.25
    thud = lp(rng.standard_normal(n), 300) * np.exp(-tt / 0.08)
    return np.tanh((boom * 1.2 + crash + thud * 0.8) * 1.3)

def riser(length):
    n = int(length * SR); tt = np.arange(n) / SR
    x = tt / length
    noise = rng.standard_normal(n)
    out = np.zeros(n)
    segs = 24
    for s in range(segs):
        a, b = int(n * s / segs), int(n * (s + 1) / segs)
        fc = 300 * (25 ** ((s + 0.5) / segs))
        out[a:b] = bp(noise[max(0, a - 2000):b], fc * 0.7, min(fc * 1.4, 18000))[-(b - a):]
    tone = np.sin(2 * np.pi * np.cumsum(200 * 4 ** x) / SR) * 0.25
    return (out * 0.5 + tone) * x ** 2

for t, size in [(5, .7), (11, .8), (19, .7), (24, 1.0), (30, .8), (36, 1.0), (40, 1.2), (48, .8), (52, .7), (56, 1.6)]:
    add(impact(size), t, 0.55 if t != 56 else 0.75)
for t_end, length in [(5, 2.0), (24, 2.0), (40, 4.0), (56, 2.0)]:
    add(riser(length), t_end - length, 0.22)

# ------------------------------------------------------------------ final chord (56-60)
n = int(4.0 * SR)
sig = np.zeros(n)
for m in [38, 50, 53, 57, 62]:
    for det in (-0.1, 0.1):
        sig += saw(hz(m) * 2 ** (det / 12), n, harmonics=18)
sig = lp(sig, 2200) * env_adsr(n, 0.05, 0.6, 0.6, 2.6)
add(sig, 56, 0.06)

# ------------------------------------------------------------------ reverb + master
def ir(seed):
    r = np.random.default_rng(seed)
    n = int(2.4 * SR); tt = np.arange(n) / SR
    return lp(r.standard_normal(n), 6000) * np.exp(-tt / 0.55) * 0.02
wetL = fftconvolve(L, ir(1))[:N]; wetR = fftconvolve(R, ir(2))[:N]
L = L + wetL * 1.2; R = R + wetR * 1.2
mix = np.stack([L, R], 1)
mix = hp(mix.T, 28).T
mix /= np.max(np.abs(mix)) + 1e-9
mix = np.tanh(mix * 1.8) / np.tanh(1.8)          # gentle saturation / limiting
fade_in = int(0.4 * SR); mix[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]
fade_out = int(2.5 * SR); mix[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None] ** 1.5
mix *= 0.89
with wave.open("/home/claude/video/out2/soundtrack.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("ok", mix.shape)
