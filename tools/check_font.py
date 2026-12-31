"""Simulate dialogue from the built disc and compare it with PCSX2.

py -3.11 tools/check_font.py [boot.ram] member:index=capture.png ...
boot.ram is a 32 MiB EE memory dump. Each capture is matched to the record it shows.
"""
from story import *
from ofl_font import CHARS
import build as g
import numpy as np
import sys

ATLAS = 0x8152c0
# Text origin of the lower and upper panels in a 640 x 480 capture.
SCALE_Y = 480 / 448


def disc_font():
    data = g.read(7, g.FONT, len(g.font), g.dst)
    assert data == g.font
    changed = {k for k in range(len(data) // 240) if data[k*240:k*240+240] != g.original_font[k*240:k*240+240]}
    codes = g.codes | {'/': 242, '+': 13, '(': 145, ')': 146, '%': 11, '"': 244, "'": APOS, '\uff25': 2211}
    assert changed == {codes[c] for c in CHARS + '\uff25'}
    print(len(changed), 'redrawn tiles on disc, others unchanged')
    return data


def simulate(member, index, font):
    """Draw one record the way the engine does, from bytes on the disc alone."""
    rows = json.loads(Path(f'work/translation/en/{member}.en.json').read_text('utf8'))
    entry = json.loads(Path('docs/dialogue.json').read_text())[rows[index]['id']]
    disc = g.pycdlib.PyCdlib()
    disc.open(str(g.dst))
    start = disc.get_record(iso_path='/DATA/DATA09.DAT;1').extent_location() + entry['sector']
    disc.close()
    pos = start * 2048 + word(rawread(start * 2048 + entry['ref'], 4, g.dst), 0)
    canvas = Image.new('L', (420, 70))
    x = y = 0
    while True:
        cmd = rawread(pos, 16, g.dst)
        if cmd == g.end:
            break
        flag, k, w, h, adv, mark = g.glyph.unpack(cmd)
        assert mark == g.MARK
        if flag & 16:
            x, y = 0, y + h
        cell = Image.frombytes('L', (24, 20), bytes(51 * v for b in font[k:k+240] for v in (b & 15, b >> 4)))
        cell = cell.crop((0, 0, 20, 20)).resize((w, h), Image.Resampling.BILINEAR)
        canvas.paste(255, (x, y), cell)
        x += adv
        pos += 16
    box = canvas.getbbox()
    return rows[index]['en'], canvas.crop((0, 0, box[2] + 2, y + h))


def best(area, mask):
    """Best normalized correlation of a mask over every position in an area."""
    m = mask - mask.mean()
    H, W = mask.shape
    size = [a + b for a, b in zip(area.shape, mask.shape)]
    corr = np.fft.irfft2(np.fft.rfft2(area, size) * np.conj(np.fft.rfft2(m, size)), size)[:area.shape[0]-H+1, :area.shape[1]-W+1]
    def box(v):
        c = np.pad(v.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        return c[H:, W:] - c[:-H, W:] - c[H:, :-W] + c[:-H, :-W]
    var = box(area ** 2) - box(area) ** 2 / (H * W)
    score = corr / np.sqrt(np.maximum(var, 1) * (m ** 2).sum())
    at = np.unravel_index(score.argmax(), score.shape)
    return score[at], at


if __name__ == '__main__':
    args = sys.argv[1:]
    font = disc_font()
    if args and args[0].endswith('.ram'):
        ram = Path(args.pop(0)).read_bytes()
        assert ram[ATLAS:ATLAS+len(font)] == font
        print('Boot RAM atlas matches the disc')
    panels = []
    for arg in args:
        key, path = arg.split('=')
        member, index = key.split(':')
        text, mask = simulate(member, int(index), font)
        mask = mask.resize((mask.width, round(mask.height * SCALE_Y)), Image.Resampling.BILINEAR)
        frame = Image.open(path).convert('RGB')
        # Dark ink on a light panel.
        area = 255 - np.asarray(frame.convert('L'), float)
        score, (y, x) = best(area, np.asarray(mask, float))
        print(f'{key} {score:.4f} at {x},{y}', text)
        assert score > .8, key
        shot = frame.crop((x - 6, y - 4, x + 420, y + 72))
        sim = Image.new('RGB', shot.size, (197, 215, 198))
        sim.paste('#1c2420', (6, 4), mask)
        panels.append((sim, shot))
    if panels:
        sheet = Image.new('RGB', (872, 84 * len(panels) + 8), '#0b171e')
        for i, pair in enumerate(panels):
            for j, im in enumerate(pair):
                sheet.paste(im, (8 + j * 434, 8 + i * 84))
        sheet.save('work/ui/font-comparison.png')
        print('Left simulated from disc, right PCSX2: work/ui/font-comparison.png')
