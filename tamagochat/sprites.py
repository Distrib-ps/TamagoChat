"""Sprites pixel-art du chat (chaînes de caractères -> grilles de couleurs).

Chaque sprite est une liste de chaînes de même longueur. Un caractère = un pixel.
'.' = transparent. Les autres lettres renvoient à PALETTE.
"""

PALETTE = {
    "K": "#3b2a22",  # contour
    "O": "#f2a65a",  # pelage orange
    "D": "#d9823b",  # rayures
    "L": "#c46f2c",  # patte arrière (plus sombre)
    "W": "#fff1df",  # crème
    "P": "#f4a3b4",  # rose (oreilles, nez)
    "E": "#2b2b3a",  # yeux
    "S": "#ffffff",  # reflet
    "R": "#e8455a",  # coeur
    "r": "#ff99a8",  # reflet coeur
    "B": "#5aa9e6",  # eau
    "b": "#a8dcff",  # reflet eau
    "M": "#5b6fd6",  # bol
    "m": "#8797ee",  # bol clair
    "C": "#9b5a2b",  # croquettes
    "c": "#c98a4f",  # croquettes claires
    "Y": "#d65b9e",  # pelote
    "y": "#f08cc0",  # pelote clair
    "Z": "#7b8cff",  # Zzz
    "G": "#ffd84a",  # étoile / poisson
    "V": "#2f8a46",  # vert sapin / houx
    "v": "#6cc070",  # vert clair
    "k": "#26262e",  # corps de mouche
    "F": "#cfe6f5",  # ailes de mouche
    "f": "#e8455a",  # yeux de mouche
    "A": "#a8a2b8",  # peluche souris
    "a": "#d4cfe0",  # peluche souris clair
    "U": "#8e9cc6",  # vaisseau souris
    "u": "#c3cce8",  # vaisseau souris : reflet
    "N": "#66739e",  # vaisseau souris : ombre
    "Q": "#f39a7f",  # vaisseau souris : nez et oreille
    "q": "#ffc4b0",  # vaisseau souris : reflet du nez
}


def mirror_half(half_rows):
    """Construit une ligne symétrique à partir de la moitié gauche."""
    return [row + row[::-1] for row in half_rows]


def flip(rows):
    return [row[::-1] for row in rows]


def overlay(base, patch, ox, oy):
    """Retourne une copie de base avec patch collé en (ox, oy) ('.' ignorés)."""
    out = [list(r) for r in base]
    for y, row in enumerate(patch):
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            yy, xx = oy + y, ox + x
            if 0 <= yy < len(out) and 0 <= xx < len(out[0]):
                out[yy][xx] = ch
    return ["".join(r) for r in out]


def points(base, pts):
    out = [list(r) for r in base]
    for x, y, ch in pts:
        out[y][x] = ch
    return ["".join(r) for r in out]


def pad(rows, width, height, ox=0, oy=0):
    canvas = ["." * width for _ in range(height)]
    return overlay(canvas, rows, ox, oy)


# ---------------------------------------------------------------- chat assis
SIT_HALF = [
    "............",
    "...K........",
    "..KOK.......",
    "..KPOK......",
    ".KPPOOK.....",
    ".KPPOOOKKKKK",
    ".KOOOOOOODOO",
    "KOOOOOOOOODO",
    "KOOOOOOOOOOO",
    "KOOOOOOOOOOO",
    "KOOOOOOOOOOO",
    "KOOOOOOOOOWW",
    ".KOOOOOOWWWW",
    "..KKOOOWWWWW",
    "...KOOOOWWWW",
    "..KOOOOOWWWW",
    "..KODOOOOWWW",
    ".KOOODOOOWWW",
    ".KOOOOOOOOWW",
    ".KODOOOOOOOW",
    ".KOODOOOOOOO",
    ".KOOOOOKWWWK",
    ".KOOOOKWWWWK",
    "..KKKKKKKKKK",
]
SIT_BODY = mirror_half(SIT_HALF)  # 24 x 24

# yeux / bouche (coordonnées dans le sprite assis)
FACE_NOSE = [(11, 10, "P"), (12, 10, "P")]
FACE_MOUTH = [(10, 11, "K"), (11, 12, "K"), (12, 12, "K"), (13, 11, "K")]
FACE_MOUTH_OPEN = [(10, 11, "K"), (13, 11, "K"), (11, 11, "K"), (12, 11, "K"),
                   (11, 12, "P"), (12, 12, "P"), (10, 12, "K"), (13, 12, "K"),
                   (11, 13, "K"), (12, 13, "K")]


def _eye_pts(kind):
    pts = []
    for ex, mirror in ((5, False), (17, True)):
        if kind == "open":
            sx = ex if mirror else ex + 1
            pts += [(ex, 7, "E"), (ex + 1, 7, "E"), (ex, 8, "E"), (ex + 1, 8, "E"),
                    (ex, 9, "E"), (ex + 1, 9, "E"), (sx, 7, "S")]
        elif kind == "closed":
            pts += [(ex - 1, 9, "K"), (ex, 9, "K"), (ex + 1, 9, "K"), (ex + 2, 9, "K")]
        elif kind == "happy":
            pts += [(ex - 1, 9, "K"), (ex, 8, "K"), (ex + 1, 8, "K"), (ex + 2, 9, "K")]
        elif kind == "cross":  # yeux qui louchent (mode FOU)
            px = ex + 1 if not mirror else ex
            pts += [(ex, 7, "S"), (ex + 1, 7, "S"), (ex, 8, "S"), (ex + 1, 8, "S"),
                    (ex, 9, "S"), (ex + 1, 9, "S"), (px, 8, "E"), (px, 9, "E")]
        elif kind == "sad":
            pts += [(ex, 8, "E"), (ex + 1, 8, "E"), (ex, 9, "E"), (ex + 1, 9, "E")]
            if mirror:
                pts += [(ex - 1, 7, "K"), (ex, 6, "K")]
            else:
                pts += [(ex + 2, 7, "K"), (ex + 1, 6, "K")]
    return pts


BLUSH = [(2, 11, "P"), (3, 11, "P"), (20, 11, "P"), (21, 11, "P")]

TAIL_UP = [
    "....KK..",
    "...KOOK.",
    "...KODK.",
    "....KOK.",
    "....KOK.",
    "...KOOK.",
    "..KODK..",
    ".KOOK...",
    "KODK....",
    "KOOK....",
    "KOK.....",
    "KK......",
]
TAIL_SIDE = [
    "........",
    "........",
    "......KK",
    ".....KOK",
    ".....KDK",
    "....KOOK",
    "....KOK.",
    "...KOOK.",
    "..KODK..",
    ".KOOK...",
    "KOOK....",
    "KKK.....",
]


def make_sit(eyes="open", mouth="normal", tail="up", blush=False):
    tail_rows = TAIL_UP if tail == "up" else TAIL_SIDE
    canvas = pad([], 31, 24)
    canvas = overlay(canvas, tail_rows, 21, 12)
    canvas = overlay(canvas, SIT_BODY, 0, 0)
    pts = _eye_pts(eyes) + FACE_NOSE
    pts += FACE_MOUTH_OPEN if mouth == "open" else FACE_MOUTH
    if blush:
        pts += BLUSH
    return points(canvas, pts)


# ---------------------------------------------------------------- chat couché
LOAF_BODY_HALF = [
    "KOOOOOOOOOOO",
    "KODOOOOOOOOO",
    "KOODOOOOOOOO",
    "KOOOOOOOOOOO",
    "KOOOOKWWWKKK",
    ".KKKKKKKKKKK",
]


def make_sleep(eyes="closed"):
    head = SIT_BODY[1:13]
    body = mirror_half(LOAF_BODY_HALF)
    rows = head + body  # 18 lignes
    tail = [
        "KKKKKKKK..",
        "OOOOOOOOKK",
        "OODOOOOOOK",
        "KKKKKKKKKK",
    ]
    canvas = pad([], 31, 24)
    canvas = overlay(canvas, rows, 0, 6)
    canvas = overlay(canvas, tail, 20, 19)
    pts = [(x, y + 5, c) for x, y, c in _eye_pts(eyes) + FACE_NOSE + FACE_MOUTH]
    return points(canvas, pts)


# ---------------------------------------------------------------- chat qui marche (profil, vers la droite)
WALK_BODY = [
    "...................K....K.....",
    "..................KPK..KPK....",
    "..................KOOKKOOOK...",
    ".................KOOOOOOOOOK..",
    "..KK.............KOODOOOOOOK..",
    ".KOOK............KOOOOOOEEOOK.",
    ".KOK.............KOOOOOOESOOK.",
    ".KOK.............KOOOOOOOOOOPK",
    "..KOK............KWWOOOOOWWWK.",
    "..KOK.......KKKKKKWWWOOOWWWK..",
    "...KOKKKKKKKOOOOODDKWWWWWKK...",
    "....KOOOOOODOOOODOOOKKKKK.....",
    "....KOOOODOOOODOOOOOOOOK......",
    "....KOOOOOOOOOOOOOOOWWWK......",
    "....KOOOOOOOOOOOOOOWWWWK......",
    "....KKKKKKKKKKKKKKKKKKKK......",
]
LEG_NEAR = ["KOK", "KOK", "KOK", "KWK", "KKK"]
LEG_FAR = ["KLK", "KLK", "KLK", "KWK", "KKK"]


def make_walk(frame, facing="right", crazy=False):
    canvas = pad([], 31, 24)
    canvas = overlay(canvas, WALK_BODY, 0, 4)
    if crazy:  # grand oeil blanc, petite pupille, bouche ouverte
        canvas = points(canvas, [(23, 9, "S"), (24, 9, "S"), (25, 9, "S"),
                                 (23, 10, "S"), (24, 10, "S"), (25, 10, "E"),
                                 (27, 12, "K"), (28, 12, "P"), (27, 13, "K")])
    if frame == 0:
        legs = [(8, LEG_FAR), (20, LEG_FAR), (5, LEG_NEAR), (17, LEG_NEAR)]
    else:
        legs = [(4, LEG_FAR), (16, LEG_FAR), (9, LEG_NEAR), (21, LEG_NEAR)]
    for x, leg in legs:
        canvas = overlay(canvas, leg, x, 19)
    return canvas if facing == "right" else flip(canvas)


# ---------------------------------------------------------------- réactions
# bouche grande ouverte (bâillement), sous le nez
FACE_YAWN = [(10, 11, "K"), (11, 11, "K"), (12, 11, "K"), (13, 11, "K"),
             (9, 12, "K"), (10, 12, "P"), (11, 12, "P"), (12, 12, "P"), (13, 12, "P"), (14, 12, "K"),
             (9, 13, "K"), (10, 13, "P"), (11, 13, "R"), (12, 13, "R"), (13, 13, "P"), (14, 13, "K"),
             (10, 14, "K"), (11, 14, "K"), (12, 14, "K"), (13, 14, "K")]
# patte avant levée jusqu'à la bouche (toilette)
GROOM_PAW = [
    "..KKKK..",
    ".KWWWWK.",
    ".KWWWWK.",
    ".KOOOOK.",
    "..KOOOK.",
    "..KOOOK.",
    "..KODK..",
    "..KOOK..",
]


def _sit_face(rows, eyes, mouth_pts, dy=0):
    return points(rows, [(x, y + dy, c) for x, y, c in _eye_pts(eyes) + FACE_NOSE + mouth_pts])


def make_yawn():
    """Assis, yeux fermés, bouche grande ouverte."""
    canvas = pad([], 31, 24)
    canvas = overlay(canvas, TAIL_UP, 21, 12)
    canvas = overlay(canvas, SIT_BODY, 0, 0)
    return _sit_face(canvas, "closed", FACE_YAWN)


def make_groom(frame):
    """Fait sa toilette : patte levée et petite langue rose ; frame 0/1 = patte haute/basse."""
    canvas = make_sit("closed", "normal", "side")
    if frame == 0:
        canvas = overlay(canvas, GROOM_PAW, 5, 10)
        return points(canvas, [(13, 12, "P"), (13, 13, "P")])
    canvas = overlay(canvas, GROOM_PAW, 5, 13)
    return points(canvas, [(11, 12, "P"), (12, 12, "P"), (12, 13, "P")])


def _wide_eyes(look):
    """Grands yeux blancs (3 x 3) et pupilles de 1 x 2 pixels.
    look : "center" (regarde devant), "in" (louche), "down" (louche sur le bout du nez)."""
    pts = []
    for left, right in ((4, 6), (17, 19)):           # colonnes de chaque oeil
        pts += [(x, y, "S") for x in range(left, right + 1) for y in (7, 8, 9)]
        inner = right if left == 4 else left           # côté du nez
        if look == "center":
            px, rows = left + 1, (7, 8)
        elif look == "in":
            px, rows = inner, (7, 8)
        else:
            px, rows = inner, (8, 9)
        pts += [(px, y, "E") for y in rows]
    return pts


def make_cross_eyed(look, mouth="normal"):
    """Assis, grands yeux qui suivent quelque chose jusqu'à son nez (et louchent dessus)."""
    canvas = pad([], 31, 24)
    canvas = overlay(canvas, TAIL_UP, 21, 12)
    canvas = overlay(canvas, SIT_BODY, 0, 0)
    pts = _wide_eyes(look) + FACE_NOSE
    pts += FACE_MOUTH_OPEN if mouth == "open" else FACE_MOUTH
    return points(canvas, pts)


# coccinelle (vue de dessus) qui vient se poser sur son nez
LADYBUG = [
    "..k.k..",
    "...k...",
    "..kkk..",
    ".RrkRR.",
    "RkRkRkR",
    "RRRkRRR",
    ".RkRkR.",
    "..RRR..",
]
LADYBUG_FLY = [                     # ailes ouvertes
    "..k.k..",
    "FF.k.FF",
    "FFkkkFF",
    ".RrkRR.",
    "RkR.RkR",
    "RRR.RRR",
    ".RkRkR.",
    "..R.R..",
]


def make_stretch(extra, yawn=False):
    """S'étire vers le haut : buste allongé de `extra` lignes (sprite plus haut que 24)."""
    torso = SIT_BODY[15:17]       # lignes du buste sans encoche : on peut les répéter
    body = SIT_BODY[:14] + [torso[i % len(torso)] for i in range(extra)] + SIT_BODY[14:]
    canvas = pad([], 31, 24 + extra)
    canvas = overlay(canvas, TAIL_UP, 21, 12 + extra)
    canvas = overlay(canvas, body, 0, 0)
    return _sit_face(canvas, "closed", FACE_YAWN if yawn else FACE_MOUTH)


# ---------------------------------------------------------------- Noël
FLAKE = [                              # petit flocon
    ".S.",
    "SFS",
    ".S.",
]
FLAKE_BIG = [                          # flocon étoilé
    "S.S.S",
    ".SFS.",
    "SFSFS",
    ".SFS.",
    "S.S.S",
]
GIFT_LID = [                           # couvercle du cadeau, avec son noeud doré
    "..GG.GG..",
    "...GGG...",
    "KKKKGKKKK",
    "KRrRGRRRK",
    "KKKKGKKKK",
]
GIFT_BOX = [
    "KRRRGRRRK",
    "KRrRGRRRK",
    "KGGGGGGGK",
    "KRRRGRRRK",
    "KRRRGRRRK",
    "KKKKKKKKK",
]
GIFT_OPEN = [                          # boîte ouverte, vue un peu de dessus
    "KKKKKKKKK",
    "KkkkkkkkK",
    "KRRRGRRRK",
    "KGGGGGGGK",
    "KRRRGRRRK",
    "KKKKKKKKK",
]
SLEIGH = [                             # le père Noël dans son traîneau (vers la droite)
    "....RRR.............",
    "...RRRRRS...........",
    "...WWWWW............",
    "...KPEPK............",
    "...WWWWW............",
    "KKKKWWWKKKKKKKKKKK..",
    "KRRRRRRRRRRRRRRRRK..",
    "KRRGRRRRRRRRRRRRRK..",
    ".KRRRRRRRRRRRRRRK...",
    "..KKKKKKKKKKKKKK....",
    "..G..........G...G..",
    ".GGGGGGGGGGGGGGGG...",
]
REINDEER_BODY = [                      # renne au galop (vers la droite), sans les pattes
    "............C.C..",
    ".............C.C.",
    ".............CC..",
    "............KCCK.",
    "............KCECK",
    "............KCCCR",
    "...KKKKKKKKKKCCK.",
    "..KCCCCCCCCCCCK..",
    "..KCcCCCCCCcCCK..",
    "...KCCCCCCCCCK...",
]
REINDEER_LEGS = (["...KK.KK..KK.KK..", "...K...K..K...K.."],
                 ["..KK...KK.KK...KK", "..K.....K.K.....K"])


def make_sleigh(frame, facing="right"):
    """Traîneau + renne relié par une corde avec un grelot ; frame 0/1 = galop."""
    canvas = pad([], 41, 12)
    canvas = overlay(canvas, SLEIGH, 0, 0)
    canvas = overlay(canvas, REINDEER_BODY + REINDEER_LEGS[frame % 2], 24, 0)
    canvas = points(canvas, [(x, 7, "K") for x in range(18, 27)] + [(22, 8, "G")])
    return canvas if facing == "right" else flip(canvas)


HOLLY = [                              # branche de houx (coin de la bulle)
    "VV.....VV",
    "VvV...VvV",
    ".VvV.VvV.",
    "..VVRVV..",
    "...RRR...",
    "....R....",
]


# ---------------------------------------------------------------- accessoires
HEART = [
    ".KK.KK.",
    "KRrKRRK",
    "KRRRRRK",
    ".KRRRK.",
    "..KRK..",
    "...K...",
]

ZZZ = [
    "ZZZZ",
    "..Z.",
    ".Z..",
    "ZZZZ",
]

BOWL_FOOD = [
    "..cCcCcCcC..",
    ".CcCcCcCcCc.",
    "KMMMMMMMMMMK",
    "KMmmmmmmmmMK",
    ".KMMMMMMMMK.",
    "..KKKKKKKK..",
]
BOWL_FOOD_EMPTY = [
    "............",
    "............",
    "KMMMMMMMMMMK",
    "KMmmmmmmmmMK",
    ".KMMMMMMMMK.",
    "..KKKKKKKK..",
]
BOWL_WATER = [
    "............",
    ".BbBBBbBBBB.",
    "KMMMMMMMMMMK",
    "KMmmmmmmmmMK",
    ".KMMMMMMMMK.",
    "..KKKKKKKK..",
]

YARN = [
    "..KKKK..",
    ".KYyYYK.",
    "KYYyYyYK",
    "KyYYyYYK",
    "KYyYYyYK",
    ".KYYyYK.",
    "..KKKKYY",
]


def make_xmas_yarn(size=12, colors=("R", "W"), glint="G"):
    """Pelote de Noël (cadeau du père Noël) : rayée en diagonale de deux couleurs, avec un
    reflet et un brin qui dépasse."""
    c = (size - 1) / 2
    inside = [[(x - c) ** 2 + (y - c) ** 2 <= (c + 0.4) ** 2 for x in range(size)]
              for y in range(size)]
    rows = []
    for y in range(size):
        row = ""
        for x in range(size):
            if not inside[y][x]:
                row += "."
            elif any(not (0 <= x + dx < size and 0 <= y + dy < size and inside[y + dy][x + dx])
                     for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                row += "K"                                    # contour
            else:
                row += colors[((x - y) // 2) % 2]             # rayures en diagonale
        rows.append(row)
    g = max(2, size // 4)
    rows = points(rows, [(g, g, glint), (g + 1, g, glint), (g, g + 1, glint)])   # reflet
    return rows + ["." * (size - 4) + "K" + colors[0] * 2 + "K"]            # le brin qui dépasse


# pelotes du père Noël : nom -> (libellé, dessin) ; petites, moyennes et grandes
XMAS_YARNS = {
    "gold": ("dorée", make_xmas_yarn(8, ("G", "c"), "S")),
    "violet": ("violette", make_xmas_yarn(9, ("M", "m"), "S")),
    "fir": ("sapin", make_xmas_yarn(10, ("V", "v"), "G")),
    "candy": ("sucre d'orge", make_xmas_yarn(12, ("R", "W"), "G")),
    "frost": ("flocon", make_xmas_yarn(14, ("b", "S"), "B")),
    "elf": ("lutin", make_xmas_yarn(16, ("R", "V"), "G")),
    "candyfloss": ("barbe à papa", make_xmas_yarn(16, ("Y", "y"), "S")),
}
YARN_XMAS = XMAS_YARNS["candy"][1]

# peluche souris (cadeau du père Noël), tournée vers la droite
MOUSE_TOY = [
    "............KKK....",
    "...........KPPPK...",
    "...........KPPAK...",
    "........KKKKKKAKK..",
    "......KKaAAAAAAEAK.",
    ".KK..KaaAAAAAAAAAPK",
    "K..KKAaAAAAAAAAAAK.",
    "K...KAAAAAAAAaaaK..",
    ".K.KAAAAAAaaaaaKK..",
    "..KKKKKKKKKKKKKK...",
]


# ---------------------------------------------------------------- vaisseau souris
def make_mouse_ship():
    """Vaisseau souris vu de côté, tournée vers la droite : siège ouvert à l'arrière, tête de
    souris à l'avant (gros nez, oreille ronde, moustaches) et une patte devant."""
    W, H = 44, 20
    g = [["."] * W for _ in range(H)]
    ok = lambda x, y: 0 <= x < W and 0 <= y < H
    def ell(cx, cy, rx, ry):
        return {(x, y) for y in range(H) for x in range(W)
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1}
    def rect(x0, y0, x1, y1):
        return {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)}
    def paint(cells, fill, edge="K"):
        """Remplit la forme et trace son contour (pixels de la forme touchant l'extérieur)."""
        for x, y in cells:
            border = any((x + dx, y + dy) not in cells for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if ok(x, y):
                g[y][x] = edge if border else fill
    body = (rect(3, 10, 30, 18) | rect(2, 11, 2, 17) | ell(4.5, 10, 4, 7.5) | ell(31, 11, 9.5, 7.8))
    paint(body, "U")
    paint(ell(25, 4.6, 3.9, 3.9), "Q")                         # oreille ronde
    paint(ell(40.4, 12, 3.1, 3.1), "Q")                        # gros nez
    paint(ell(33.5, 17.6, 3.4, 2.1), "U")                      # patte avant
    for x in range(W):                                         # ombre en bas, reflet sur le bord
        for y in range(H):
            if g[y][x] == "U" and y >= 16:
                g[y][x] = "N"
    for x in range(4, 31):
        if g[11][x] == "U":
            g[11][x] = "u"
    for x, y in ((31, 5), (32, 5), (33, 5), (30, 6), (4, 4), (3, 5), (24, 2), (23, 3), (39, 10), (40, 10), (39, 11), (32, 17)):
        if g[y][x] in "UQN":
            g[y][x] = {"U": "u", "Q": "q", "N": "u"}[g[y][x]]
    g[5][26] = "K"                                             # point dans l'oreille
    for x, y in ((34, 6), (35, 5), (36, 6)):                   # sourcil
        g[y][x] = "K"
    for x, y in ((35, 8), (35, 9), (36, 9), (36, 8)):          # oeil
        g[y][x] = "E"
    g[8][36] = "S"
    for x, y in ((32, 13), (33, 14), (34, 14), (35, 13)):   # sourire
        g[y][x] = "K"
    for x, y in ((37, 9), (38, 8), (37, 15), (38, 16)):         # moustaches (autour du nez)
        g[y][x] = "K"
    return ["".join(r) for r in g]


MOUSE_SHIP = make_mouse_ship()                 # tournée vers la droite
MOUSE_SHIP_LEFT = flip(MOUSE_SHIP)


def toy_sprite(toy, t=0):
    """(clé, dessin) du jouet de la partie (dict de actions.act_play) : pelote, pelote de Noël
    ou peluche souris, tournée dans le sens où elle file et qui fait des culbutes en l'air."""
    if toy.get("toy") == "mouse":
        face = toy.get("face", 1)
        upside = bool(toy.get("spin") and toy["h"] > 0 and (t // 3) % 2)
        rows = MOUSE_TOY if face > 0 else flip(MOUSE_TOY)
        return ("mouse", face, upside), (rows[::-1] if upside else rows)
    xmas = toy.get("xmas")
    return ("yarn", xmas), (XMAS_YARNS[xmas][1] if xmas else YARN)

def add_outline(rows, ch, around="kf"):
    """Entoure (1 px) les pixels de `around` avec `ch`, en agrandissant le sprite."""
    w, h = len(rows[0]) + 2, len(rows) + 2
    grid = [list("." * w) for _ in range(h)]
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c in around:
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if grid[y + 1 + dy][x + 1 + dx] == ".":
                            grid[y + 1 + dy][x + 1 + dx] = ch
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c != ".":
                grid[y + 1][x + 1] = c
    return ["".join(r) for r in grid]


PALETTE["w"] = "#f4f6f8"  # contour clair (visible sur fond sombre)
FLY = [add_outline(f, "w") for f in (
    [   # ailes en haut
        "FF...FF",
        ".FF.FF.",
        "..kkf..",
        ".kkkkk.",
        "..k.k..",
    ],
    [   # ailes en bas
        ".......",
        "..kkf..",
        "FFkkkFF",
        "FF.k.FF",
        ".......",
    ],
)]

DUST = [
    ".WW.",
    "WWWW",
    ".WW.",
]

SPARKLE = [
    "..G..",
    ".GGG.",
    "GGGGG",
    ".GGG.",
    "..G..",
]


def make_mini_ship():
    """Vaisseau souris miniature (télécommandé), tourné vers la droite, avec une petite souris
    grise assise dedans. Couleurs en aplats, contour seulement autour de l'ensemble."""
    W, H = 28, 15
    g = [["."] * W for _ in range(H)]
    def ell(cx, cy, rx, ry):
        return {(x, y) for y in range(H) for x in range(W)
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1}
    def rect(x0, y0, x1, y1):
        return {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)}
    def fill(cells, ch):
        for x, y in cells:
            if 0 <= x < W and 0 <= y < H:
                g[y][x] = ch
    # la souris pilote, assise à l'arrière
    fill(ell(8, 5.2, 3.2, 2.8), "A")
    fill(ell(6.2, 2.2, 1.6, 1.6), "P")
    g[5][10] = "E"; g[6][12] = "P"; g[4][7] = "a"; g[4][8] = "a"
    # carrosserie, avec un rebord sombre au-dessus
    body = rect(1, 8, 17, 13) | ell(2.4, 8.5, 2.4, 4.5) | ell(19.5, 9, 6.5, 4.8)
    fill(body, "U")
    for x, y in body:
        if (x, y - 1) not in body and 0 <= y < H:
            g[y][x] = "K"
    fill(ell(16.5, 5, 2.3, 2.3), "Q")               # oreille ronde
    g[4][16] = "q"
    fill(ell(25.8, 10, 1.7, 1.7), "Q")              # gros nez
    g[9][25] = "q"
    for x, y in body:
        if g[y][x] == "U" and y >= 12:
            g[y][x] = "N"
        elif g[y][x] == "U" and y == 9 and x < 15:
            g[y][x] = "u"
    g[7][22] = "E"; g[8][22] = "E"
    for x, y in ((20, 10), (21, 11), (22, 11), (23, 10)):
        g[y][x] = "K"
    return add_outline(["".join(r) for r in g], "K", around="".join(set("".join("".join(r) for r in g)) - {"."}))


MINI_SHIP = make_mini_ship()                 # tourné vers la droite
MINI_SHIP_LEFT = flip(MINI_SHIP)
REMOTE = [                                   # télécommande (antenne, bouton rouge qui clignote)
    ".....R",
    "....K.",
    "...K..",
    "KKKKKK",
    "KkRkkK",
    "KkkkGK",
    "KKKKKK",
]
REMOTE_BLINK = points(REMOTE, [(2, 4, "r"), (5, 0, "r")])


def sprite_size(rows):
    return len(rows[0]), len(rows)
