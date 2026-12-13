# Coro - paso 1: partitura "The lion sleeps tonight" (arr. Julio Domínguez) como datos
# Sol♭ mayor, 4/4. Notas en MIDI, tiempos en beats (negra = 1).
import numpy as np

BPM = 120
BEAT = 60 / BPM            # 0.5 s por negra -> 1 compás = 2 s
BAR = 4                    # beats por compás

def midi2hz(m):
    return 440 * 2 ** ((m - 69) / 12)

# --- Soprano: cada bloque = 4 compases; (midi, inicio_beat, duración_beats)
SOP_INTRO = [  # c.1-4  "Wee... o-wim-o-weh"
    (66, 0, 1), (68, 1, .5), (70, 1.5, 1), (68, 2.5, 1), (70, 3.5, .5),
    (71, 4, 1), (70, 5, .5), (68, 5.5, 1), (66, 6.5, 1), (68, 7.5, .5),
    (70, 8, 1), (61, 9, .5), (61, 9.5, 1), (61, 10.5, .5), (61, 11, 3),
]
MEL_A = [      # c.9-12 "In the jungle, the mighty jungle, the lion sleeps tonight"
    (66, 0, 1), (68, 1, .5), (70, 1.5, 1), (68, 2.5, 1), (70, 3.5, .5),
    (71, 4, 1), (70, 5, .5), (68, 5.5, 1), (66, 6.5, 1), (68, 7.5, .5),
    (70, 8, 1), (68, 9, .5), (66, 9.5, 1.5), (70, 11, .5), (68, 11.5, 3.5),
]
MEL_B = [      # c.13-16 (empieza en Re♭5)
    (73, 0, 1), (70, 1, .5), (68, 1.5, 1), (70, 2.5, 1), (73, 3.5, .5),
    (71, 4, 1), (70, 5, .5), (68, 5.5, 1), (66, 6.5, 1), (68, 7.5, .5),
    (70, 8, 1), (68, 9, .5), (66, 9.5, 1.5), (70, 11, .5), (68, 11.5, 3.5),
]

# --- Ostinato "wim-o-weh" (c.5-8): corcheas en los beats 0, .5, 1 (+ anacrusa en 3.5 en c.5 y c.7)
def ostinato(pitches_per_bar):
    """pitches_per_bar: 4 listas; 4 notas si el compás lleva anacrusa, 3 si no."""
    notes = []
    for b, p in enumerate(pitches_per_bar):
        starts = [0, .5, 1, 3.5][:len(p)]
        notes += [(m, b * BAR + s, .5) for m, s in zip(p, starts)]
    return notes

ALT_OST = ostinato([[61]*4, [63]*3, [61, 61, 66, 66], [65]*3])   # Reb4 / Mib4 / Reb-Solb4 / Fa4
TEN_OST = ostinato([[58]*4, [59]*3, [58]*4,           [56]*3])   # Sib3 / Dob4 / Sib3 / Lab3
BAS_OST = ostinato([[54]*4, [47]*3, [54]*4,           [49]*3])   # Solb3 / Dob3 / Solb3 / Reb3

# --- Arreglo: lista de (bloque, compás de inicio)
def place(block, start_bar):
    return [(m, s + start_bar * BAR, d) for m, s, d in block]

score = {
    'S': place(SOP_INTRO, 0) + place(SOP_INTRO, 4) + place(MEL_A, 16) + place(MEL_B, 20),
    'C': sum([place(ALT_OST, b) for b in (8, 12, 16, 20)], []),
    'T': sum([place(TEN_OST, b) for b in (8, 12, 16, 20)], []),
    'B': sum([place(BAS_OST, b) for b in (8, 12, 16, 20)], []),
}

total_beats = 24 * BAR
print(f'duración: {total_beats * BEAT:.1f} s')
for v, notes in score.items():
    print(v, len(notes), 'notas, rango', min(n[0] for n in notes), '-', max(n[0] for n in notes))