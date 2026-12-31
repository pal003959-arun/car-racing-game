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
from kivy.metrics imfrom kivy.app import App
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
from kivy.core.image import Image as CoreImage
import random
import os
import math
import wave
import struct

LANE = [95, 165, 235, 305]

def safed_hatao(path):
    # Photo ke bahari safed hisse ko gayab karo, kinaro se andar tak
    from kivy.graphics.texture import Texture
    try:
        img = CoreImage(path).image
        w, h = img.width, img.height
        data = bytearray(img.data)
        if img.fmt == "rgb":
            naya = bytearray(w * h * 4)
            for i in range(w * h):
                naya[i*4:i*4+3] = data[i*3:i*3+3]
                naya[i*4+3] = 255
            data = naya
        # Photo badi ho to chhoti kar lo, warna phone thak jata hai
        if w > 160:
            kadam = w / 160
            nw, nh = 160, int(h / kadam)
            chhota = bytearray(nw * nh * 4)
            for y in range(nh):
                purana_y = int(y * kadam)
                for x in range(nw):
                    purana_x = int(x * kadam)
                    a = (purana_y * w + purana_x) * 4
                    b = (y * nw + x) * 4
                    chhota[b:b+4] = data[a:a+4]
            w, h, data = nw, nh, chhota
        dekha = bytearray(w * h)
        stack = []
        for x in range(w):
            stack.append((x, 0)); stack.append((x, h - 1))
        for y in range(h):
            stack.append((0, y)); stack.append((w - 1, y))
        while stack:
            x, y = stack.pop()
            if x < 0 or y < 0 or x >= w or y >= h:
                continue
            i = y * w + x
            if dekha[i]:
                continue
            dekha[i] = 1
            j = i * 4
            if data[j] > 235 and data[j+1] > 235 and data[j+2] > 235:
                data[j+3] = 0
                stack += [(x+1, y), (x-1, y), (x, y+1), (x, y-1)]
        tex = Texture.create(size=(w, h), colorfmt="rgba")
        tex.blit_buffer(bytes(data), colorfmt="rgba", bufferfmt="ubyte")
        tex.flip_vertical()
        return tex
    except Exception:
        return CoreImage(path).texture

class Race(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.score_label = None
        self.speed_label = None
        self.end_box = None
        self.naam = ""
        naam_file = os.path.join(os.path.expanduser("~"), "naam.txt")
        if os.path.exists(naam_file):
            with open(naam_file) as f:
                self.naam = f.read().strip()
        self.naam_baki = True
        self.ginti = -1
        self.ginti_samay = 0
        self.photo = {}
        for naam in ["car.png", "car_blue.png", "car_green.png",
                     "car_yellow.png", "tree.png", "mountain.png"]:
            for file in (naam, naam.replace(".png", ".jpg")):
                if os.path.exists(file):
                    self.photo[naam] = safed_hatao(file)
                    break
        self.engine = self.sound_banao()
        if self.engine:
            self.engine.loop = True
            self.engine.volume = 0.7
        self.naya_game()

    def sound_banao(self):
        path = os.path.join(os.path.expanduser("~"), "engine.wav")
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
        self.meri_x = LANE[1]
        self.meri_doori = 0
        self.meri_speed = 0
        self.boost = 0
        self.khatm = False
        self.mera_khatm = False
        self.kram = []
        self.ending = 95000
        self.takkar = 0
        self.takkar_ruk = 0
        self.dushman = [
            {"x": LANE[0], "doori": 0, "speed": 8.35, "rang": (0, 0.4, 1),
             "photo": "car_blue.png", "naam": "Neeli gaadi",
             "crash": False, "crash_samay": 0, "bacha": 0,
             "dheema": 0, "khatm": False},
            {"x": LANE[2], "doori": 30, "speed": 8.6, "rang": (0, 0.8, 0),
             "photo": "car_green.png", "naam": "Hari gaadi",
             "crash": False, "crash_samay": 0, "bacha": 0,
             "dheema": 0, "khatm": False},
            {"x": LANE[3], "doori": 0, "speed": 8.85, "rang": (1, 0.85, 0),
             "photo": "car_yellow.png", "naam": "Peeli gaadi",
             "crash": False, "crash_samay": 0, "bacha": 0,
             "dheema": 0, "khatm": False},
        ]
        self.power = []
        d = 3000
        while d < self.ending:
            self.power.append({"x": random.choice(LANE),
                               "doori": d, "liya": False})
            d += 3000
        self.cone = []
        d = 1500
        while d < self.ending - 500:
            self.cone.append({"x": random.choice(LANE),
                              "doori": d, "gira": False})
            d += random.randint(1300, 2100)

    def on_touch_down(self, touch):
        if self.naam_baki or self.ginti >= 0:
            return False
        if self.khatm or self.mera_khatm:
            return True
        if touch.x < Window.width / 2:
            self.meri_x = max(LANE[0], self.meri_x - 70)
        else:
            self.meri_x = min(LANE[3], self.meri_x + 70)
        return True

    def position(self):
        if self.mera_khatm:
            return self.kram.index(self.naam) + 1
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
            if not self.mera_khatm:
                top = 11 if self.boost > 0 else 8.5
                if self.meri_speed < top:
                    self.meri_speed += 0.05
                if self.boost > 0:
                    self.boost -= 1
                self.meri_doori += self.meri_speed
                if self.meri_doori >= self.ending:
                    self.mera_khatm = True
                    self.kram.append(self.naam)
            else:
                self.meri_speed = max(0, self.meri_speed - 0.1)
                self.meri_doori = min(self.ending + 250,
                                      self.meri_doori + self.meri_speed)
            if self.takkar > 0:
                self.takkar -= 1
            if self.takkar_ruk > 0:
                self.takkar_ruk -= 1
            if self.engine and not self.mera_khatm:
                if self.engine.state != "play":
                    self.engine.play()
                self.engine.pitch = 0.7 + self.meri_speed / 8
            elif self.engine and self.mera_khatm:
                self.engine.stop()
            for car in self.dushman:
                if car["khatm"]:
                    continue
                if car["bacha"] > 0:
                    car["bacha"] -= 1
                if car["dheema"] > 0:
                    car["dheema"] -= 1
                if car["crash"]:
                    car["crash_samay"] -= 1
                    if car["crash_samay"] <= 0:
                        car["crash"] = False
                        car["bacha"] = 120
                    continue
                farak = self.meri_doori - car["doori"]
                zor = 0
                if farak > 500:
                    zor = 1.0
                elif farak < -500:
                    zor = -0.7
                raftaar = car["speed"] + zor + random.uniform(-0.25, 0.25)
                if car["dheema"] > 0:
                    raftaar *= 0.45
                car["doori"] += raftaar
                if random.random() < 0.008:
                    car["x"] = random.choice(LANE)
                if car["doori"] >= self.ending:
                    car["khatm"] = True
                    car["doori"] = self.ending + 120
                    self.kram.append(car["naam"])
            if not self.mera_khatm:
                for car in self.dushman:
                    if car["crash"] or car["bacha"] > 0 or car["khatm"]:
                        continue
                    if abs(car["doori"] - self.meri_doori) < 70 \
                            and abs(car["x"] - self.meri_x) < 35:
                        if self.boost > 0:
                            car["crash"] = True
                            car["crash_samay"] = 180
                            self.takkar = 60
                        elif self.takkar_ruk == 0:
                            self.meri_speed *= 0.4
                            if self.meri_x <= car["x"]:
                                self.meri_x = max(LANE[0], self.meri_x - 35)
                            else:
                                self.meri_x = min(LANE[3], self.meri_x + 35)
                            self.takkar = 60
                            self.takkar_ruk = 90
            for c in self.cone:
                if c["gira"]:
                    continue
                if not self.mera_khatm \
                        and abs(c["doori"] - self.meri_doori) < 30 \
                        and abs(c["x"] - self.meri_x) < 30:
                    c["gira"] = True
                    self.meri_speed *= 0.45
                    self.takkar = 60
                    continue
                for car in self.dushman:
                    if car["khatm"] or car["crash"]:
                        continue
                    if abs(c["doori"] - car["doori"]) < 30 \
                            and abs(c["x"] - car["x"]) < 30:
                        c["gira"] = True
                        car["dheema"] = 90
                        break
            for p in self.power:
                if not p["liya"] and not self.mera_khatm \
                        and abs(p["doori"] - self.meri_doori) < 25 \
                        and abs(p["x"] - self.meri_x) < 35:
                    p["liya"] = True
                    self.boost = 180
            if len(self.kram) >= 4:
                self.khatm = True
        self.banao()

    def car_banao(self, x, y, rang, photo=None, jali=False):
        if photo and photo in self.photo:
            if jali:
                Color(0.35, 0.35, 0.35, 1)
            else:
                Color(1, 1, 1, 1)
            Rectangle(pos=(x - 25, y), size=(50, 92),
                      texture=self.photo[photo])
            return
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

    def crash_car_banao(self, x, y, photo=None):
        self.car_banao(x, y, (0.25, 0.25, 0.25), photo=photo, jali=True)
        Color(1, 0.4, 0, 1)
        Ellipse(pos=(x - 18, y + 55), size=(36, 36))
        Color(1, 0.85, 0, 1)
        Ellipse(pos=(x - 10, y + 63), size=(20, 20))
        Color(0.4, 0.4, 0.4, 0.8)
        Ellipse(pos=(x - 14, y + 92), size=(28, 28))

    def cone_banao(self, x, y, gira):
        if gira:
            Color(0.9, 0.35, 0.05, 0.7)
            Rectangle(pos=(x - 16, y), size=(32, 9))
            Color(1, 1, 1, 0.7)
            Rectangle(pos=(x - 4, y), size=(8, 9))
            return
        Color(0.9, 0.35, 0.05, 1)
        Rectangle(pos=(x - 15, y), size=(30, 6))
        Triangle(points=[x - 12, y + 6, x + 12, y + 6, x, y + 36])
        Color(1, 1, 1, 1)
        Triangle(points=[x - 7, y + 16, x + 7, y + 16, x, y + 28])

    def ped_banao(self, x, y, bada=1.0):
        if "tree.png" in self.photo:
            Color(1, 1, 1, 1)
            Rectangle(pos=(x - 24 * bada, y), size=(48 * bada, 72 * bada),
                      texture=self.photo["tree.png"])
            return
        Color(0.4, 0.25, 0.1, 1)
        Rectangle(pos=(x - 3 * bada, y), size=(6 * bada, 22 * bada))
        Color(0.05, 0.4, 0.12, 1)
        Ellipse(pos=(x - 20 * bada, y + 14 * bada), size=(40 * bada, 40 * bada))
        Color(0.08, 0.5, 0.15, 1)
        Ellipse(pos=(x - 15 * bada, y + 34 * bada), size=(30 * bada, 30 * bada))
        Color(0.12, 0.6, 0.2, 1)
        Ellipse(pos=(x - 9 * bada, y + 50 * bada), size=(18 * bada, 18 * bada))

    def pahad_banao(self, x, y, chauda, uncha):
        if "mountain.png" in self.photo:
            Color(1, 1, 1, 1)
            Rectangle(pos=(x, y), size=(chauda, uncha),
                      texture=self.photo["mountain.png"])
            return
        Color(0.42, 0.4, 0.48, 1)
        Triangle(points=[x, y, x + chauda / 2, y + uncha, x + chauda, y])
        Color(1, 1, 1, 1)
        Triangle(points=[x + chauda / 2 - 9, y + uncha - 20,
                         x + chauda / 2, y + uncha,
                         x + chauda / 2 + 9, y + uncha - 20])

    def speed_meter_banao(self):
        cx, cy, r = 358, 46, 30
        Color(0, 0, 0, 0.65)
        Ellipse(pos=(cx - r, cy - r), size=(r * 2, r * 2))
        Color(1, 1, 1, 1)
        Line(circle=(cx, cy, r), width=2)
        for i in range(9):
            kon = math.radians(210 - i * 30)
            Line(points=[cx + math.cos(kon) * (r - 7),
                         cy + math.sin(kon) * (r - 7),
                         cx + math.cos(kon) * (r - 2),
                         cy + math.sin(kon) * (r - 2)], width=2)
        hissa = min(1, self.meri_speed / 11)
        kon = math.radians(210 - hissa * 240)
        if self.boost > 0:
            Color(1, 0.2, 0, 1)
        else:
            Color(1, 0.85, 0, 1)
        Line(points=[cx, cy,
                     cx + math.cos(kon) * (r - 9),
                     cy + math.sin(kon) * (r - 9)], width=3)
        Color(1, 1, 1, 1)
        Ellipse(pos=(cx - 5, cy - 5), size=(10, 10))

    def naksha_banao(self):
        x, neeche, upar = 362, 150, 610
        Color(0, 0, 0, 0.6)
        Rectangle(pos=(x - 4, neeche - 6), size=(24, upar - neeche + 12))
        Color(1, 1, 1, 1)
        Rectangle(pos=(x - 4, upar), size=(24, 5))
        for car in self.dushman:
            hissa = min(1, max(0, car["doori"] / self.ending))
            by = neeche + hissa * (upar - neeche)
            if car["crash"]:
                Color(0.5, 0.5, 0.5, 1)
            else:
                Color(car["rang"][0], car["rang"][1], car["rang"][2], 1)
            Ellipse(pos=(x + 2, by - 6), size=(12, 12))
        hissa = min(1, max(0, self.meri_doori / self.ending))
        by = neeche + hissa * (upar - neeche)
        Color(1, 0, 0, 1)
        Ellipse(pos=(x, by - 8), size=(16, 16))
        Color(1, 1, 1, 1)
        Line(circle=(x + 8, by, 8), width=2)

    def road_banao(self, camera):
        Color(0.25, 0.25, 0.25, 1)
        Rectangle(pos=(60, 0), size=(280, 700))
        Color(1, 1, 1, 1)
        Rectangle(pos=(60, 0), size=(6, 700))
        Rectangle(pos=(334, 0), size=(6, 700))
        for i in range(15):
            ky = (i * 50) - (camera % 100)
            if i % 2 == 0:
                Color(0.85, 0.1, 0.1, 1)
            else:
                Color(1, 1, 1, 1)
            Rectangle(pos=(52, ky), size=(8, 50))
            Rectangle(pos=(340, ky), size=(8, 50))
        Color(1, 1, 1, 1)
        for i in range(12):
            patti_y = (i * 80) - (camera % 80)
            for lx in (127, 197, 267):
                Rectangle(pos=(lx, patti_y), size=(6, 42))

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
                self.road_banao(0)
                self.pahad_banao(-10, 520, 90, 130)
                self.pahad_banao(320, 500, 90, 140)
                self.ped_banao(28, 300, 1.1)
                self.ped_banao(372, 260, 1.1)
                self.car_banao(LANE[1], 120, (1, 0, 0), photo="car.png")
                PopMatrix()
                if self.score_label:
                    self.score_label.text = "Apna naam likho"
                if self.speed_label:
                    self.speed_label.text = ""
                return
            pahad_camera = camera * 0.3
            for i in range(6):
                py = (i * 260) - (pahad_camera % 260)
                self.pahad_banao(-25, py, 95, 150)
                self.pahad_banao(330, py + 130, 95, 160)
            self.road_banao(camera)
            for i in range(8):
                ty = (i * 110) - (camera % 110)
                self.ped_banao(26, ty, 1.0)
                self.ped_banao(374, ty + 55, 1.0)
            end_y = self.ending - camera
            if -50 < end_y < 750:
                for i in range(10):
                    for j in range(2):
                        if (i + j) % 2 == 0:
                            Color(0, 0, 0, 1)
                        else:
                            Color(1, 1, 1, 1)
                        Rectangle(pos=(60 + i * 28, end_y + j * 18),
                                  size=(28, 18))
            for c in self.cone:
                cy = c["doori"] - camera
                if -40 < cy < 740:
                    self.cone_banao(c["x"], cy, c["gira"])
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
                if -110 < cy < 790:
                    if car["crash"]:
                        self.crash_car_banao(car["x"], cy, photo=car["photo"])
                    else:
                        self.car_banao(car["x"], cy, car["rang"],
                                       photo=car["photo"])
            meri_y = self.meri_doori - camera
            self.car_banao(self.meri_x, meri_y, (1, 0, 0), photo="car.png")
            self.naksha_banao()
            self.speed_meter_banao()
            PopMatrix()
        if self.end_box:
            self.end_box.opacity = 1 if self.khatm else 0
            for btn in self.end_box.children:
                btn.disabled = not self.khatm
        if self.speed_label:
            self.speed_label.text = f"{int(self.meri_speed * 18)} km/h"
        if self.score_label:
            if self.ginti > 0:
                self.score_label.text = str(self.ginti)
            elif self.ginti == 0:
                self.score_label.text = "GO!"
            elif self.khatm:
                list_text = "  ".join(
                    f"{i+1}. {n}" for i, n in enumerate(self.kram))
                if self.position() == 1:
                    self.score_label.text = (
                        f"WINNER! {self.naam} pehle pahuncha\n{list_text}")
                else:
                    self.score_label.text = (
                        f"Race khatm! {self.naam} {self.position()} number par\n"
                        f"{list_text}")
            elif self.mera_khatm:
                self.score_label.text = (
                    f"Tum pahunch gaye! {self.position()} number\n"
                    f"Baaki gaadiyan aa rahi hain {len(self.kram)}/4")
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
        self.game = game
        label = Label(text="", font_size="17sp", bold=True,
                      color=(1, 1, 1, 1), halign="center",
                      pos_hint={"center_x": 0.5, "top": 1},
                      size_hint=(1, 0.14))
        game.score_label = label
        layout.add_widget(game)
        layout.add_widget(label)
        speed_label = Label(text="", font_size="14sp", bold=True,
                            color=(1, 1, 1, 1), halign="center",
                            pos_hint={"center_x": 0.895, "y": 0.005},
                            size_hint=(0.2, 0.05))
        game.speed_label = speed_label
        layout.add_widget(speed_label)
        naam_box = BoxLayout(orientation="vertical", spacing=dp(12),
                             size_hint=(0.8, None), height=dp(130),
                             pos_hint={"center_x": 0.5, "center_y": 0.55})
        naam_input = TextInput(text=game.naam, hint_text="Tumhara naam",
                               multiline=False, font_size="20sp",
                               halign="center",
                               size_hint=(1, None), height=dp(55))
        shuru_btn = Button(text="Race Shuru Karo", font_size="20sp",
                           bold=True, size_hint=(1, None), height=dp(55))
        def naam_diya(btn):
            game.naam = naam_input.text.strip() or "Player"
            naam_file = os.path.join(os.path.expanduser("~"), "naam.txt")
            with open(naam_file, "w") as f:
                f.write(game.naam)
            game.naam_baki = False
            layout.remove_widget(naam_box)
            game.counting_shuru()
        shuru_btn.bind(on_press=naam_diya)
        naam_box.add_widget(naam_input)
        naam_box.add_widget(shuru_btn)
        layout.add_widget(naam_box)
        end_box = BoxLayout(orientation="horizontal", spacing=dp(16),
                            size_hint=(0.8, None), height=dp(55),
                            pos_hint={"center_x": 0.5, "y": 0.08})
        restart_btn = Button(text="Restart", font_size="20sp", bold=True)
        exit_btn = Button(text="Exit", font_size="20sp", bold=True)
        def restart_dabaya(btn):
            game.naya_game()
            game.counting_shuru()
        def exit_dabaya(btn):
            App.get_running_app().stop()
        restart_btn.bind(on_press=restart_dabaya)
        exit_btn.bind(on_press=exit_dabaya)
        end_box.add_widget(restart_btn)
        end_box.add_widget(exit_btn)
        end_box.opacity = 0
        game.end_box = end_box
        layout.add_widget(end_box)
        Clock.schedule_interval(game.update, 1 / 60)
        return layout

    def on_pause(self):
        if self.game.engine:
            self.game.engine.stop()
        return True

    def on_resume(self):
        if not self.game.naam_baki:
            self.game.naya_game()
            self.game.counting_shuru()

if __name__ == "__main__":
    RaceApp().run()port dp
from kivy.core.audio import SoundLoader
from kivy.core.image import Image as CoreImage
import random
import os
import math
import wave
import struct

LANE = [95, 165, 235, 305]

def safed_hatao(path):
    # Photo ke bahari safed hisse ko gayab karo, kinaro se andar tak
    from kivy.graphics.texture import Texture
    try:
        img = CoreImage(path).image
        w, h = img.width, img.height
        data = bytearray(img.data)
        if img.fmt == "rgb":
            naya = bytearray(w * h * 4)
            for i in range(w * h):
                naya[i*4:i*4+3] = data[i*3:i*3+3]
                naya[i*4+3] = 255
            data = naya
        dekha = bytearray(w * h)
        stack = []
        for x in range(w):
            stack.append((x, 0)); stack.append((x, h - 1))
        for y in range(h):
            stack.append((0, y)); stack.append((w - 1, y))
        while stack:
            x, y = stack.pop()
            if x < 0 or y < 0 or x >= w or y >= h:
                continue
            i = y * w + x
            if dekha[i]:
                continue
            dekha[i] = 1
            j = i * 4
            if data[j] > 235 and data[j+1] > 235 and data[j+2] > 235:
                data[j+3] = 0
                stack += [(x+1, y), (x-1, y), (x, y+1), (x, y-1)]
        tex = Texture.create(size=(w, h), colorfmt="rgba")
        tex.blit_buffer(bytes(data), colorfmt="rgba", bufferfmt="ubyte")
        tex.flip_vertical()
        return tex
    except Exception:
        return CoreImage(path).texture

class Race(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.score_label = None
        self.speed_label = None
        self.end_box = None
        self.naam = ""
        naam_file = os.path.join(os.path.expanduser("~"), "naam.txt")
        if os.path.exists(naam_file):
            with open(naam_file) as f:
                self.naam = f.read().strip()
        self.naam_baki = True
        self.ginti = -1
        self.ginti_samay = 0
        self.photo = {}
        for naam in ["car.png", "car_blue.png", "car_green.png",
                     "car_yellow.png", "tree.png", "mountain.png"]:
            for file in (naam, naam.replace(".png", ".jpg")):
                if os.path.exists(file):
                    self.photo[naam] = safed_hatao(file)
                    break
        self.engine = self.sound_banao()
        if self.engine:
            self.engine.loop = True
            self.engine.volume = 0.7
        self.naya_game()

    def sound_banao(self):
        path = os.path.join(os.path.expanduser("~"), "engine.wav")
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
        self.meri_x = LANE[1]
        self.meri_doori = 0
        self.meri_speed = 0
        self.boost = 0
        self.khatm = False
        self.mera_khatm = False
        self.kram = []
        self.ending = 95000
        self.takkar = 0
        self.takkar_ruk = 0
        self.dushman = [
            {"x": LANE[0], "doori": 0, "speed": 8.35, "rang": (0, 0.4, 1),
             "photo": "car_blue.png", "naam": "Neeli gaadi",
             "crash": False, "crash_samay": 0, "bacha": 0,
             "dheema": 0, "khatm": False},
            {"x": LANE[2], "doori": 30, "speed": 8.6, "rang": (0, 0.8, 0),
             "photo": "car_green.png", "naam": "Hari gaadi",
             "crash": False, "crash_samay": 0, "bacha": 0,
             "dheema": 0, "khatm": False},
            {"x": LANE[3], "doori": 0, "speed": 8.85, "rang": (1, 0.85, 0),
             "photo": "car_yellow.png", "naam": "Peeli gaadi",
             "crash": False, "crash_samay": 0, "bacha": 0,
             "dheema": 0, "khatm": False},
        ]
        self.power = []
        d = 3000
        while d < self.ending:
            self.power.append({"x": random.choice(LANE),
                               "doori": d, "liya": False})
            d += 3000
        self.cone = []
        d = 1500
        while d < self.ending - 500:
            self.cone.append({"x": random.choice(LANE),
                              "doori": d, "gira": False})
            d += random.randint(1300, 2100)

    def on_touch_down(self, touch):
        if self.naam_baki or self.ginti >= 0:
            return False
        if self.khatm or self.mera_khatm:
            return True
        if touch.x < Window.width / 2:
            self.meri_x = max(LANE[0], self.meri_x - 70)
        else:
            self.meri_x = min(LANE[3], self.meri_x + 70)
        return True

    def position(self):
        if self.mera_khatm:
            return self.kram.index(self.naam) + 1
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
            if not self.mera_khatm:
                top = 11 if self.boost > 0 else 8.5
                if self.meri_speed < top:
                    self.meri_speed += 0.05
                if self.boost > 0:
                    self.boost -= 1
                self.meri_doori += self.meri_speed
                if self.meri_doori >= self.ending:
                    self.mera_khatm = True
                    self.kram.append(self.naam)
            else:
                self.meri_speed = max(0, self.meri_speed - 0.1)
                self.meri_doori = min(self.ending + 250,
                                      self.meri_doori + self.meri_speed)
            if self.takkar > 0:
                self.takkar -= 1
            if self.takkar_ruk > 0:
                self.takkar_ruk -= 1
            if self.engine and not self.mera_khatm:
                if self.engine.state != "play":
                    self.engine.play()
                self.engine.pitch = 0.7 + self.meri_speed / 8
            elif self.engine and self.mera_khatm:
                self.engine.stop()
            for car in self.dushman:
                if car["khatm"]:
                    continue
                if car["bacha"] > 0:
                    car["bacha"] -= 1
                if car["dheema"] > 0:
                    car["dheema"] -= 1
                if car["crash"]:
                    car["crash_samay"] -= 1
                    if car["crash_samay"] <= 0:
                        car["crash"] = False
                        car["bacha"] = 120
                    continue
                farak = self.meri_doori - car["doori"]
                zor = 0
                if farak > 500:
                    zor = 1.0
                elif farak < -500:
                    zor = -0.7
                raftaar = car["speed"] + zor + random.uniform(-0.25, 0.25)
                if car["dheema"] > 0:
                    raftaar *= 0.45
                car["doori"] += raftaar
                if random.random() < 0.008:
                    car["x"] = random.choice(LANE)
                if car["doori"] >= self.ending:
                    car["khatm"] = True
                    car["doori"] = self.ending + 120
                    self.kram.append(car["naam"])
            if not self.mera_khatm:
                for car in self.dushman:
                    if car["crash"] or car["bacha"] > 0 or car["khatm"]:
                        continue
                    if abs(car["doori"] - self.meri_doori) < 70 \
                            and abs(car["x"] - self.meri_x) < 35:
                        if self.boost > 0:
                            car["crash"] = True
                            car["crash_samay"] = 180
                            self.takkar = 60
                        elif self.takkar_ruk == 0:
                            self.meri_speed *= 0.4
                            if self.meri_x <= car["x"]:
                                self.meri_x = max(LANE[0], self.meri_x - 35)
                            else:
                                self.meri_x = min(LANE[3], self.meri_x + 35)
                            self.takkar = 60
                            self.takkar_ruk = 90
            for c in self.cone:
                if c["gira"]:
                    continue
                if not self.mera_khatm \
                        and abs(c["doori"] - self.meri_doori) < 30 \
                        and abs(c["x"] - self.meri_x) < 30:
                    c["gira"] = True
                    self.meri_speed *= 0.45
                    self.takkar = 60
                    continue
                for car in self.dushman:
                    if car["khatm"] or car["crash"]:
                        continue
                    if abs(c["doori"] - car["doori"]) < 30 \
                            and abs(c["x"] - car["x"]) < 30:
                        c["gira"] = True
                        car["dheema"] = 90
                        break
            for p in self.power:
                if not p["liya"] and not self.mera_khatm \
                        and abs(p["doori"] - self.meri_doori) < 25 \
                        and abs(p["x"] - self.meri_x) < 35:
                    p["liya"] = True
                    self.boost = 180
            if len(self.kram) >= 4:
                self.khatm = True
        self.banao()

    def car_banao(self, x, y, rang, photo=None, jali=False):
        if photo and photo in self.photo:
            if jali:
                Color(0.35, 0.35, 0.35, 1)
            else:
                Color(1, 1, 1, 1)
            Rectangle(pos=(x - 25, y), size=(50, 92),
                      texture=self.photo[photo])
            return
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

    def crash_car_banao(self, x, y, photo=None):
        self.car_banao(x, y, (0.25, 0.25, 0.25), photo=photo, jali=True)
        Color(1, 0.4, 0, 1)
        Ellipse(pos=(x - 18, y + 55), size=(36, 36))
        Color(1, 0.85, 0, 1)
        Ellipse(pos=(x - 10, y + 63), size=(20, 20))
        Color(0.4, 0.4, 0.4, 0.8)
        Ellipse(pos=(x - 14, y + 92), size=(28, 28))

    def cone_banao(self, x, y, gira):
        if gira:
            Color(0.9, 0.35, 0.05, 0.7)
            Rectangle(pos=(x - 16, y), size=(32, 9))
            Color(1, 1, 1, 0.7)
            Rectangle(pos=(x - 4, y), size=(8, 9))
            return
        Color(0.9, 0.35, 0.05, 1)
        Rectangle(pos=(x - 15, y), size=(30, 6))
        Triangle(points=[x - 12, y + 6, x + 12, y + 6, x, y + 36])
        Color(1, 1, 1, 1)
        Triangle(points=[x - 7, y + 16, x + 7, y + 16, x, y + 28])

    def ped_banao(self, x, y, bada=1.0):
        if "tree.png" in self.photo:
            Color(1, 1, 1, 1)
            Rectangle(pos=(x - 24 * bada, y), size=(48 * bada, 72 * bada),
                      texture=self.photo["tree.png"])
            return
        Color(0.4, 0.25, 0.1, 1)
        Rectangle(pos=(x - 3 * bada, y), size=(6 * bada, 22 * bada))
        Color(0.05, 0.4, 0.12, 1)
        Ellipse(pos=(x - 20 * bada, y + 14 * bada), size=(40 * bada, 40 * bada))
        Color(0.08, 0.5, 0.15, 1)
        Ellipse(pos=(x - 15 * bada, y + 34 * bada), size=(30 * bada, 30 * bada))
        Color(0.12, 0.6, 0.2, 1)
        Ellipse(pos=(x - 9 * bada, y + 50 * bada), size=(18 * bada, 18 * bada))

    def pahad_banao(self, x, y, chauda, uncha):
        if "mountain.png" in self.photo:
            Color(1, 1, 1, 1)
            Rectangle(pos=(x, y), size=(chauda, uncha),
                      texture=self.photo["mountain.png"])
            return
        Color(0.42, 0.4, 0.48, 1)
        Triangle(points=[x, y, x + chauda / 2, y + uncha, x + chauda, y])
        Color(1, 1, 1, 1)
        Triangle(points=[x + chauda / 2 - 9, y + uncha - 20,
                         x + chauda / 2, y + uncha,
                         x + chauda / 2 + 9, y + uncha - 20])

    def speed_meter_banao(self):
        cx, cy, r = 358, 46, 30
        Color(0, 0, 0, 0.65)
        Ellipse(pos=(cx - r, cy - r), size=(r * 2, r * 2))
        Color(1, 1, 1, 1)
        Line(circle=(cx, cy, r), width=2)
        for i in range(9):
            kon = math.radians(210 - i * 30)
            Line(points=[cx + math.cos(kon) * (r - 7),
                         cy + math.sin(kon) * (r - 7),
                         cx + math.cos(kon) * (r - 2),
                         cy + math.sin(kon) * (r - 2)], width=2)
        hissa = min(1, self.meri_speed / 11)
        kon = math.radians(210 - hissa * 240)
        if self.boost > 0:
            Color(1, 0.2, 0, 1)
        else:
            Color(1, 0.85, 0, 1)
        Line(points=[cx, cy,
                     cx + math.cos(kon) * (r - 9),
                     cy + math.sin(kon) * (r - 9)], width=3)
        Color(1, 1, 1, 1)
        Ellipse(pos=(cx - 5, cy - 5), size=(10, 10))

    def naksha_banao(self):
        x, neeche, upar = 362, 150, 610
        Color(0, 0, 0, 0.6)
        Rectangle(pos=(x - 4, neeche - 6), size=(24, upar - neeche + 12))
        Color(1, 1, 1, 1)
        Rectangle(pos=(x - 4, upar), size=(24, 5))
        for car in self.dushman:
            hissa = min(1, max(0, car["doori"] / self.ending))
            by = neeche + hissa * (upar - neeche)
            if car["crash"]:
                Color(0.5, 0.5, 0.5, 1)
            else:
                Color(car["rang"][0], car["rang"][1], car["rang"][2], 1)
            Ellipse(pos=(x + 2, by - 6), size=(12, 12))
        hissa = min(1, max(0, self.meri_doori / self.ending))
        by = neeche + hissa * (upar - neeche)
        Color(1, 0, 0, 1)
        Ellipse(pos=(x, by - 8), size=(16, 16))
        Color(1, 1, 1, 1)
        Line(circle=(x + 8, by, 8), width=2)

    def road_banao(self, camera):
        Color(0.25, 0.25, 0.25, 1)
        Rectangle(pos=(60, 0), size=(280, 700))
        Color(1, 1, 1, 1)
        Rectangle(pos=(60, 0), size=(6, 700))
        Rectangle(pos=(334, 0), size=(6, 700))
        for i in range(15):
            ky = (i * 50) - (camera % 100)
            if i % 2 == 0:
                Color(0.85, 0.1, 0.1, 1)
            else:
                Color(1, 1, 1, 1)
            Rectangle(pos=(52, ky), size=(8, 50))
            Rectangle(pos=(340, ky), size=(8, 50))
        Color(1, 1, 1, 1)
        for i in range(12):
            patti_y = (i * 80) - (camera % 80)
            for lx in (127, 197, 267):
                Rectangle(pos=(lx, patti_y), size=(6, 42))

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
                self.road_banao(0)
                self.pahad_banao(-10, 520, 90, 130)
                self.pahad_banao(320, 500, 90, 140)
                self.ped_banao(28, 300, 1.1)
                self.ped_banao(372, 260, 1.1)
                self.car_banao(LANE[1], 120, (1, 0, 0), photo="car.png")
                PopMatrix()
                if self.score_label:
                    self.score_label.text = "Apna naam likho"
                if self.speed_label:
                    self.speed_label.text = ""
                return
            pahad_camera = camera * 0.3
            for i in range(6):
                py = (i * 260) - (pahad_camera % 260)
                self.pahad_banao(-25, py, 95, 150)
                self.pahad_banao(330, py + 130, 95, 160)
            self.road_banao(camera)
            for i in range(8):
                ty = (i * 110) - (camera % 110)
                self.ped_banao(26, ty, 1.0)
                self.ped_banao(374, ty + 55, 1.0)
            end_y = self.ending - camera
            if -50 < end_y < 750:
                for i in range(10):
                    for j in range(2):
                        if (i + j) % 2 == 0:
                            Color(0, 0, 0, 1)
                        else:
                            Color(1, 1, 1, 1)
                        Rectangle(pos=(60 + i * 28, end_y + j * 18),
                                  size=(28, 18))
            for c in self.cone:
                cy = c["doori"] - camera
                if -40 < cy < 740:
                    self.cone_banao(c["x"], cy, c["gira"])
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
                if -110 < cy < 790:
                    if car["crash"]:
                        self.crash_car_banao(car["x"], cy, photo=car["photo"])
                    else:
                        self.car_banao(car["x"], cy, car["rang"],
                                       photo=car["photo"])
            meri_y = self.meri_doori - camera
            self.car_banao(self.meri_x, meri_y, (1, 0, 0), photo="car.png")
            self.naksha_banao()
            self.speed_meter_banao()
            PopMatrix()
        if self.end_box:
            self.end_box.opacity = 1 if self.khatm else 0
            for btn in self.end_box.children:
                btn.disabled = not self.khatm
        if self.speed_label:
            self.speed_label.text = f"{int(self.meri_speed * 18)} km/h"
        if self.score_label:
            if self.ginti > 0:
                self.score_label.text = str(self.ginti)
            elif self.ginti == 0:
                self.score_label.text = "GO!"
            elif self.khatm:
                list_text = "  ".join(
                    f"{i+1}. {n}" for i, n in enumerate(self.kram))
                if self.position() == 1:
                    self.score_label.text = (
                        f"WINNER! {self.naam} pehle pahuncha\n{list_text}")
                else:
                    self.score_label.text = (
                        f"Race khatm! {self.naam} {self.position()} number par\n"
                        f"{list_text}")
            elif self.mera_khatm:
                self.score_label.text = (
                    f"Tum pahunch gaye! {self.position()} number\n"
                    f"Baaki gaadiyan aa rahi hain {len(self.kram)}/4")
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
        self.game = game
        label = Label(text="", font_size="17sp", bold=True,
                      color=(1, 1, 1, 1), halign="center",
                      pos_hint={"center_x": 0.5, "top": 1},
                      size_hint=(1, 0.14))
        game.score_label = label
        layout.add_widget(game)
        layout.add_widget(label)
        speed_label = Label(text="", font_size="14sp", bold=True,
                            color=(1, 1, 1, 1), halign="center",
                            pos_hint={"center_x": 0.895, "y": 0.005},
                            size_hint=(0.2, 0.05))
        game.speed_label = speed_label
        layout.add_widget(speed_label)
        naam_box = BoxLayout(orientation="vertical", spacing=dp(12),
                             size_hint=(0.8, None), height=dp(130),
                             pos_hint={"center_x": 0.5, "center_y": 0.55})
        naam_input = TextInput(text=game.naam, hint_text="Tumhara naam",
                               multiline=False, font_size="20sp",
                               halign="center",
                               size_hint=(1, None), height=dp(55))
        shuru_btn = Button(text="Race Shuru Karo", font_size="20sp",
                           bold=True, size_hint=(1, None), height=dp(55))
        def naam_diya(btn):
            game.naam = naam_input.text.strip() or "Player"
            naam_file = os.path.join(os.path.expanduser("~"), "naam.txt")
            with open(naam_file, "w") as f:
                f.write(game.naam)
            game.naam_baki = False
            layout.remove_widget(naam_box)
            game.counting_shuru()
        shuru_btn.bind(on_press=naam_diya)
        naam_box.add_widget(naam_input)
        naam_box.add_widget(shuru_btn)
        layout.add_widget(naam_box)
        end_box = BoxLayout(orientation="horizontal", spacing=dp(16),
                            size_hint=(0.8, None), height=dp(55),
                            pos_hint={"center_x": 0.5, "y": 0.08})
        restart_btn = Button(text="Restart", font_size="20sp", bold=True)
        exit_btn = Button(text="Exit", font_size="20sp", bold=True)
        def restart_dabaya(btn):
            game.naya_game()
            game.counting_shuru()
        def exit_dabaya(btn):
            App.get_running_app().stop()
        restart_btn.bind(on_press=restart_dabaya)
        exit_btn.bind(on_press=exit_dabaya)
        end_box.add_widget(restart_btn)
        end_box.add_widget(exit_btn)
        end_box.opacity = 0
        game.end_box = end_box
        layout.add_widget(end_box)
        Clock.schedule_interval(game.update, 1 / 60)
        return layout

    def on_pause(self):
        if self.game.engine:
            self.game.engine.stop()
        return True

    def on_resume(self):
        if not self.game.naam_baki:
            self.game.naya_game()
            self.game.counting_shuru()

if __name__ == "__main__":
    RaceApp().run()
