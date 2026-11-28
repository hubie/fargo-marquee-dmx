"""Looks for one 5-letter marquee.

Each look is a function of t (seconds since the look started) that returns
5 (r, g, b, w) tuples, values 0-255, one per letter in reading order
(F A R G O). w is the letter's separate white LED.
Colours are perceptual; main.py applies gamma correction before output.
"""
import math

N = 5

WARM = (160, 60, 0, 255)  # white LED tinted amber
WHITE = (0, 0, 0, 255)
RED = (255, 0, 0, 0)
AMBER = (255, 120, 0, 0)
GREEN = (0, 255, 0, 0)
BLUE = (0, 60, 255, 0)
PURPLE = (160, 0, 255, 0)
OFF = (0, 0, 0, 0)


def scale(c, k):
    return tuple(x * k for x in c)


def mix(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


def hsv(h, s=1.0, v=1.0):
    h = (h % 1.0) * 6
    i = int(h)
    f = h - i
    p = v * (1 - s)
    q = v * (1 - s * f)
    u = v * (1 - s * (1 - f))
    r, g, b = ((v, u, p), (q, v, p), (p, v, u),
               (p, q, v), (u, p, v), (v, p, q))[i]
    return (r * 255, g * 255, b * 255, 0)


def solid(c):
    return lambda t: [c] * N


def rainbow_letters(t):
    return [hsv(i / N) for i in range(N)]


def breathe(t, c=WARM, period=4.0):
    k = 0.5 - 0.5 * math.cos(2 * math.pi * t / period)
    return [scale(c, 0.15 + 0.85 * k)] * N


def twinkle(t):
    # Warm base; each letter sparkles white on its own irregular rhythm.
    out = []
    for i in range(N):
        s = math.sin(t * (1.1 + 0.37 * i) + i * 2.1) * math.sin(t * (0.7 + 0.23 * i))
        out.append(mix(scale(WARM, 0.5), WHITE, max(0.0, s) ** 6))
    return out


def chase(t, c=WARM, step=0.3):
    lit = int(t / step) % N
    return [c if i == lit else scale(c, 0.1) for i in range(N)]


def spell(t, step=0.5):
    # F, FA, FAR, FARG, FARGO, hold, flash twice, dark, repeat.
    k = int(t / step) % 14
    if k < N:
        return [WARM if i <= k else OFF for i in range(N)]
    if k < 9:
        return [WARM] * N
    if k < 13:
        return [WARM if k % 2 == 0 else OFF] * N
    return [OFF] * N


def _spell_over(t, base, top, step=1.0, fade=0.2):
    # Letters change from base to top one at a time, F first, every `step` s.
    out = []
    for i in range(N):
        k = (t - i * step) / fade
        out.append(mix(base, top, 0 if k <= 0 else 1 if k >= 1 else k))
    return out


def _hold_then_spell(t, base, top, hold, step):
    return [base] * N if t < hold else _spell_over(t - hold, base, top, step)


def spell_white(t, hold=3.0, step=1.0):
    # Green, spell FARGO in white, hold white, repeat.
    t %= hold + N * step + hold
    return _hold_then_spell(t, GREEN, WHITE, hold, step)


def spell_white_green(t, hold=3.0, step=1.0):
    # Green, spell FARGO in white, hold white, spell it back in green, repeat.
    half = hold + N * step
    t %= 2 * half
    if t < half:
        return _hold_then_spell(t, GREEN, WHITE, hold, step)
    return _hold_then_spell(t - half, WHITE, GREEN, hold, step)


def rainbow_wave(t, speed=0.1):
    return [hsv(t * speed - i / (2 * N)) for i in range(N)]


def color_cycle(t, speed=0.03):
    return [hsv(t * speed)] * N


def alternate(t, a=RED, b=WHITE, step=0.6):
    flip = int(t / step) % 2
    return [a if (i + flip) % 2 else b for i in range(N)]


# Order here is the order BOOTSEL steps through.
LOOKS = [
    ("Warm white", solid(WARM)),
    ("Cool white", solid(WHITE)),
    ("Red", solid(RED)),
    ("Amber", solid(AMBER)),
    ("Green", solid(GREEN)),
    ("Blue", solid(BLUE)),
    ("Purple", solid(PURPLE)),
    ("Rainbow letters", rainbow_letters),
    ("Breathe", breathe),
    ("Twinkle", twinkle),
    ("Chase", chase),
    ("Spell it out", spell),
    ("Spell white on green", spell_white),
    ("Spell white, then green", spell_white_green),
    ("Rainbow wave", rainbow_wave),
    ("Colour cycle", color_cycle),
    ("Red/white alternate", alternate),
    ("Blackout", solid(OFF)),
]
