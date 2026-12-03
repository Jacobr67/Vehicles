"""Expedition Vehicles: original, fully synthesized engine sounds (no recordings, no samples, no game sounds).
Each vehicle gets a bank of four seamless 2-second loops that the game's own engine-sound system plays and pitches:
  <vehicle>-0  idle          <vehicle>-1  low revs, on load
  <vehicle>-2  middle revs   <vehicle>-3  high revs
The game plays every layer slower or faster with the revs and the top speed (pitch x top speed / 35), so each layer is
authored at the pitch that lands on the wanted sound in the game (see TARGET and TYP below).
  rover  four-cylinder petrol: warm rumble with a light uneven lope
  truck  big diesel: deep knock, rattle and a turbo whistle on high revs
  hover  turbine: low rotor drone, two whining blade tones and air rush
Usage: python3 sound/gen_sounds.py <output folder>   (Python 3 + numpy)
"""
import numpy as np, wave, sys, os
SR = 44100
LOOP = 2.0                       # seconds; every frequency is a multiple of 1 / LOOP, so the loop is seamless
N = int(SR * LOOP)
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(20261203)
t = np.arange(N) / SR
fr = np.fft.rfftfreq(N, 1 / SR)

def q(f): return max(1 / LOOP, round(f * LOOP) / LOOP)          # snap to a whole number of cycles per loop

def save(name, sig, peak=0.8):
    sig = sig - sig.mean()
    sig = sig / np.max(np.abs(sig)) * peak
    pcm = (sig * 32767).astype('<i2')
    w = wave.open(os.path.join(OUT, name + '.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(pcm.tobytes()); w.close()
    jump = abs(int(pcm[0]) - int(pcm[-1]))
    print(f'{name}: {LOOP:.1f} s loop, end-to-start step {jump}')

def cnoise(lo, hi, tilt=0.0):
    """circular (loop-safe) band noise, optional 1/f^tilt colour"""
    f = np.fft.rfft(rng.standard_normal(N))
    f[(fr < lo) | (fr > hi)] = 0
    f[1:] /= np.maximum(fr[1:], 1) ** (tilt / 2)
    x = np.fft.irfft(f, N); return x / (np.std(x) + 1e-9)

def slow(n_cycles_max=6, depth=0.1):
    """slow loop-safe wobble around 1"""
    w = np.zeros(N)
    for k in range(1, n_cycles_max + 1):
        w += rng.uniform(0.3, 1) / k * np.sin(2 * np.pi * k / LOOP * t + rng.uniform(0, 6.3))
    return 1 + depth * w / np.max(np.abs(w))

def engine(f0, tilt, lope, knock, noise, formants, nh=60):
    """f0 = firing frequency. Harmonic series with formant peaks, a half-order lope (uneven firing) and noise
    gated by the firing pulse."""
    f0 = q(f0)
    s = np.zeros(N)
    for k in range(1, nh + 1):
        f = f0 * k
        if f > 15000: break
        a = 1 / k ** tilt
        for fc, g, bw in formants: a *= 1 + g * np.exp(-((np.log(f) - np.log(fc)) ** 2) / bw)
        s += a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.3))
    if lope:
        for k in (0.5, 1.5, 2.5):
            s += lope / k * np.sin(2 * np.pi * q(f0 * k) * t + rng.uniform(0, 6.3))
    s /= np.std(s)
    phase = (t * f0) % 1.0                                   # firing pulse 0..1, exact in the loop
    pulse = (1 - np.exp(-phase * 80)) * np.exp(-phase * 7)   # soft attack: no click at each firing
    s += knock * cnoise(800, 6000) * pulse ** 2
    s += noise * cnoise(120, 4000, tilt=1.0) * (0.6 + 0.4 * pulse)
    return s

def tone(f, a=1.0): return a * np.sin(2 * np.pi * q(f) * t + rng.uniform(0, 6.3))

# The game's pitch: idle = k, other layers move around TYP x k, where k = top speed / 35.
TYP = (1.0, 0.9, 0.6, 0.45)
RISE = (1.0, 1.6, 2.3, 3.2)                                  # wanted firing frequency vs idle
def authored(target_idle, k, layer): return target_idle * RISE[layer] / (TYP[layer] * k)

# rover (top speed 24 -> k 0.686): four-cylinder petrol, idle firing about 40 Hz (1200 rpm)
k = 24 / 35
for L in range(4):
    f0 = authored(40, k, L)
    s = engine(f0, tilt=1.05 - 0.1 * L, lope=0.35 - 0.08 * L, knock=0.12, noise=0.18 + 0.05 * L,
               formants=[(f0 * 3, 1.2, 0.3), (900, 0.8, 0.5)])
    save(f'rover-{L}', s * slow(depth=0.06 + 0.02 * L), 0.75)

# truck (top speed 16 -> k 0.457): six-cylinder diesel, idle firing about 32 Hz (640 rpm), strong knock
k = 16 / 35
for L in range(4):
    f0 = authored(32, k, L)
    s = engine(f0, tilt=0.85, lope=0.2, knock=0.55 - 0.05 * L, noise=0.25 + 0.05 * L,
               formants=[(f0 * 2, 1.5, 0.3), (600, 1.0, 0.6), (2200, 0.4, 0.3)])
    if L >= 2:                                               # turbo whistle on higher revs
        s += (0.10 * (L - 1)) * tone(f0 * 37) * slow(depth=0.3)
    save(f'truck-{L}', s * slow(depth=0.05), 0.75)

# hover (top speed 32 -> k 0.914): turbine. rotor drone + two blade-pass whines + air rush
k = 32 / 35
for L in range(4):
    f0 = authored(55, k, L)                                  # rotor drone
    drone = engine(f0, tilt=1.6, lope=0, knock=0, noise=0, formants=[], nh=12)
    whine = tone(f0 * 11, 0.30 + 0.07 * L) + tone(f0 * 17, 0.16 + 0.05 * L) + tone(f0 * 22, 0.06 * L)
    beat = 1 + 0.15 * np.sin(2 * np.pi * q(3.5) * t)         # slow beating between the two fans
    air = cnoise(300, 9000, tilt=0.6) * (0.35 + 0.12 * L)
    save(f'hover-{L}', drone * 0.8 + whine * beat + air * slow(depth=0.2), 0.7)
