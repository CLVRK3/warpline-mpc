#!/usr/bin/env python3
"""Warpline's Sounds mode tile and Track Edit icon (SDK 1.2, docs/plugin-images.md in the SDK).

  python3 tools/make_browser_images.py            -> browser_images/soundsmode.png (270 x 110), trackedit.png (64 x 64)
  python3 tools/make_browser_images.py --preview out.png   also a mock of the tile in a Sounds mode grid

The tile: the stacked wavetable picture of the MAIN page (mint, blue, amber) behind the name, big and centred with a
soft dark glow; corners rounded (4 px). Warpline plays MPE, so the MPC draws its MPE badge over the top-right corner
(x 218-260, y 10-32): the name keeps clear of it. The icon: the same picture in a circle with a white arrow.
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "browser_images")
BG = (14, 16, 19)
MINT, BLUE, AMBER = (94, 230, 184), (127, 178, 255), (255, 179, 92)


def font(size):
    for f in ("/usr/share/fonts/opentype/inter/InterDisplay-Black.otf", "/usr/share/fonts/opentype/inter/Inter-Black.otf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def wave(t, k):
    """A morph from a soft sine to a bright, folded shape: the stacked frames of the picture."""
    return (math.sin(2 * math.pi * t) * (1 - k) + (2 * ((t * (1 + k)) % 1) - 1) * k * 0.85
            + 0.18 * k * math.sin(2 * math.pi * 5 * t))


def stack(w, h, S, col, x0, y0, dx, dy, ww, amp, frames=9, glow=True):
    """A stack of wave frames going back and to the right, the front one lit."""
    layer = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for f in range(frames - 1, -1, -1):
        k = f / (frames - 1)
        pts = [((x0 + f * dx + ww * i / 120) * S, (y0 - f * dy - amp * wave(i / 120, k)) * S) for i in range(121)]
        a = 255 if f == 0 else int(40 + 90 * (1 - k))
        d.line(pts, fill=col + (a,), width=int((2.4 if f == 0 else 1.2) * S), joint="curve")
    if glow:
        g = layer.filter(ImageFilter.GaussianBlur(4 * S))
        layer = Image.alpha_composite(g, layer)
    return layer


def background(w, h, S):
    im = Image.new("RGBA", (w * S, h * S), BG + (255,))
    # soft colour fields
    fx = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(fx)
    d.ellipse((-40 * S, -30 * S, 150 * S, 140 * S), fill=MINT + (90,))
    d.ellipse((90 * S, -50 * S, 240 * S, 120 * S), fill=BLUE + (70,))
    d.ellipse((170 * S, 20 * S, 330 * S, 170 * S), fill=AMBER + (70,))
    im = Image.alpha_composite(im, fx.filter(ImageFilter.GaussianBlur(28 * S)))
    for col, x0, y0 in ((AMBER, 150, 70), (BLUE, 80, 74), (MINT, 10, 78)):
        im = Image.alpha_composite(im, stack(w, h, S, col, x0, y0, 7, 5, 110, 22))
    return im


def tile():
    W, H, S = 270, 110, 4
    im = background(W, H, S)
    # calm the middle behind the name
    shade = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(shade).rounded_rectangle((20 * S, 34 * S, 210 * S, 84 * S), 26 * S, fill=(8, 10, 12, 120))
    im = Image.alpha_composite(im, shade.filter(ImageFilter.GaussianBlur(14 * S)))
    # the name: centred, as big as fits beside the MPE badge (keep x 214-264, y 6-36 clear)
    text = "WARPLINE"
    size = 60
    while size > 20:
        f = font(size * S)
        box = ImageDraw.Draw(im).textbbox((0, 0), text, font=f)
        tw, th = (box[2] - box[0]) / S, (box[3] - box[1]) / S
        cx, cy = 135, 62
        x0, y0, x1 = cx - tw / 2, cy - th / 2, cx + tw / 2
        if tw <= 212 and not (x1 > 212 and y0 < 38):
            break
        size -= 1
    pos = ((cx - tw / 2) * S - box[0], (cy - th / 2) * S - box[1])
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).text(pos, text, font=f, fill=(0, 0, 0, 200), stroke_width=3 * S, stroke_fill=(0, 0, 0, 200))
    im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(4 * S)))
    ImageDraw.Draw(im).text(pos, text, font=f, fill=(255, 255, 255, 255))
    im = im.resize((W, H), Image.LANCZOS)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, W - 1, H - 1), 4, fill=255)
    im.putalpha(mask)
    print(f"tile: name {tw:.0f} px wide ({tw / W:.0%} of the tile), {th:.0f} px high")
    return im


def icon():
    N, S = 64, 6
    im = Image.new("RGBA", (N * S, N * S), BG + (255,))
    fx = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(fx)
    d.ellipse((-10 * S, -10 * S, 40 * S, 40 * S), fill=MINT + (120,))
    d.ellipse((30 * S, 24 * S, 80 * S, 80 * S), fill=AMBER + (100,))
    d.ellipse((28 * S, -16 * S, 76 * S, 30 * S), fill=BLUE + (110,))   # so no part of the rim is grey
    im = Image.alpha_composite(im, fx.filter(ImageFilter.GaussianBlur(10 * S)))
    for col, x0, y0 in ((AMBER, 22, 44), (BLUE, 12, 42), (MINT, 2, 40)):
        im = Image.alpha_composite(im, stack(N, N, S, col, x0, y0, 3, 3, 40, 10, frames=6))
    # the arrow: white, pointing right, about 25 px long with a 5 px stroke, a soft dark glow behind it
    a = [(21 * S, 32 * S), (43 * S, 32 * S)]
    head = [(35 * S, 24 * S), (43 * S, 32 * S), (35 * S, 40 * S)]
    g = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.line(a, fill=(0, 0, 0, 170), width=9 * S); gd.line(head, fill=(0, 0, 0, 170), width=9 * S, joint="curve")
    im = Image.alpha_composite(im, g.filter(ImageFilter.GaussianBlur(3 * S)))
    d = ImageDraw.Draw(im)
    d.line(a, fill=(255, 255, 255, 255), width=5 * S); d.line(head, fill=(255, 255, 255, 255), width=5 * S, joint="curve")
    im = im.resize((N, N), Image.LANCZOS)
    mask = Image.new("L", (N * 4, N * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, N * 4 - 1, N * 4 - 1), fill=255)
    im.putalpha(mask.resize((N, N), Image.LANCZOS))
    return im


def preview(t, path):
    """The tile in a mock Sounds mode grid (dark purple, 4 x 2 of grey tiles), with the MPE badge drawn on."""
    g = Image.new("RGBA", (4 * 282 + 12, 2 * 122 + 12), (36, 24, 48, 255))
    d = ImageDraw.Draw(g)
    for i in range(8):
        x, y = 12 + (i % 4) * 282, 12 + (i // 4) * 122
        if i == 5:
            g.alpha_composite(t, (x, y))
            d.rounded_rectangle((x + 218, y + 10, x + 260, y + 32), 11, fill=(255, 255, 255, 255))
            d.text((x + 239, y + 21), "MPE", font=font(12), fill=(0, 0, 0, 255), anchor="mm")
        else:
            d.rounded_rectangle((x, y, x + 269, y + 109), 4, fill=(70, 66, 78, 255))
            d.text((x + 135, y + 55), "Plugin %d" % (i + 1), font=font(18), fill=(220, 220, 220, 255), anchor="mm")
    g.save(path)


def main():
    os.makedirs(OUT, exist_ok=True)
    t = tile(); t.save(os.path.join(OUT, "soundsmode.png"))
    icon().save(os.path.join(OUT, "trackedit.png"))
    if "--preview" in sys.argv:
        preview(t, sys.argv[sys.argv.index("--preview") + 1])
    for n in ("soundsmode.png", "trackedit.png"):
        print(n, os.path.getsize(os.path.join(OUT, n)), "bytes")


if __name__ == "__main__":
    main()
