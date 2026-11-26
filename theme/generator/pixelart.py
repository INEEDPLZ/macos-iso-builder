"""Tiny pixel-art toolkit used by every PixelParrot asset generator.

Sprites are written as ASCII grids. Each character maps to a palette
entry ('.' is transparent). Sprites are rendered with nearest-neighbour
scaling only, so every exported PNG/SVG stays perfectly crisp.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Tuple

from PIL import Image

RGBA = Tuple[int, int, int, int]

# --- Palette -----------------------------------------------------------------
# Single source of truth for colours. Keep in sync with
# theme/static/color-schemes/*.colors (checked by scripts/lint.sh).
ORANGE = "#FF8200"
ORANGE_DARK = "#B35B00"
ORANGE_LIGHT = "#FFB15C"
BLACK = "#0B0B0B"
PANEL = "#151311"
SURFACE = "#1E1B18"
GREY = "#4A4540"
GREY_LIGHT = "#8C847C"
CREAM = "#F4EBDD"
WHITE = "#FFFFFF"
RED = "#E5483E"
YELLOW = "#F2C230"
GREEN = "#4CC35A"
BLUE = "#4FA3E0"


def hex_to_rgba(value: str, alpha: int = 255) -> RGBA:
    value = value.lstrip("#")
    return (int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16), alpha)


DEFAULT_KEY: Dict[str, Optional[str]] = {
    ".": None,
    "K": BLACK,
    "P": PANEL,
    "S": SURFACE,
    "G": GREY,
    "g": GREY_LIGHT,
    "O": ORANGE,
    "o": ORANGE_DARK,
    "l": ORANGE_LIGHT,
    "W": CREAM,
    "w": WHITE,
    "R": RED,
    "Y": YELLOW,
    "N": GREEN,
    "B": BLUE,
}


@dataclass
class Sprite:
    rows: List[List[Optional[str]]]  # hex colour or None

    @property
    def width(self) -> int:
        return len(self.rows[0]) if self.rows else 0

    @property
    def height(self) -> int:
        return len(self.rows)

    @classmethod
    def parse(
        cls,
        art: str,
        key: Optional[Dict[str, Optional[str]]] = None,
        pad: bool = False,
        width: Optional[int] = None,
    ) -> "Sprite":
        """Parse ASCII art. With pad=True short rows are right-padded with '.'."""
        key = {**DEFAULT_KEY, **(key or {})}
        lines = [ln.strip() for ln in art.strip("\n").splitlines()]
        lines = [ln for ln in lines if ln]
        width = width or max(len(ln) for ln in lines)
        if pad:
            lines = [ln.ljust(width, ".") for ln in lines]
        rows = []
        for ln in lines:
            if len(ln) != width:
                raise ValueError(f"ragged sprite row ({len(ln)} != {width}): {ln!r}")
            row = []
            for ch in ln:
                if ch not in key:
                    raise ValueError(f"unknown sprite colour key {ch!r}")
                row.append(key[ch])
            rows.append(row)
        return cls(rows)

    @classmethod
    def blank(cls, width: int, height: int, fill: Optional[str] = None) -> "Sprite":
        return cls([[fill] * width for _ in range(height)])

    def copy(self) -> "Sprite":
        return Sprite([list(r) for r in self.rows])

    def paste(self, other: "Sprite", x: int, y: int) -> "Sprite":
        for j, row in enumerate(other.rows):
            for i, c in enumerate(row):
                if c is None:
                    continue
                if 0 <= y + j < self.height and 0 <= x + i < self.width:
                    self.rows[y + j][x + i] = c
        return self

    def fill_rect(self, x: int, y: int, w: int, h: int, color: Optional[str]) -> "Sprite":
        for j in range(y, y + h):
            for i in range(x, x + w):
                if 0 <= j < self.height and 0 <= i < self.width:
                    self.rows[j][i] = color
        return self

    def frame(
        self, x: int, y: int, w: int, h: int, outline: str, fill: Optional[str] = None,
        rounded: bool = True,
    ) -> "Sprite":
        """Rectangle with 1px outline; 'rounded' knocks out the corner pixels."""
        if fill is not None:
            self.fill_rect(x + 1, y + 1, w - 2, h - 2, fill)
        self.fill_rect(x + (1 if rounded else 0), y, w - (2 if rounded else 0), 1, outline)
        self.fill_rect(x + (1 if rounded else 0), y + h - 1, w - (2 if rounded else 0), 1, outline)
        self.fill_rect(x, y + (1 if rounded else 0), 1, h - (2 if rounded else 0), outline)
        self.fill_rect(x + w - 1, y + (1 if rounded else 0), 1, h - (2 if rounded else 0), outline)
        return self

    def recolor(self, mapping: Dict[str, str]) -> "Sprite":
        up = {k.upper(): v for k, v in mapping.items()}
        return Sprite([[up.get(c.upper(), c) if c else None for c in r] for r in self.rows])

    def flip_h(self) -> "Sprite":
        return Sprite([list(reversed(r)) for r in self.rows])

    def pad(self, width: int, height: int) -> "Sprite":
        out = Sprite.blank(width, height)
        return out.paste(self, (width - self.width) // 2, (height - self.height) // 2)

    # --- rendering ---------------------------------------------------------
    def to_image(self, scale: int = 1) -> Image.Image:
        img = Image.new("RGBA", (self.width, self.height), (0, 0, 0, 0))
        px = img.load()
        for y, row in enumerate(self.rows):
            for x, c in enumerate(row):
                if c is not None:
                    px[x, y] = hex_to_rgba(c)
        if scale != 1:
            img = img.resize((self.width * scale, self.height * scale), Image.NEAREST)
        return img

    def to_svg(self, unit: int = 1) -> str:
        """Scalable SVG made of merged horizontal runs of <rect>s."""
        w, h = self.width * unit, self.height * unit
        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {self.width} {self.height}" shape-rendering="crispEdges">'
        ]
        for y, row in enumerate(self.rows):
            x = 0
            while x < len(row):
                c = row[x]
                if c is None:
                    x += 1
                    continue
                run = 1
                while x + run < len(row) and row[x + run] == c:
                    run += 1
                parts.append(f'<rect x="{x}" y="{y}" width="{run}" height="1" fill="{c}"/>')
                x += run
        parts.append("</svg>")
        return "".join(parts)


# --- 3x5 pixel font for icon labels and wallpapers ---------------------------
_FONT_3X5 = {
    "A": "010101111101101", "B": "110101110101110", "C": "011100100100011",
    "D": "110101101101110", "E": "111100110100111", "F": "111100110100100",
    "G": "011100101101011", "H": "101101111101101", "I": "111010010010111",
    "J": "001001001101010", "K": "101101110101101", "L": "100100100100111",
    "M": "101111111101101", "N": "110101101101101", "O": "010101101101010",
    "P": "110101110100100", "Q": "010101101110011", "R": "110101110101101",
    "S": "011100010001110", "T": "111010010010010", "U": "101101101101111",
    "V": "101101101101010", "W": "101101111111101", "X": "101101010101101",
    "Y": "101101010010010", "Z": "111001010100111", "0": "111101101101111",
    "1": "010110010010111", "2": "110001010100111", "3": "110001010001110",
    "4": "101101111001001", "5": "111100110001110", "6": "011100111101111",
    "7": "111001010010010", "8": "111101111101111", "9": "111101111001110",
    " ": "000000000000000", "-": "000000111000000", ".": "000000000000010",
    "/": "001001010100100", ":": "000010000010000", "_": "000000000000111",
    ">": "100010001010100", "!": "010010010000010", "?": "110001010000010",
}


def text_sprite(text: str, color: str = CREAM, spacing: int = 1) -> Sprite:
    text = text.upper()
    width = max(0, len(text) * (3 + spacing) - spacing)
    out = Sprite.blank(max(width, 1), 5)
    for n, ch in enumerate(text):
        bits = _FONT_3X5.get(ch, _FONT_3X5["?"])
        for i, b in enumerate(bits):
            if b == "1":
                out.rows[i // 3][n * (3 + spacing) + i % 3] = color
    return out


# --- export helpers ----------------------------------------------------------
def ensure_dir(path: str) -> str:
    os.makedirs(path, exist_ok=True)
    return path


def save_png(sprite: Sprite, path: str, scale: int = 1) -> None:
    ensure_dir(os.path.dirname(path))
    sprite.to_image(scale).save(path, optimize=True)


def save_svg(sprite: Sprite, path: str) -> None:
    ensure_dir(os.path.dirname(path))
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(sprite.to_svg())


def best_render(sprite: Sprite, size: int) -> Image.Image:
    """Render at the largest integer scale that fits `size`, centred.

    Non-integer sizes (22, 24 ...) get padding instead of blurry scaling.
    """
    biggest = max(sprite.width, sprite.height)
    if biggest > size:  # e.g. 24px logo at 16/22px: shrink (lossy but in-bounds)
        return sprite.to_image(1).resize((size, size), Image.NEAREST)
    scale = size // biggest
    img = sprite.to_image(scale)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.paste(img, ((size - img.width) // 2, (size - img.height) // 2))
    return canvas


def iter_sizes() -> Iterable[int]:
    return (16, 22, 24, 32, 48, 64, 96, 128, 256)
