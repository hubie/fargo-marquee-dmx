"""DMX512 output: Pico UART TX -> RS-485 module (SH-U12) -> XLR."""
import time
from machine import Pin, UART

_ALT_UART = getattr(Pin, "ALT_UART", 2)  # GPIO function 2 = UART on RP2040/RP2350


class DmxOut:
    def __init__(self, uart_id=0, tx_pin=0, slots=512):
        self._tx = tx_pin
        # buf[0] is the DMX start code (always 0); buf[n] is channel n.
        self.buf = bytearray(slots + 1)
        self._uart = UART(uart_id, baudrate=250000, bits=8, parity=None,
                          stop=2, tx=Pin(tx_pin), txbuf=len(self.buf))

    def clear(self):
        for i in range(1, len(self.buf)):
            self.buf[i] = 0

    def send(self):
        # Wait for the previous frame to finish leaving the UART.
        while not self._uart.txdone():
            pass
        # Break (>= 88 us low), then mark-after-break (>= 8 us high). The
        # UART can't hold the line low on its own, so take the pin over
        # briefly and then hand it back.
        pin = Pin(self._tx, Pin.OUT, value=0)
        time.sleep_us(120)
        pin.value(1)
        time.sleep_us(16)
        Pin(self._tx, Pin.ALT, alt=_ALT_UART)
        # Non-blocking: the whole frame fits in the TX buffer.
        self._uart.write(self.buf)
