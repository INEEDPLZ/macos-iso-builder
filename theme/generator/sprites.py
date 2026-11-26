"""Original PixelParrot pixel art: mascot, glyphs, emblems, buttons, cursors.

All artwork here is original and released under the project licence
(GPL-3.0-or-later). Keys: see pixelart.DEFAULT_KEY.
"""
from __future__ import annotations

from pixelart import (BLACK, CREAM, GREEN, ORANGE, ORANGE_DARK, ORANGE_LIGHT,
                      PANEL, RED, YELLOW, Sprite, text_sprite)

P = lambda art, **kw: Sprite.parse(art, pad=True, **kw)  # noqa: E731

# --- Mascot: "Pix", an original 20x20 pixel parrot ------------------------
MASCOT = P("""
........KKKKK
......KKOOOOOKK
.....KOOOOOOOOOK
....KOOOOOOWWWOOK
....KOOOOOWWKKWOK
...KOOOOOOWWKKWOKKK
...KOOOOOOOWWWOKWWWK
...KOOOOOOOOOOOKWWWWK
...KOOOOOOOOOOOKKWWK
...KOlOOOOOOOOOOKKK
..KOllOOOOOOOOOOK
..KOlllOOOOOOOOK
..KoOllllOOOOOOK
..KooOllllOOOOK
...KooOOlllOOOK
...KoooOOOOOOK
....KoooooOOK
.....KKooooK
......KWK.KWK
.....KWWK.KWWK
""", width=22)

# --- 8x8 glyphs (drawn in black on an orange "screen") -----------------------
GLYPHS = {
    "terminal": """
........
.K......
..K.....
...K....
..K.....
.K..KKK.
........
........""",
    "folder": """
........
KKK.....
K..KKKKK
K......K
K......K
K......K
KKKKKKKK
........""",
    "globe": """
..KKKK..
.K.KK.K.
KKKKKKKK
K..KK..K
K..KK..K
KKKKKKKK
.K.KK.K.
..KKKK..""",
    "gear": """
...KK...
.K.KK.K.
..KKKK..
KKK..KKK
KKK..KKK
..KKKK..
.K.KK.K.
...KK...""",
    "bag": """
..KKKK..
.K....K.
KKKKKKKK
K......K
K.K..K.K
K......K
K......K
KKKKKKKK""",
    "page": """
KKKKK...
K...KK..
K.KK.KK.
K.....K.
K.KKK.K.
K.....K.
K.KKK.K.
KKKKKKK.""",
    "monitor": """
KKKKKKKK
K......K
K....K.K
K.K.K..K
K..K...K
K......K
KKKKKKKK
...KK...""",
    "camera": """
..KK....
KKKKKKKK
K..KK..K
K.K..K.K
K.K..K.K
K..KK..K
KKKKKKKK
........""",
    "help": """
..KKKK..
.K....K.
......K.
....KK..
...K....
...K....
........
...K....""",
    "toolbox": """
..KKKK..
..K..K..
KKKKKKKK
K......K
KKK..KKK
K..KK..K
K......K
KKKKKKKK""",
    "wifi": """
.KKKKKK.
K......K
..KKKK..
.K....K.
...KK...
..K..K..
........
...KK...""",
    "star": """
...KK...
...KK...
KKKKKKKK
.KKKKKK.
..KKKK..
.KK..KK.
.K....K.
........""",
    "calc": """
KKKKKKKK
K......K
KKKKKKKK
K.K.K..K
KKKKKKKK
K.K.K..K
KKKKKKKK
........""",
    "eye": """
........
..KKKK..
.K....K.
K..KK..K
K..KK..K
.K....K.
..KKKK..
........""",
    "bug": """
.K....K.
..KKKK..
.KKKKKK.
KK.KK.KK
.KKKKKK.
KK.KK.KK
.KKKKKK.
K......K""",
    "lock": """
..KKKK..
.K....K.
.K....K.
KKKKKKKK
K......K
K..KK..K
K......K
KKKKKKKK""",
    "magnifier": """
.KKKK...
K....K..
K....K..
K....K..
.KKKK...
....KK..
.....KK.
......KK""",
    "chip": """
.K.K.K..
KKKKKKK.
K.....K.
K.KKK.KK
K.KKK.K.
K.....KK
KKKKKKK.
.K.K.K..""",
    "chart": """
........
......K.
......K.
...K..K.
...K..K.
K..K..K.
K..K..K.
KKKKKKKK""",
    "radar": """
..KKKK..
.K....K.
K..KK..K
K.K..K.K
K.K.KK.K
K..KK..K
.K....K.
..KKKK..""",
    "doc": """
KKKKKK..
K....KK.
K.KK..K.
K.....K.
K.KKK.K.
K.....K.
K.KKK.K.
KKKKKKK.""",
}
GLYPHS = {k: P(v) for k, v in GLYPHS.items()}

# --- 5x5 folder emblems -----------------------------------------------------
EMBLEMS = {k: P(v) for k, v in {
    "home": """
..K..
.KKK.
KKKKK
.K.K.
.KKK.""",
    "docs": """
KKKKK
.....
KKKKK
.....
KKK..""",
    "download": """
..K..
..K..
K.K.K
.KKK.
..K..""",
    "music": """
.KKKK
.K..K
.K..K
KK.KK
KK.KK""",
    "pictures": """
.....
...K.
.K...
KKK.K
KKKKK""",
    "videos": """
K....
KKK..
KKKKK
KKK..
K....""",
    "desktop": """
KKKKK
K...K
KKKKK
..K..
.KKK.""",
    "network": """
.KKK.
..K..
KKKKK
K.K.K
K.K.K""",
    "templates": """
KKKKK
K.K.K
KKKKK
K.K.K
KKKKK""",
}.items()}

TRASH = P("""
......KKKK
.....K....K
..KKKKKKKKKKKK
..KWWWWWWWWWWK
..KKKKKKKKKKKK
...KGGGGGGGGK
...KGgGgGgGGK
...KGgGgGgGGK
...KGgGgGgGGK
...KGgGgGgGGK
...KGgGgGgGGK
...KGgGgGgGGK
...KGGGGGGGGK
....KKKKKKKK
""", width=16).pad(16, 16)

TRASH_FULL = TRASH.copy().paste(P("""
.....KKK
....KOOOK.KK
...KOlOOOKOOK
""", width=14), 1, 0)


# --- Builders ----------------------------------------------------------------
def device_icon(glyph: Sprite, screen: str = ORANGE, body: str = PANEL) -> Sprite:
    """16x16 'handheld' app icon: dark rounded body, orange screen, glyph."""
    s = Sprite.blank(16, 16)
    s.frame(0, 0, 16, 16, BLACK, body)
    s.frame(2, 2, 12, 12, BLACK, screen, rounded=False)
    s.paste(glyph, 4, 4)
    return s


def folder_icon(emblem: Sprite | None = None) -> Sprite:
    s = Sprite.blank(16, 16)
    s.frame(0, 2, 7, 4, BLACK, ORANGE_DARK)            # tab
    s.frame(0, 4, 16, 11, BLACK, ORANGE)               # body
    s.fill_rect(1, 5, 14, 1, ORANGE_LIGHT)             # highlight
    if emblem is not None:
        s.paste(emblem, 6, 7)
    return s


def label_icon(label: str, screen: str = ORANGE) -> Sprite:
    """Tool icon: device body with a 3-letter label in the 3x5 font."""
    s = Sprite.blank(16, 16)
    s.frame(0, 0, 16, 16, BLACK, PANEL)
    s.fill_rect(1, 4, 14, 9, screen)   # borderless screen keeps a 1px gap around the text
    txt = text_sprite(label[:3], BLACK)
    s.paste(txt, (16 - txt.width) // 2, 6)  # rows 6-10, screen rows 4-12
    s.fill_rect(3, 1, 2, 1, ORANGE)  # tiny status LED
    return s


def logo_icon() -> Sprite:
    """Start-menu / distributor logo: mascot head on a black chip."""
    s = Sprite.blank(24, 24)
    s.frame(0, 0, 24, 24, ORANGE, BLACK)
    s.paste(MASCOT, 2, 2)
    return s


# --- Window buttons (Aurorae) -----------------------------------------------
_DOT = """
..KKK..
.KCCCK.
KCCCCCK
KCCCCCK
KCCCCCK
.KCCCK.
..KKK.."""

_BUTTON_GLYPH = {
    "close": """
.......
.......
..K.K..
...K...
..K.K..
.......
.......""",
    "minimize": """
.......
.......
.......
..KKK..
.......
.......
.......""",
    "maximize": """
.......
.......
...K...
..KKK..
...K...
.......
.......""",
    "restore": """
.......
.......
..KKK..
..K.K..
..KKK..
.......
.......""",
}

BUTTON_COLORS = {"close": RED, "minimize": YELLOW, "maximize": GREEN, "restore": GREEN}


def window_button(kind: str, state: str) -> Sprite:
    """state: active | hover | pressed | inactive | deactivated."""
    base = BUTTON_COLORS.get(kind, ORANGE)
    if state in ("inactive", "deactivated"):
        color = "#4A4540"
    elif state == "pressed":
        color = ORANGE_DARK
    else:
        color = base
    s = Sprite.parse(_DOT, key={"C": color})
    if state in ("hover", "pressed"):
        s.paste(Sprite.parse(_BUTTON_GLYPH[kind]), 0, 0)
    return s


# --- Cursors (12x12, hotspot noted) -----------------------------------------
CURSORS = {
    "default": ((0, 0), """
K
KK
KOK
KOOK
KOOOK
KOOOOK
KOOOOOK
KOOOOOOK
KOOOKKKK
KOKOK
KK.KOK
....KK"""),
    "pointer": ((4, 0), """
....KK
...KOOK
...KOOK
...KOOKKK
...KOOKOOKK
.KKKOOKOOKOK
KOOKOOOOOOOK
KOOOOOOOOOOK
.KOOOOOOOOOK
..KOOOOOOOK
...KOOOOOOK
...KKKKKKK"""),
    "text": ((5, 6), """
.KKK.KKK
....K
....K
....K
....K
....K
....K
....K
....K
....K
....K
.KKK.KKK"""),
    "wait": ((5, 6), """
KKKKKKKKKK
KOOOOOOOOK
.KOOOOOOK
..KOOOOK
...KOOK
....KK
....KK
...KlOK
..KlllOK
.KOOOOOOK
KOOOOOOOOK
KKKKKKKKKK"""),
    "crosshair": ((5, 5), """
.....K
.....K
.....K
.....K
.....
KKKK.O.KKKK
.....
.....K
.....K
.....K
.....K"""),
    "not-allowed": ((5, 5), """
...KKKKK
..KRRRRRK
.KRR...RRK
KRR...KRRK
KR...KR.RK
KR..KR..RK
KR.KR...RK
KRRK...RRK
.KRR...RRK
..KRRRRRK
...KKKKK"""),
    "move": ((5, 5), """
.....K
....KOK
...KOOOK
.....O
.K...O...K
KOOOOOOOOOK
.K...O...K
.....O
...KOOOK
....KOK
.....K"""),
}


def cursor_sprite(name: str):
    hot, art = CURSORS[name]
    return hot, P(art, width=12)


# Shape-name aliases so X11/Wayland apps find our cursors (rest inherit breeze).
CURSOR_ALIASES = {
    "default": ["left_ptr", "arrow", "top_left_arrow", "context-menu", "help",
                "question_arrow", "copy", "alias", "dnd-copy", "dnd-link", "dnd-move"],
    "pointer": ["hand1", "hand2", "pointing_hand", "openhand", "grab", "grabbing",
                "closedhand", "dnd-none", "9d800788f1b08800ae810202380a0822",
                "e29285e634086352946a0e7090d73106"],
    "text": ["xterm", "ibeam", "vertical-text"],
    "wait": ["watch", "progress", "left_ptr_watch", "half-busy",
             "08e8e1c95fe2fc01f976f1e063a24ccd", "3ecb610c1bf2410f44200f48c40d3599"],
    "crosshair": ["cross", "tcross", "cell", "color-picker"],
    "not-allowed": ["forbidden", "crossed_circle", "no-drop", "circle", "dnd-no-drop"],
    "move": ["fleur", "size_all", "all-scroll", "all-resize"],
}

CREAM_HEX = CREAM  # re-export for generators that need it
