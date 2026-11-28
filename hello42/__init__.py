import app
from events.input import Buttons, BUTTON_TYPES
from tildagonos import tildagonos
from system.eventbus import eventbus
from system.patterndisplay.events import PatternDisable, PatternEnable
import math


class Hello42App(app.App):
    def __init__(self):
        super().__init__()
        self.button_states = Buttons(self)
        self.hue = 0.0
        self.press_count = 0
        eventbus.emit(PatternDisable())

    def update(self, delta):
        if self.button_states.get(BUTTON_TYPES["CANCEL"]):
            self.button_states.clear()
            eventbus.emit(PatternEnable())
            self.minimise()
            return

        if self.button_states.get(BUTTON_TYPES["CONFIRM"]):
            self.button_states.clear()
            self.press_count += 1

        self.hue = (self.hue + delta * 0.002) % 1.0
        for i in range(12):
            angle = (self.hue + i / 12.0) * 2 * math.pi
            r = int((math.sin(angle) + 1) * 127)
            g = int((math.sin(angle + 2.094) + 1) * 127)
            b = int((math.sin(angle + 4.188) + 1) * 127)
            tildagonos.leds[i + 1] = (r, g, b)
        tildagonos.leds.write()

    def draw(self, ctx):
        ctx.rgb(0.05, 0.07, 0.12).rectangle(-120, -120, 240, 240).fill()

        ctx.rgb(0.0, 0.85, 0.75)
        ctx.font_size = 36
        ctx.text_align = ctx.CENTER
        ctx.move_to(0, -25).text("42 BERLIN")

        ctx.rgb(1.0, 1.0, 1.0)
        ctx.font_size = 22
        ctx.move_to(0, 15).text(f"Presses: {self.press_count}")

        ctx.rgb(0.6, 0.6, 0.7)
        ctx.font_size = 16
        ctx.move_to(0, 55).text("[A] Count  [C] Exit")


__app_export__ = Hello42App
