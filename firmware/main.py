"""Fargo Theatre marquee DMX controller (one Pico per marquee).

Press BOOTSEL:        next look (saved; survives power loss).
Hold BOOTSEL 3 s:     enter/leave channel-finder mode.
In finder mode press: light the next DMX channel (1-24) on its own.

Each letter is an RGBW LED on 4 consecutive DMX channels.
"""
import time
import machine
import rp2
from machine import Pin

import looks
from dmx import DmxOut

# --- Settings ----------------------------------------------------------------
START_ADDRESS = 1                 # decoder DIP address
CHANNEL_ORDER = "WGBR"            # colour of each letter's channels, in DMX order
LETTER_SLOTS = [0, 1, 2, 3, 4]    # slot (0 = first 4 channels, 1 = next 4, ...)
                                  # holding F, A, R, G, O
MASTER = 1.0                      # overall brightness, 0.0-1.0
GAMMA = 2.2
FPS = 30
FADE_S = 0.6                      # crossfade between looks
LONG_PRESS_MS = 3000
STATE_FILE = "look.txt"
DECODER_CHANNELS = 24
# -----------------------------------------------------------------------------

GAMMA_TABLE = bytes(round(255 * (i / 255) ** GAMMA) for i in range(256))
_ORDER = ["RGBW".index(c) for c in CHANNEL_ORDER]


def render(buf, colors):
    for letter, slot in enumerate(LETTER_SLOTS):
        c = colors[letter]
        base = START_ADDRESS + slot * len(CHANNEL_ORDER)
        for k in range(len(CHANNEL_ORDER)):
            v = int(c[_ORDER[k]] * MASTER)
            buf[base + k] = GAMMA_TABLE[0 if v < 0 else 255 if v > 255 else v]


def load_look():
    try:
        with open(STATE_FILE) as f:
            return int(f.read()) % len(looks.LOOKS)
    except (OSError, ValueError):
        return 0


def save_look(index):
    with open(STATE_FILE, "w") as f:
        f.write(str(index))


class Button:
    """BOOTSEL button: poll() returns "short" on release, or "long" once
    when held for LONG_PRESS_MS (the release after a long press is ignored)."""

    def __init__(self):
        self._down_at = None
        self._long_fired = False

    def poll(self, now):
        pressed = rp2.bootsel_button()
        if pressed and self._down_at is None:
            self._down_at = now
            self._long_fired = False
        elif pressed and not self._long_fired and \
                time.ticks_diff(now, self._down_at) >= LONG_PRESS_MS:
            self._long_fired = True
            return "long"
        elif not pressed and self._down_at is not None:
            self._down_at = None
            if not self._long_fired:
                return "short"
        return None


def describe_channel(ch):
    slot, k = divmod(ch - 1, len(CHANNEL_ORDER))
    out, terminal = divmod(ch - 1, 3)
    return "Channel %d: slot %d %s (decoder output %d, %s terminal)" % (
        ch, slot, CHANNEL_ORDER[k] if slot < len(LETTER_SLOTS) else "-",
        out + 1, "RGB"[terminal])


def main():
    dmx = DmxOut()
    led = Pin("LED", Pin.OUT)
    button = Button()
    frame_ms = 1000 // FPS

    index = load_look()
    current = looks.LOOKS[index][1]
    started = time.ticks_ms()
    previous = None
    prev_started = started
    finder = None  # channel being shown in finder mode, else None
    print("Look %d: %s" % (index, looks.LOOKS[index][0]))

    while True:
        now = time.ticks_ms()
        event = button.poll(now)

        if event == "long":
            finder = None if finder is not None else 1
            dmx.clear()
            print("Finder mode off" if finder is None else describe_channel(finder))
        elif event == "short" and finder is not None:
            finder = finder % DECODER_CHANNELS + 1
            print(describe_channel(finder))
        elif event == "short":
            index = (index + 1) % len(looks.LOOKS)
            previous, prev_started = current, started
            current, started = looks.LOOKS[index][1], now
            save_look(index)
            print("Look %d: %s" % (index, looks.LOOKS[index][0]))

        if finder is not None:
            dmx.clear()
            dmx.buf[START_ADDRESS + finder - 1] = 255
            led.value((now // 100) % 2)
        else:
            colors = current(time.ticks_diff(now, started) / 1000)
            if previous is not None:
                k = time.ticks_diff(now, started) / 1000 / FADE_S
                if k >= 1:
                    previous = None
                else:
                    old = previous(time.ticks_diff(now, prev_started) / 1000)
                    colors = [looks.mix(a, b, k) for a, b in zip(old, colors)]
            render(dmx.buf, colors)
            led.value((now // 500) % 2)

        dmx.send()
        time.sleep_ms(max(0, frame_ms - time.ticks_diff(time.ticks_ms(), now)))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        # Unattended install: log and restart rather than sit dark.
        print("Crashed:", e)
        time.sleep(2)
        machine.reset()
