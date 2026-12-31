"""Rasterize Source Sans 3 into the game's 24 x 20 low-nibble-first tiles.

Same typeface, weights and method as the first Scramble Commander translation.
There the tiles are 18 rows high with an 18 px em and the baseline at row 14.
Here they are 20 rows high, so the em is 20 px and the baseline is at row 15.
"""
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
import numpy as np
import string

FONTS = Path(__file__).resolve().parent / 'fonts' / 'source-sans-3'
TEXT = str(FONTS / 'SourceSans3-Semibold.ttf')
BOLD = str(FONTS / 'SourceSans3-Bold.ttf')
CHARS = string.ascii_letters + string.digits + "/+()?.'!-,:%\"\u2026"
SIZE = 240
GAP_E = '\uff25'


def ink(tile):
    cols = np.nonzero(tile)[1]
    return int(cols.min()), int(cols.max()) + 1


def replace_latin(font, codes):
    """Return a copy of the font with the Latin tiles redrawn."""
    out = bytearray(font)
    face = ImageFont.truetype(TEXT, 160)
    for char in CHARS:
        k = codes[char]
        raw = np.frombuffer(font, 'u1', SIZE, k * SIZE).reshape(20, 12)
        old = np.stack((raw & 15, raw >> 4), -1).reshape(20, 24)
        if char == "'":
            # This slot held an unused kanji. Budget one stroke of the native quote.
            raw = np.frombuffer(font, 'u1', SIZE, codes['"'] * SIZE).reshape(20, 12)
            old = np.zeros_like(old)
            old[:, 5:15] = np.stack((raw & 15, raw >> 4), -1).reshape(20, 24)[:, :10]
        left, right = ink(old)
        canvas = Image.new('L', (240, 160))
        ImageDraw.Draw(canvas).text((16, 120), char, font=face, fill=255, anchor='ls')
        a, top, b, bottom = canvas.getbbox()
        assert top > 0 and bottom < 160 and a and b < 240, char
        # Keep a common baseline and fit inside the original horizontal budget.
        width = min(right - left, round((b - a) * 1.28 / 8))
        # Letters and punctuation share a left edge, so lines start in one column
        # and a narrow letter can precede any mark. Digits stay centered for
        # counters drawn at a fixed pitch.
        if char in string.digits:
            x = (left + right - width) // 2
        else:
            x = 5 if char == ':' else min(3, 20 - width)
        cell = canvas.crop((a, 0, b, 160)).resize((width, 20), Image.Resampling.LANCZOS)
        tile = np.zeros((20, 24), 'u1')
        tile[:, x:x + width] = np.rint(np.asarray(cell) / 51)
        assert 4 <= tile.max() <= 5 and not tile[:, 20:].any(), char
        out[k * SIZE:(k + 1) * SIZE] = (tile[:, ::2] | tile[:, 1::2] << 4).tobytes()
        if char == 'E' and GAP_E in codes:
            # E with a word space in front, for text that follows an inserted name
            # where the engine allows no extra glyph.
            wide = np.zeros((20, 24), 'u1')
            wide[:, 20 - width:20] = tile[:, x:x + width]
            assert 20 - width >= 6
            k = codes[GAP_E]
            out[k * SIZE:(k + 1) * SIZE] = (wide[:, ::2] | wide[:, 1::2] << 4).tobytes()
    return bytes(out)
