"""Check the firmware on a computer before you copy it to a Pico.

Usage (from the repository folder):
    macOS:   python3 tools/simulate.py
    Windows: py tools\\simulate.py

The script replaces the Pico hardware with fakes, then:
  1. runs every look for 60 seconds and checks each colour value, and
  2. runs the main loop with simulated BOOTSEL presses.
It prints FAIL and exits with code 1 if something is wrong.
"""
import os
import sys
import tempfile
import time
import types

FIRMWARE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "firmware")

# --- Fake Pico hardware -------------------------------------------------------
clock = [0]
button = [False]
frames = []


class Pin:
    OUT = 1
    ALT = 3
    ALT_UART = 2

    def __init__(self, *args, **kwargs):
        pass

    def value(self, v=None):
        pass


class UART:
    def __init__(self, *args, **kwargs):
        pass

    def txdone(self):
        return True

    def write(self, data):
        frames.append(bytes(data))


machine = types.ModuleType("machine")
machine.Pin = Pin
machine.UART = UART
machine.reset = lambda: None
rp2 = types.ModuleType("rp2")
rp2.bootsel_button = lambda: int(button[0])
sys.modules["machine"] = machine
sys.modules["rp2"] = rp2

time.ticks_ms = lambda: clock[0]
time.ticks_diff = lambda a, b: a - b
time.sleep_us = lambda us: None
# ------------------------------------------------------------------------------

sys.path.insert(0, FIRMWARE)
os.chdir(tempfile.mkdtemp())  # look.txt goes here, not into the repository
import looks  # noqa: E402
import main  # noqa: E402

errors = []

# 1. Every look: 5 letters, 4 values each (r, g, b, w), each 0-255.
for name, look in looks.LOOKS:
    for i in range(60 * main.FPS):
        colors = look(i / main.FPS)
        if len(colors) != looks.N or any(len(c) != 4 for c in colors):
            errors.append("%s: must return %d (r, g, b, w) tuples" % (name, looks.N))
            break
        bad = [v for c in colors for v in c if not -0.5 <= v <= 255.5]
        if bad:
            errors.append("%s: value %r out of range 0-255 at t=%.2f s" % (name, bad[0], i / main.FPS))
            break
print("Checked %d looks." % len(looks.LOOKS))

# 2. Main loop: one short press, then a 3 s hold (finder on), a press, and a
#    3 s hold (finder off). The frame number is the key.
long_frames = main.LONG_PRESS_MS // (1000 // main.FPS) + 5
script = {10: True, 13: False,
          40: True, 40 + long_frames: False,
          150: True, 152: False,
          200: True, 200 + long_frames: False}
frame = [0]


def next_frame(ms):
    frame[0] += 1
    if frame[0] in script:
        button[0] = script[frame[0]]
    if frame[0] > 300:
        raise StopIteration
    clock[0] += 1000 // main.FPS


time.sleep_ms = next_frame
try:
    main.main()
except StopIteration:
    pass

if len(frames) < 300 or len(frames[0]) != 513:
    errors.append("main loop: expected 300 DMX frames of 513 bytes")
if open(main.STATE_FILE).read() != "1":
    errors.append("main loop: one press should save look 1")

if errors:
    print("\nFAIL")
    for e in errors:
        print("  " + e)
    sys.exit(1)
print("\nOK")
