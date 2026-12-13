### Coro (estrategia A: sampler por notas)

De momento solo la **primera frase** (c.1–4, soprano "Wee… o-wim-o-weh", 0–8 s). Cada nota de la partitura se sintetiza por separado a partir del análisis HPS de `girl-sings-laa` (transposición con `freqScaling`, fade in/out), se coloca en una rejilla de tiempo y se suman. Después se aplica un efecto ensemble (varias copias desafinadas y con vibrato).

# ======== cell ========
# Coro - paso 1: primera frase de "The lion sleeps tonight" (arr. Julio Domínguez), soprano c.1-4
# Sol♭ mayor, 4/4. Notas en MIDI, tiempos en beats (negra = 1).
import numpy as np

BPM = 120
BEAT = 60 / BPM            # 0.5 s por negra -> 1 compás = 2 s

def midi2hz(m):
    return 440 * 2 ** ((m - 69) / 12)

# (midi, inicio_beat, duración_beats)   Solb4=66, Lab4=68, Sib4=70, Dob5=71, Reb4=61
PHRASE = [
    (66, 0, 1), (68, 1, .5), (70, 1.5, 1), (68, 2.5, 1), (70, 3.5, .5),      # c.1  "Wee..."
    (71, 4, 1), (70, 5, .5), (68, 5.5, 1), (66, 6.5, 1), (68, 7.5, .5),      # c.2
    (70, 8, 1), (61, 9, .5), (61, 9.5, 1), (61, 10.5, .5), (61, 11, 3),      # c.3-4 "o-wim-o-weh"
]
total_beats = 16           # 4 compases = 8 s
print(f'{len(PHRASE)} notas, duración {total_beats * BEAT:.1f} s')

# ======== cell ========
# Coro - paso 2: análisis HPS del sample y elección del tramo estable de la "aa"
import matplotlib.pyplot as plt
import IPython.display as ipd
from scipy.signal import get_window
from smstools.models import utilFunctions as UF
from smstools.models import hpsModel as HPS

# mismos parámetros que en E8 (parte 2)
choir_file = '../sounds/girl-sings-laa_clean.wav'
window, M, N = 'blackman', 801, 2048
t, minSineDur, nH = -100, 0.1, 50
minf0, maxf0, f0et = 300, 500, 10
harmDevSlope, stocf = 0.01, 0.1
Ns, H = 512, 128

fs, x_choir = UF.wavread(choir_file)
w = get_window(window, M, fftbins=True)
hfreq, hmag, hphase, stocEnv = HPS.hpsModelAnal(x_choir, fs, w, N, H, t, nH, minf0, maxf0,
                                                f0et, harmDevSlope, minSineDur, Ns, stocf)
hmag = np.where(hfreq > 0, hmag, -100.0)       # mismo arreglo que en E8 (sms-tools >= 1.2)

F0_SAMPLE = 404.5                              # f0 media medida (Hz)

# --- tramos del sample (en segundos), elegidos mirando las gráficas de abajo
ATTACK_END = 0.30      # 0 - 0.30 s: consonante "l" (solo el armónico 1 es fuerte; el 2º sube
                       #   de -43 a -15 dB hacia 0.28 s, cuando se abre la vocal "aa")
STABLE_END = 2.85      # 0.30 - 2.85 s: vocal estable, f0 ± ~20 cents, energía plana (~-26 dB)
                       # > 2.85 s: aparece vibrato y la energía decae -> no se usa

tt = np.arange(hfreq.shape[0]) * H / fs
f0 = hfreq[:, 0]
cents = np.where(f0 > 0, 1200 * np.log2(np.maximum(f0, 1) / F0_SAMPLE), np.nan)

fig, ax = plt.subplots(2, 1, figsize=(12, 6), sharex=True)
ax[0].plot(tt, cents)
ax[0].set_ylabel('f0 (cents resp. 404.5 Hz)'); ax[0].set_ylim(-60, 60)
ax[1].plot(tt, np.where(f0 > 0, hmag[:, 0], np.nan))
ax[1].set_ylabel('magnitud armónico 1 (dB)'); ax[1].set_xlabel('tiempo (s)')
for a in ax:
    a.axvspan(0, ATTACK_END, color='orange', alpha=.2, label='ataque')
    a.axvspan(ATTACK_END, STABLE_END, color='green', alpha=.15, label='tramo estable')
ax[0].legend(); plt.tight_layout(); plt.show()

# escuchar el tramo elegido
ipd.display(ipd.Audio(x_choir[:int(STABLE_END * fs)], rate=fs))

# ======== cell ========
# Coro - paso 3: render_note -> sintetiza UNA nota a partir del análisis HPS del sample
from functools import lru_cache
from smstools.transformations import harmonicTransformations as HT

FRAME = H / fs                                  # duración de un frame (s)
N_STABLE = int(STABLE_END * fs / H)             # último frame utilizable
NOTE_START = int(ATTACK_END * fs / H)           # las notas empiezan en la vocal "aa" (se salta la "l")

ARTIC = 0.95                                    # fracción de la duración escrita que suena (legato)
TIMBRE = 1                                      # timbrePreservation: conserva los formantes
FADE_IN, FADE_OUT = 0.015, 0.03                 # s (el fade-in hace de ataque)

@lru_cache(maxsize=None)
def render_note(midi, dur, detune=0.0, vib_depth=0.0, vib_rate=5.5, vib_phase=0.0, stoch_gain=1.0):
    """midi: nota; dur: duración que suena (s); detune y vib_depth en cents."""
    nf = max(int(round(dur / FRAME)), 4)
    if NOTE_START + nf > N_STABLE:
        raise ValueError(f'nota de {dur:.2f} s más larga que el tramo disponible')
    # 1) recorte de los frames necesarios del tramo estable (sin time-stretch)
    sl = slice(NOTE_START, NOTE_START + nf)
    hf, hm, se = hfreq[sl], hmag[sl], stocEnv[sl]
    # 2) freqScaling frame a frame: nota + desafinación + vibrato (entra poco a poco en 0.3 s)
    tsec = np.arange(nf) * FRAME
    cents = detune + vib_depth * np.minimum(1, tsec / 0.3) * np.sin(2 * np.pi * vib_rate * tsec + vib_phase)
    fac = midi2hz(midi) / F0_SAMPLE * 2 ** (cents / 1200)
    times = np.r_[np.arange(nf), nf]            # en frames (último punto = nf -> sin reescalado)
    freqScaling = np.ravel(np.column_stack([times, np.r_[fac, fac[-1]]]))
    hf_t, hm_t = HT.harmonicFreqScaling(hf, hm, freqScaling, np.array([0, 1, 1, 1]), TIMBRE, fs)
    # 3) síntesis (fase regenerada)
    y, _, _ = HPS.hpsModelSynth(hf_t, hm_t, np.array([]), se + 20 * np.log10(stoch_gain), Ns, H, fs)
    # 4) longitud exacta + fades
    n = int(round(dur * fs))
    y = np.pad(y, (0, max(0, n - len(y))))[:n]
    fi, fo = int(FADE_IN * fs), int(FADE_OUT * fs)
    y[:fi] *= np.linspace(0, 1, fi)
    y[-fo:] *= np.linspace(1, 0, fo)
    return y

# ======== cell ========
# Coro - paso 4: colocar las notas en la rejilla -> frase sin ensemble
import os

STEM_DIR = 'E10-1_stems'
os.makedirs(STEM_DIR, exist_ok=True)
TAIL = 1.0                                      # s de margen al final

def render_phrase(detune=0.0, vib_depth=0.0, vib_rate=5.5, vib_phase=0.0, stoch_gain=1.0,
                  delay=0.0, jitter=0.0, rng=None):
    """Sintetiza todas las notas de PHRASE y las suma en su instante."""
    buf = np.zeros(int((total_beats * BEAT + TAIL) * fs))
    for m, start, d in PHRASE:
        y = render_note(m, d * BEAT * ARTIC, detune, vib_depth, vib_rate, vib_phase, stoch_gain)
        dt = delay + (abs(rng.normal(0, jitter)) if jitter else 0)
        a = int(round((start * BEAT + dt) * fs))
        buf[a:a + len(y)] += y
    return buf

dry = render_phrase()
dry *= 0.9 / np.max(np.abs(dry))
UF.wavwrite(dry, fs, f'{STEM_DIR}/phrase1_dry.wav')
ipd.display(ipd.Audio(dry, rate=fs))

# ======== cell ========
# Coro - paso 5: efecto ensemble -> N_COPIES cantantes ligeramente distintos
# Cada copia: desafinación fija (± alterno), retraso fijo, vibrato propio (velocidad y fase), nivel;
# además cada nota lleva un pequeño desfase aleatorio (los cantantes no entran exactamente a la vez).
rng = np.random.default_rng(0)                  # semilla fija -> resultado reproducible

N_COPIES = 3
DETUNE_MAX = 8                                  # cents
DELAY_MAX = 0.025                               # s, retraso fijo máximo de cada copia
JITTER = 0.008                                  # s, desviación típica del desfase por nota
VIB_DEPTH = 25                                  # cents de pico

COPIES = [dict(detune=0.0 if k == 0 else round((-1) ** k * rng.uniform(DETUNE_MAX / 2, DETUNE_MAX), 2),
               delay=0.0 if k == 0 else rng.uniform(0, DELAY_MAX),
               vib_rate=round(rng.uniform(4.8, 6.0), 2),
               vib_phase=round(rng.uniform(0, 2 * np.pi), 2),
               gain=rng.uniform(0.8, 1.0))
          for k in range(N_COPIES)]

ens = sum(c['gain'] * render_phrase(c['detune'], VIB_DEPTH, c['vib_rate'], c['vib_phase'],
                                    1 / np.sqrt(N_COPIES), c['delay'], JITTER, rng)
          for c in COPIES) / np.sqrt(N_COPIES)
ens *= 0.9 / np.max(np.abs(ens))
UF.wavwrite(ens, fs, f'{STEM_DIR}/phrase1_ens.wav')

for c in COPIES:
    print(f"detune {c['detune']:+.1f} cents, retraso {1000 * c['delay']:.1f} ms, vibrato {c['vib_rate']} Hz")
print('sin ensemble:'); ipd.display(ipd.Audio(dry, rate=fs))
print('con ensemble:'); ipd.display(ipd.Audio(ens, rate=fs))