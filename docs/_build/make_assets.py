import math
import os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
OUT_DIR = os.path.join(SITE, "downloads", "character")
IMG_DIR = os.path.join(SITE, "assets", "img")

CELL = 32
COLUMNS = 6
ROWS = 3

SKIN = (241, 196, 160, 255)
HAIR = (92, 58, 40, 255)
EYE = (30, 24, 40, 255)
TUNIC = (91, 116, 255, 255)
TUNIC_DARK = (64, 82, 200, 255)
BELT = (120, 80, 50, 255)
PANTS = (52, 56, 84, 255)
BOOTS = (70, 44, 32, 255)
BLADE = (220, 226, 240, 255)
HILT = (240, 190, 90, 255)
OUTLINE = (18, 16, 30, 255)


def draw_character(cell, bob=0, front_leg=0, arm=(0, 0), sword_angle=None):
    d = ImageDraw.Draw(cell)
    hip_y = 23 + bob

    back_foot = 15 - front_leg
    front_foot = 16 + front_leg
    d.line([(15, hip_y), (back_foot, 28)], fill=PANTS, width=2)
    d.rectangle([back_foot - 1, 28, back_foot + 1, 29], fill=BOOTS)

    d.rectangle([13, 15 + bob, 18, 22 + bob], fill=TUNIC)
    d.rectangle([13, 15 + bob, 13, 22 + bob], fill=TUNIC_DARK)
    d.rectangle([13, 21 + bob, 18, 21 + bob], fill=BELT)

    d.line([(16, hip_y), (front_foot, 28)], fill=PANTS, width=2)
    d.rectangle([front_foot - 1, 28, front_foot + 1, 29], fill=BOOTS)

    d.rectangle([13, 8 + bob, 19, 14 + bob], fill=SKIN)
    d.rectangle([12, 6 + bob, 19, 8 + bob], fill=HAIR)
    d.rectangle([12, 8 + bob, 13, 12 + bob], fill=HAIR)
    d.point((18, 11 + bob), fill=EYE)

    shoulder = (16, 16 + bob)
    hand = (shoulder[0] + arm[0], shoulder[1] + 5 + arm[1])
    if sword_angle is not None:
        rad = math.radians(sword_angle)
        hand = (round(shoulder[0] + 5 * math.cos(rad)), round(shoulder[1] + 5 * math.sin(rad)))
        tip = (round(hand[0] + 11 * math.cos(rad)), round(hand[1] + 11 * math.sin(rad)))
        d.line([hand, tip], fill=BLADE, width=2)
        guard = (round(-2 * math.sin(rad)), round(2 * math.cos(rad)))
        d.line([(hand[0] - guard[0], hand[1] - guard[1]), (hand[0] + guard[0], hand[1] + guard[1])], fill=HILT, width=1)
    d.line([shoulder, hand], fill=TUNIC_DARK, width=2)
    d.rectangle([hand[0] - 1, hand[1] - 1, hand[0], hand[1]], fill=SKIN)


def outline(cell):
    src = cell.copy()
    px = src.load()
    out = cell.load()
    for y in range(CELL):
        for x in range(CELL):
            if px[x, y][3] != 0:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < CELL and 0 <= ny < CELL and px[nx, ny][3] != 0:
                    out[x, y] = OUTLINE
                    break


def frames():
    rows = []
    rows.append([dict(bob=b) for b in (0, 0, 1, 1)])
    run = []
    for i in range(6):
        phase = math.sin(i / 6 * 2 * math.pi)
        run.append(dict(bob=-1 if i % 3 == 0 else 0, front_leg=round(3 * phase), arm=(round(-3 * phase), -1)))
    rows.append(run)
    rows.append([dict(sword_angle=a) for a in (-150, -100, -40, 15, 50)])
    return rows


def make_sheet():
    sheet = Image.new("RGBA", (CELL * COLUMNS, CELL * ROWS), (0, 0, 0, 0))
    cells = []
    for r, row in enumerate(frames()):
        row_cells = []
        for c, params in enumerate(row):
            cell = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
            draw_character(cell, **params)
            outline(cell)
            sheet.paste(cell, (c * CELL, r * CELL))
            row_cells.append(cell)
        cells.append(row_cells)
    os.makedirs(OUT_DIR, exist_ok=True)
    sheet.save(os.path.join(OUT_DIR, "player.png"))
    return sheet, cells


def make_preview(cells):
    scale = 6
    w, h = 640, 260
    sequence = [(0, i % 4, 160) for i in range(8)] + [(1, i % 6, 85) for i in range(18)] + [(2, i, 70) for i in range(5)] + [(0, 0, 400)]
    images, durations = [], []
    for row, col, ms in sequence:
        frame = Image.new("RGBA", (w, h), (40, 44, 60, 255))
        d = ImageDraw.Draw(frame)
        d.rectangle([0, h - 30, w, h - 26], fill=(90, 100, 130, 255))
        big = cells[row][col].resize((CELL * scale, CELL * scale), Image.NEAREST)
        frame.paste(big, ((w - CELL * scale) // 2, h - 32 - 30 * scale), big)
        images.append(frame.convert("RGB"))
        durations.append(ms)
    palette = images[0].quantize(colors=32, method=Image.MEDIANCUT)
    all_colors = Image.new("RGB", (w, h * 3))
    all_colors.paste(images[0], (0, 0))
    all_colors.paste(images[10], (0, h))
    all_colors.paste(images[-3], (0, h * 2))
    palette = all_colors.quantize(colors=48, method=Image.MEDIANCUT)
    images = [im.quantize(palette=palette, dither=Image.Dither.NONE) for im in images]
    images[0].save(os.path.join(IMG_DIR, "example-character.gif"), save_all=True, append_images=images[1:],
                   duration=durations, loop=0, disposal=2)

    big_sheet = Image.new("RGBA", (CELL * COLUMNS * 4, CELL * ROWS * 4), (0, 0, 0, 0))
    for r, row in enumerate(cells):
        for c, cell in enumerate(row):
            big_sheet.paste(cell.resize((CELL * 4, CELL * 4), Image.NEAREST), (c * CELL * 4, r * CELL * 4))
    big_sheet.save(os.path.join(IMG_DIR, "example-character-sheet.png"))


if True:
    _, cells = make_sheet()
    make_preview(cells)
    print("wrote character assets")
