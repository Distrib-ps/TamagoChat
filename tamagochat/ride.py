"""Tour en voiture souris : une petite voiture en forme de souris arrive toute seule, il saute
dedans, elle l'emmène à toute allure à travers l'écran en tournoyant sur elle-même, puis il
redescend la tête qui tourne.

Le chat reste dans sa fenêtre : c'est la fenêtre qui roule, la voiture est dessinée devant lui.
"""
import random

from . import sprites as sp
from .config import CH, CW, FPS, SIDE

CAR_W = len(sp.MOUSE_CAR[0])
CAR_Y = CH - len(sp.MOUSE_CAR)          # haut de la voiture posée par terre (pixels du canvas)
SEAT_LIFT = 6                           # assis dans la voiture, il est un peu plus haut
# où poser la voiture pour qu'il soit dans le siège : il est en SIDE, le siège est à l'arrière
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
        side = random.choice((-1, 1))         # côté d'où elle arrive
        drive = random.randint(10 * FPS, 16 * FPS)
        self.ride = {"from": side, "facing": -side, "vx": 0.0, "target": None, "spin": 0,
                     "bump": 0, "drive": drive}
        self.set_state("ride", ARRIVE + BOARD + drive + EXIT + DIZZY)
        self.say_text(random.choice(["Bip bip ! Une voiture souris !", "Oh ! Une voiture souris !!",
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
            self.say_text(random.choice(["Vroum vroum !", "C'est parti !", "En voiture !"]))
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
        """Elle file vers un point de l'écran, puis tournoie sur elle-même ou repart ailleurs."""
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
        """(x de la voiture, y de la voiture, hauteur du chat) en pixels du canvas ; x None
        quand la voiture est partie."""
        r, t = self.ride, self.st_t
        rest = REST_X[r["facing"]]
        drive_at, exit_at, dizzy_at = self.ride_marks()
        if t < ARRIVE:                           # elle arrive en ralentissant
            k = 1 - (1 - t / ARRIVE) ** 2
            start = CW if r["from"] > 0 else -CAR_W
            return start + (rest - start) * k, CAR_Y, 0
        if t < drive_at:                         # il saute dedans
            k = (t - ARRIVE) / BOARD
            return rest, CAR_Y, SEAT_LIFT * k + 40 * k * (1 - k)
        if t < exit_at:
            bump = 1 if r["bump"] > 2 else 0
            return rest, CAR_Y - bump, SEAT_LIFT + bump
        if t < dizzy_at:                         # il saute dehors, elle repart sans lui
            k = (t - exit_at) / EXIT
            j = min(1.0, k * 1.6)
            lift = SEAT_LIFT * (1 - j) + 40 * j * (1 - j)
            go = max(0.0, (k - 0.3) / 0.7)
            return rest + r["facing"] * go * go * (CW + CAR_W), CAR_Y, lift
        return None, None, 0

    # ---------------------------------------------------------- dessin
    def ride_sprite(self):
        """Le chat pendant le tour : surpris, ravi dans la voiture, puis la tête qui tourne."""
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
        """La voiture, devant lui."""
        if self.state != "ride" or not self.ride:
            return []
        car_x, car_y, _ = self.ride_pose()
        if car_x is None:
            return []
        facing = self.ride["facing"]
        rows = sp.MOUSE_CAR if facing > 0 else sp.MOUSE_CAR_LEFT
        return [(("mouse_car", facing), lambda rows=rows: rows, car_x, car_y)]
