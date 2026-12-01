"""Garde-robe du chat : chapeaux, lunettes, accessoires du cou et pulls, en pixel art.

Chaque accessoire est dessiné pour le chat vu de face (assis, et couché en décalant de 5 lignes)
et de profil (en marche, tourné vers la droite ; retourné quand il va à gauche). Les pulls
recolorent le pelage du corps : ils épousent donc la silhouette quelle que soit la pose.
"""
from .sprites import flip, overlay, pad

# emplacement -> (libellé, {accessoire: libellé})
SLOTS = {
    "hat": ("Tête", {"party": "Chapeau de fête", "santa": "Bonnet de Noël", "crown": "Couronne",
                     "tophat": "Haut-de-forme", "headphones": "Casque audio", "ribbon": "Nœud",
                     "elf": "Bonnet de lutin", "antlers": "Bois de renne"}),
    "glasses": ("Visage", {"round": "Lunettes rondes", "sun": "Lunettes de soleil",
                         "heart": "Lunettes cœur", "monocle": "Monocle",
                           "rudolph": "Nez de Rudolph"}),
    "neck": ("Cou", {"bowtie": "Nœud papillon", "scarf": "Écharpe", "bell": "Collier à grelot",
                     "tie": "Cravate", "xmas_scarf": "Écharpe de Noël", "garland": "Guirlande lumineuse"}),
    "body": ("Corps", {"stripes": "Pull rayé", "blue": "Pull bleu", "pink": "Pull rose",
                       "xmas_sweater": "Pull de Noël", "santa_suit": "Costume de père Noël"}),
}
SLOT_ORDER = ("body", "neck", "glasses", "hat")      # ordre de dessin : le chapeau par-dessus tout


def clean(value):
    """Tenue venant de la sauvegarde ou du serveur : seulement des accessoires connus."""
    if not isinstance(value, dict):
        return {}
    return {slot: item for slot, item in value.items()
            if slot in SLOTS and isinstance(item, str) and item in SLOTS[slot][1]}


# ---------------------------------------------------------------- dessins
# Coordonnées dans le sprite assis (31 x 24) : sommet de la tête ligne 5 (centre entre les
# colonnes 11 et 12), yeux lignes 7-9 (colonnes 5-6 et 17-18), cou ligne 13.
# De profil (sprite en marche) : sommet de la tête ligne 6-7 (centre colonne 22),
# oeil lignes 9-10 colonnes 24-25, cou lignes 12-13.
PARTY = [
    "...GG...",
    "...KK...",
    "..KYyK..",
    "..KyYK..",
    ".KYyYyK.",
    ".KyYyYK.",
    "KYyYyYyK",
    "KKKKKKKK",
]
SANTA = [
    "....KKK.....",
    "...KRRRK....",
    "..KRRRRRKK..",
    "..KRRRRRRRKS",
    ".KRRRRRRRKSS",
    "KWWWWWWWWWK.",
    "KWWWWWWWWWK.",
    ".KKKKKKKKK..",
]
CROWN = [
    "K..KK..K",
    "GK.GG.KG",
    "GGKGGKGG",
    "GRGGGGBG",
    "GGGGGGGG",
    "KKKKKKKK",
]
TOPHAT = [
    "..KKKKKK..",
    "..KkkkkK..",
    "..KkkkkK..",
    "..KkkkkK..",
    "..KRRRRK..",
    "KKKKKKKKKK",
    "KkkkkkkkkK",
    "KKKKKKKKKK",
]

GLASSES_FRAME = [
    "KKKK........KKKK",
    "K..KKKKKKKKKK..K",
    "K..K........K..K",
    "K..K........K..K",
    "KKKK........KKKK",
]
SUNGLASSES = [
    "KKKK........KKKK",
    "KSkKKKKKKKKKKSkK",
    "KkkK........KkkK",
    "KkkK........KkkK",
    "KKKK........KKKK",
]
HEART_GLASSES = [                      # deux coeurs (6 x 5) reliés par un pont
    ".R..R." + "......" + ".R..R.",
    "RrRRrR" + "RRRRRR" + "RrRRrR",
    "RrrrrR" + "......" + "RrrrrR",
    ".RrrR." + "......" + ".RrrR.",
    "..RR.." + "......" + "..RR..",
]
GLASSES_SIDE = {
    "round": ["....KKKK", "KKKKK..K", "....K..K", "....KKKK"],
    "sun": ["....KKKK", "KKKKKSkK", "....KkkK", "....KKKK"],
    "heart": [".....R.R", "RRRRRrRr", ".....RrR", "......R."],
}

BOWTIE = [
    "KK....KK",
    "KRK..KRK",
    "KRRKKRRK",
    "KRK..KRK",
    "KK....KK",
]
BOWTIE_SIDE = ["KK..", "KRK.", "KRRK", "KRK.", "KK.."]
SCARF = [
    ".KKKKKKKKKKKKKKKKKK.",
    "KBBbbBBbbBBbbBBbbBBK",
    "KbBBbbBBbbBBbbBBbbBK",
    ".KKKKKKKKKKKKKKKKKK.",
    "..............KBbK..",
    "..............KbBK..",
    "..............KBbK..",
    "..............KKKK..",
]
SCARF_SIDE = [
    "KKKKKKKKKK",
    "KBBbbBBbbK",
    "KbBBbbBBbK",
    "KKKbBKKKKK",
    "..KBbK....",
    "..KbBK....",
    "..KKKK....",
]
BELL = [
    "KKKKKKKKKKKKKKKK",
    "KRRRRRRRRRRRRRRK",
    "KKKKKKKGGKKKKKKK",
    "......KGGK......",
    "......KGGK......",
    ".......KK.......",
]
BELL_SIDE = [
    "KKKKKKKK",
    "KRRRRRRK",
    "KKKGGKKK",
    "..KGGK..",
    "...KK...",
]

HEADPHONES = [                         # arceau par-dessus la tête, écouteurs sur les côtés
    "......KKKKKKKKKKKK......",
    "....KKkkkkkkkkkkkkKK....",
    "...KkKK..........KKkK...",
    "..KkK..............KkK..",
    "..KkK..............KkK..",
    ".KkK................KkK.",
    "KKKK................KKKK",
    "KMmK................KmMK",
    "KMmK................KmMK",
    "KMmK................KmMK",
    "KMmK................KmMK",
    "KKKK................KKKK",
]
HEADPHONES_SIDE = [
    "..KKKKK.",
    ".KkkkkkK",
    "KkK.....",
    "KkK.....",
    "KKKK....",
    "KMmK....",
    "KMmK....",
    "KMmK....",
    "KKKK....",
]
RIBBON = [                             # noeud rose sur l'oreille gauche
    "KK...KK",
    "KYK.KYK",
    "KYyKyYK",
    "KYK.KYK",
    "KK...KK",
]
MONOCLE = [
    "KGGK..",
    "G..G..",
    "G..G..",
    "G..G..",
    "KGGK..",
    "...K..",
    "....K.",
    "....K.",
    ".....K",
]
MONOCLE_SIDE = [".GG.", "G..G", "G..G", ".GG."]
TIE = [
    "KBBK",
    ".KK.",
    "KBbK",
    "KbBK",
    "KBbK",
    "KbBK",
    ".KK.",
]
TIE_SIDE = ["KBK", ".K.", "KbK", "KBK", ".K."]

# ---- Noël
ELF = [                                # bonnet de lutin vert, bord à damier, grelot au bout
    "....KKK.....",
    "...KVVvK....",
    "..KVVVVvKK..",
    "..KVVVVVVVKG",
    ".KVVVVVVVKGG",
    "KRWRWRWRWRK.",
    "KWRWRWRWRWK.",
    ".KKKKKKKKK..",
]
ANTLERS = [                            # bois de renne sur un serre-tête
    ".C..C..........C..C.",
    ".CC.C..........C.CC.",
    "..CcC..........CcC..",
    "...CC..........CC...",
    "...cC..........Cc...",
    "...CC..........CC...",
]
ANTLER_SIDE = [
    "C..C..",
    "CC.C..",
    ".CcC..",
    "..CC..",
    "..cC..",
    "..CC..",
]
RUDOLPH = [".RR.", "RrRR", ".RR."]   # gros nez rouge
RUDOLPH_SIDE = [".R.", "RrR", ".R."]
XMAS_SCARF = [r.replace("B", "R").replace("b", "V") for r in SCARF]
XMAS_SCARF_SIDE = [r.replace("B", "R").replace("b", "V") for r in SCARF_SIDE]
GARLAND = [                            # fil + ampoules (deux couleurs, qui alternent)
    "KKKKKKKKKKKKKKKKKK",
    ".R..G..B..v..R..G.",
    ".R..G..B..v..R..G.",
]
GARLAND_SIDE = ["KKKKKKK", ".R..G..", ".R..G.."]
BLINK = {"R": "G", "G": "B", "B": "v", "v": "R"}     # couleurs suivantes quand ça clignote

# accessoire -> {"front": (dessin, x, y), "side": (dessin, x, y)}
ART = {
    "party": {"front": (PARTY, 8, -2), "side": (PARTY, 18, -1)},
    "santa": {"front": (SANTA, 6, -2), "side": (SANTA, 16, -1)},
    "crown": {"front": (CROWN, 8, 0), "side": (CROWN, 18, 1)},
    "tophat": {"front": (TOPHAT, 7, -2), "side": (TOPHAT, 17, -1)},
    "headphones": {"front": (HEADPHONES, 0, -1), "side": (HEADPHONES_SIDE, 18, 3)},
    "ribbon": {"front": (RIBBON, 0, 0), "side": (RIBBON, 15, 2)},
    "monocle": {"front": (MONOCLE, 16, 6), "side": (MONOCLE_SIDE, 23, 8)},
    "tie": {"front": (TIE, 10, 14), "side": (TIE_SIDE, 21, 14)},
    "elf": {"front": (ELF, 6, -2), "side": (ELF, 16, -1)},
    "antlers": {"front": (ANTLERS, 2, -1), "side": (ANTLER_SIDE, 18, 0)},
    "rudolph": {"front": (RUDOLPH, 10, 9), "side": (RUDOLPH_SIDE, 28, 10)},
    "xmas_scarf": {"front": (XMAS_SCARF, 2, 12), "side": (XMAS_SCARF_SIDE, 17, 12)},
    "garland": {"front": (GARLAND, 3, 12), "side": (GARLAND_SIDE, 19, 13)},
    "round": {"front": (GLASSES_FRAME, 4, 6), "side": (GLASSES_SIDE["round"], 19, 8)},
    "sun": {"front": (SUNGLASSES, 4, 6), "side": (GLASSES_SIDE["sun"], 19, 8)},
    "heart": {"front": (HEART_GLASSES, 3, 6), "side": (GLASSES_SIDE["heart"], 19, 8)},
    "bowtie": {"front": (BOWTIE, 8, 13), "side": (BOWTIE_SIDE, 23, 13)},
    "scarf": {"front": (SCARF, 2, 12), "side": (SCARF_SIDE, 17, 12)},
    "bell": {"front": (BELL, 4, 12), "side": (BELL_SIDE, 18, 12)},
}

# pulls : couleur de chaque ligne, en alternance (motif rayé) ; le contour (K) reste.
# Une « couleur » de plusieurs lettres alterne le long de la ligne (motif) ; un dict donne
# un motif par vue (de face, couché, de profil) quand les lignes doivent tomber juste (ceinture).
SWEATERS = {
    "stripes": ("R", "W"), "blue": ("B", "B", "b"), "pink": ("Y", "y"),
    "xmas_sweater": {"front": ("V", "V", "RW", "V", "V", "WR", "V"), "loaf": ("V", "RW", "V", "V"),
                     "side": ("V", "RW", "V", "WR", "V")},
    "santa_suit": {"front": ("W", "R", "R", "k", "R", "R", "W"), "loaf": ("R", "k", "R", "W"),
                   "side": ("W", "R", "k", "R", "W")},
}
# boucle dorée de la ceinture du père Noël : (dessin, x, y) par vue
BUCKLE = {"front": (["KGGK"], 10, 17), "loaf": (["KGGK"], 10, 19), "side": (["GG"], 19, 16)}
FUR = set("ODLW")
# zone du corps recolorée : (lignes, colonnes) selon la pose
BODY_ZONE = {"front": (range(14, 21), range(0, 24)), "loaf": (range(18, 22), range(0, 24)),
             "side": (range(14, 19), range(4, 24))}


def _recolor(rows, zone, colors, shift=0, mirror=False):
    out = [list(r) for r in rows]
    lines, cols = zone
    width = len(rows[0])
    for i, y in enumerate(lines):
        y += shift
        if not 0 <= y < len(out):
            continue
        color = colors[i % len(colors)]
        for x in cols:
            x = width - 1 - x if mirror else x
            if out[y][x] in FUR:
                out[y][x] = color[x % len(color)]
    return ["".join(r) for r in out]


def _layers(pose, outfit, width, frame=0):
    """Dessins à poser (hors pull) : [(dessin, x, y)] dans les coordonnées du sprite.
    frame : la guirlande change de couleurs une image sur deux (elle clignote)."""
    side = isinstance(pose, tuple)
    facing = pose[1] if side else "right"
    dy = 5 if pose == "loaf" else 0                       # couché : la tête est 5 lignes plus bas
    layers = []
    for slot in SLOT_ORDER[1:]:
        if slot in outfit:
            art, x, y = ART[outfit[slot]]["side" if side else "front"]
            if outfit[slot] == "garland" and frame % 2:
                art = ["".join(BLINK.get(ch, ch) for ch in row) for row in art]
            if side and facing == "left":
                art, x = flip(art), width - x - len(art[0])
            layers.append((art, x, y + dy))
    return layers


def headroom(pose, outfit, width=31):
    """Lignes à ajouter au-dessus du sprite pour que le chapeau ne soit pas coupé."""
    return max([0] + [-y for _, _, y in _layers(pose, clean(outfit), width)])


def hat_top(pose, outfit):
    """Ligne du haut du chapeau dans le sprite (négative si au-dessus), ou None sans chapeau."""
    item = clean(outfit).get("hat")
    if not item:
        return None
    return ART[item]["side" if isinstance(pose, tuple) else "front"][2] + (5 if pose == "loaf" else 0)


def dress(rows, pose, outfit, stretch=0, frame=0):
    """Habille un sprite du chat. pose : "front", "loaf" (couché) ou ("side", facing).
    stretch : lignes ajoutées au buste (étirement). Renvoie le sprite, plus haut s'il y a un
    chapeau (de headroom(pose, outfit) lignes)."""
    outfit = clean(outfit)
    if not outfit:
        return rows
    side = isinstance(pose, tuple)
    width = len(rows[0])
    if "body" in outfit:
        zone = BODY_ZONE["side" if side else pose]
        if pose == "front" and stretch:        # le pull s'allonge avec le buste
            zone = (range(14, 21 + stretch), zone[1])
        view = "side" if side else pose
        colors = SWEATERS[outfit["body"]]
        if isinstance(colors, dict):
            colors = colors[view]
        rows = _recolor(rows, zone, colors, mirror=side and pose[1] == "left")
        if outfit["body"] == "santa_suit":       # boucle de ceinture
            art, x, y = BUCKLE[view]
            if side and pose[1] == "left":
                x = width - x - len(art[0])
            rows = overlay(rows, art, x, y + (stretch if view == "front" else 0))
    layers = _layers(pose, outfit, width, frame)
    top = headroom(pose, outfit, width)
    canvas = pad(rows, width, len(rows) + top, 0, top)
    for art, x, y in layers:
        canvas = overlay(canvas, art, x, y + top)
    return canvas
