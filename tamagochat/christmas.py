"""Mode Noël (Options > Mode Noël) : tenue de fête, averses de neige, traîneau du père Noël
qui lâche des cadeaux, phrases de saison, compte à rebours, menu et bulle aux couleurs de fête."""
import datetime
import math
import random
import time
import tkinter as tk

from . import accessories
from . import sprites as sp
from . import theme as th
from .config import CAT_W, CH, CW, FPS, SIDE, TOP
from .render import draw_runs, pixel_runs

# tenues complètes ; « daily » en change chaque jour
LOOKS = {
    "santa": ("Père Noël", {"hat": "santa", "body": "santa_suit"}),
    "reindeer": ("Renne", {"hat": "antlers", "glasses": "rudolph", "neck": "garland"}),
    "elf": ("Lutin", {"hat": "elf", "neck": "xmas_scarf", "body": "xmas_sweater"}),
}
SNOW_EVERY = 22                       # pendant une averse : un flocon tous les 22 tours (une dizaine à la fois)
SNOW_SECONDS = (40, 80)               # durée d'une averse
SNOW_MINUTES = (8, 16)                # entre deux averses
GIFT_X = SIDE + CAT_W + 1             # le cadeau se pose à droite du chat (en pixels du canvas)
GIFT_FLOOR = CH - len(sp.GIFT_BOX)    # haut de la boîte posée par terre
GIFT_LAND, GIFT_POP, GIFT_END = int(0.7 * FPS), int(2.0 * FPS), int(4.2 * FPS)
GIFT_MINUTES = (20, 40)               # passage du père Noël (avec un cadeau)
# ce qu'il peut y avoir dans un cadeau : clé -> (libellé, chances par défaut sur 100, par pas
# de 5 comme les réglettes) ;
# l'utilisateur les règle dans Noël > Contenu des cadeaux (data["gift_odds"])
GIFTS = {
    "yarn": ("Pelote de Noël", 35),
    "mouse": ("Peluche souris", 20),
    "love": ("Paquet de câlins", 15),
    "treat": ("Croquettes de Noël", 10),
    "snow": ("Neige", 10),
    "flies": ("Mouches", 10),
}


def clean_odds(odds):
    """Chances réglées -> {cadeau: 0 à 100}, la valeur par défaut pour ce qui manque."""
    odds = odds if isinstance(odds, dict) else {}
    out = {}
    for key, (_, default) in GIFTS.items():
        v = odds.get(key, default)
        ok = isinstance(v, (int, float)) and not isinstance(v, bool)
        out[key] = max(0, min(100, round(v))) if ok else default
    return out
LICK_LEN = int(3.5 * FPS)
SLEIGH_SECONDS = 7                    # temps pour traverser l'écran
SLEIGH_RUNS = {(f, d): pixel_runs(sp.make_sleigh(f, d)) for f in (0, 1) for d in ("right", "left")}


class Sleigh:
    """Le traîneau du père Noël, dans sa propre fenêtre transparente, qui traverse l'écran."""

    def __init__(self, app):
        from . import desktop             # ici seulement : les tests importent ce module hors Windows/Mac
        self.app = app
        w = self.win = tk.Toplevel(app.root)
        w.overrideredirect(True)
        desktop.make_transparent(w)
        w.attributes("-topmost", True)
        w.protocol("WM_DELETE_WINDOW", app.quit)
        self.c = tk.Canvas(w, bg=desktop.BG, highlightthickness=0, bd=0)
        self.c.pack()
        self.active = False
        self.key = None
        self.hide()
        desktop.make_tool_window(w)

    def hide(self):
        self.active = False
        self.win.geometry("1x1+-32000+-32000")

    def start(self, area):
        app = self.app
        self.scale = max(3, round(app.S * 0.9))
        self.w, self.h = 41 * self.scale, 12 * self.scale
        self.dir = random.choice((1, -1))
        L, T, R, B = area
        self.x = L - self.w if self.dir > 0 else R
        self.y0 = T + (B - T) * random.uniform(0.06, 0.18)
        self.vx = self.dir * (R - L + self.w) / (SLEIGH_SECONDS * FPS)
        self.end = R if self.dir > 0 else L - self.w
        self.t = 0
        self.dropped = False
        self.active = True
        self.key = None
        self.c.config(width=self.w, height=self.h)

    def update(self):
        if not self.active:
            return
        self.t += 1
        self.x += self.vx
        if (self.dir > 0 and self.x > self.end) or (self.dir < 0 and self.x < self.end):
            self.hide()
            return
        key = ((self.t // 4) % 2, "right" if self.dir > 0 else "left")
        if key != self.key:                       # galop : on ne redessine qu'au changement
            self.key = key
            self.c.delete("all")
            draw_runs(self.c, SLEIGH_RUNS[key], self.scale, 0, 0)
        y = self.y0 + math.sin(self.t / 6) * 2 * self.scale     # il ondule un peu
        self.win.geometry(f"{self.w}x{self.h}+{int(self.x)}+{int(y)}")
        app = self.app
        cat_x = app.x + (SIDE + 15) * app.S
        if not self.dropped and abs(self.x + self.w / 2 - cat_x) <= abs(self.vx):
            self.dropped = True                   # au-dessus du chat : il lâche le cadeau
            app.start_gift(from_sleigh=True)


class ChristmasMixin:
    def christmas(self):
        return bool(self.data.get("christmas"))

    def set_christmas(self, on):
        self.data["christmas"] = bool(on)
        self.save()
        th.set_festive(on)
        self.bubble.festive = bool(on)
        if on:
            self.schedule_gift(soon=True)
            self.start_snow(seconds=30)               # une première averse pour fêter ça
            if self.state == "sleep":
                self.set_state("idle")
            self.say_text("Ho ho ho ! C'est Noël !", priority=True, secs=4)
        else:
            self.snow_until = 0
            self.particles = [p for p in self.particles if p["kind"] not in ("snow", "snow_big")]
            if self.sleigh:
                self.sleigh.hide()
            self.say_text("Déjà fini, Noël ?", secs=3)

    def set_christmas_look(self, look):
        self.data["christmas_look"] = look
        self.save()
        if look != "daily":
            self.say("dressed", chance=0.6)

    def christmas_look(self):
        """La tenue de Noël : celle choisie dans le menu, ou une différente chaque jour."""
        look = self.data.get("christmas_look", "daily")
        if look not in LOOKS:
            look = list(LOOKS)[datetime.date.today().toordinal() % len(LOOKS)]
        return look

    def christmas_outfit(self, outfit):
        """En mode Noël : la tenue de fête, sauf aux emplacements où une tenue a été choisie."""
        outfit = accessories.clean(outfit)
        if not self.christmas():
            return outfit
        dressed = dict(LOOKS[self.christmas_look()][1])
        dressed.update(outfit)
        return dressed

    # ---------------------------------------------------------- neige
    def start_snow(self, seconds=None):
        self.snow_until = time.time() + (seconds or random.uniform(*SNOW_SECONDS))
        self.snow_licked = False
        self.snow_next = self.snow_until + random.uniform(*SNOW_MINUTES) * 60
        if seconds is None and self.state in ("idle", "walk"):
            self.say_text(random.choice(["Il neige !", "Oh, des flocons !", "Regarde, la neige !"]))

    def snowing(self):
        return time.time() < self.snow_until

    def spawn_flake(self, anywhere=False, x=None):
        big = random.random() < 0.15
        vy = random.uniform(0.12, 0.2) * (0.8 if big else 1)
        y = random.uniform(-4, CH - 6) if anywhere else -5
        x = random.uniform(0, CW - 5) if x is None else x
        self.spawn("snow_big" if big else "snow", x, y,
                   vx=random.uniform(-0.05, 0.05), vy=vy, life=int((CH + 2 - y) / vy))

    def christmas_tick(self):
        """Appelé à chaque tour : averses de neige et traîneau du père Noël."""
        if self.sleigh:
            self.sleigh.update()
        if not self.christmas() or self.state == "hidden":
            return
        if not self.snowing() and time.time() >= self.snow_next:
            self.start_snow()
        if self.snowing() and self.t % SNOW_EVERY == 0:
            self.spawn_flake()
        if self.state == "lick_snow" and self.st_t % 6 == 0:     # des flocons pour sa langue
            self.spawn("snow", SIDE + 10.5 + random.uniform(-1, 1), TOP - 6, vy=0.25,
                       life=int(18 / 0.25))

    def christmas_decide(self):
        """Pendant les décisions : renvoie True s'il a lancé quelque chose de Noël."""
        if not self.christmas():
            return False
        if time.time() >= self.gift_next and self.stats["energie"] > 15:
            self.schedule_gift()
            self.start_sleigh()
            return True
        if self.snowing() and not self.snow_licked and random.random() < 0.5:
            self.snow_licked = True
            self.take_over()
            self.set_state("lick_snow", LICK_LEN)
            self.say_text(random.choice(["Miam, des flocons !", "Ahhh... (attrape un flocon)",
                                         "Les flocons, ça a goût de rien !"]))
            return True
        return False

    def schedule_gift(self, soon=False):
        lo, hi = (2, 5) if soon else GIFT_MINUTES
        self.gift_next = time.time() + random.uniform(lo, hi) * 60

    def st_lick_snow(self):
        if self.st_t >= self.st_len:
            self.change("bonheur", 3)
            self.set_state("idle")
            self.next_decision = random.randint(3 * FPS, 6 * FPS)

    # ---------------------------------------------------------- traîneau
    def start_sleigh(self):
        """Le père Noël traverse l'écran en traîneau et lâche un cadeau au-dessus du chat."""
        if self.sleigh is None:
            self.sleigh = Sleigh(self)
        if self.sleigh.active or self.state == "hidden":
            return
        self.sleigh.start(self.area())
        if self.state == "sleep":
            self.set_state("idle")
        self.say_text(random.choice(["Le père Noël !!", "Regarde là-haut ! Le traîneau !",
                                     "Ho ho ho ! C'est lui !"]), priority=True, secs=4)

    # ---------------------------------------------------------- phrases
    def christmas_phrase(self):
        """Une phrase de saison, ou le compte à rebours en décembre."""
        today = datetime.date.today()
        if today.month == 12 and today.day < 25 and random.random() < 0.35:
            left = 25 - today.day
            if left == 1:
                return "C'est ce soir ! Le père Noël arrive !"
            return f"Plus que {left} dodos avant Noël !"
        options = self.phrases("christmas")
        return random.choice(options) if options else None

    def christmas_greeting(self):
        """Le 24 au soir et le 25 : un grand « Joyeux Noël » à l'ouverture."""
        now = datetime.datetime.now()
        if not self.christmas() or now.month != 12:
            return False
        if now.day == 25 or (now.day == 24 and now.hour >= 18):
            self.say_text("Joyeux Noël !!!", priority=True, secs=6)
            for _ in range(10):
                self.spawn("heart", SIDE + random.uniform(-4, 22), TOP + random.uniform(-2, 8),
                           vx=random.uniform(-0.25, 0.25), vy=random.uniform(-0.45, -0.2), life=40)
            return True
        return False

    # ---------------------------------------------------------- cadeaux
    def start_gift(self, from_sleigh=False, surprise=None):
        """Un cadeau tombe à côté de lui, tremble, s'ouvre... surprise !
        surprise : le contenu imposé (depuis la page admin), sinon tiré au sort."""
        if self.state in ("gift", "hidden", "drag") or (self.busy() and self.state != "crazy"):
            return
        if self.y < self.ground() - 1:
            return
        if self.state == "sleep":
            self.set_state("idle")
        self.take_over()
        if not (from_sleigh or surprise):
            self.schedule_gift()
        odds = self.gift_odds()
        self.gift = surprise or random.choices(list(odds), weights=list(odds.values()))[0]
        self.gift_yarn = random.choice(list(sp.XMAS_YARNS))       # quelle pelote, si c'en est une
        self.set_state("gift", GIFT_END)
        self.say("gift", chance=0.8)

    def gift_odds(self):
        """Les chances réglées par l'utilisateur ; tout à 0 : celles par défaut."""
        odds = clean_odds(self.data.get("gift_odds"))
        return odds if sum(odds.values()) else {k: v for k, (_, v) in GIFTS.items()}

    def st_gift(self):
        t = self.st_t
        if t == GIFT_POP:
            for _ in range(8):                    # le couvercle saute dans une pluie d'étincelles
                self.spawn("sparkle", GIFT_X + random.uniform(-2, 7),
                           GIFT_FLOOR + random.uniform(-6, 0), vx=random.uniform(-0.3, 0.3),
                           vy=random.uniform(-0.45, -0.15), life=18)
            self.open_gift()
        if t >= self.st_len:
            surprise, self.gift = self.gift, None
            self.set_state("idle")
            self.next_decision = random.randint(3 * FPS, 6 * FPS)
            if surprise == "yarn":
                self.act_play(festive=self.gift_yarn)
            elif surprise == "mouse":                # la peluche saute hors de la boîte
                S = self.S
                self.act_play(toy="mouse", launch=(self.x + (GIFT_X + 4.5) * S, 5 * S,
                                                   1.2 * S, 1.4 * S))
            elif surprise == "flies":
                self.spawn_flies(manual=True, count=2)

    def open_gift(self):
        surprise = self.gift
        if surprise == "treat":
            self.change("satiete", 25)
            self.change("bonheur", 10)
            self.say_text("Des croquettes de Noël ! Miam !", priority=True)
        elif surprise == "yarn":
            self.change("bonheur", 5)
            label, rows = sp.XMAS_YARNS[self.gift_yarn]
            size = len(rows[0])
            text = (f"Une mini pelote {label} !" if size <= 9 else
                    f"Une pelote {label} ! À moi !" if size <= 12 else
                    f"Une pelote {label} GÉANTE !! À moi !")
            self.say_text(text, priority=True)
        elif surprise == "mouse":
            self.change("bonheur", 8)
            self.say_text(random.choice(["Une peluche souris !! Couic couic !",
                                         "Une souris rien que pour moi !"]), priority=True)
        elif surprise == "love":
            self.change("bonheur", 20)
            for _ in range(10):
                self.spawn("heart", GIFT_X + random.uniform(-2, 6), GIFT_FLOOR - 4,
                           vx=random.uniform(-0.35, 0.2), vy=random.uniform(-0.45, -0.2), life=38)
            self.say_text("Plein de câlins en paquet cadeau !", priority=True)
        elif surprise == "snow":
            self.change("bonheur", 8)
            self.start_snow(seconds=25)
            for _ in range(8):
                self.spawn_flake(anywhere=True)
            self.say_text("De la neige en cadeau ! J'adore !", priority=True)
        else:
            self.say_text("Des mouches ?! Drôle de cadeau...", priority=True)

    def gift_pose(self):
        """(x, y, ouvert ?) du cadeau selon l'avancement."""
        t = self.st_t
        if t < GIFT_LAND:                          # il tombe du ciel
            k = (t / GIFT_LAND) ** 2
            return GIFT_X, -12 + (GIFT_FLOOR + 12) * k, False
        if t < GIFT_POP:                           # il tremble
            return GIFT_X + (1 if (t // 2) % 2 else -1) * (t > GIFT_LAND + 6), GIFT_FLOOR, False
        return GIFT_X, GIFT_FLOOR, True

    def christmas_extras(self):
        """Ce qui se dessine par-dessus la scène : le cadeau (et son couvercle qui s'envole)."""
        if self.state != "gift":
            return []
        x, y, opened = self.gift_pose()
        if not opened:
            return [(("gift_lid",), lambda: sp.GIFT_LID, x, y - len(sp.GIFT_LID)),
                    (("gift_box",), lambda: sp.GIFT_BOX, x, y)]
        lift = min(14, (self.st_t - GIFT_POP) * 0.9)
        peek = []
        if self.gift == "mouse":                   # la peluche sort la tête de la boîte et gigote
            k = self.st_t - GIFT_POP
            rise = min(10, k * 1.5) + (1 if k > 10 and (k // 5) % 2 else 0)
            rows = sp.MOUSE_TOY
            peek = [(("mouse", 1, False), lambda rows=rows: rows, x + 4.5 - len(rows[0]) / 2,
                     y + 1 - rise)]                        # posée sur la boîte
        return peek + [(("gift_open",), lambda: sp.GIFT_OPEN, x, y),
                (("gift_lid",), lambda: sp.GIFT_LID, x + lift * 0.4, y - len(sp.GIFT_LID) - lift)]

    def gift_sprite(self):
        """Le chat devant son cadeau (bouche ouverte quand il s'ouvre), ou qui attrape des flocons."""
        if self.state == "lick_snow":                # tête levée, langue tirée
            return (("lick_snow",),
                    lambda: sp.points(sp.make_sit("happy", "open", "side"), [(11, 13, "P"), (12, 13, "P")]), 0)
        if self.state != "gift":
            return None
        mouth = "open" if GIFT_POP <= self.st_t < GIFT_POP + 14 else "normal"
        eyes = "open" if self.st_t < GIFT_LAND else "happy"
        return (("sit", eyes, mouth, "side", False),
                lambda: sp.make_sit(eyes, mouth, "side"), 0)
