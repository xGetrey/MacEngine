import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
ICON = os.path.join(SITE, "assets", "img", "icon-256.png")
FONT = "/System/Library/Fonts/SFNS.ttf"
W, H = 1200, 630

TEXT = {
    "en": ("2D games on macOS, in C++.", "A small game framework rendered with Metal.", "macOS 13+  ·  C++20  ·  zlib license"),
    "hu": ("2D játékok macOS-re, C++-ban.", "Egy kis játékkeretrendszer Metal rendereléssel.", "macOS 13+  ·  C++20  ·  zlib licenc"),
    "de": ("2D-Spiele für macOS, in C++.", "Ein kleines Spiele-Framework mit Metal-Rendering.", "macOS 13+  ·  C++20  ·  zlib-Lizenz"),
    "fr": ("Des jeux 2D sur macOS, en C++.", "Un petit framework de jeu, rendu avec Metal.", "macOS 13+  ·  C++20  ·  licence zlib"),
    "it": ("Giochi 2D su macOS, in C++.", "Un piccolo framework per giochi, con rendering Metal.", "macOS 13+  ·  C++20  ·  licenza zlib"),
    "pl": ("Gry 2D na macOS, w C++.", "Mały framework do gier z renderowaniem Metal.", "macOS 13+  ·  C++20  ·  licencja zlib"),
    "es": ("Juegos 2D en macOS, en C++.", "Un pequeño framework de juegos con renderizado Metal.", "macOS 13+  ·  C++20  ·  licencia zlib"),
}


def font(size, weight):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_axes([100, min(96, max(17, size)), 400, weight])
    except Exception:
        pass
    return f


def gradient_text(img, xy, text, fnt, colors):
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).text(xy, text, font=fnt, fill=255)
    box = mask.getbbox()
    grad = Image.new("RGB", img.size)
    gd = ImageDraw.Draw(grad)
    x0, x1 = box[0], box[2]
    for x in range(img.size[0]):
        t = min(1.0, max(0.0, (x - x0) / max(1, x1 - x0)))
        if t < 0.55:
            k = t / 0.55
            c = tuple(int(colors[0][i] + (colors[1][i] - colors[0][i]) * k) for i in range(3))
        else:
            k = (t - 0.55) / 0.45
            c = tuple(int(colors[1][i] + (colors[2][i] - colors[1][i]) * k) for i in range(3))
        gd.line([(x, 0), (x, img.size[1])], fill=c)
    img.paste(grad, (0, 0), mask)


def make(lang):
    img = Image.new("RGB", (W, H), (10, 13, 27))
    glow = Image.new("RGB", (W, H), (10, 13, 27))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-150, -120, 650, 560), fill=(40, 52, 140))
    gd.ellipse((780, -160, 1380, 340), fill=(70, 34, 50))
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    img = Image.blend(img, glow, 0.85)

    icon = Image.open(ICON).convert("RGBA").resize((230, 230), Image.LANCZOS)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((95, 205, 315, 425), 50, fill=(30, 50, 255, 140))
    shadow = shadow.filter(ImageFilter.GaussianBlur(40))
    img.paste(shadow, (0, 0), shadow)
    img.paste(icon, (90, 200), icon)

    d = ImageDraw.Draw(img)
    x = 380
    title, lead, meta = TEXT[lang]
    d.text((x, 168), "MacEngine", font=font(92, 760), fill=(231, 233, 243))
    gradient_text(img, (x, 282), title, font(44, 700), [(147, 227, 166), (217, 176, 111), (242, 113, 95)])
    d = ImageDraw.Draw(img)
    d.text((x, 350), lead, font=font(26, 420), fill=(154, 161, 187))

    pill_font = font(22, 650)
    label = "v0.3.0"
    tw = d.textlength(label, font=pill_font)
    d.rounded_rectangle((x, 418, x + tw + 32, 456), 20, fill=(91, 116, 255))
    d.text((x + 16, 422), label, font=pill_font, fill=(255, 255, 255))
    d.text((x + tw + 52, 422), meta, font=font(22, 450), fill=(108, 115, 145))

    d.rectangle((0, H - 6, W, H), fill=(91, 116, 255))
    out = os.path.join(SITE, "assets", "img", f"og-{lang}.png")
    img.save(out, optimize=True)
    print("wrote", out)


for lang in TEXT:
    make(lang)
