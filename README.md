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

## Flash a Pico

Do these steps once for each unit. Step 1 is necessary only on a new
Pico.

### What you need

- A USB cable that carries data. Some micro-USB cables carry only power.
- `mpremote`, the MicroPython file tool. Install it one time.

  **macOS** (Terminal):

  ```sh
  brew install pipx      # if you do not have pipx
  pipx install mpremote
  pipx ensurepath        # then open a new terminal window
  ```

  **Windows** (PowerShell):

  ```powershell
  winget install Python.Python.3.13   # if you do not have Python
  py -m pip install --user mpremote
  ```

  On Windows, type `py -m mpremote` everywhere this README says
  `mpremote`. For example, `py -m mpremote cp looks.py : + reset`.
  `mpremote` finds the Pico's COM port automatically.

If you prefer a graphical editor, see [Edit with Thonny](#edit-with-thonny).

### Step 1: Install MicroPython

1. Download the MicroPython `.uf2` file for your board. You need version
   1.20 or later. The units were tested with v1.29.0 on a plain Pico.

   | Board | Download page |
   |---|---|
   | Pico (no metal shield) | <https://micropython.org/download/RPI_PICO/> |
   | Pico W (metal shield) | <https://micropython.org/download/RPI_PICO_W/> |
   | Pico 2 | <https://micropython.org/download/RPI_PICO2/> |

2. Disconnect the Pico. Hold the BOOTSEL button, connect the USB cable,
   then release the button. A drive named `RPI-RP2` (`RP2350` on a Pico 2)
   comes into view in Finder (macOS) or File Explorer (Windows).
3. Copy the `.uf2` file to that drive. The drive closes and the Pico
   restarts. If the computer says that the disk was not ejected correctly,
   ignore the message.
4. Make sure that MicroPython runs:

   ```sh
   mpremote exec "import sys; print(sys.version)"
   ```

   The output must show the MicroPython version.

### Step 2: Copy the firmware

```sh
cd firmware
mpremote cp dmx.py looks.py main.py : + reset
mpremote ls    # shows dmx.py, looks.py, main.py
mpremote reset
```

### Step 3: Make sure the firmware runs

- The onboard LED (next to the USB connector) blinks one time each second.
- The RXD LED on the SH-U12 flickers or stays on.
- When you press BOOTSEL, the marquee fades to the next look.

To see the messages from the firmware (look names, channel finder), run
`mpremote` without arguments. Push Ctrl-] to disconnect. Do not push
Ctrl-C, because it stops the program.

### Change the firmware later

Copy only the files that you changed. Always end with `+ reset`:

```sh
mpremote cp looks.py : + reset
```

All `mpremote` commands except `mpremote` without arguments stop the
running program. If you forget `reset`, the marquee stays on its last
frame until you disconnect and connect the power again.

The saved look (`look.txt` on the Pico) is kept when you copy new files.

### Flashing problems

| Problem | Do this |
|---|---|
| The `RPI-RP2` drive does not come into view | Use a different USB cable (it must carry data). Hold BOOTSEL *before* you connect the cable. |
| `mpremote: no device found` | If the `RPI-RP2` drive is still in view, do Step 1 first. Close Thonny or other serial programs that can use the port. |
| `mpremote: command not found` | macOS: run `pipx ensurepath` and open a new terminal window. Windows: type `py -m mpremote`. |
| The Pico starts and then the marquee stays dark | Run `mpremote` and look for a `Crashed:` message. The firmware restarts by itself 2 seconds after a crash. |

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

## Edit the firmware

### Files

| File | Contents | Edit it? |
|---|---|---|
| `firmware/looks.py` | Colours and looks | Yes. Most changes go here. |
| `firmware/main.py` | Settings at the top (address, channel order, brightness, fade time), button handling, main loop | Settings only, usually |
| `firmware/dmx.py` | DMX output | No |
| `tools/simulate.py` | Checks the firmware on a computer | No |

### Change a colour

Colours are `(red, green, blue, white)`, each 0–255. The values go to the
decoder unchanged. Pick colours by eye on the marquee, for example:

```python
AMBER = (255, 49, 0, 0)
```

### Add a look

1. In `looks.py`, write a function that takes `t` (seconds since the look
   started) and returns a list of 5 colours, one for each letter
   F, A, R, G, O:

   ```python
   def red_green(t):
       return [RED, GREEN, RED, GREEN, RED]
   ```

2. Add it to the `LOOKS` list. The position in the list is the order in
   which BOOTSEL steps through the looks.
3. Update the table in [Staff instructions](#staff-instructions).

If you put the new look before others in the list, the saved look on each
Pico can change to a different look. Press BOOTSEL to select the correct
look again.

### Test on the computer, then copy to the Pico

```sh
python3 tools/simulate.py      # macOS
py tools\simulate.py           # Windows
```

The script must print `OK`. Then copy the changed files:

```sh
cd firmware
mpremote cp looks.py main.py : + reset
```

### Edit with Thonny

[Thonny](https://thonny.org) is a free Python editor for Windows and
macOS. It can edit files directly on the Pico.

1. Close all `mpremote` windows. Only one program at a time can use the
   Pico.
2. In Thonny, select **Tools > Options > Interpreter** and set
   **MicroPython (Raspberry Pi Pico)**. Thonny stops the running program
   when it connects.
3. Select **View > Files**. The lower panel shows the files on the Pico.
4. To edit a file, open it from the Pico panel, change it, and save. Or
   edit the file in the repository, then right-click it in the upper panel
   and select **Upload to /**.
5. Push **Ctrl+D** to restart the Pico. `main.py` starts again.

Keep the files in the repository and on the Pico the same. Commit your
changes to git.
