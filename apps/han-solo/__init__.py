import asyncio
from math import pi
from time import ticks_diff, ticks_ms

import app
import settings
from app_components.dialog import TextDialog
from events.input import Buttons, BUTTON_TYPES, ButtonDownEvent, ButtonUpEvent
from frontboards.common import FRONTBOARD_BUTTON_TYPES
from system.eventbus import eventbus
from system.patterndisplay.events import PatternDisable, PatternEnable
from system.scheduler import scheduler
from tildagonos import tildagonos


WHITE = (64, 64, 64)
RED = (64, 0, 0)
OFF = (0, 0, 0)
SYMBOL_LED_COLORS = {".": WHITE, "-": RED}
DIT_TIMING_KEY = "hello.morse_dit_ms"
LEGACY_TIMING_KEY = "hello.morse_timing_ms"
DEFAULT_DIT_MS = 150
DASH_UNITS = 3
LETTER_GAP_UNITS = 3
WORD_GAP_UNITS = 7
DASH_THRESHOLD_UNITS = 2
DECODE_SCROLL_EDGE = 112
DECODE_SPEED_KEY = "hello.morse_decode_scroll_speed"
DEFAULT_DECODE_SPEED = 56
MIN_DECODE_SPEED = 16
MAX_DECODE_SPEED = 160
DECODE_SPEED_STEP = 8
DECODE_SPEED_FEEDBACK_MS = 1200
TIMING_STEP_MS = 25
MIN_TIMING_MS = 50
MAX_TIMING_MS = 2000
MORSE = {
    "A": ".-",
    "B": "-...",
    "C": "-.-.",
    "D": "-..",
    "E": ".",
    "F": "..-.",
    "G": "--.",
    "H": "....",
    "I": "..",
    "J": ".---",
    "K": "-.-",
    "L": ".-..",
    "M": "--",
    "N": "-.",
    "O": "---",
    "P": ".--.",
    "Q": "--.-",
    "R": ".-.",
    "S": "...",
    "T": "-",
    "U": "..-",
    "V": "...-",
    "W": ".--",
    "X": "-..-",
    "Y": "-.--",
    "Z": "--..",
    "0": "-----",
    "1": ".----",
    "2": "..---",
    "3": "...--",
    "4": "....-",
    "5": ".....",
    "6": "-....",
    "7": "--...",
    "8": "---..",
    "9": "----.",
    ".": ".-.-.-",
    ",": "--..--",
    "?": "..--..",
    "!": "-.-.--",
    "'": ".----.",
    '"': ".-..-.",
    ":": "---...",
    ";": "-.-.-.",
    "-": "-....-",
    "/": "-..-.",
    "(": "-.--.",
    ")": "-.--.-",
    "&": ".-...",
    "=": "-...-",
    "+": ".-.-.",
    "_": "..--.-",
    "$": "...-..-",
    "@": ".--.-.",
}
MORSE_TO_CHAR = {symbols: character for character, symbols in MORSE.items()}


class MorseDecoder:
    def __init__(self, dit_ms):
        self.dit_ms = dit_ms
        self.symbols = ""
        self.text = ""
        self.pressed_at = None
        self.released_at = None

    def press(self, now):
        if self.pressed_at is not None:
            return False

        self.finish_letter(now)
        if (
            self.released_at is not None
            and ticks_diff(now, self.released_at) >= WORD_GAP_UNITS * self.dit_ms
        ):
            self.text += " "

        self.pressed_at = now
        self.released_at = None
        return True

    def release(self, now):
        if self.pressed_at is None:
            return False

        self.symbols += "-" if self.is_dash(now) else "."
        self.pressed_at = None
        self.released_at = now
        return True

    def is_dash(self, now):
        return (
            self.pressed_at is not None
            and ticks_diff(now, self.pressed_at) >= DASH_THRESHOLD_UNITS * self.dit_ms
        )

    def finish_letter(self, now):
        if not self.symbols or self.released_at is None:
            return False
        if ticks_diff(now, self.released_at) < LETTER_GAP_UNITS * self.dit_ms:
            return False

        self.text += MORSE_TO_CHAR.get(self.symbols, "?")
        self.symbols = ""
        return True


class MorseApp(app.App):
    def __init__(self):
        super().__init__()
        self.button_states = Buttons(self)
        self._dit_ms = settings.get(DIT_TIMING_KEY)
        if self._dit_ms is None:
            self._dit_ms = settings.get(LEGACY_TIMING_KEY, (DEFAULT_DIT_MS,))[0]
        self._message = ""
        self._unsupported = ""
        self._playback = None
        self._playback_symbol = None
        self._decoder = None
        self._decode_wait_for_release = False
        self._decode_led_color = OFF
        self._decode_scroll_x = -DECODE_SCROLL_EDGE
        self._decode_frame_ms = None
        self._decode_speed = settings.get(DECODE_SPEED_KEY, DEFAULT_DECODE_SPEED)
        self._decode_speed_changed_at = None
        eventbus.on(ButtonDownEvent, self._handle_decode_press, self)
        eventbus.on(ButtonUpEvent, self._handle_decode_release, self)

    async def run(self, render_update):
        eventbus.emit(PatternDisable())
        try:
            await render_update()
            self._set_led_color(OFF)

            while not self.button_states.pressed(BUTTON_TYPES["CANCEL"]):
                edit = self.button_states.pressed(FRONTBOARD_BUTTON_TYPES["E"])
                play = self.button_states.pressed(FRONTBOARD_BUTTON_TYPES["B"])
                decode = self.button_states.pressed(FRONTBOARD_BUTTON_TYPES["C"])
                changed = self._update_dit()

                if edit and self._playback is None:
                    await self._edit_message(render_update)
                    changed = True
                elif decode and self._playback is None:
                    await self._run_decoder(render_update)
                    changed = True
                elif play and self._can_play():
                    self._playback = asyncio.create_task(
                        self._play_morse(self._message, self._dit_ms)
                    )

                if changed:
                    await render_update()
                else:
                    await asyncio.sleep(0.05)
        finally:
            playback = self._playback
            if playback is not None:
                playback.cancel()
                try:
                    await playback
                except asyncio.CancelledError:
                    pass
            self._set_led_color(OFF)
            eventbus.emit(PatternEnable())

        self.terminate()

    async def _edit_message(self, render_update):
        dialog = TextDialog("Enter Morse message", self)
        dialog.text = self._message
        result = await dialog.run(render_update)
        self._latch_held_buttons()

        if result is False:
            return

        self._message = " ".join(dialog.text.upper().split())
        self._unsupported = ""
        for character in self._message:
            if character != " " and character not in MORSE:
                self._unsupported = character
                break

    async def _run_decoder(self, render_update):
        decoder = MorseDecoder(self._dit_ms)
        self._decode_wait_for_release = self.button_states.get(FRONTBOARD_BUTTON_TYPES["C"])
        self._decode_scroll_x = -DECODE_SCROLL_EDGE
        self._decode_frame_ms = None
        self._decode_speed_changed_at = None
        self._decoder = decoder
        try:
            await render_update()
            while not self.button_states.pressed(BUTTON_TYPES["CANCEL"]):
                now = ticks_ms()
                decoder.finish_letter(now)
                if decoder.is_dash(now):
                    self._set_decode_led(RED)
                speed_display_changed = self._update_decode_speed(now)
                if decoder.text or speed_display_changed:
                    await render_update()
                else:
                    await asyncio.sleep(0.05)
        finally:
            self._decoder = None
            self._set_decode_led(OFF)
        self._latch_held_buttons()

    def _update_decode_speed(self, now):
        increase = self.button_states.pressed(FRONTBOARD_BUTTON_TYPES["A"])
        decrease = self.button_states.pressed(FRONTBOARD_BUTTON_TYPES["D"])
        if increase != decrease:
            adjustment = DECODE_SPEED_STEP if increase else -DECODE_SPEED_STEP
            requested_speed = self._decode_speed + adjustment
            speed = min(MAX_DECODE_SPEED, max(MIN_DECODE_SPEED, requested_speed))
            if speed != self._decode_speed:
                self._decode_speed = speed
                settings.set(DECODE_SPEED_KEY, speed)
                settings.save()
            self._decode_speed_changed_at = now
            return True

        if (
            self._decode_speed_changed_at is not None
            and ticks_diff(now, self._decode_speed_changed_at) >= DECODE_SPEED_FEEDBACK_MS
        ):
            self._decode_speed_changed_at = None
            return True
        return False

    def _handle_decode_press(self, event):
        if not self._decoder or self._decode_wait_for_release:
            return
        if FRONTBOARD_BUTTON_TYPES["C"] in event.button and self._decoder.press(ticks_ms()):
            self._set_decode_led(WHITE)

    def _handle_decode_release(self, event):
        if not self._decoder or FRONTBOARD_BUTTON_TYPES["C"] not in event.button:
            return
        if self._decode_wait_for_release:
            self._decode_wait_for_release = False
        elif self._decoder.release(ticks_ms()):
            self._set_decode_led(OFF)

    def _set_decode_led(self, color):
        if self._decode_led_color != color:
            self._decode_led_color = color
            self._set_led_color(color)

    def _latch_held_buttons(self):
        for button in FRONTBOARD_BUTTON_TYPES.values():
            self.button_states.pressed(button)
        self.button_states.pressed(BUTTON_TYPES["CANCEL"])

    def _can_play(self):
        return bool(self._message) and not self._unsupported and self._playback is None

    def _update_dit(self):
        increase = self.button_states.pressed(FRONTBOARD_BUTTON_TYPES["A"])
        decrease = self.button_states.pressed(FRONTBOARD_BUTTON_TYPES["D"])
        adjustment = (int(increase) - int(decrease)) * TIMING_STEP_MS
        duration = min(MAX_TIMING_MS, max(MIN_TIMING_MS, self._dit_ms + adjustment))
        if duration == self._dit_ms:
            return False

        self._dit_ms = duration
        settings.set(DIT_TIMING_KEY, duration)
        settings.save()
        return True

    async def _play_morse(self, message, dit_ms):
        dit = dit_ms / 1000
        dash = DASH_UNITS * dit_ms / 1000
        try:
            for word_index, word in enumerate(message.split()):
                if word_index:
                    await asyncio.sleep(WORD_GAP_UNITS * dit)
                for letter_index, letter in enumerate(word):
                    if letter_index:
                        await asyncio.sleep(LETTER_GAP_UNITS * dit)
                    for symbol_index, symbol in enumerate(MORSE[letter]):
                        if symbol_index:
                            await asyncio.sleep(dit)
                        self._show_playback_symbol(symbol)
                        await asyncio.sleep(dit if symbol == "." else dash)
                        self._show_playback_symbol(None)
        finally:
            self._playback = None
            self._show_playback_symbol(None)

    def _show_playback_symbol(self, symbol):
        if self._playback_symbol != symbol:
            self._playback_symbol = symbol
            self._set_led_color(SYMBOL_LED_COLORS.get(symbol, OFF))
        # Wake the renderer without adding its foreground wait to the Morse timing.
        scheduler.render_needed.set()

    def _set_led_color(self, color):
        tildagonos.leds.fill(color)
        tildagonos.leds.write()

    def draw(self, ctx):
        ctx.save()
        ctx.rgb(0, 0, 0).rectangle(-120, -120, 240, 240).fill()
        if self.overlays:
            self.draw_overlays(ctx)
            ctx.restore()
            return

        if self._decoder is not None:
            self._draw_decoder(ctx)
            ctx.restore()
            return

        if self._playback is not None:
            if self._playback_symbol == ".":
                ctx.rgb(1, 1, 1).arc(0, 0, 42, 0, 2 * pi, 0).fill()
            elif self._playback_symbol == "-":
                ctx.rgb(1, 0, 0).rectangle(-88, -15, 176, 30).fill()
            ctx.restore()
            return

        ctx.text_align = ctx.CENTER
        ctx.text_baseline = ctx.MIDDLE
        ctx.font_size = 24
        ctx.rgb(1, 1, 1).move_to(0, -72).text("Morse Code")

        if self._unsupported:
            preview = f"No Morse for: {self._unsupported}"
        elif len(self._message) > 14:
            preview = self._message[:11] + "..."
        else:
            preview = self._message or "Enter a message"
        ctx.font_size = 16
        ctx.move_to(0, -42).text(preview)

        ctx.font_size = 20
        ctx.rgb(0.12, 0.30, 0.48).rectangle(-76, -23, 152, 28).fill()
        ctx.rgb(1, 1, 1).move_to(0, -9).text(f"Dit  {self._dit_ms} ms")
        ctx.rgb(0.8, 0.8, 0.8).move_to(0, 24).text(f"Dash  {DASH_UNITS * self._dit_ms} ms")

        ctx.font_size = 14
        ctx.move_to(0, 48).text("A Dit +   D Dit -")
        ctx.move_to(0, 66).text("E Edit   C Decode")
        ctx.move_to(0, 84).text("B Play   F Exit" if self._can_play() else "F Exit")
        ctx.restore()

    def _draw_decoder(self, ctx):
        ctx.text_baseline = ctx.MIDDLE
        text = self._decoder.text[-36:].strip()
        if text:
            ctx.text_align = ctx.LEFT
            ctx.font_size = 48
            now = ticks_ms()
            if self._decode_frame_ms is not None:
                elapsed = ticks_diff(now, self._decode_frame_ms)
                self._decode_scroll_x += elapsed * self._decode_speed / 1000
            self._decode_frame_ms = now
            if self._decode_scroll_x >= DECODE_SCROLL_EDGE:
                self._decode_scroll_x = -DECODE_SCROLL_EDGE - ctx.text_width(text)
            ctx.rgb(1, 1, 1).move_to(self._decode_scroll_x, -8).text(text)

        ctx.text_align = ctx.CENTER
        ctx.font_size = 14
        ctx.rgb(0.8, 0.8, 0.8)
        if self._decode_speed_changed_at is not None:
            ctx.move_to(0, -68).text(f"Speed {self._decode_speed} px/s")
        ctx.move_to(0, 78).text("C Key   F Back")


__app_export__ = MorseApp
