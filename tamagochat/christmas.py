"""Mode Noël (Options > Mode Noël) : neige, bonnet et écharpe, cadeaux, phrases de saison,
compte à rebours, menu et bulle aux couleurs de fête."""
import datetime
import random
import time

from . import accessories
from . import sprites as sp
from . import theme as th
from .config import CAT_W, CH, CW, FPS, SIDE, TOP

SNOW_EVERY = 9                        # un flocon tous les 9 tours (environ 2 par seconde)
GIFT_X = SIDE + CAT_W + 1             # le cadeau se pose à droite du chat (en pixels du canvas)
GIFT_FLOOR = CH - len(sp.GIFT_BOX)    # haut de la boîte posée par terre
GIFT_LAND, GIFT_POP, GIFT_END = int(0.7 * FPS), int(2.0 * FPS), int(4.2 * FPS)
GIFT_MINUTES = (20, 40)               # un cadeau de temps en temps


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
            for _ in range(12):                       # petite tempête de bienvenue
                self.spawn_flake(anywhere=True)
            if self.state == "sleep":
                self.set_state("idle")
            self.say_text("Ho ho ho ! C'est Noël !", priority=True, secs=4)
        else:
            self.particles = [p for p in self.particles if p["kind"] not in ("snow", "snow_big")]
            self.say_text("Déjà fini, Noël ?", secs=3)

    def christmas_outfit(self, outfit):
        """En mode Noël : bonnet et écharpe, sauf si une autre tenue a été choisie à cet endroit."""
        outfit = accessories.clean(outfit)
        if self.christmas():
            outfit.setdefault("hat", "santa")
            outfit.setdefault("neck", "scarf")
        return outfit

    # ---------------------------------------------------------- neige
    def spawn_flake(self, anywhere=False):
        big = random.random() < 0.3
        vy = random.uniform(0.12, 0.22) * (0.8 if big else 1)
        y = random.uniform(-4, CH - 6) if anywhere else -5
        self.spawn("snow_big" if big else "snow", random.uniform(0, CW - 5), y,
                   vx=random.uniform(-0.06, 0.06), vy=vy, life=int((CH + 2 - y) / vy))

    def christmas_tick(self):
        """Appelé à chaque tour : neige, et cadeau surprise de temps en temps."""
        if not self.christmas() or self.state == "hidden":
            return
        if self.t % SNOW_EVERY == 0:
            self.spawn_flake()

    def christmas_decide(self):
        """Pendant les décisions : renvoie True s'il a lancé quelque chose de Noël."""
        if not self.christmas():
            return False
        if time.time() >= self.gift_next and self.stats["energie"] > 15:
            self.start_gift()
            return True
        return False

    def schedule_gift(self, soon=False):
        lo, hi = (2, 5) if soon else GIFT_MINUTES
        self.gift_next = time.time() + random.uniform(lo, hi) * 60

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
    def start_gift(self):
        """Un cadeau tombe à côté de lui, tremble, s'ouvre... surprise !"""
        if self.state in ("gift", "hidden", "drag") or (self.busy() and self.state != "crazy"):
            return
        if self.y < self.ground() - 1:
            return
        if self.state == "sleep":
            self.set_state("idle")
        self.take_over()
        self.schedule_gift()
        self.gift = random.choice(("treat", "yarn", "love", "snow", "flies"))
        self.set_state("gift", GIFT_END)
        self.say("gift", chance=0.8)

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
                self.act_play()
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
            self.say_text("Une pelote toute neuve !", priority=True)
        elif surprise == "love":
            self.change("bonheur", 20)
            for _ in range(10):
                self.spawn("heart", GIFT_X + random.uniform(-2, 6), GIFT_FLOOR - 4,
                           vx=random.uniform(-0.35, 0.2), vy=random.uniform(-0.45, -0.2), life=38)
            self.say_text("Plein de câlins en paquet cadeau !", priority=True)
        elif surprise == "snow":
            self.change("bonheur", 8)
            for _ in range(16):
                self.spawn_flake(anywhere=True)
            self.say_text("Encore de la neige ! J'adore !", priority=True)
        else:
            self.say_text("Des mouches ?! Drôle de cadeau...", priority=True)

    def gift_pose(self):
        """(x, y, ouvert ?, tremblement) du cadeau selon l'avancement."""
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
        return [(("gift_open",), lambda: sp.GIFT_OPEN, x, y),
                (("gift_lid",), lambda: sp.GIFT_LID, x + lift * 0.4, y - len(sp.GIFT_LID) - lift)]

    def gift_sprite(self):
        """Le chat regarde le cadeau, tout content (bouche ouverte quand il s'ouvre)."""
        if self.state != "gift":
            return None
        mouth = "open" if GIFT_POP <= self.st_t < GIFT_POP + 14 else "normal"
        eyes = "open" if self.st_t < GIFT_LAND else "happy"
        return (("sit", eyes, mouth, "side", False),
                lambda: sp.make_sit(eyes, mouth, "side"), 0)
