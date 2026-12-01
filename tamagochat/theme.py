"""Style du menu du clic droit : couleurs et dimensions (en points, avant mise à l'échelle)."""

INK = "#3b2a22"
PAPER = "#fff8ef"
HOVER = "#fde3c8"
MUTED = "#b5a196"
SHADOW = "#d9c2ae"
ACCENT = "#d9823b"

FONT_SIZE = 10
RADIUS = 14
BORDER = 2
SHADOW_OFFSET = 4
PADDING = 6
ROW_HEIGHT = 28
SEPARATOR_HEIGHT = 9
ICON_PIXEL = 2
GAP = 10
MIN_WIDTH = 170
SUBMENU_DELAY_MS = 150


# Mode Noël : mêmes rôles, couleurs de fête (voir set_festive)
DEFAULT = {"PAPER": PAPER, "HOVER": HOVER, "MUTED": MUTED, "SHADOW": SHADOW, "ACCENT": ACCENT}
FESTIVE = {"PAPER": "#fbfff7", "HOVER": "#ffdfe1", "MUTED": "#a9b5a4", "SHADOW": "#a7cfa2",
           "ACCENT": "#c8323c"}
GARLAND = ("#e8455a", "#ffd84a", "#5aa9e6", "#6cc070")    # ampoules de la guirlande
festive = False


def set_festive(on):
    """Couleurs de fête (et guirlande) pour le menu du clic droit."""
    global festive
    festive = bool(on)
    globals().update(FESTIVE if festive else DEFAULT)
