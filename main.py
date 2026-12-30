from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.graphics import Color, Rectangle, Ellipse, Triangle, Line
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.core.audio import SoundLoader
import random
import os
import math
import wave
import struct

class Race(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.score_label = None
        self.speed_label = None
        self.naam = ""
        self.naam_baki = True
        self.ginti = -1
        self.ginti_samay = 0
        self.engine = self.sound_banao()
        if self.engine:
            self.engine.loop = True
            self.engine.volume = 0.7
        self.naya_game()

    def sound_banao(self):
        path = "engine.wav"
        if not os.path.exists(path):
            rate = 22050
            f = wave.open(path, "w")
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(rate)
            for i in range(rate * 2):
                t = i / rate
                awaaz = (math.sin(2 * math.pi * 80 * t) * 0.6 +
                         math.sin(2 * math.pi * 160 * t) * 0.3 +
                         math.sin(2 * math.pi * 240 * t) * 0.15)
                f.writeframes(struct.pack("<h", int(awaaz * 12000)))
            f.close()
        return SoundLoader.load(path)

    def counting_shuru(self):
        self.ginti = 3
        self.ginti_samay = 0

    def naya_game(self):
        self.meri_x = 200
        self.meri_doori = 0
        self.meri_speed = 0
        self.boost = 0
        self.khatm = False
        self.ending = 5000
        self.takkar = 0
        self.takkar_ruk = 0

        self.dushman = [
            {"x": 130, "doori": 0, "speed": 7.2, "rang": (0, 0.4, 1),
             "crash": False, "crash_samay": 0, "bacha": 0},
            {"x": 200, "doori": 20, "speed": 7.8, "rang": (0, 0.8, 0),
             "crash": False, "crash_samay": 0, "bacha": 0},
            {"x": 270, "doori": 0, "speed": 8.3, "rang": (1, 0.6, 0),
             "crash": False, "crash_samay": 0, "bacha": 0},
        ]

        self.power = []
        d = 400
        while d < self.ending:
            self.power.append({"x": random.choice([130, 200, 270]),
                               "doori": d, "liya": False})
            d += 400

    def on_touch_down(self, touch):
        if self.naam_baki or self.ginti >= 0:
            return False
        if self.khatm:
            self.naya_game()
            self.counting_shuru()
            return True
        if touch.x < Window.width / 2:
            self.meri_x = max(115, self.meri_x - 70)
        else:
            self.meri_x = min(285, self.meri_x + 70)
        return True

    def position(self):
        aage = 0
        for car in self.dushman:
            if car["doori"] > self.meri_doori:
                aage += 1
        return aage + 1

    def update(self, dt):
        if self.naam_baki:
            self.banao()
            return

        if self.ginti >= 0:
            self.ginti_samay += dt
            rukna = 0.7 if self.ginti == 0 else 1.0
            if self.ginti_samay >= rukna:
                self.ginti_samay = 0
                self.ginti -= 1
                if self.ginti == 0 and self.engine:
                    self.engine.play()
            self.banao()
            return

        if not self.khatm:
            top = 11 if self.boost > 0 else 8.5
            if self.meri_speed < top:
                self.meri_speed += 0.05
            if self.boost > 0:
                self.boost -= 1
            if self.takkar > 0:
                self.takkar -= 1
            if self.takkar_ruk > 0:
                self.takkar_ruk -= 1
            self.meri_doori += self.meri_speed

            if self.engine:
                self.engine.pitch = 0.7 + self.meri_speed / 8

            for car in self.dushman:
                if car["bacha"] > 0:
                    car["bacha"] -= 1
                if car["crash"]:
                    car["crash_samay"] -= 1
                    if car["crash_samay"] <= 0:
                        car["crash"] = False
                        car["bacha"] = 120
                    continue
                car["doori"] += car["speed"] + random.uniform(-0.4, 0.4)
                if random.random() < 0.01:
                    car["x"] = random.choice([130, 200, 270])

            for car in self.dushman:
                if car["crash"] or car["bacha"] > 0:
                    continue
                if abs(car["doori"] - self.meri_doori) < 60 \
                        and abs(car["x"] - self.meri_x) < 35:
                    if self.boost > 0:
                        car["crash"] = True
                        car["crash_samay"] = 180
                        self.takkar = 60
                    elif self.takkar_ruk == 0:
                        self.meri_speed = self.meri_speed * 0.4
                        if self.meri_x <= car["x"]:
                            self.meri_x = max(115, self.meri_x - 35)
                        else:
                            self.meri_x = min(285, self.meri_x + 35)
                        self.takkar = 60
                        self.takkar_ruk = 90

            for p in self.power:
                if not p["liya"] and abs(p["doori"] - self.meri_doori) < 25 \
                        and abs(p["x"] - self.meri_x) < 35:
                    p["liya"] = True
                    self.boost = 180

            if self.meri_doori >= self.ending:
                self.khatm = True
                if self.engine:
                    self.engine.stop()

        self.banao()

    def car_banao(self, x, y, rang):
        Color(0, 0, 0, 1)
        Rectangle(pos=(x - 24, y + 8), size=(10, 18))
        Rectangle(pos=(x + 14, y + 8), size=(10, 18))
        Rectangle(pos=(x - 24, y + 44), size=(10, 18))
        Rectangle(pos=(x + 14, y + 44), size=(10, 18))
        Color(rang[0], rang[1], rang[2], 1)
        Rectangle(pos=(x - 20, y), size=(40, 70))
        Color(0.7, 0.9, 1, 1)
        Rectangle(pos=(x - 14, y + 38), size=(28, 16))
        Rectangle(pos=(x - 14, y + 12), size=(28, 12))
        Color(1, 1, 0.6, 1)
        Ellipse(pos=(x - 16, y + 62), size=(10, 8))
        Ellipse(pos=(x + 6, y + 62), size=(10, 8))

    def crash_car_banao(self, x, y):
        self.car_banao(x, y, (0.25, 0.25, 0.25))
        Color(1, 0.4, 0, 1)
        Ellipse(pos=(x - 18, y + 45), size=(36, 36))
        Color(1, 0.85, 0, 1)
        Ellipse(pos=(x - 10, y + 53), size=(20, 20))
        Color(0.4, 0.4, 0.4, 0.8)
        Ellipse(pos=(x - 14, y + 82), size=(28, 28))

    def speed_meter_banao(self):
        cx, cy, r = 348, 62, 44
        Color(0, 0, 0, 0.65)
        Ellipse(pos=(cx - r, cy - r), size=(r * 2, r * 2))
        Color(1, 1, 1, 1)
        Line(circle=(cx, cy, r), width=2)
        # chhoti lakeerein
        for i in range(9):
            kon = math.radians(210 - i * 30)
            Line(points=[cx + math.cos(kon) * (r - 9),
                         cy + math.sin(kon) * (r - 9),
                         cx + math.cos(kon) * (r - 2),
                         cy + math.sin(kon) * (r - 2)], width=2)
        # sui, power par laal ho jayegi
        hissa = min(1, self.meri_speed / 11)
        kon = math.radians(210 - hissa * 240)
        if self.boost > 0:
            Color(1, 0.2, 0, 1)
        else:
            Color(1, 0.85, 0, 1)
        Line(points=[cx, cy,
                     cx + math.cos(kon) * (r - 12),
                     cy + math.sin(kon) * (r - 12)], width=3)
        Color(1, 1, 1, 1)
        Ellipse(pos=(cx - 6, cy - 6), size=(12, 12))

    def naksha_banao(self):
        x, neeche, upar = 372, 150, 620
        Color(0, 0, 0, 0.6)
        Rectangle(pos=(x - 4, neeche - 6),
                  size=(24, upar - neeche + 12))
        Color(1, 1, 1, 1)
        Rectangle(pos=(x - 4, upar), size=(24, 5))
        # dushman ke bindu
        for car in self.dushman:
            hissa = min(1, max(0, car["doori"] / self.ending))
            by = neeche + hissa * (upar - neeche)
            if car["crash"]:
                Color(0.5, 0.5, 0.5, 1)
            else:
                Color(car["rang"][0], car["rang"][1], car["rang"][2], 1)
            Ellipse(pos=(x + 2, by - 6), size=(12, 12))
        # mera laal bindu, sabse bada
        hissa = min(1, max(0, self.meri_doori / self.ending))
        by = neeche + hissa * (upar - neeche)
        Color(1, 0, 0, 1)
        Ellipse(pos=(x, by - 8), size=(16, 16))
        Color(1, 1, 1, 1)
        Line(circle=(x + 8, by, 8), width=2)

    def banao(self):
        self.canvas.clear()
        sx = Window.width / 400
        sy = Window.height / 700
        camera = self.meri_doori - 120

        with self.canvas:
            from kivy.graphics import PushMatrix, PopMatrix, Scale
            PushMatrix()
            Scale(sx, sy, 1)

            Color(0.15, 0.55, 0.2, 1)
            Rectangle(pos=(0, 0), size=(400, 700))

            if self.naam_baki:
                Color(0.25, 0.25, 0.25, 1)
                Rectangle(pos=(95, 0), size=(210, 700))
                Color(1, 1, 1, 1)
                Rectangle(pos=(95, 0), size=(6, 700))
                Rectangle(pos=(299, 0), size=(6, 700))
                self.car_banao(200, 120, (1, 0, 0))
                PopMatrix()
                if self.score_label:
                    self.score_label.text = "Apna naam likho"
                if self.speed_label:
                    self.speed_label.text = ""
                return

            for i in range(10):
                duniya_y = (i * 160) - (camera % 160)
                Color(0.45, 0.4, 0.45, 1)
                Triangle(points=[0, duniya_y, 45, duniya_y + 90,
                                 90, duniya_y])
                Triangle(points=[310, duniya_y + 60, 360, duniya_y + 150,
                                 400, duniya_y + 60])
                Color(0.05, 0.35, 0.1, 1)
                Ellipse(pos=(8, duniya_y + 100), size=(38, 38))
                Ellipse(pos=(355, duniya_y + 10), size=(38, 38))

            Color(0.25, 0.25, 0.25, 1)
            Rectangle(pos=(95, 0), size=(210, 700))
            Color(1, 1, 1, 1)
            Rectangle(pos=(95, 0), size=(6, 700))
            Rectangle(pos=(299, 0), size=(6, 700))

            for i in range(12):
                patti_y = (i * 80) - (camera % 80)
                Rectangle(pos=(163, patti_y), size=(6, 42))
                Rectangle(pos=(233, patti_y), size=(6, 42))

            end_y = self.ending - camera
            if -50 < end_y < 750:
                for i in range(7):
                    for j in range(2):
                        if (i + j) % 2 == 0:
                            Color(0, 0, 0, 1)
                        else:
                            Color(1, 1, 1, 1)
                        Rectangle(pos=(95 + i * 30, end_y + j * 18),
                                  size=(30, 18))

            for p in self.power:
                if p["liya"]:
                    continue
                py = p["doori"] - camera
                if -40 < py < 740:
                    Color(1, 0.85, 0, 1)
                    Ellipse(pos=(p["x"] - 16, py), size=(32, 32))
                    Color(1, 0.4, 0, 1)
                    Ellipse(pos=(p["x"] - 8, py + 8), size=(16, 16))

            for car in self.dushman:
                cy = car["doori"] - camera
                if -90 < cy < 790:
                    if car["crash"]:
                        self.crash_car_banao(car["x"], cy)
                    else:
                        self.car_banao(car["x"], cy, car["rang"])

            self.car_banao(self.meri_x, 120, (1, 0, 0))

            self.naksha_banao()
            self.speed_meter_banao()

            PopMatrix()

        if self.speed_label:
            self.speed_label.text = f"{int(self.meri_speed * 18)} km/h"

        if self.score_label:
            if self.ginti > 0:
                self.score_label.text = str(self.ginti)
            elif self.ginti == 0:
                self.score_label.text = "GO!"
            elif self.khatm:
                pos = self.position()
                if pos == 1:
                    self.score_label.text = f"WINNER! {self.naam} pehle pahuncha\nDobara khelne ke liye dabao"
                else:
                    self.score_label.text = f"Race khatm! {self.naam} {pos} number par raha\nDobara khelne ke liye dabao"
            elif self.takkar > 0 and self.boost > 0:
                self.score_label.text = "CRASH! Dushman ruka!"
            elif self.takkar > 0:
                self.score_label.text = "TAKKAR! Speed kam!"
            else:
                boost_text = "  POWER!" if self.boost > 0 else ""
                self.score_label.text = (
                    f"{self.naam}  Position: {self.position()}/4   "
                    f"{int(self.meri_doori)}/{self.ending}m{boost_text}")

class RaceApp(App):
    def build(self):
        layout = FloatLayout()
        game = Race()
        label = Label(text="", font_size="24sp", bold=True,
                      color=(1, 1, 1, 1), halign="center",
                      pos_hint={"center_x": 0.5, "top": 1},
                      size_hint=(1, 0.12))
        game.score_label = label
        layout.add_widget(game)
        layout.add_widget(label)

        speed_label = Label(text="", font_size="16sp", bold=True,
                            color=(1, 1, 1, 1), halign="center",
                            pos_hint={"center_x": 0.87, "y": 0.005},
                            size_hint=(0.26, 0.05))
        game.speed_label = speed_label
        layout.add_widget(speed_label)

        naam_box = BoxLayout(orientation="vertical", spacing=dp(12),
                             size_hint=(0.8, None), height=dp(130),
                             pos_hint={"center_x": 0.5, "center_y": 0.55})
        naam_input = TextInput(text="", hint_text="Tumhara naam",
                               multiline=False, font_size="20sp",
                               halign="center",
                               size_hint=(1, None), height=dp(55))
        shuru_btn = Button(text="Race Shuru Karo", font_size="20sp",
                           bold=True, size_hint=(1, None), height=dp(55))

        def naam_diya(btn):
            game.naam = naam_input.text.strip() or "Player"
            game.naam_baki = False
            layout.remove_widget(naam_box)
            game.counting_shuru()

        shuru_btn.bind(on_press=naam_diya)
        naam_box.add_widget(naam_input)
        naam_box.add_widget(shuru_btn)
        layout.add_widget(naam_box)

        Clock.schedule_interval(game.update, 1 / 60)
        return layout

if __name__ == "__main__":
    RaceApp().run()
