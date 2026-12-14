"""Tests rapides, sans écran : python -m unittest discover -s tests"""
import json
import os
import re
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tamagochat import __version__, ed25519, sprites  # noqa: E402
from tamagochat.phrases import PHRASE_CATEGORIES, PHRASES  # noqa: E402
from tamagochat.render import pixel_runs  # noqa: E402


class TestVersion(unittest.TestCase):
    def test_format(self):
        # semantic-release remplace cette ligne : elle doit garder ce format
        self.assertRegex(__version__, r"^\d+\.\d+\.\d+$")
        src = open(os.path.join(os.path.dirname(ed25519.__file__), "__init__.py")).read()
        self.assertTrue(re.search(r'^__version__ = "[^"]*"', src, re.M))


class TestSignature(unittest.TestCase):
    def test_sign_verify(self):
        secret = bytes(range(32))
        pub = ed25519.public_key(secret)
        msg = b"minou-update|1.2.3|abc"
        sig = ed25519.sign(secret, msg)
        self.assertTrue(ed25519.verify(pub, msg, sig))
        # une signature Windows n'est pas valable pour Mac (et inversement)
        self.assertFalse(ed25519.verify(pub, b"minou-update-mac|1.2.3|abc", sig))


class TestSprites(unittest.TestCase):
    def test_runs_cover_opaque_pixels(self):
        rows = sprites.make_sit("open", "normal", "up")
        covered = set()
        for x0, y, x1, color in pixel_runs(rows):
            for x in range(x0, x1):
                self.assertEqual(sprites.PALETTE[rows[y][x]], color)
                covered.add((x, y))
        opaque = {(x, y) for y, row in enumerate(rows) for x, ch in enumerate(row)
                  if ch in sprites.PALETTE}
        self.assertEqual(covered, opaque)


class TestReactions(unittest.TestCase):
    def test_sprites(self):
        for rows in (sprites.make_yawn(), sprites.make_groom(0), sprites.make_groom(1),
                     *(sprites.make_cross_eyed(look, mouth) for look in ("center", "in", "down")
                       for mouth in ("normal", "open"))):
            self.assertEqual((len(rows[0]), len(rows)), (31, 24))
        for extra in range(0, 7):
            rows = sprites.make_stretch(extra, yawn=extra == 6)
            self.assertEqual(len(rows), 24 + extra)          # plus haut, même largeur
            self.assertEqual({len(r) for r in rows}, {31})
        self.assertEqual(sprites.make_stretch(0), sprites.make_sit("closed", "normal", "up"))
        for bug in (sprites.LADYBUG, sprites.LADYBUG_FLY):                 # coccinelle : 7 x 8
            self.assertEqual((len(bug), {len(r) for r in bug}), (8, {7}))
            self.assertTrue(set("".join(bug)) <= set(sprites.PALETTE) | {"."})

    def test_reactions_known_everywhere(self):
        from tamagochat.reactions import REACTION_LABELS, REACTIONS
        self.assertEqual(set(REACTION_LABELS), set(REACTIONS))
        for kind in REACTIONS + ("dizzy",):                  # chaque réaction a ses phrases
            self.assertTrue(PHRASES[kind])
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(root, "server", "tamagochat_server", "settings.py"), encoding="utf-8") as f:
            server = f.read()
        with open(os.path.join(root, "web", "src", "constants.js"), encoding="utf-8") as f:
            admin = f.read()
        for kind in REACTIONS + ("plush", "ship", "rc"):           # action à distance acceptée et affichée
            self.assertIn(f'"{kind}"', server)
            self.assertIn(f'["{kind}"', admin)
        self.assertIn("play_plush:", admin)                  # état « joue avec sa peluche »
        self.assertIn("ride:", admin)                        # état « fait un tour en vaisseau souris »
        self.assertIn("rc:", admin)                          # état « pilote son vaisseau télécommandé »


class TestMenuIcons(unittest.TestCase):
    def test_icons_are_square_and_use_the_palette(self):
        from tamagochat.icons import ICONS, SIZE
        for name, rows in ICONS.items():
            self.assertEqual((len(rows), {len(r) for r in rows}), (SIZE, {SIZE}), name)
            self.assertTrue(set("".join(rows)) <= set(sprites.PALETTE) | {"."}, name)

    def test_web_uses_the_same_icons(self):
        from tamagochat.icons import ICONS
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(root, "web", "src", "lib", "icons.js"), encoding="utf-8") as f:
            web = f.read()
        for name, rows in ICONS.items():
            self.assertIn(f"  {name}: [\n" + "".join(f'    "{r}",\n' for r in rows), web, name)
        for key, color in sprites.PALETTE.items():
            self.assertIn(f'  {key}: "{color}",', web)


class TestWardrobe(unittest.TestCase):
    def test_every_outfit_fits_every_pose(self):
        from tamagochat import accessories as acc
        for name, views in acc.ART.items():
            for view, (rows, x, y) in views.items():
                self.assertEqual(len({len(r) for r in rows}), 1, (name, view))
                self.assertTrue(set("".join(rows)) <= set(sprites.PALETTE) | {"."}, name)
        poses = [("front", sprites.make_sit()), ("loaf", sprites.make_sleep()),
                 (("side", "right"), sprites.make_walk(0, "right")),
                 (("side", "left"), sprites.make_walk(1, "left"))]
        everything = {slot: list(items)[-1] for slot, (_, items) in acc.SLOTS.items()}
        for pose, rows in poses:
            dressed = acc.dress(rows, pose, everything)
            self.assertEqual({len(r) for r in dressed}, {31})
            self.assertEqual(len(dressed), 24 + acc.headroom(pose, everything))
        self.assertEqual(acc.dress(sprites.make_sit(), "front", {}), sprites.make_sit())
        self.assertEqual(acc.clean({"hat": "party", "hat2": "x", "neck": "inconnu", "body": 3}),
                         {"hat": "party"})

    def test_web_and_server_know_the_wardrobe(self):
        from tamagochat.accessories import SLOTS
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(root, "web", "src", "constants.js"), encoding="utf-8") as f:
            web = f.read()
        with open(os.path.join(root, "server", "tamagochat_server", "settings.py"), encoding="utf-8") as f:
            server = f.read()
        for slot, (label, items) in SLOTS.items():
            self.assertIn(f'["{slot}", "{label}", [', web)
            self.assertIn(f'"{slot}"', server)
            for item, text in items.items():
                self.assertIn(f'["{item}", "{text}"]', web)


class TestNeedSpeeds(unittest.TestCase):
    def test_speeds(self):
        from types import SimpleNamespace
        from tamagochat.behavior import BehaviorMixin
        from tamagochat.config import DECAY_PER_S, NEED_SPEEDS, need_hours
        self.assertEqual(need_hours(1), 6)                     # ventre vide en 6 h à « Normale »
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(root, "web", "src", "constants.js"), encoding="utf-8") as f:
            web = f.read()
        with open(os.path.join(root, "server", "tamagochat_server", "settings.py"), encoding="utf-8") as f:
            server = f.read()
        self.assertIn(f"NEED_SPEEDS = ({', '.join(str(m) for _, m in NEED_SPEEDS)})", server)
        for label, mult in NEED_SPEEDS:
            self.assertIn(f'[{mult}, "{label} ({need_hours(mult):g} h)"]', web)
        # une heure éveillé : la satiété baisse selon la vitesse ; la sieste recharge pareil
        for mult in (0.5, 2, "n'importe quoi"):
            cat = SimpleNamespace(data={"needs_speed": mult}, state="idle",
                                  stats={"satiete": 100.0, "hydratation": 100.0, "bonheur": 100.0, "energie": 50.0})
            cat.change = lambda k, d, c=cat: BehaviorMixin.change(c, k, d)
            cat.needs_speed = lambda c=cat: BehaviorMixin.needs_speed(c)
            BehaviorMixin.decay(cat, 3600)
            m = mult if mult in (0.5, 2) else 1
            self.assertAlmostEqual(100 - cat.stats["satiete"], DECAY_PER_S["satiete"] * 3600 * m)
            cat.state = "sleep"
            before = cat.stats["energie"]
            BehaviorMixin.decay(cat, 60)
            self.assertGreater(cat.stats["energie"], before + 15)


class TestGiftOdds(unittest.TestCase):
    def test_gift_odds(self):
        from types import SimpleNamespace
        from tamagochat.christmas import GIFTS, ChristmasMixin, clean_odds
        defaults = {k: v for k, (_, v) in GIFTS.items()}
        self.assertEqual(sum(defaults.values()), 100)
        self.assertTrue(all(v % 5 == 0 for v in defaults.values()))   # pas des réglettes
        self.assertEqual(clean_odds(None), defaults)
        # valeurs bornées, inconnues ignorées, manquantes ou invalides remises par défaut
        got = clean_odds({"mouse": 250, "yarn": -3, "snow": "beaucoup", "flies": True, "x": 9})
        self.assertEqual((got["mouse"], got["yarn"], got["snow"], got["flies"], "x" in got),
                         (100, 0, 10, 10, False))
        cat = SimpleNamespace(data={"gift_odds": {k: 0 for k in GIFTS} | {"mouse": 40}})
        self.assertEqual(ChristmasMixin.gift_odds(cat), {k: 40 if k == "mouse" else 0 for k in GIFTS})
        cat.data["gift_odds"] = {k: 0 for k in GIFTS}           # tout à 0 : chances par défaut
        self.assertEqual(ChristmasMixin.gift_odds(cat), defaults)

    def test_web_and_server_know_the_gifts(self):
        from tamagochat.christmas import GIFTS
        from tamagochat.config import REMOTE_SETTINGS
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(root, "web", "src", "constants.js"), encoding="utf-8") as f:
            web = f.read()
        with open(os.path.join(root, "server", "tamagochat_server", "settings.py"), encoding="utf-8") as f:
            server = f.read()
        server_keys = server.split("GIFT_KEYS = (")[1].split(")")[0]
        self.assertEqual(server_keys, ", ".join(f'"{k}"' for k in GIFTS))
        for key, (label, default) in GIFTS.items():
            self.assertIn(f'["{key}", "{label}", {default}]', web)
        self.assertTrue({"christmas", "gift_odds"} <= set(REMOTE_SETTINGS))


@unittest.skipUnless(sys.platform == "darwin", "macOS seulement")
class TestMacHttps(unittest.TestCase):
    def test_root_certificates_loaded(self):
        # le Python de l'app compilée n'a aucun certificat : sans ceux du système, pas de serveur
        from tamagochat.desktop import macos
        self.assertGreater(macos.ssl_context().cert_store_stats()["x509_ca"], 50)


class TestChristmas(unittest.TestCase):
    def test_sprites_and_theme(self):
        for rows in (sprites.FLAKE, sprites.FLAKE_BIG, sprites.GIFT_LID, sprites.GIFT_BOX,
                     sprites.GIFT_OPEN, sprites.HOLLY, sprites.make_sleigh(0), sprites.make_sleigh(1, "left"),
                     sprites.MOUSE_TOY, sprites.MOUSE_SHIP, sprites.MOUSE_SHIP_LEFT, sprites.MINI_SHIP,
                     sprites.REMOTE, sprites.REMOTE_BLINK,
                     *(rows for _, rows in sprites.XMAS_YARNS.values())):
            self.assertEqual(len({len(r) for r in rows}), 1)
            self.assertTrue(set("".join(rows)) <= set(sprites.PALETTE) | {"."})
        self.assertEqual(len(sprites.GIFT_LID[0]), len(sprites.GIFT_BOX[0]))
        # la peluche souris regarde là où elle file et fait des culbutes en l'air
        toy = {"toy": "mouse", "face": -1, "spin": 2, "h": 5}
        (_, face, upside), rows = sprites.toy_sprite(toy, t=3)
        self.assertEqual((face, upside), (-1, True))
        self.assertEqual(rows, sprites.flip(sprites.MOUSE_TOY)[::-1])
        self.assertEqual(sprites.toy_sprite({"xmas": None})[1], sprites.YARN)
        from tamagochat import theme
        theme.set_festive(True)
        self.assertTrue(theme.festive)
        self.assertEqual(theme.PAPER, theme.FESTIVE["PAPER"])
        theme.set_festive(False)
        self.assertEqual(theme.PAPER, theme.DEFAULT["PAPER"])

    def test_christmas_outfit_keeps_chosen_items(self):
        from tamagochat.christmas import ChristmasMixin

        class Cat(ChristmasMixin):
            def __init__(self, on):
                self.data = {"christmas": on}
        from tamagochat import accessories
        from tamagochat.christmas import LOOKS
        for _, look in LOOKS.values():                       # tenues de Noël : accessoires connus
            self.assertEqual(accessories.clean(look), look)
        santa = Cat(True)
        santa.data["christmas_look"] = "santa"
        self.assertEqual(santa.christmas_outfit({}), {"hat": "santa", "body": "santa_suit"})
        self.assertEqual(santa.christmas_outfit({"hat": "crown", "neck": "bowtie"}),
                         {"hat": "crown", "body": "santa_suit", "neck": "bowtie"})
        daily = Cat(True)                                     # une tenue chaque jour
        self.assertIn(daily.christmas_outfit({}), [look for _, look in LOOKS.values()])
        self.assertEqual(Cat(False).christmas_outfit({"glasses": "sun"}), {"glasses": "sun"})


class TestPhrases(unittest.TestCase):
    def test_every_category_has_phrases(self):
        self.assertEqual({k for k, _ in PHRASE_CATEGORIES}, set(PHRASES))


class TestSave(unittest.TestCase):
    def test_load_old_save(self):
        import tamagochat.storage as storage
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "save.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump({"name": "Félix", "silent": True, "stats": {"satiete": 12},
                           "phrases": {"idle": ["Coucou"], "inconnue": ["x"]}}, f)
            old = storage.SAVE_FILE
            storage.SAVE_FILE = path
            try:
                data = storage.load_save()
            finally:
                storage.SAVE_FILE = old
        self.assertEqual(data["name"], "Félix")
        self.assertEqual(data["chatter_s"], 0)          # ancien « mode silencieux »
        self.assertEqual(data["stats"]["satiete"], 12.0)
        self.assertEqual(data["stats"]["energie"], 80)
        self.assertEqual(data["phrases"], {"idle": ["Coucou"]})


if __name__ == "__main__":
    unittest.main()
