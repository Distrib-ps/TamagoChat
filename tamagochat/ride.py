"""Tour en vaisseau souris : un petit vaisseau en forme de souris arrive tout seul, il saute
dedans, il l'emmène à toute allure à travers l'écran en tournoyant sur lui-même, puis le chat
redescend la tête qui tourne.

Le chat reste dans sa fenêtre : c'est la fenêtre qui roule, le vaisseau est dessiné devant lui.
"""
import random

from . import sprites as sp
from .config import CH, CW, FPS, SIDE

CAR_W = len(sp.MOUSE_SHIP[0])
CAR_Y = CH - len(sp.MOUSE_SHIP)          # haut du vaisseau posé par terre (pixels du canvas)
SEAT_LIFT = 6                           # assis dans le vaisseau, il est un peu plus haut
# où poser le vaisseau pour qu'il soit dans le siège : il est en SIDE, le siège est à l'arrière
REST_X = {1: SIDE - 4, -1: SIDE - (CAR_W - 4 - 31)}
ARRIVE, BOARD = int(1.2 * FPS), int(0.6 * FPS)
EXIT, DIZZY = int(1.2 * FPS), int(1.6 * FPS)
TOP_SPEED = 4.0                         # en pixels du chat par tour (il marche à 1,5)


class RideMixin:
    def start_ride(self):
        if self.state in ("ride", "hidden", "drag", "fall") or (self.busy() and self.state != "crazy"):
            return
        if self.y < self.ground() - 1:       # en plein saut : on attend qu'il soit posé
            return
        if self.state == "sleep":
            self.set_state("idle")
        self.take_over()
        side = random.choice((-1, 1))         # côté d'où il arrive
        drive = random.randint(10 * FPS, 16 * FPS)
        self.ride = {"from": side, "facing": -side, "vx": 0.0, "target": None, "spin": 0,
                     "bump": 0, "drive": drive}
        self.set_state("ride", ARRIVE + BOARD + drive + EXIT + DIZZY)
        self.say_text(random.choice(["Bip bip ! Un vaisseau souris !", "Oh ! Un vaisseau souris !!",
                                     "Taxi ? Taxi !"]))

    def ride_marks(self):
        """Débuts du tour, de la descente et du vertige (en tours depuis le début)."""
        drive_at = ARRIVE + BOARD
        exit_at = drive_at + self.ride["drive"]
        return drive_at, exit_at, exit_at + EXIT

    def st_ride(self):
        r = self.ride
        if not r:
            self.set_state("idle")
            return
        t = self.st_t
        drive_at, exit_at, dizzy_at = self.ride_marks()
        if t == drive_at:
            self.say_text(random.choice(["Vroum vroum !", "C'est parti !", "Embarquement immédiat !"]))
        if drive_at <= t < exit_at:
            self.ride_drive(r)
        elif t == exit_at:
            r["vx"], r["spin"], r["bump"] = 0.0, 0, 0
            self.say_text(random.choice(["Terminus !", "Fin du voyage !", "On descend !"]))
        elif t == dizzy_at:
            self.say_text(random.choice(["La tête qui tourne...", "Tout tourne autour de moi...",
                                         "Encore un tour ? ... Non, plus tard.", "Wouah... quel manège !"]))
        if t >= self.st_len:
            self.change("bonheur", 25)
            self.change("energie", -6)
            self.ride = None
            self.set_state("idle")
            self.next_decision = random.randint(3 * FPS, 6 * FPS)

    def ride_drive(self, r):
        """Il file vers un point de l'écran, puis tournoie sur lui-même ou repart ailleurs."""
        S = self.S
        lo, hi = self.x_bounds(self.area())
        if r["spin"]:                            # elle tourne sur place en ralentissant
            r["spin"] -= 1
            if r["spin"] % 3 == 0:
                r["facing"] = -r["facing"]
            r["vx"] *= 0.85
            if not r["spin"]:
                r["target"] = None
        else:
            if r["target"] is None:
                r["target"] = random.uniform(lo, hi)
            dist = r["target"] - self.x
            if abs(dist) < 6 * S:
                if random.random() < 0.6:
                    r["spin"] = random.choice((12, 18, 24))
                    if random.random() < 0.4:
                        self.say_text(random.choice(["Ça tourne !!", "Wiiiii !", "Youhouuu !"]), secs=1.5)
                else:
                    r["target"] = None
            else:
                r["facing"] = 1 if dist > 0 else -1
                r["vx"] += r["facing"] * 0.35 * S
                r["vx"] = max(-TOP_SPEED * S, min(TOP_SPEED * S, r["vx"]))
        self.x += r["vx"]
        if not lo <= self.x <= hi:               # le bord de l'écran : demi-tour
            self.x = max(lo, min(hi, self.x))
            r["vx"], r["target"] = 0.0, None
        self.move_window()
        if r["bump"]:                            # petit cahot
            r["bump"] -= 1
        elif random.random() < 0.04:
            r["bump"] = 4
        if abs(r["vx"]) > S and self.t % 3 == 0:  # poussière derrière la roue arrière
            car_x = REST_X[r["facing"]]
            rear = car_x + (2 if r["facing"] > 0 else CAR_W - 6)
            self.spawn("dust", rear, CH - 4, vx=-r["facing"] * random.uniform(0.2, 0.5),
                       vy=random.uniform(-0.25, -0.05), life=10)
        if random.random() < 0.005:
            self.say_text(random.choice(["Plus vite !", "Bip bip !", "Pousse-toi, j'arrive !",
                                         "Wiiiii !"]), secs=1.5)

    def ride_pose(self):
        """(x du vaisseau, y du vaisseau, hauteur du chat) en pixels du canvas ; x None
        quand le vaisseau est parti."""
        r, t = self.ride, self.st_t
        rest = REST_X[r["facing"]]
        drive_at, exit_at, dizzy_at = self.ride_marks()
        if t < ARRIVE:                           # il arrive en ralentissant
            k = 1 - (1 - t / ARRIVE) ** 2
            start = CW if r["from"] > 0 else -CAR_W
            return start + (rest - start) * k, CAR_Y, 0
        if t < drive_at:                         # il saute dedans
            k = (t - ARRIVE) / BOARD
            return rest, CAR_Y, SEAT_LIFT * k + 40 * k * (1 - k)
        if t < exit_at:
            bump = 1 if r["bump"] > 2 else 0
            return rest, CAR_Y - bump, SEAT_LIFT + bump
        if t < dizzy_at:                         # le chat saute dehors, le vaisseau repart sans lui
            k = (t - exit_at) / EXIT
            j = min(1.0, k * 1.6)
            lift = SEAT_LIFT * (1 - j) + 40 * j * (1 - j)
            go = max(0.0, (k - 0.3) / 0.7)
            return rest + r["facing"] * go * go * (CW + CAR_W), CAR_Y, lift
        return None, None, 0

    # ---------------------------------------------------------- dessin
    def ride_sprite(self):
        """Le chat pendant le tour : surpris, ravi dans le vaisseau, puis la tête qui tourne."""
        if self.state != "ride" or not self.ride:
            return None
        car_x, _, lift = self.ride_pose()
        t = self.t
        drive_at, exit_at, dizzy_at = self.ride_marks()
        if car_x is None or self.st_t >= dizzy_at:
            return (("sit", "cross", "open", "side", False),
                    lambda: sp.make_sit("cross", "open", "side"), 0)
        if self.st_t < ARRIVE:
            return (("sit", "open", "open", "up", False),
                    lambda: sp.make_sit("open", "open", "up"), 0)
        mouth = "open" if (t // 4) % 2 else "normal"
        tail = "side" if (t // 5) % 2 else "up"
        return (("sit", "happy", mouth, tail, True),
                lambda: sp.make_sit("happy", mouth, tail, True), lift)

    def ride_extras(self):
        """Le vaisseau, devant lui."""
        if self.state != "ride" or not self.ride:
            return []
        car_x, car_y, _ = self.ride_pose()
        if car_x is None:
            return []
        facing = self.ride["facing"]
        rows = sp.MOUSE_SHIP if facing > 0 else sp.MOUSE_SHIP_LEFT
        return [(("mouse_ship", facing), lambda rows=rows: rows, car_x, car_y)]


# ---------------------------------------------------------------------- vaisseau télécommandé
RC_POP = int(0.6 * FPS)                 # le mini vaisseau apparaît à côté de lui
RC_BOUNCE = int(1.6 * FPS)              # après l'accident : il rebondit, tournoie, puis disparaît
RC_LIMIT = 30 * FPS                     # sécurité : fin du jeu quoi qu'il arrive
REMOTE_AT = (SIDE + 13, CH - len(sp.REMOTE) - 1)    # la télécommande, dans ses pattes


class MiniShip:
    """Le vaisseau souris miniature, dans sa propre fenêtre transparente posée par terre, pour
    pouvoir rouler loin du chat."""

    def __init__(self, app):
        import tkinter as tk
        from . import desktop               # ici seulement : les tests importent ce module hors Windows/Mac
        from .render import pixel_runs
        self.app = app
        w = self.win = tk.Toplevel(app.root)
        w.overrideredirect(True)
        desktop.make_transparent(w)
        w.attributes("-topmost", True)
        w.protocol("WM_DELETE_WINDOW", app.quit)
        self.c = tk.Canvas(w, bg=desktop.BG, highlightthickness=0, bd=0)
        self.c.pack()
        self.runs = {(1, False): pixel_runs(sp.MINI_SHIP), (-1, False): pixel_runs(sp.MINI_SHIP_LEFT),
                     (1, True): pixel_runs(sp.MINI_SHIP[::-1]), (-1, True): pixel_runs(sp.MINI_SHIP_LEFT[::-1])}
        self.active = False
        self.key = None
        self.w = self.h = 1
        self.hide()
        desktop.make_tool_window(w)

    def show(self):
        S = self.app.S
        self.w, self.h = len(sp.MINI_SHIP[0]) * S, len(sp.MINI_SHIP) * S
        self.c.config(width=self.w, height=self.h)
        self.active = True
        self.key = None

    def hide(self):
        self.active = False
        self.win.geometry("1x1+-32000+-32000")

    def place(self, cx, bottom, facing, upside=False):
        """cx : milieu du vaisseau, bottom : son bas (pixels de l'écran)."""
        from .render import draw_runs
        key = (facing, upside)
        if key != self.key:
            self.key = key
            self.c.delete("all")
            draw_runs(self.c, self.runs[key], self.app.S, 0, 0)
        self.win.geometry(f"{self.w}x{self.h}+{int(cx - self.w / 2)}+{int(bottom - self.h)}")


class RemoteControlMixin:
    def cat_center(self):
        return self.x + (SIDE + 15) * self.S

    def start_rc(self):
        """Il sort sa télécommande : un mini vaisseau souris (avec une souris dedans) file sur
        l'écran, tournoie, saute... et finit par lui rentrer dedans."""
        if self.state in ("rc", "ride", "hidden", "drag", "fall") or (self.busy() and self.state != "crazy"):
            return
        if self.y < self.ground() - 1:
            return
        if self.state == "sleep":
            self.set_state("idle")
        self.take_over()
        if self.mini_ship is None:
            self.mini_ship = MiniShip(self)
        side = random.choice((-1, 1))
        self.rc = {"x": self.cat_center() + side * 32 * self.S, "h": 0.0, "vh": 0.0, "vx": 0.0,
                   "facing": side, "target": None, "spin": 0, "crash": None,
                   "drive": random.randint(10 * FPS, 14 * FPS)}
        self.mini_ship.show()
        self.set_state("rc", RC_LIMIT)
        for _ in range(6):
            self.spawn("sparkle", SIDE + 15 + side * 26 + random.uniform(-4, 4), CH - random.uniform(4, 10),
                       vx=random.uniform(-0.3, 0.3), vy=random.uniform(-0.4, -0.1), life=14)
        self.say_text(random.choice(["Mon vaisseau télécommandé !", "Pilote, en piste !",
                                     "Accroche-toi, petite souris !"]))

    def stop_rc(self):
        """Range le mini vaisseau (fin du jeu, ou jeu interrompu)."""
        self.rc = None
        if self.mini_ship is not None and self.mini_ship.active:
            self.mini_ship.hide()

    def st_rc(self):
        r = self.rc
        if not r:
            self.end_rc()
            return
        S, t = self.S, self.st_t
        cx = self.cat_center()
        if r["crash"] is not None:
            r["crash"] += 1
            r["x"] += r["vx"]
            r["vx"] *= 0.9
            if r["crash"] % 3 == 0 and r["crash"] < RC_BOUNCE * 0.6:
                r["facing"] = -r["facing"]
            if r["crash"] < 6:                     # le choc le secoue
                dx = S if r["crash"] % 2 else -S
                self.root.geometry(f"+{int(self.x + dx)}+{int(self.y)}")
            elif r["crash"] == 6:
                self.move_window()
            if r["crash"] == int(0.8 * FPS):
                self.say_text(random.choice(["Oups... permis retiré !", "Hihi, encore !",
                                             "Pardon, petite souris !"]))
            if r["crash"] >= RC_BOUNCE:
                self.end_rc()
                return
        elif t >= RC_POP:
            returning = t >= RC_POP + r["drive"]
            self.rc_drive(r, cx, returning)
            if returning and abs(r["x"] - cx) < 13 * S:
                self.rc_crash(r)
        # petits sauts
        r["vh"] -= 0.35 * S
        r["h"] = max(0.0, r["h"] + r["vh"])
        if r["h"] == 0:
            r["vh"] = 0.0
        upside = bool(r["crash"] is not None and r["h"] > 2 * S and (t // 3) % 2)
        self.mini_ship.place(r["x"], self.y + CH * S - r["h"], r["facing"], upside)
        if t >= self.st_len:
            self.end_rc()

    def rc_drive(self, r, cx, returning):
        S = self.S
        area = self.area()
        half = self.mini_ship.w / 2
        lo, hi = area[0] + half, area[2] - half
        if r["spin"] and not returning:            # toupie sur place
            r["spin"] -= 1
            if r["spin"] % 3 == 0:
                r["facing"] = -r["facing"]
            r["vx"] *= 0.85
            if not r["spin"]:
                r["target"] = None
        else:
            if returning:
                r["target"] = cx
            elif r["target"] is None:
                r["target"] = max(lo, min(hi, cx + random.choice((-1, 1)) * random.uniform(35, 110) * S))
            dist = r["target"] - r["x"]
            if not returning and abs(dist) < 5 * S:
                if random.random() < 0.55:
                    r["spin"] = random.choice((12, 18, 24))
                    if random.random() < 0.35:
                        self.say_text(random.choice(["Toupie !", "Wiiiii !", "Ça tourne !!"]), secs=1.4)
                else:
                    r["target"] = None
            else:
                r["facing"] = 1 if dist > 0 else -1
                top = (6 if returning else 5) * S
                r["vx"] = max(-top, min(top, r["vx"] + r["facing"] * 0.5 * S))
        r["x"] += r["vx"]
        if not lo <= r["x"] <= hi:
            r["x"] = max(lo, min(hi, r["x"]))
            r["vx"], r["target"] = 0.0, None
        if r["h"] == 0 and random.random() < 0.03:     # hop !
            r["vh"] = 2.2 * S
        if random.random() < 0.006:
            self.say_text(random.choice(["À gauche !", "À droite !", "Attention au virage !",
                                         "Plus vite, petite souris !", "Je suis le meilleur pilote !",
                                         "Bip bip !"]), secs=1.5)

    def rc_crash(self, r):
        """Le mini vaisseau lui rentre dedans : il rebondit en arrière, en l'air, en tournoyant."""
        S = self.S
        r["crash"] = 0
        r["facing"] = 1 if r["x"] < self.cat_center() else -1
        r["vx"] = -r["facing"] * 5 * S
        r["vh"] = 3 * S
        for _ in range(8):
            self.spawn("sparkle", SIDE + random.uniform(4, 24), CH - random.uniform(4, 14),
                       vx=random.uniform(-0.45, 0.45), vy=random.uniform(-0.5, -0.15), life=16)
        self.say_text(random.choice(["Aïe ! Accident !", "BOUM !", "Ouille, mes pattes !"]),
                      priority=True, secs=2)
        self.change("bonheur", 20)
        self.change("energie", -4)

    def end_rc(self):
        self.stop_rc()
        self.set_state("idle")
        self.next_decision = random.randint(3 * FPS, 6 * FPS)

    # ---------------------------------------------------------- dessin
    def rc_sprite(self):
        """Le chat concentré sur sa télécommande ; les yeux fermés au choc, puis il rit."""
        if self.state != "rc" or not self.rc:
            return None
        t, crash = self.t, self.rc["crash"]
        if crash is not None and crash < 14:
            return (("sit", "closed", "open", "side", False),
                    lambda: sp.make_sit("closed", "open", "side"), 0)
        if crash is not None:
            mouth = "open" if (t // 3) % 2 else "normal"
            return (("sit", "happy", mouth, "side", True),
                    lambda: sp.make_sit("happy", mouth, "side", True), 0)
        eyes = "closed" if self.blink else "open"
        mouth = "open" if (t // 6) % 4 == 0 else "normal"
        tail = "side" if (t // 5) % 2 else "up"
        return (("sit", eyes, mouth, tail, False),
                lambda: sp.make_sit(eyes, mouth, tail), 0)

    def rc_extras(self):
        """La télécommande dans ses pattes (le bouton clignote pendant qu'il pilote)."""
        if self.state != "rc" or not self.rc:
            return []
        blink = bool(self.rc["crash"] is None and (self.t // 4) % 2)
        rows = sp.REMOTE_BLINK if blink else sp.REMOTE
        return [(("remote", blink), lambda rows=rows: rows, REMOTE_AT[0], REMOTE_AT[1])]
