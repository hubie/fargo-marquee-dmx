# Fargo Theatre Marquee DMX Controller

One Raspberry Pi Pico per marquee. The Pico sends DMX to the marquee's
24-channel RGB decoder. Staff press the Pico's BOOTSEL button to pick a
look. The look is saved and comes back after a power loss.

## Hardware (per unit)

- Raspberry Pi Pico and a USB wall adapter
- DSD TECH SH-U12 RS-485 module (MAX13487, auto-direction)
- 1 kΩ resistor
- DMX or mic cable, and a female 3-pin XLR plug

### Wiring

| Pico | SH-U12 header |
|---|---|
| VBUS (pin 40) | 5V0 |
| GND (pin 3) | GND |
| GP0 (pin 1), through 1 kΩ | RXD |
| (not connected) | TXD |

| SH-U12 terminal | XLR female |
|---|---|
| GND | pin 1 and shield |
| B− | pin 2 |
| A+ | pin 3 |

Do not add a 120 Ω terminator. The auto-direction module works better
without it.

### Decoder DIP switches

- 001: ON. All other address switches: OFF.
- FUN: OFF. If FUN is ON, the decoder ignores DMX.

## Install the firmware

1. Download MicroPython 1.20 or later for your board (Pico, Pico W or
   Pico 2) from <https://micropython.org/download/>.
2. Hold BOOTSEL and connect the Pico to the computer. Drag the `.uf2` file
   onto the `RPI-RP2` drive.
3. Copy the firmware to the Pico:

   ```sh
   pipx install mpremote
   cd firmware
   mpremote cp dmx.py looks.py main.py : + reset
   ```

The program starts on power-up. The onboard LED blinks slowly when the
program runs.

## First-time setup: channel finder

Each letter is an RGBW LED with 4 circuits (white, green, blue, red). The
firmware expects each letter on 4 consecutive DMX channels: channels 1–4,
5–8, 9–12, 13–16 and 17–20. Each group of 4 is a "slot". A letter can
start partway through a decoder output, for example on the G terminal.

Use the channel finder to find which slot holds which letter, and the
colour order inside a slot.

1. Connect the unit to the marquee and to the computer. Run `mpremote` to
   see the serial output.
2. Hold BOOTSEL for 3 seconds. The onboard LED blinks fast and channel 1
   comes on at full.
3. Press BOOTSEL to go to the next channel (1 to 24). Each line of serial
   output names the channel, for example
   `Channel 6: slot 1 G (decoder output 2, R terminal)`. Write down the
   letter and colour that come on.
4. Hold BOOTSEL for 3 seconds to leave finder mode.
5. Edit the settings at the top of `firmware/main.py`:
   - `CHANNEL_ORDER`: the colours of a letter's 4 channels, in DMX order.
     The default is `"WGBR"`.
   - `LETTER_SLOTS`: the slot (0–4) of each letter, in the order F, A, R,
     G, O. For example, if channels 1–4 light the O, the O is slot 0.
6. Copy `main.py` to the Pico again.

If you have no computer, count the presses. Channel *n* is in slot
⌊(n−1)/4⌋.

## Staff instructions

Press the white BOOTSEL button on the Pico to go to the next look. The
marquee fades to the new look. The look stays after a power loss.

Do not hold BOOTSEL when you connect the power. If you do, the Pico starts
in update mode and the marquee stays dark. Disconnect the power and connect
it again.

| # | Look | # | Look |
|---|---|---|---|
| 1 | Warm white | 10 | Twinkle |
| 2 | Cool white | 11 | Chase |
| 3 | Red | 12 | Spell it out (F-A-R-G-O) |
| 4 | Amber | 13 | Spell white on green |
| 5 | Green | 14 | Spell white, then green |
| 6 | Blue | 15 | Rainbow wave |
| 7 | Purple | 16 | Colour cycle |
| 8 | Rainbow letters | 17 | Red/white alternate |
| 9 | Breathe (warm) | 18 | Blackout |

- **Spell white on green:** green for 3 s, then the letters turn white one
  per second, then all white for about 4 s. Repeats.
- **Spell white, then green:** green for 3 s, then the letters turn white
  one per second, then all white. After that the letters turn back to green
  one per second, then all green. Repeats.

## Troubleshooting

| Symptom | Check |
|---|---|
| The RXD LED on the SH-U12 does not flicker | Is the onboard LED of the Pico blinking? Is GP0 connected to RXD (not TXD)? |
| The RXD LED flickers, but the decoder DMX LED is off | XLR wiring: pin 2 = B−, pin 3 = A+. Is the decoder FUN switch OFF? |
| Wrong letters or wrong colours | Do the channel finder procedure again. |
| All letters are too bright or too dim | Change `MASTER` in `main.py`. |

To change colours or looks, edit `firmware/looks.py`.
