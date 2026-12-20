#!/usr/bin/env python3
"""Builds Warpline's hand-designed MPC skin (the look of the original mockup) into skins/.

usage:  python3 tools_build_skin.py [--out DIR]
needs:  Python 3 with Pillow and numpy, and build/params.json (written by tools/build.py).
The SDK's tools/gen_ui.py is imported for its JSON writer (it handles the MPC's duplicate "version" keys).

Pages (function keys): F1 MAIN, F2 OSC, F3 FILTER, F4 ENV/MAC, F5 FX, F6 PATCH. Every page uses four
panels side by side, one per column of Q-Links, like the mockup. Wavetable displays follow each
oscillator's WT POS, filter displays follow cutoff and filter model, envelope displays are the MPC's
live envelope editor.
"""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SDK = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(SDK, "tools"))
import gen_ui as G  # noqa: E402

OUT = os.path.join(HERE, "skins")
if "--out" in sys.argv:
    OUT = os.path.abspath(sys.argv[sys.argv.index("--out") + 1])
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.endswith(".png") or f.endswith(".json"):
        os.remove(os.path.join(OUT, f))

PARAMS = json.load(open(os.path.join(HERE, "build", "params.json")))["params"]
PI = {p["name"]: p["index"] for p in PARAMS}
NUM_LIST_ROWS = 12
BROWSER_OPEN = "IndexedEnabling/1/2/Parameter %d" % PI["Browser"]   # visible while the browser is open
LIVE_ON = "IndexedEnabling/1/2/Parameter %d" % PI["Live View"]   # visible while Live View is On
def wav_on(osc):   # 1.5: OSC osc plays one of your own WAVs
    return "IndexedEnabling/1/2/Parameter %d" % PI[f"Osc{osc} WAV"]
BARS_ON = "IndexedEnabling/1/2/Parameter %d" % PI["WAV Bars"]   # 1.5: WAV Bars (experimental) is On
TOUCH_DRAG = "IndexedEnabling/0/2/Parameter %d" % PI["List Touch"]   # list drag rows, while List Touch = Drag
TOUCH_TAP = "IndexedEnabling/1/2/Parameter %d" % PI["List Touch"]    # plain button rows, while List Touch = Tap
BIG_OFF = "IndexedEnabling/0/2/Parameter %d" % PI["Big UI"]   # 1.5: the normal page controls, while BIG is off
BIG_ON = "IndexedEnabling/1/2/Parameter %d" % PI["Big UI"]    # 1.5: the BIG layout, while BIG is on
BIG_TABS = 5
def big_tab(t):
    return "IndexedEnabling/%d/%d/Parameter %d" % (t, BIG_TABS, PI["Big Tab"])
PANEL_ARP, PANEL_GRAIN, PANEL_MOD1, PANEL_MOD2, PANEL_LFO, PANEL_GEN = 1, 2, 3, 4, 5, 6
PANEL_TABLES1 = 7   # 7, 8, 9: the big wavetable menu for OSC 1, 2, 3
PANEL_GENRES = 10   # the GENRE menu
PANEL_FILES1 = 11   # 11, 12, 13: the SD card browser for OSC 1, 2, 3 (1.5)
NUM_PANELS = 14
FILE_ROWS = 8       # kFileRows in Warpline.cpp
WAVE_BARS = 32      # kWaveBars in Warpline.cpp (1.5, experimental)
GENRES = ["All", "Trap / Rage", "Hip-Hop", "R&B / Soul", "EDM", "House / Techno", "Pop", "Synthwave / Retro",
          "Ambient / Cinematic", "Lo-Fi / Chill", "UK Garage", "DnB / Jungle", "Breakcore"]
GENRE_HINTS = ["every patch", "808s, dark bells, rage leads", "keys, subs, soul samples", "Rhodes, smooth leads, pads",
               "supersaws, drops, plucks", "acid, organ bass, stabs", "bright keys, plucks, pads", "80s polys, arps, brass",
               "pads, strings, textures", "dusty keys, soft tones",
               "organ bass, 2-step stabs, vox chops", "reese, neuro, liquid, 90s rave", "gabber kicks, crushed leads, glitch"]
GENRE_ACC = ["mint", "violet", "amber", "pink", "teal", "blue", "coral", "pink", "blue", "amber", "teal", "coral", "violet"]
# 1.2 wavetable picker: the display art per Osc Table value (0 = Patch keeps the column's own picture)
TABLE_KINDS = [None, "shapes", "sine", "tri", "sawpure", "square", "pwm", "harm", "formant", "sync"]
TABLE_NAMES = ["Patch", "Basic Shapes", "Sine", "Triangle", "Saw", "Square", "PWM", "Harmonics", "Formant", "Sync"]
TABLE_HINTS = ["the patch's own", "sine to saw", "pure", "soft", "bright", "hollow", "narrowing pulse", "adds partials",
               "vowels A-U", "hard sync"]
NUM_TABLES = len(TABLE_KINDS)
MAX_USER_TABLES = 64                       # 1.4: Osc Table choices = the 10 built-in tables + 64 WAV slots
NUM_TABLE_CHOICES = NUM_TABLES + MAX_USER_TABLES
def panel_on(k):
    return "IndexedEnabling/%d/%d/Parameter %d" % (k, NUM_PANELS, PI["Panel"])
PK = {p["name"]: p for p in PARAMS}

W, H = 1280, 628
# ------------------------------------------------------------------------------------------------ palette (from the mockup)
BG = (14, 16, 19)
PANEL, BORDER = (23, 26, 31), (38, 43, 51)
WELL, WELL_EDGE, GRID = (11, 13, 16), (34, 38, 45), (28, 32, 38)
TEXT, LABEL, MUTED = (232, 236, 241), (174, 182, 192), (154, 163, 174)
TRACK, CAP, CAP_EDGE = (44, 50, 59), (34, 39, 46), (52, 59, 69)
ACC = {"mint": (94, 230, 184), "blue": (127, 178, 255), "amber": (255, 179, 92), "pink": (233, 138, 242),
       "violet": (181, 156, 255), "white": (242, 245, 248), "coral": (255, 138, 155), "teal": (102, 214, 230)}
OSC_ACC = ["mint", "blue", "amber"]

# Choice lists the plugin uses (must match src/Warpline.cpp exactly: they become replacementStrings).
FILTER_MODELS = ["Analog", "Dirty", "Ladder", "Digital", "Diode", "Formant", "Comb", "Phaser"]
DIST_TYPES = ["Soft Clip", "Hard Clip", "Linear Fold", "Sine Fold", "Bit Crush", "Down Sample"]
DELAY_TIMES = ["4/1", "2/1", "1/1", "1/2", "1/4", "1/8", "1/16", "1/32", "1/64"]
def warp_names(o):
    a, b = (2, 3) if o == 1 else ((1, 3) if o == 2 else (1, 2))
    return ["None", "Sync", "Formant", "Quantize", "Bend", "Squeeze", "Pulse", f"FM <- Osc {a}", f"FM <- Osc {b}",
            "FM <- Sample", f"RM <- Osc {a}", f"RM <- Osc {b}", "RM <- Sample"]
TYPE_CODES = ["AR", "BS", "BL", "BR", "DY", "FX", "KY", "LD", "PD", "PC", "PL", "RH", "ST", "VX", "SY"]
TYPE_NAMES = ["Arp", "Bass", "Bell", "Brass", "Dreamy", "FX", "Keys", "Lead", "Pad", "Perc", "Pluck", "Rhodes", "Strings", "Vocal", "Other"]
CATEGORIES = ["ALL"] + [f"{c} {n}" for c, n in zip(TYPE_CODES, TYPE_NAMES)]
CHOICES = {"Category": CATEGORIES, "F1 Model": FILTER_MODELS, "F2 Model": FILTER_MODELS, "Dist Type": DIST_TYPES, "Delay Time": DELAY_TIMES,
           "Quality": ["Eco", "High"], "Osc1 Warp Mode": warp_names(1), "Osc2 Warp Mode": warp_names(2), "Osc3 Warp Mode": warp_names(3)}


def argb(rgb, a=255):
    return "%02x%02x%02x%02x" % (a, rgb[0], rgb[1], rgb[2])


def font(size, weight="SemiBold", display=False):
    fam = "InterDisplay" if display else "Inter"
    for cand in (f"/usr/share/fonts/opentype/inter/{fam}-{weight}.otf", f"/usr/share/fonts/opentype/inter/Inter-{weight}.otf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(cand):
            return ImageFont.truetype(cand, size)
    return ImageFont.load_default()


def spaced(d, xy, text, f, fill, spacing=1.5, anchor="l"):
    """Letter-spaced text. anchor l = left, c = centre, r = right (x); y is the top."""
    widths = [d.textlength(ch, font=f) for ch in text]
    total = sum(widths) + spacing * max(0, len(text) - 1)
    x, y = xy
    if anchor == "c": x -= total / 2
    elif anchor == "r": x -= total
    for ch, w in zip(text, widths):
        d.text((x, y), ch, font=f, fill=fill)
        x += w + spacing
    return total


def rmask(w, h, r):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
    return m


def glow_line(im, pts, col, width=2, glow=5, alpha=255):
    g = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).line(pts, fill=col + (110,), width=width + glow, joint="curve")
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(glow * 0.7)))
    ImageDraw.Draw(im).line(pts, fill=col + (alpha,), width=width, joint="curve")


# ------------------------------------------------------------------------------------------------ assets
ASSETS = set()
def save(img, name):
    if name not in ASSETS:
        img.save(os.path.join(OUT, name), optimize=True)
        ASSETS.add(name)
    return name


KNOB_FRAMES = 64   # 1.5: was 127. MPC copies every knob strip into RAM on each skin load and never frees it (NOTES), and
                   # 64 steps of 4.2 degrees still read as smooth on the screen; this halves that cost.


def knob_strip(size, acc, bipolar):
    """The mockup's knob: dark track, coloured value arc, flat cap, white pointer. KNOB_FRAMES frames."""
    name = f"knob{size}_{acc}_{'bi' if bipolar else 'uni'}.png"
    if name in ASSETS:
        return name
    S = 3; s = size * S; frames = KNOB_FRAMES
    col = ACC[acc]
    c = s / 2; rt = s * 26 / 64; tw = int(s * 5 / 64)
    rc = s * 17 / 64
    base = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(base)
    d.arc((c - rt, c - rt, c + rt, c + rt), 135, 405, fill=TRACK + (255,), width=tw)
    d.ellipse((c - rc, c - rc, c + rc, c + rc), fill=CAP + (255,), outline=CAP_EDGE + (255,), width=S)
    strip = Image.new("RGBA", (size, size * frames), (0, 0, 0, 0))
    for k in range(frames):
        v = k / (frames - 1)
        fr = base.copy(); fd = ImageDraw.Draw(fr)
        end = 135 + 270 * v
        a0, a1 = (270, end) if bipolar else (135, end)
        if a1 < a0: a0, a1 = a1, a0
        if a1 - a0 > 0.6:
            g = Image.new("RGBA", (s, s), (0, 0, 0, 0))
            ImageDraw.Draw(g).arc((c - rt, c - rt, c + rt, c + rt), a0, a1, fill=col + (90,), width=tw + 3 * S)
            fr.alpha_composite(g.filter(ImageFilter.GaussianBlur(2 * S)))
            fd.arc((c - rt, c - rt, c + rt, c + rt), a0, a1, fill=col + (255,), width=tw)
            for a in (a0, a1):   # round caps
                ra = math.radians(a)
                px, py = c + rt * math.cos(ra) - tw / 2 * 0, c + rt * math.sin(ra)
                q = (rt - tw / 2) if False else rt
                cx_, cy_ = c + (rt - tw / 2 + tw / 2) * math.cos(ra), c + (rt - tw / 2 + tw / 2) * math.sin(ra)
                fd.ellipse((cx_ - tw / 2 + S, cy_ - tw / 2 + S, cx_ + tw / 2 - S, cy_ + tw / 2 - S), fill=col + (255,))
        ang = math.radians(end)
        p0 = (c + math.cos(ang) * s * 6 / 64, c + math.sin(ang) * s * 6 / 64)
        p1 = (c + math.cos(ang) * s * 15 / 64, c + math.sin(ang) * s * 15 / 64)
        fd.line((p0, p1), fill=(232, 236, 241, 255), width=int(2.6 * S))
        for p in (p0, p1):
            fd.ellipse((p[0] - 1.3 * S, p[1] - 1.3 * S, p[0] + 1.3 * S, p[1] + 1.3 * S), fill=(232, 236, 241, 255))
        strip.paste(fr.resize((size, size), Image.LANCZOS), (0, k * size))
    return save(strip, name)


def pill_img(w, h, acc, on, label, r=None):
    """Toggle / segment button in the mockup's style (outlined pill, lit when on)."""
    safe = "".join(ch for ch in label.lower() if ch.isalnum())
    name = f"pill{w}x{h}_{acc}_{'on' if on else 'off'}_{safe}.png"
    if name in ASSETS:
        return name
    S = 3; r = (h // 2) if r is None else r
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    col = ACC[acc]
    if on:
        g = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(g).rounded_rectangle((3 * S, 3 * S, w * S - 3 * S, h * S - 3 * S), r * S, fill=col + (110,))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(2 * S)))
        d.rounded_rectangle((S, S, w * S - S, h * S - S), r * S, fill=col + (255,))
        d.text((w * S / 2, h * S / 2), label, font=font(int(h * 0.44 * S), "Bold"), fill=(11, 31, 24, 255), anchor="mm")
    else:
        d.rounded_rectangle((S, S, w * S - S, h * S - S), r * S, fill=(21, 24, 28, 255), outline=(46, 52, 61, 255), width=S)
        d.text((w * S / 2, h * S / 2), label, font=font(int(h * 0.44 * S), "Bold"), fill=MUTED + (255,), anchor="mm")
    return save(im.resize((w, h), Image.LANCZOS), name)


def arrow_img(left, on, w=44, h=42):
    name = f"arrow_{'l' if left else 'r'}_{'on' if on else 'off'}_{w}x{h}.png"
    if name in ASSETS:
        return name
    S = 3
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if on:
        d.rectangle((0, 0, w * S, h * S), fill=(34, 39, 46, 255))
    cx, cy, k = w * S / 2, h * S / 2, 6 * S
    pts = [(cx + k * 0.55, cy - k), (cx - k * 0.45, cy), (cx + k * 0.55, cy + k)] if left else \
          [(cx - k * 0.55, cy - k), (cx + k * 0.45, cy), (cx - k * 0.55, cy + k)]
    d.line(pts, fill=(197, 204, 213, 255), width=int(2.2 * S), joint="curve")
    return save(im.resize((w, h), Image.LANCZOS), name)


# ---------- wavetable displays (the mockup's 3D frame stack; the lit frame follows WT POS)
WT_W, WT_H = 279, 150
WT_FRAMES = 8
def table_box(p, n, rect, acc):
    """OSC n's table name; a tap opens the big TABLES menu (Panel = PANEL_TABLES1 + n - 1) instead of the small list."""
    x0, y0, x1, y1 = rect
    p.tagbox(rect)
    # 1.5: the name comes from Osc<n> Table Name (MPC reads a choice's names from the skin only at startup, so a WAV
    # picked from the SD card would show "WAV n" until a restart).
    p.add(comp_box(x1 - x0, y1 - y0, acc, False, 12.0, TEXT, show_value=False), f"Osc{n} Table", f"{x0} {y0} {x1 - x0} {y1 - y0}", focusable=False)
    w, h = x1 - x0, y1 - y0
    p.value_label(f"Osc{n} Table Name", f"{x0 + 4} {y0} {w - 8} {h}", argb(TEXT), 12.0)
    p.add(comp_button(clear_img(w, h), clear_img(w, h), PANEL_TABLES1 + n - 1, NUM_PANELS, w, h), "Panel",
          f"{x0} {y0} {w} {h}", focusable=False)
    p.slot(f"Osc{n} Table", None)


def table_tile_img(w, h, acc, on, t):
    name = f"ttile_{w}x{h}_{acc}_{t}_{'on' if on else 'off'}.png"
    if name in ASSETS:
        return name
    S = 2
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    col = ACC[acc]
    d.rounded_rectangle((S, S, w * S - S, h * S - S), 16 * S, fill=(30, 44, 42, 255) if on else (21, 24, 28, 255),
                        outline=col + (255,) if on else (52, 59, 69, 255), width=(3 if on else 1) * S)
    # a small picture of the wave (Patch: a question of the patch, so three faint lines)
    gx0, gy0, gx1, gy1 = 18 * S, 16 * S, w * S - 18 * S, int(h * 0.56) * S
    kind = TABLE_KINDS[t]
    ks = [0.0, 0.5, 1.0] if kind not in (None, "sine", "tri", "sawpure", "square") else [0.0]
    for j, k in enumerate(ks):
        pts = []
        for i in range(97):
            x = i / 96
            v = wave_value(kind or "saw", k, x) if kind else math.sin(2 * math.pi * x) * (0.3 + 0.3 * j)
            pts.append((gx0 + (gx1 - gx0) * x, (gy0 + gy1) / 2 - v * (gy1 - gy0) / 2 * 0.9))
        a = 255 if j == len(ks) - 1 else 110
        d.line(pts, fill=(col if kind else MUTED) + (a,), width=int(2.5 * S), joint="curve")
    d.text((w * S / 2, h * S * 0.72), TABLE_NAMES[t], font=font(22 * S, "Bold", display=True), fill=TEXT + (255,), anchor="mm")
    d.text((w * S / 2, h * S * 0.88), TABLE_HINTS[t], font=font(12 * S), fill=MUTED + (255,), anchor="mm")
    return save(im.resize((w, h), Image.LANCZOS), name)


def genre_tile_img(w, h, on, g):
    name = f"gtile_{w}x{h}_{g}_{'on' if on else 'off'}.png"
    if name in ASSETS:
        return name
    S = 2
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    col = ACC[GENRE_ACC[g]]
    d.rounded_rectangle((S, S, w * S - S, h * S - S), 16 * S, fill=(30, 44, 42, 255) if on else (21, 24, 28, 255),
                        outline=col + (255,) if on else (52, 59, 69, 255), width=(3 if on else 1) * S)
    d.rounded_rectangle((18 * S, 18 * S, 58 * S, 24 * S), 3 * S, fill=col + (255,))
    words = GENRES[g].split(" / ")
    y = h * S * (0.44 if len(words) == 1 else 0.36)
    for j, wd in enumerate(words):
        d.text((w * S / 2, y + j * 26 * S), wd.upper() if j == 0 else "/ " + wd.upper(), font=font((24 if j == 0 else 18) * S, "Bold", display=True),
               fill=TEXT + (255,) if j == 0 else MUTED + (255,), anchor="mm")
    d.text((w * S / 2, h * S * 0.86), GENRE_HINTS[g], font=font(12 * S), fill=MUTED + (255,), anchor="mm")
    return save(im.resize((w, h), Image.LANCZOS), name)


def genres_panel(p):
    """The GENRE menu: ten big tiles on Genre (All + 9). A pick filters every list and the arrows, then the menu closes."""
    inv, y0 = panel_shell(p, PANEL_GENRES, "GENRE", "mint", "TAP ONE TO SHOW ONLY THOSE PATCHES")
    tw, th, gap = 238, 148, 12   # 5 x 3 since 1.5 (13 tiles; 4 x 3 in 1.3-1.4)
    x_start = (W - (5 * tw + 4 * gap)) // 2
    for g in range(len(GENRES)):
        x = x_start + (g % 5) * (tw + gap); y = y0 + 62 + (g // 5) * (th + gap)
        p.add(comp_button(genre_tile_img(tw, th, True, g), genre_tile_img(tw, th, False, g), g, len(GENRES), tw, th),
              "Genre", f"{x} {y} {tw} {th}", focusable=False, inv=inv)


def picker_box(p, pname, panel, rect, acc, size=12.0, colour=None, inv=None):
    """A value box that opens one of the big tap menus (Panel = panel) instead of the MPC's small list."""
    x0, y0, x1, y1 = rect
    w, h = x1 - x0, y1 - y0
    p.add(comp_box(w, h, acc, False, size, colour or TEXT), pname, f"{x0} {y0} {w} {h}", focusable=False, inv=inv)
    p.add(comp_button(clear_img(w, h), clear_img(w, h), panel, NUM_PANELS, w, h), "Panel", f"{x0} {y0} {w} {h}",
          focusable=False, inv=inv)


def tables_panel(p):
    """The big wavetable menu, one per oscillator: ten tiles, tap one to pick it (the plugin then closes the menu)."""
    for o in range(3):
        n = o + 1; acc = OSC_ACC[o]
        inv, y0 = panel_shell(p, PANEL_TABLES1 + o, f"OSC {n} WAVETABLE", acc, "TAP ONE")
        tw, th, gap = 232, 230, 13
        x_start = (W - (5 * tw + 4 * gap)) // 2
        for t in range(NUM_TABLES):
            x = x_start + (t % 5) * (tw + gap); y = y0 + 66 + (t // 5) * (th + gap)
            p.add(comp_button(table_tile_img(tw, th, acc, True, t), table_tile_img(tw, th, acc, False, t), t, NUM_TABLE_CHOICES, tw, th),
                  f"Osc{n} Table", f"{x} {y} {tw} {th}", focusable=False, inv=inv)
        # 1.4: your own WAVs (<drive>/Warpline/Wavetables): previous / next, and the picked table's name.
        # 1.5: narrower, to make room for SD CARD, which opens the browser for any WAV on the card.
        bx = 410
        p.add(comp_arrow(True, 44, 38), f"Osc{n} WAV Prev", f"{bx} {y0 + 12} 44 38", focusable=False, inv=inv)
        p.image_inv(wav_box_img(360, 38, acc), f"{bx + 50} {y0 + 12} 360 38", inv)
        p.value_label(f"Osc{n} Table Name", f"{bx + 172} {y0 + 12} 232 38", argb(TEXT), 16.0, "left verticallyCentred", inv=inv, style="Bold")
        p.add(comp_arrow(False, 44, 38), f"Osc{n} WAV Next", f"{bx + 416} {y0 + 12} 44 38", focusable=False, inv=inv)
        sd = pill_img(230, 38, acc, True, "BROWSE SD CARD")
        p.add(comp_button(sd, sd, PANEL_FILES1 + o, NUM_PANELS, 230, 38), "Panel", f"{bx + 476} {y0 + 12} 230 38", focusable=False, inv=inv)


def files_panel(p):
    """1.5: the SD card browser, one per oscillator (Panel = PANEL_FILES1 + o). Folders first, then WAVs; a tap on a
    folder opens it, a tap on a WAV loads it into that oscillator as a wavetable (the menu stays open to try others).
    The rows' text, the folder and the info line come from the plugin (File Row N, File Path, File Info)."""
    for o in range(3):
        n = o + 1; acc = OSC_ACC[o]
        inv, y0 = panel_shell(p, PANEL_FILES1 + o, f"OSC {n}  SD CARD", acc, "TAP A WAV TO LOAD IT")
        # WAV BARS (experimental): draw your WAV's real shape in the oscillator display
        p.image_inv(bars_label_img(acc), f"470 {y0 + 12} 110 38", inv)
        key, sw, sh = comp_seg(["OFF", "ON"], 62, 38, 6, acc)
        p.add(key, "WAV Bars", f"584 {y0 + 12} {sw} {sh}", focusable=False, inv=inv)
        # header: what OSC n plays now
        p.image_inv(now_box_img(330, 38, acc), f"{W - 512} {y0 + 12} 330 38", inv)
        p.value_label(f"Osc{n} Table Name", f"{W - 450} {y0 + 12} 262 38", argb(TEXT), 15.0, "left verticallyCentred", inv=inv, style="Bold")
        # folder bar: BACK, the folder, the info line
        y = y0 + 64
        back = pill_img(130, 48, acc, True, "BACK")
        p.add(comp_button(back, back, 1, 1, 130, 48), "File Up", f"32 {y} 130 48", focusable=False, inv=inv)
        p.image_inv(path_bar_img(W - 64 - 146, 48, acc), f"178 {y} {W - 64 - 146} 48", inv)
        p.value_label("File Path", f"196 {y} 640 48", argb(ACC[acc]), 19.0, "left verticallyCentred", inv=inv, style="Bold")
        p.value_label("File Info", f"840 {y} {W - 32 - 18 - 840} 48", argb(MUTED), 14.0, "right verticallyCentred", inv=inv)
        # rows, and PREV / NEXT page on the right
        ry0, row_h = y + 62, 50
        rw = W - 64 - 132
        for r in range(FILE_ROWS):
            ry = ry0 + r * row_h
            p.entries.append(G.entry(f"file outline {o} {r}", "Image", G.obj(("version", 2), ("imageType", "Regular"), ("colour", "0"), ("image", row_outline_img(rw, row_h - 8))),
                                     f"32 {ry + 4} {rw} {row_h - 8}", "No", "Hide", "Always", invalidating=inv))
            p.add(comp_row(rw, row_h - 8, argb(TEXT), 19.0), "File Row %d" % (r + 1), f"32 {ry + 4} {rw} {row_h - 8}", focusable=False, inv=inv)
        ph = (FILE_ROWS * row_h - 12) // 2
        up = page_btn_img(116, ph, acc, True); dn = page_btn_img(116, ph, acc, False)
        p.add(comp_button(up, up, 1, 1, 116, ph), "File Page Up", f"{W - 32 - 116} {ry0 + 4} 116 {ph}", focusable=False, inv=inv)
        p.add(comp_button(dn, dn, 1, 1, 116, ph), "File Page Down", f"{W - 32 - 116} {ry0 + 4 + ph + 4} 116 {ph}", focusable=False, inv=inv)


def page_btn_img(w, h, acc, up):
    """1.5: the SD card browser's tall PREV / NEXT page buttons: a chevron and a small word."""
    name = f"pagebtn_{w}x{h}_{acc}_{'up' if up else 'down'}.png"
    if name in ASSETS:
        return name
    S = 3; col = ACC[acc]
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((S, S, w * S - S, h * S - S), 14 * S, fill=(21, 24, 28, 255), outline=col + (255,), width=2 * S)
    cx, cy, a = w * S / 2, h * S / 2 - 14 * S, 18 * S
    pts = [(cx - a, cy + a / 2), (cx, cy - a / 2), (cx + a, cy + a / 2)] if up else [(cx - a, cy - a / 2), (cx, cy + a / 2), (cx + a, cy - a / 2)]
    d.line(pts, fill=col + (255,), width=5 * S, joint="curve")
    spaced(d, (cx, cy + 26 * S), "PREV" if up else "NEXT", font(15 * S, "Bold"), col, spacing=2 * S, anchor="c")
    return save(im.resize((w, h), Image.LANCZOS), name)


def bars_label_img(acc):
    name = f"barslabel_{acc}.png"
    if name in ASSETS:
        return name
    im = Image.new("RGBA", (110, 38), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    spaced(d, (4, 8), "WAV BARS", font(11, "SemiBold"), LABEL, spacing=1.5)
    spaced(d, (4, 23), "EXPERIMENT", font(9, "Medium"), MUTED, spacing=1.2)
    return save(im, name)


def now_box_img(w, h, acc):
    """1.5: the NOW PLAYING strip in an SD card browser's header."""
    name = f"nowbox_{w}x{h}_{acc}.png"
    if name in ASSETS:
        return name
    S = 3
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((S, S, w * S - S, h * S - S), 10 * S, fill=(19, 22, 26, 255), outline=ACC[acc] + (255,), width=S)
    spaced(d, (14 * S, h * S / 2 - 7 * S), "NOW", font(11 * S, "SemiBold"), ACC[acc], spacing=2 * S)
    return save(im.resize((w, h), Image.LANCZOS), name)


def path_bar_img(w, h, acc):
    """1.5: the folder bar behind File Path and File Info."""
    name = f"pathbar_{w}x{h}_{acc}.png"
    if name in ASSETS:
        return name
    S = 2
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((S, S, w * S - S, h * S - S), 12 * S, fill=(19, 22, 26, 255), outline=(46, 52, 61, 255), width=S)
    return save(im.resize((w, h), Image.LANCZOS), name)


def wav_box_img(w, h, acc):
    """1.4: the YOUR WAVS strip in a TABLES menu's header."""
    name = f"wavbox_{w}x{h}_{acc}.png"
    if name in ASSETS:
        return name
    S = 3
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((S, S, w * S - S, h * S - S), 10 * S, fill=(19, 22, 26, 255), outline=ACC[acc] + (255,), width=S)
    spaced(d, (14 * S, h * S / 2 - 7 * S), "YOUR WAVS", font(11 * S, "SemiBold"), ACC[acc], spacing=2 * S)
    return save(im.resize((w, h), Image.LANCZOS), name)


def cpu_dot_img(size, rating):
    """1.4: a list row's CPU mark: 1 light (mint), 2 medium (amber), 3 heavy (coral)."""
    name = f"cpudot_{size}_{rating}.png"
    if name in ASSETS:
        return name
    col = {1: ACC["mint"], 2: ACC["amber"], 3: ACC["coral"]}[rating]
    S = 4
    im = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bars = 3
    bw = size * S // 4
    for k in range(bars):   # a little meter: 1, 2 or 3 bars lit
        hgt = int(size * S * (0.4 + 0.3 * k))
        x = k * (bw + bw // 2)
        lit = k < rating
        d.rounded_rectangle((x, size * S - hgt, x + bw, size * S - 1), bw // 3, fill=(col + (255,)) if lit else (52, 59, 69, 255))
    return save(im.resize((size, size), Image.LANCZOS), name)


def user_chip_img(w, h):
    name = f"userchip_{w}x{h}.png"
    if name in ASSETS:
        return name
    S = 3
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((S, S, w * S - S, h * S - S), (h // 2) * S, fill=ACC["violet"] + (60,), outline=ACC["violet"] + (255,), width=S)
    d.text((w * S / 2, h * S / 2), "USER", font=font(int(h * 0.5 * S), "Bold"), fill=ACC["violet"] + (255,), anchor="mm")
    return save(im.resize((w, h), Image.LANCZOS), name)


def wave_value(kind, k, t):
    import math as _m
    tri = lambda x: 4 * x if x < 0.25 else (2 - 4 * x if x < 0.75 else 4 * x - 4)
    if kind == "shapes":    # sine > saturated sine > triangle > square > pulse > saw
        seq = [lambda x: _m.sin(2 * _m.pi * x), lambda x: _m.tanh(2.5 * _m.sin(2 * _m.pi * x)) / _m.tanh(2.5), tri,
               lambda x: 1.0 if x < 0.5 else -1.0, lambda x: 1.0 if x < 0.2 else -1.0, lambda x: 1 - 2 * x]
        return seq[min(5, int(round(k * 5)))](t)
    if kind == "sine":
        return _m.sin(2 * _m.pi * t)
    if kind == "tri":
        return tri(t)
    if kind == "sawpure":
        return 1 - 2 * t
    if kind == "square":
        return 0.85 if t < 0.5 else -0.85
    if kind == "pwm":
        return 0.85 if t < 0.5 - 0.46 * k else -0.85
    if kind == "harm":
        n = 1 + 15 * k
        v = sum(max(0.0, min(1.0, n - (h - 1))) * _m.sin(2 * _m.pi * h * t) / h for h in range(1, 17))
        return v * 0.7
    if kind == "formant":
        f = 3 + 6 * k
        return _m.sin(2 * _m.pi * t * f) * (0.5 - 0.5 * _m.cos(2 * _m.pi * t)) * 0.9
    if kind == "sync":
        ph = (t * (1 + 6 * k)) % 1.0
        return 0.85 * (1 - 2 * ph)
    if kind == "saw":
        return (1 - k) * math.sin(2 * math.pi * t) + k * (1 - 2 * t)
    if kind == "wav":   # 1.5: the picture for your own WAVs: an uneven, sample-like wave that changes along the table
        return 0.8 * (0.55 * _m.sin(2 * _m.pi * t) + 0.3 * _m.sin(2 * _m.pi * (3 + 2 * k) * t + 1.3 * k)
                      + 0.2 * _m.sin(2 * _m.pi * (7 + 5 * k) * t + 0.4) * (1 - t) + 0.12 * _m.sin(2 * _m.pi * 17 * t) * k)
    if kind == "vox":
        return math.sin(2 * math.pi * t) * (0.55 + 0.45 * math.sin(2 * math.pi * t * (2 + k * 6)))
    return math.sin(2 * math.pi * t + k * 1.6 * math.sin(2 * math.pi * t))


def bar_strip(w, h, acc, frames=33):
    """1.5 (experimental): one bar of WAV Bars: frame i draws from the middle line to height i / (frames - 1)."""
    name = f"bar_{w}x{h}_{acc}.png"
    if name in ASSETS:
        return name
    col = ACC[acc]
    strip = Image.new("RGBA", (w, h * frames), (0, 0, 0, 0))
    for i in range(frames):
        v = i / (frames - 1)
        fr = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(fr)
        mid = h / 2; y = (1 - v) * (h - 4) + 2
        top, bot = sorted((mid, y))
        d.rectangle((0, top, w - 1, max(top + 1, bot)), fill=col + (230,))
        strip.paste(fr, (0, i * h))
    return save(strip, name)


def wave_bars(p, osc, rect, acc, gate=None):
    """1.5 (experimental): the WAV's shape as WAVE_BARS bars (OscN Bar 1-32), over a dark cover, while WAV Bars is On."""
    x0, y0, x1, y1 = rect
    inv = (gate or []) + [wav_on(osc), BARS_ON]
    cover = f"barcover_{x1 - x0 - 6}x{y1 - y0 - 6}.png"
    if cover not in ASSETS:
        im = Image.new("RGBA", (x1 - x0 - 6, y1 - y0 - 6), WELL + (255,)); d = ImageDraw.Draw(im)
        d.line((0, im.size[1] // 2, im.size[0], im.size[1] // 2), fill=GRID + (255,), width=1)
        spaced(d, (8, 6), "YOUR WAV", font(10, "Bold"), ACC[acc], spacing=2)
        save(im, cover)
    p.image_inv(cover, f"{x0 + 3} {y0 + 3} {x1 - x0 - 6} {y1 - y0 - 6}", inv)
    pad = 10
    bw_total = (x1 - x0 - 2 * pad) / WAVE_BARS
    bw = max(2, int(bw_total) - 2)
    bh = y1 - y0 - 28
    img = bar_strip(bw, bh, acc)
    for b in range(WAVE_BARS):
        bx = int(x0 + pad + b * bw_total)
        p.strip(img, f"{bx} {y0 + 20} {bw} {bh}", 33, f"Osc{osc} Bar {b + 1}", inv=inv)


def wt_strip(kind, acc, frames=48):
    name = f"wt_{kind}_{acc}.png" if frames == 48 else f"wt_{kind}_{acc}_{frames}.png"
    if name in ASSETS:
        return name
    S = 2; w, h = WT_W * S, WT_H * S
    col = ACC[acc]
    def frame_pts(f, frac=None):
        k = f / (WT_FRAMES - 1) if frac is None else frac
        pos = f if frac is None else frac * (WT_FRAMES - 1)
        ox = (10 + pos * 6) * S; base = (104 - pos * 9) * S
        return [(ox + (i / 63) * (w - 70 * S), base - wave_value(kind, k, i / 63) * 26 * S) for i in range(64)]
    stack = Image.new("RGBA", (w, h), (0, 0, 0, 0)); sd = ImageDraw.Draw(stack)
    for f in reversed(range(WT_FRAMES)):
        sd.line(frame_pts(f), fill=(58, 65, 76, 255), width=S, joint="curve")
    strip = Image.new("RGBA", (WT_W, WT_H * frames), (0, 0, 0, 0))
    for n in range(frames):
        frac = n / (frames - 1) if frames > 1 else 0.0
        fr = stack.copy()
        pts = frame_pts(None, frac)
        base = (104 - frac * (WT_FRAMES - 1) * 9) * S
        fill = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(fill).polygon(pts + [(pts[-1][0], base), (pts[0][0], base)], fill=col + (34,))
        fr.alpha_composite(fill)
        glow_line(fr, pts, col, width=int(2.2 * S), glow=4 * S)
        if kind == "wav":   # 1.5: say whose table it is
            spaced(ImageDraw.Draw(fr), (8 * S, 6 * S), "YOUR WAV", font(10 * S, "Bold"), col, spacing=2 * S)
        strip.paste(fr.resize((WT_W, WT_H), Image.LANCZOS), (0, n * WT_H))
    return save(strip, name)


# ---------- filter displays (follow cutoff; one image set per filter-model family)
FLT_W, FLT_H = 279, 150
MODEL_FAMILY = ["lp", "lp", "lp", "lp", "lp", "formant", "comb", "phaser"]
def filter_strip(fam, acc, frames=48):
    name = f"flt_{fam}_{acc}.png"
    if name in ASSETS:
        return name
    S = 2; w, h = FLT_W * S, FLT_H * S
    col = ACC[acc]
    fs = np.exp(np.linspace(np.log(20), np.log(20000), 240))
    grid = Image.new("RGBA", (w, h), (0, 0, 0, 0)); gd = ImageDraw.Draw(grid)
    for x in (0.25, 0.5, 0.75):
        gd.line((x * w, 0, x * w, h), fill=GRID + (255,), width=S)
    for y in (0.33, 0.66):
        gd.line((0, y * h, w, y * h), fill=GRID + (255,), width=S)
    strip = Image.new("RGBA", (FLT_W, FLT_H * frames), (0, 0, 0, 0))
    for n in range(frames):
        note = 8 + 128 * n / (frames - 1)                # Vital cutoff is a MIDI note, 8 .. 136
        fc = 440 * 2 ** ((note - 69) / 12)
        x = fs / fc
        if fam == "lp":
            q = 1.4
            mag = 1 / np.sqrt((1 - x ** 2) ** 2 + (x / q) ** 2); mag = mag ** 2
        elif fam == "formant":
            mag = 0.25 + sum(a / np.sqrt((1 - (fs / (fc * m)) ** 2) ** 2 + (fs / (fc * m) / 6) ** 2) for m, a in ((1, 1.0), (2.3, 0.6), (3.6, 0.35))) * 0.5
        elif fam == "comb":
            mag = 1 + 0.8 * np.cos(2 * np.pi * fs / max(fc, 30))
            mag = np.maximum(mag, 0.05)
        else:
            mag = np.ones_like(fs)
            for m in (1, 2.2, 3.7):
                mag *= np.abs(1 - (fs / (fc * m)) ** 2) / np.sqrt((1 - (fs / (fc * m)) ** 2) ** 2 + (fs / (fc * m) / 2.5) ** 2)
            mag = np.maximum(mag, 0.03)
        db = 20 * np.log10(np.maximum(mag, 1e-4))
        yv = np.clip(0.46 - db / 52, 0.03, 0.98)
        pts = [(i / (len(fs) - 1) * (w - 1), yv[i] * h) for i in range(len(fs))]
        fr = grid.copy()
        ImageDraw.Draw(fr).polygon(pts + [(w, h), (0, h)], fill=col + (36,))
        glow_line(fr, pts, col, width=int(2.2 * S), glow=4 * S)
        strip.paste(fr.resize((FLT_W, FLT_H), Image.LANCZOS), (0, n * FLT_H))
    return save(strip, name)


# ---------- static effect icons for the FX page wells
def fx_icon(kind, acc, w=279, h=110):
    name = f"fx_{kind}_{acc}.png" if (w, h) == (279, 110) else f"fx_{kind}_{acc}_{w}x{h}.png"
    if name in ASSETS:
        return name
    S = 2; W_, H_ = w * S, h * S
    col = ACC[acc]
    im = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cy = H_ / 2
    d.line((0, cy, W_, cy), fill=GRID + (255,), width=S)
    if kind == "dist":
        pts = [(x, cy - math.tanh(3.2 * math.sin(2 * math.pi * x / W_ * 2)) * H_ * 0.32) for x in range(0, W_, 2)]
        ghost = [(x, cy - math.sin(2 * math.pi * x / W_ * 2) * H_ * 0.32) for x in range(0, W_, 2)]
        d.line(ghost, fill=(58, 65, 76, 255), width=S)
        glow_line(im, pts, col, width=int(2.2 * S), glow=4 * S)
    elif kind == "delay":
        for i in range(6):
            x = W_ * (0.08 + i * 0.15); a = 1.0 * (0.68 ** i)
            hh = H_ * 0.38 * a
            d.rounded_rectangle((x - 5 * S, cy - hh, x + 5 * S, cy + hh), 4 * S, fill=col + (int(255 * (0.35 + 0.65 * a)),))
    elif kind == "reverb":
        rng = np.random.RandomState(3)
        for x in range(0, W_, 3):
            t = x / W_
            env = math.exp(-3.4 * t) * (1 - math.exp(-40 * t))
            hh = H_ * 0.40 * env * (0.6 + 0.4 * rng.rand())
            d.line((x, cy - hh, x, cy + hh), fill=col + (int(80 + 150 * env),), width=S)
    else:   # chorus / phaser: two drifting voices
        for k, (ph, a) in enumerate(((0.0, 255), (0.9, 150))):
            pts = [(x, cy - math.sin(2 * math.pi * x / W_ * 3 + ph + 0.6 * math.sin(2 * math.pi * x / W_)) * H_ * 0.3) for x in range(0, W_, 2)]
            if k == 0:
                glow_line(im, pts, col, width=int(2.2 * S), glow=4 * S)
            else:
                d.line(pts, fill=col + (a,), width=S)
    return save(im.resize((w, h), Image.LANCZOS), name)


# ------------------------------------------------------------------------------------------------ TUI components
DEFS = {}


def lbl(kind, colour, size, just="horizontallyCentred verticallyCentred", style="SemiBold", text=None, handle="Data", fontname="Titillium Web"):
    pairs = [("version", 1),
             ("textStyle", G.obj(("version", 1), ("font", G.obj(("version", 1), ("name", fontname), ("style", style), ("height", float(size)))),
                                 ("colour", colour), ("justification", just), ("case", "Original"))),
             ("type", kind), ("handleName", handle)]
    if text is not None:
        pairs.append(("text", text))
    return G.Obj(pairs)


def focus(acc, w, h, r=None):
    return G.entry("focus", "Focus", G.obj(("version", 1), ("backgroundColour", "12ffffff"), ("outlineColour", argb(ACC[acc])),
                                           ("backgroundInset", 2.0), ("outlineThickness", 1.5)), f"0 0 {w} {h}", "No", "Show", "WhenFocussed")


def clear_strip(w, h, frames=2):
    name = f"clearstrip_{w}x{h}.png"
    if name not in ASSETS:
        save(Image.new("RGBA", (w, h * frames), (0, 0, 0, 0)), name)
    return name


def hdrag_knob(w, h, image=None, frames=2):
    """Horizontal drag area: a film-strip Knob with dragOrientation Horizontal, the horizontal slider that works on
    MPC hardware (mpc-vst-plugins docs/SDK-PORTING.md). A Slider (ColourBar) did not drag on a Live III
    (2026-11-19). See-through unless an image strip is given. Keep it the component's last child: touch goes there."""
    data = G.obj(("version", 5), ("knobType", "FilmStrip"), ("filmStrip", image or clear_strip(w, h, frames)), ("numFrames", frames),
                 ("invert", False), ("dragOrientation", "Horizontal"), ("handleName", "Data"))
    return G.entry("drag", "Knob", data, f"0 0 {w} {h}", "No", "Show", "Always")


def slider_bar(w, h):
    return hdrag_knob(w, h)


KNOB_W = 72          # component width; the knob image is centred in it
def comp_knob(size, acc, bi, vsize=15.0, vy=None):
    """vsize / vy: the value text's height and top (1.5 BIG knobs use bigger text, lower down)."""
    vy = size + 16 if vy is None else vy
    vh = int(vsize + 3)
    W_ = max(KNOB_W, size + 16); H_ = vy + vh
    key = f"knob{size}_{acc}_{'bi' if bi else 'uni'}" + ("" if vsize == 15.0 else f"_v{int(vsize)}")
    if key not in DEFS:
        img = knob_strip(size, acc, bi)
        kid = [focus(acc, W_, H_),
               G.entry("knob", "Knob", G.knob_filmstrip_data(img, KNOB_FRAMES), f"{(W_ - size) // 2} 0 {size} {size}", "No", "Show", "Always"),
               G.entry("value", "Label", lbl("Value", argb(TEXT), vsize), f"0 {vy} {W_} {vh}", "No", "Show", "Always")]
        DEFS[key] = G.component_definition(G.control_actions("knob overlay bipolar" if bi else "knob overlay"), kid, "00000000")
    return key, W_, H_


def comp_box(w, h, acc, menu, size=15.0, colour=None, show_value=True):
    key = f"box{'M' if menu else 'K'}_{w}x{h}_{acc}_{int(size)}" + ("" if show_value else "_blank")
    if key not in DEFS:
        kid = [focus(acc, w, h)]
        if show_value:   # 1.4: the PATCH boxes show the Patch Name parameter on top instead
            kid.append(G.entry("value", "Label", lbl("Value", argb(colour or ACC[acc]), size), f"6 0 {w - 12} {h}", "No", "Show", "Always"))
        kid.append(slider_bar(w, h))
        # Menu boxes (Patch, Type) open no overlay on double-tap: the MPC's menu shows plugin lists
        # without text, so the PATCH page has its own list instead.
        # Menu boxes (Patch, Type) open no overlay at all (no double-tap, no Enter): the MPC's menu shows
        # plugin lists without text, so the PATCH page has its own list instead.
        acts = [G.action("Mouse Down", "Q-Link", "Data", "")] if menu else G.control_actions("knob overlay")
        DEFS[key] = G.component_definition(acts, kid, "00000000")
    return key


def comp_toggle(acc, w, h, label):
    key = f"tgl_{acc}_{w}x{h}_{label}"
    if key not in DEFS:
        kid = [focus(acc, w, h), G.entry("toggle", "Button", G.button_data(pill_img(w, h, acc, True, label), pill_img(w, h, acc, False, label), 1, 1),
                                         f"0 0 {w} {h}", "No", "Show", "Always")]
        DEFS[key] = G.component_definition(G.control_actions("menu overlay", double_click=False), kid, "00000000")
    return key


def comp_seg(labels, bw, bh, gap, acc):
    n = len(labels)
    key = f"seg_{acc}_{bw}x{bh}_" + "_".join("".join(c for c in l.lower() if c.isalnum()) for l in labels)
    w = n * bw + (n - 1) * gap
    if key not in DEFS:
        kid = [focus(acc, w, bh)]
        for i, l in enumerate(labels):
            kid.append(G.entry(f"seg {i}", "Button", G.button_data(pill_img(bw, bh, acc, True, l, r=7), pill_img(bw, bh, acc, False, l, r=7), i, n),
                               f"{i * (bw + gap)} 0 {bw} {bh}", "No", "Show", "Always"))
        DEFS[key] = G.component_definition(G.control_actions("menu overlay", double_click=False), kid, "00000000")
    return key, w, bh


def comp_arrow(left, w=44, h=42):
    key = f"arrow{'L' if left else 'R'}{w}x{h}"
    if key not in DEFS:
        kid = [G.entry("btn", "Button", G.button_data(arrow_img(left, True, w, h), arrow_img(left, False, w, h), 1, 1), f"0 0 {w} {h}", "No", "Show", "Always")]
        DEFS[key] = G.component_definition([G.action("Mouse Down", "Q-Link", "Data", "")], kid, "00000000")
    return key


def row_img(w, h, on):
    """List row background: invisible, or a soft highlight while pressed."""
    name = f"row_{'on' if on else 'off'}_{w}x{h}.png"
    if name in ASSETS:
        return name
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if on:
        ImageDraw.Draw(im).rounded_rectangle((1, 1, w - 2, h - 2), 7, fill=ACC["mint"] + (60,))
    return save(im, name)


def comp_row(w, h, colour, size):
    """A tappable list row: the parameter's value text (a patch name) over an invisible button."""
    key = f"row_{w}x{h}_{colour}_{int(size)}"
    if key not in DEFS:
        # The button goes last so it sits on top and receives the tap; its images are see-through.
        kid = [G.entry("value", "Label", lbl("Value", colour, size, "left verticallyCentred"), f"16 0 {w - 24} {h}", "No", "Show", "Always"),
               G.entry("btn", "Button", G.button_data(row_img(w, h, True), row_img(w, h, False), 1, 1), f"0 0 {w} {h}", "No", "Show", "Always")]
        DEFS[key] = G.component_definition([G.action("Mouse Down", "Q-Link", "Data", "")], kid, "00000000")
    return key


def comp_row_drag(w, h, gap, colour, size):
    """List row for List Touch = Drag: shows the row's name (Data); touch-down presses the row (Toggle Switch on
    Data); dragging moves a see-through vertical film-strip Knob on the list's drag strip (handle Drag)."""
    key = f"rowdrag_{w}x{h}_{gap}_{colour}_{int(size)}"
    if key not in DEFS:
        knob = G.obj(("version", 5), ("knobType", "FilmStrip"), ("filmStrip", clear_strip(w, h)), ("numFrames", 2),
                     ("invert", False), ("dragOrientation", "Vertical"), ("handleName", "Drag"))
        kid = [G.entry("value", "Label", lbl("Value", colour, size, "left verticallyCentred"), f"16 {gap} {w - 24} {h - 2 * gap}", "No", "Show", "Always"),
               G.entry("drag", "Knob", knob, f"0 0 {w} {h}", "No", "Show", "Always")]
        DEFS[key] = G.component_definition([G.action("Mouse Down", "Toggle Switch", "Data", "")], kid, "00000000")
    return key


def comp_button(on_img, off_img, button_id, group_size, w, h, hide_qlinks=False):
    """A plain button (no focus) that sets its parameter to choice button_id of group_size. hide_qlinks (1.6): a
    version-4 component with hideQLinkBounds, so MPC draws no Q-Link column highlight while it is shown (used for
    the full-screen blockers of the panels, the browser and BIG, which cover the page's Q-Link columns)."""
    key = f"btn_{on_img}_{off_img}_{button_id}of{group_size}" + ("_hq" if hide_qlinks else "")
    if key not in DEFS:
        kid = [G.entry("btn", "Button", G.button_data(on_img, off_img, button_id, group_size), f"0 0 {w} {h}", "No", "Show", "Always")]
        d = G.component_definition([G.action("Mouse Down", "Q-Link", "Data", "")], kid, "00000000")
        if hide_qlinks:   # key order: version, actions, backgroundData, ignoreMousePresses, disableCoarseDataWheel, hideQLinkBounds, componentsData
            pairs = [(k, 4 if k == "version" else v) for k, v in d]
            at = [k for k, _ in pairs].index("componentsData")
            d = G.Obj(pairs[:at] + [("hideQLinkBounds", True)] + pairs[at:])
        DEFS[key] = d
    return key


def clear_img(w, h):
    name = f"clear_{w}x{h}.png"
    if name not in ASSETS:
        save(Image.new("RGBA", (w, h), (0, 0, 0, 0)), name)
    return name


def row_mark_img(w, h):
    """Background of the list row that holds the playing patch (same squircle, filled and lit)."""
    name = f"rowmark_{w}x{h}.png"
    if name in ASSETS:
        return name
    S = 3
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((S, S, w * S - S, h * S - S), min(h // 2 - 2, 14) * S, fill=(22, 46, 40, 255),
                                         outline=ACC["mint"] + (255,), width=int(1.6 * S))
    return save(im.resize((w, h), Image.LANCZOS), name)


def scroll_strip(w, h, frames=48):
    """Scroll bar: a track with a thumb, one frame per position. Frame 0 = bottom, last = top (value 1 = top)."""
    name = f"scroll_{w}x{h}.png"
    if name in ASSETS:
        return name
    S = 2
    th = max(44, h // 6)
    strip = Image.new("RGBA", (w * S, h * S * frames), (0, 0, 0, 0))
    for f in range(frames):
        y0 = f * h * S
        d = ImageDraw.Draw(strip)
        d.rounded_rectangle((w * S // 2 - 3 * S, y0 + 2 * S, w * S // 2 + 3 * S, y0 + h * S - 2 * S), 3 * S, fill=(38, 43, 51, 255))
        ty = (1 - f / (frames - 1)) * (h - th)
        d.rounded_rectangle((4 * S, y0 + int(ty * S), w * S - 4 * S, y0 + int((ty + th) * S)), 6 * S, fill=ACC["mint"] + (255,))
    return save(strip.resize((w, h * frames), Image.LANCZOS), name)


def comp_vscroll(w, h):
    """Invisible vertical drag area for the scroll bar (drag up = towards the top of the list)."""
    key = f"vscroll_{w}x{h}"
    if key not in DEFS:
        data = G.obj(("version", 2), ("sliderType", "ColourBar"), ("direction", "Vertical"), ("backgroundColour", "00000000"),
                     ("outlineColour", "00000000"), ("valueColour", "00000000"), ("isBipolar", False), ("handleName", "Data"))
        kid = [G.entry("drag", "Slider", data, f"0 0 {w} {h}", "No", "Show", "Always")]
        DEFS[key] = G.component_definition([G.action("Mouse Down", "Q-Link", "Data", "")], kid, "00000000")
    return key


def row_outline_img(w, h):
    """A squircle outline around one list row."""
    name = f"rowline_{w}x{h}.png"
    if name in ASSETS:
        return name
    S = 3
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((S, S, w * S - S, h * S - S), min(h // 2 - 2, 14) * S, fill=(19, 22, 26, 255),
                                         outline=(52, 59, 69, 255), width=int(1.4 * S))
    return save(im.resize((w, h), Image.LANCZOS), name)


def patch_list(p, x, y, w, row_h, rows, size, inv=None, drag="List Drag"):
    """Rows of patch names, each in its own squircle, with a scroll bar on the right; the playing patch's row is
    filled. List Touch = Tap: each row is a button. Drag: each row is a component whose touch-down presses the row
    (Mouse Down -> Toggle Switch on Data) and whose see-through vertical Knob drags the list strip (handle Drag);
    the plugin loads the row only when no drag follows the press (Live III, 2026-11-19: one strip over all rows
    scrolled, but reports only movement, so it can't tell which row was tapped)."""
    sb_w = 34
    rw = w - sb_w - 8
    cur = PI["List Current"]
    gap = 3 if row_h < 44 else 4
    for r in range(rows):
        ry = y + r * row_h
        p.entries.append(G.entry(f"outline {r}", "Image", G.obj(("version", 2), ("imageType", "Regular"), ("colour", "0"), ("image", row_outline_img(rw, row_h - 2 * gap))),
                                 f"{x} {ry + gap} {rw} {row_h - 2 * gap}", "No", "Hide" if inv else "Show", "Always", invalidating=inv))
        p.entries.append(G.entry(f"mark {r}", "Image", G.obj(("version", 2), ("imageType", "Regular"), ("colour", "0"), ("image", row_mark_img(rw, row_h - 2 * gap))),
                                 f"{x} {ry + gap} {rw} {row_h - 2 * gap}", "No", "Hide", "Always",
                                 invalidating=(inv or []) + ["IndexedEnabling/%d/%d/Parameter %d" % (r, NUM_LIST_ROWS + 1, cur)]))
        # USER tag on rows that hold one of your own patches (List User N, set by the plugin), under the touch layers.
        cw_, ch_ = 54, min(22, row_h - 2 * gap - 8)
        p.entries.append(G.entry(f"user {r}", "Image", G.obj(("version", 2), ("imageType", "Regular"), ("colour", "0"), ("image", user_chip_img(cw_, ch_))),
                                 f"{x + rw - cw_ - 10} {ry + (row_h - ch_) // 2} {cw_} {ch_}", "No", "Hide", "Always",
                                 invalidating=(inv or []) + ["IndexedEnabling/1/2/Parameter %d" % PI["List User %d" % (r + 1)]]))
        # 1.4: CPU mark (List CPU N: 1 light .. 3 heavy) at the row's right end; your own patches have none.
        ds = 16
        for k in (1, 2, 3):
            p.entries.append(G.entry(f"cpu {r} {k}", "Image", G.obj(("version", 2), ("imageType", "Regular"), ("colour", "0"), ("image", cpu_dot_img(ds, k))),
                                     f"{x + rw - ds - 14} {ry + (row_h - ds) // 2} {ds} {ds}", "No", "Hide", "Always",
                                     invalidating=(inv or []) + ["IndexedEnabling/%d/4/Parameter %d" % (k, PI["List CPU %d" % (r + 1)])]))
        p.add(comp_row(rw, row_h - 2 * gap, argb(TEXT), size), "List %d" % (r + 1), f"{x} {ry + gap} {rw} {row_h - 2 * gap}",
              focusable=False, inv=(inv or []) + [TOUCH_TAP])
        p.entries.append(G.entry("List %d drag" % (r + 1), comp_row_drag(rw, row_h, gap, argb(TEXT), size), G.obj(("version", 1), ("handleName", "Data")),
                                 f"{x} {ry} {rw} {row_h}", "No", "Hide", "Always",
                                 remap=[("Data", "Parameter %d" % PI["List %d" % (r + 1)]), ("Drag", "Parameter %d" % PI[drag])],
                                 invalidating=(inv or []) + [TOUCH_DRAG]))
    h = rows * row_h
    p.entries.append(G.entry("scroll thumb", "Image", G.obj(("version", 2), ("imageType", "FilmStrip"), ("colour", "0"), ("image", scroll_strip(sb_w, h)),
                                                             ("numFrames", 48), ("handleName", "Parameter %d" % PI["List Scroll"])),
                             f"{x + w - sb_w} {y} {sb_w} {h}", "No", "Hide", "Always", invalidating=inv))
    p.add(comp_vscroll(sb_w + 12, h), "List Scroll", f"{x + w - sb_w - 6} {y} {sb_w + 12} {h}", focusable=True, inv=inv)


def key_img(w, h, label, on):
    name = "key_%dx%d_%s_%s.png" % (w, h, "".join(c for c in label.lower() if c.isalnum()), "on" if on else "off")
    if name in ASSETS:
        return name
    S = 3
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((S, S, w * S - S, h * S - S), 9 * S, fill=(40, 70, 60, 255) if on else (21, 24, 28, 255),
                        outline=ACC["mint"] + (255,) if on else (52, 59, 69, 255), width=int(1.3 * S))
    d.text((w * S / 2, h * S / 2), label, font=font(int((17 if len(label) == 1 else 12) * S), "Bold"), fill=TEXT + (255,), anchor="mm")
    return save(im.resize((w, h), Image.LANCZOS), name)


def star_points(cx, cy, r_out, r_in):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        r = r_out if k % 2 == 0 else r_in
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def star_strip(size):
    """Favourite star: frame 0 = outline, frame 1 = lit."""
    name = f"star_{size}.png"
    if name in ASSETS:
        return name
    S = 4; s = size * S
    strip = Image.new("RGBA", (size, size * 2), (0, 0, 0, 0))
    for f in range(2):
        im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        pts = star_points(s / 2, s / 2 + s * 0.03, s * 0.42, s * 0.18)
        if f:
            g = Image.new("RGBA", (s, s), (0, 0, 0, 0))
            ImageDraw.Draw(g).polygon(pts, fill=ACC["amber"] + (150,))
            im.alpha_composite(g.filter(ImageFilter.GaussianBlur(3 * S)))
            ImageDraw.Draw(im).polygon(pts, fill=ACC["amber"] + (255,))
        else:
            ImageDraw.Draw(im).line(pts + [pts[0]], fill=(120, 128, 140, 255), width=int(1.6 * S), joint="curve")
        strip.paste(im.resize((size, size), Image.LANCZOS), (0, f * size))
    return save(strip, name)


def browser_overlay(p):
    """Full-screen patch browser over any page, shown while Browser = Open (header TYPE / PATCH opens it).
    Left: types. Middle: the list. Right: search keyboard and the favourites view."""
    inv = [BROWSER_OPEN]
    y0 = 64
    bw, bh = W, H - y0
    LX, LW = 300, 476          # list
    KX, KW = 800, W - 32 - 800  # keyboard
    name = "browser_bg.png"
    if name not in ASSETS:
        im = Image.new("RGBA", (bw, bh), BG + (255,)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((12, 4, bw - 12, bh - 12), 14, fill=PANEL, outline=BORDER, width=1)
        spaced(d, (32, 22), "BROWSE PATCHES", font(14, "Bold"), TEXT, spacing=2)
        d.rounded_rectangle((W - 486, 14, W - 196, 54), 12, fill=(17, 20, 24), outline=ACC["mint"], width=1)
        spaced(d, (W - 556, 27), "GENRE", font(11, "SemiBold"), LABEL, spacing=2)
        spaced(d, (32, 58), "TYPE", font(11, "SemiBold"), LABEL, spacing=2)
        spaced(d, (LX, 58), "PATCHES", font(11, "SemiBold"), LABEL, spacing=2)
        d.text((LX + LW, 64), "drag to scroll  ·  tap to load", font=font(11), fill=MUTED, anchor="rm")
        spaced(d, (KX, 58), "SEARCH", font(11, "SemiBold"), LABEL, spacing=2)
        d.rounded_rectangle((KX, 76, KX + KW, 120), 12, fill=(11, 13, 16), outline=ACC["mint"], width=1)
        # magnifier
        d.ellipse((KX + 14, 88, KX + 30, 104), outline=MUTED, width=2); d.line((KX + 28, 102, KX + 35, 109), fill=MUTED, width=3)
        spaced(d, (KX, 420), "SHOW", font(11, "SemiBold"), LABEL, spacing=2)
        spaced(d, (KX, 484), "LIST TOUCH", font(11, "SemiBold"), LABEL, spacing=2)
        d.line((286, 52, 286, bh - 28), fill=BORDER)
        d.line((KX - 12, 52, KX - 12, bh - 28), fill=BORDER)
        save(im, name)
    # Blocker: catches taps on empty parts of the browser so nothing underneath reacts (keeps it open).
    p.add(comp_button(clear_img(bw, bh), clear_img(bw, bh), 1, 2, bw, bh, hide_qlinks=True), "Browser", f"0 {y0} {bw} {bh}", focusable=False, inv=inv)
    p.entries.append(G.entry("browser bg", "Image", G.obj(("version", 2), ("imageType", "Regular"), ("colour", "0"), ("image", name)),
                             f"0 {y0} {bw} {bh}", "No", "Hide", "Always", invalidating=inv))
    p.add(comp_button(close_img(150, 40), close_img(150, 40), 0, 2, 150, 40),
          "Browser", f"{W - 182} {y0 + 14} 150 40", focusable=False, inv=inv)
    # GENRE: opens the genre menu (it draws over the browser)
    picker_box(p, "Genre", PANEL_GENRES, (W - 486, y0 + 14, W - 196, y0 + 54), "mint", 16.0, ACC["mint"], inv=inv)
    # Types: one button per type (ALL + 15), choice buttons on Category
    ty, th = y0 + 76, 29
    for i, c in enumerate(CATEGORIES):
        p.add(comp_button(pill_img(240, th - 3, "mint", True, c, r=8), pill_img(240, th - 3, "mint", False, c, r=8), i, len(CATEGORIES), 240, th - 3),
              "Category", f"32 {ty + i * th} 240 {th - 3}", focusable=False, inv=inv)
    # Patches: 12 rows + scroll bar
    patch_list(p, LX, y0 + 76, LW, 38, NUM_LIST_ROWS, 19.0, inv=inv, drag="List Drag")
    # Search text
    p.value_label("Search", f"{KX + 44} {y0 + 76} {KW - 56} 44", argb(TEXT), 21.0, "left verticallyCentred", inv=inv, style="Bold")
    # Keyboard: A-Z, then SPACE, DEL, CLR (momentary buttons)
    cols, kg = 6, 6
    kw = (KW - (cols - 1) * kg) // cols
    kh = 50
    keys = [chr(ord("A") + i) for i in range(26)] + ["SPACE", "DEL", "CLR"]
    col = row = 0
    for k in keys:
        span = 2 if k == "SPACE" else 1
        if col + span > cols:
            col, row = 0, row + 1
        kx = KX + col * (kw + kg); ky = y0 + 132 + row * (kh + 6)
        w_ = kw * span + kg * (span - 1)
        p.add(comp_button(key_img(w_, kh, k, True), key_img(w_, kh, k, False), 1, 1, w_, kh), "Key " + k, f"{kx} {ky} {w_} {kh}", focusable=False, inv=inv)
        col += span
    # Favourites view and list touch mode
    p.seg_inv("Fav Filter", KX, y0 + 438, ["ALL", "FAVS", "USER", "LIGHT"], "amber", (KW - 24) // 4, 38, 8, inv)
    # 1.4: RANDOM loads a random patch from the list as filtered
    p.add(comp_button(pill_img(130, 40, "violet", True, "RANDOM"), pill_img(130, 40, "violet", False, "RANDOM"), 1, 1, 130, 40),
          "Random Patch", f"{W - 700} {y0 + 14} 130 40", focusable=False, inv=inv)
    p.seg_inv("List Touch", KX, y0 + 502, ["DRAG", "TAP"], "mint", (KW - 8) // 2, 34, 8, inv)


def header_chip(p, x, y, w, h, label, info, on, acc, panel):
    """A mini HUD in the header: LED, name, one line of state. Tap = open its panel."""
    d = p.d
    d.rounded_rectangle((x, y, x + w, y + h), 12, fill=(19, 22, 26), outline=(46, 52, 61), width=1)
    spaced(d, (x + 30, y + 6), label, font(11, "Bold", display=True), TEXT, spacing=2)
    # chevron hint: it expands
    d.line((x + w - 22, y + 18, x + w - 16, y + 24, x + w - 10, y + 18), fill=MUTED, width=2)
    if on:
        p.strip(led_strip(14, acc), f"{x + 10} {y + 9} 14 14", 2, on)
    else:
        d.ellipse((x + 13, y + 12, x + 21, y + 20), fill=tuple(int(c * 0.8) for c in ACC[acc]))
    p.value_label(info, f"{x + 30} {y + 21} {w - 52} 20", argb(ACC[acc]), 14.0, "left verticallyCentred")
    p.add(comp_button(clear_img(w, h), clear_img(w, h), panel, NUM_PANELS, w, h), "Panel", f"{x} {y} {w} {h}", focusable=False)
    # 1.5: tap the chip again to close its panel. While one of its panels is open, a lit chip outline with an X sits
    # on top and sets Panel = Closed (the top visible button takes the touch, NOTES "Pop-up picker prototype").
    img = chip_open_img(w, h)
    for k in CHIP_PANELS.get(panel, (panel,)):
        p.add(comp_button(img, img, 0, NUM_PANELS, w, h), "Panel", f"{x} {y} {w} {h}", focusable=False, inv=[panel_on(k)])


CLOSE_RED = (255, 77, 77)


def close_x(d, cx, cy, r, S, fill=CLOSE_RED, ink=(255, 255, 255)):
    """A red disc with a white X (the mark every close control shares)."""
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill + (255,))
    a = r * 0.45
    d.line((cx - a, cy - a, cx + a, cy + a), fill=ink + (255,), width=int(2.2 * S))
    d.line((cx - a, cy + a, cx + a, cy - a), fill=ink + (255,), width=int(2.2 * S))


def close_img(w, h):
    """CLOSE for panels and the browser: dark pill, red outline with a glow, red X and white text."""
    name = f"close_{w}x{h}.png"
    if name in ASSETS:
        return name
    S = 3; r = h // 2
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    g = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).rounded_rectangle((3 * S, 3 * S, w * S - 3 * S, h * S - 3 * S), r * S, outline=CLOSE_RED + (170,), width=4 * S)
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(2 * S)))
    d.rounded_rectangle((2 * S, 2 * S, w * S - 2 * S, h * S - 2 * S), r * S, fill=(40, 18, 20, 255), outline=CLOSE_RED + (255,), width=int(2.5 * S))
    xr = (h * 0.30) * S; cx = 2 * S + r * S
    close_x(d, cx, h * S / 2, xr, S)
    d.text(((w * S + cx + xr) / 2, h * S / 2), "CLOSE", font=font(int(h * 0.42 * S), "Bold"), fill=(255, 255, 255, 255), anchor="mm")
    return save(im.resize((w, h), Image.LANCZOS), name)


def chip_open_img(w, h):
    """Drawn over a header chip while its panel is open: a red outline, and a red X where the chevron was."""
    name = f"chipopen_{w}x{h}.png"
    if name in ASSETS:
        return name
    S = 3
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    g = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).rounded_rectangle((2 * S, 2 * S, w * S - 2 * S, h * S - 2 * S), 12 * S, outline=CLOSE_RED + (150,), width=3 * S)
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(1.5 * S)))
    d.rounded_rectangle((S, S, w * S - S, h * S - S), 12 * S, outline=CLOSE_RED + (255,), width=2 * S)
    cx, cy, r = (w - 17) * S, (h // 2) * S, 10 * S
    d.ellipse((cx - r - 3 * S, cy - r - 3 * S, cx + r + 3 * S, cy + r + 3 * S), fill=(19, 22, 26, 255))
    close_x(d, cx, cy, r, S)
    return save(im.resize((w, h), Image.LANCZOS), name)


def led_strip(size, acc):
    name = f"led_{size}_{acc}.png"
    if name in ASSETS:
        return name
    S = 4; s = size * S
    strip = Image.new("RGBA", (size, size * 2), (0, 0, 0, 0))
    for f in range(2):
        im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        if f:
            g = Image.new("RGBA", (s, s), (0, 0, 0, 0))
            ImageDraw.Draw(g).ellipse((s * 0.2, s * 0.2, s * 0.8, s * 0.8), fill=ACC[acc] + (200,))
            im.alpha_composite(g.filter(ImageFilter.GaussianBlur(1.6 * S)))
            ImageDraw.Draw(im).ellipse((s * 0.28, s * 0.28, s * 0.72, s * 0.72), fill=ACC[acc] + (255,))
        else:
            ImageDraw.Draw(im).ellipse((s * 0.28, s * 0.28, s * 0.72, s * 0.72), fill=(52, 59, 69, 255))
        strip.paste(im.resize((size, size), Image.LANCZOS), (0, f * size))
    return save(strip, name)


# Panels a header chip counts as open for (MOD covers its four matrix pages).
CHIP_PANELS = {PANEL_MOD1: (PANEL_MOD1, PANEL_MOD2, PANEL_LFO, PANEL_GEN)}
CHIPS = [("ARP", "Arp Info", "Arp On", "amber", PANEL_ARP), ("GRAINZ", "Grain Info", "Grain On", "pink", PANEL_GRAIN),
         ("MOD", "Mod Info", None, "teal", PANEL_MOD1)]


def env_data(name, acc, idx4):
    col = ACC[acc]
    pairs = [("version", 1), ("envelopeType", "ADSR"), ("envelopeStyle", "WithoutHeader"), ("envelopeName", name),
             ("backgroundColour", argb(WELL)), ("scaleColour", argb(GRID)), ("lineColour", argb(col)), ("fillColour", argb(col, 0x38)),
             ("highlightColour", "ffffffff"), ("lineWidth", 3), ("handleWidth", 13), ("handleHeight", 10), ("handleShape", "Circle"),
             ("handleLineWidth", 2), ("handleLineColour", argb(col)), ("handleFillColour", argb(col)), ("handleTextColour", "ffffffff"),
             ("handleLineWidthOnPressed", 2), ("handleLineColourOnPressed", "ffffffff"), ("handleFillColourOnPressed", argb(col)),
             ("handleTextColourOnPressed", "ffffffff"), ("handleArrowLineColourOnPressed", "ffffffff"), ("handleArrowFillColourOnPressed", argb(col)),
             ("attackHandle", "Parameter %d" % idx4[0]), ("decayHandle", "Parameter %d" % idx4[1]), ("sustainHandle", "Parameter %d" % idx4[2]),
             ("releaseHandle", "Parameter %d" % idx4[3]), ("attackShapeHandle", "Invalid"), ("decayShapeHandle", "Invalid"), ("releaseShapeHandle", "Invalid"),
             ("forceHideShapeHandles", True), ("forceCurveShape", 0.5), ("curveType", "Quadratic")]
    return G.Obj(pairs)


# ------------------------------------------------------------------------------------------------ pages
PANEL_Y0, PANEL_Y1 = 76, 404           # top row (the mockup's four Q-Link blocks)
COL_X = [16 + i * 315 for i in range(4)]
COL_W = 303


class Page:
    def __init__(self, name, title, fn, sub=0):
        self.name, self.title, self.fn, self.sub = name, title, fn, sub
        self.im = Image.new("RGBA", (W, H), BG + (255,))
        self.d = ImageDraw.Draw(self.im)
        self.entries = []
        self.groups = [[None] * 4 for _ in range(4)]
        self.qbounds = ["0 0 0 0"] * 4
        # 1.5: extra visibility handles for page controls below the header: the normal layout shows while BIG is
        # off; big_page() sets its own; the overlays (browser, panels) clear it.
        self.gate = []
        self.header()
        self.gate = [BIG_OFF]

    # ---- static art
    def header(self):
        d = self.d
        d.line((0, 64, W, 64), fill=(34, 38, 45), width=1)
        spaced(d, (16, 12), "WARPLINE", font(26, "Bold", display=True), (242, 245, 248), spacing=6)
        spaced(d, (17, 44), self.title, font(10, "Medium"), MUTED, spacing=2)
        # 1.5: BIG switches the page to the big layout (one section at a time, larger controls).
        self.add(comp_toggle("mint", 66, 34, "BIG"), "Big UI", "208 15 66 34", focusable=False)
        # Mini HUD chips: tap one to open its panel (ARP, GRAINZ, MOD).
        for i, (label, info, on, acc, panel) in enumerate(CHIPS):
            header_chip(self, 286 + i * 150, 10, 140, 44, label, info, on, acc, panel)
        # patch bar
        x0, x1, y0, y1 = 744, 1264, 8, 56   # wide enough for large TYPE and PATCH text
        d.rounded_rectangle((x0, y0, x1, y1), 10, fill=(19, 22, 26), outline=(46, 52, 61), width=1)
        d.line((x0 + 44, y0 + 1, x0 + 44, y1 - 1), fill=(46, 52, 61)); d.line((x1 - 44, y0 + 1, x1 - 44, y1 - 1), fill=(46, 52, 61))
        self.add(comp_arrow(True), "Prev", f"{x0 + 1} {y0 + 3} 42 42", focusable=False)
        self.add(comp_arrow(False), "Next", f"{x1 - 43} {y0 + 3} 42 42", focusable=False)
        # type filter: the arrows only step through this type
        cx0 = x0 + 50
        spaced(d, (cx0 + 2, y0 + 3), "TYPE", font(9, "SemiBold"), MUTED, spacing=2)
        d.rounded_rectangle((cx0, y0 + 17, cx0 + 116, y0 + 45), 6, fill=(17, 20, 24), outline=(46, 52, 61))
        self.add(comp_box(116, 28, "mint", True, 17.0, colour=ACC["mint"]), "Category", f"{cx0} {y0 + 17} 116 28")
        d.line((cx0 + 124, y0 + 8, cx0 + 124, y1 - 8), fill=(46, 52, 61))
        spaced(d, (cx0 + 134, y0 + 3), "PATCH", font(9, "SemiBold"), MUTED, spacing=2)
        pw = (x1 - 140) - (cx0 + 130)
        key = comp_box(pw, 30, "white", True, 21.0, colour=TEXT, show_value=False)
        self.add(key, "Patch", f"{cx0 + 130} {y0 + 15} {pw} 30")
        self.value_label("Patch Name", f"{cx0 + 136} {y0 + 15} {pw - 12} 30", argb(TEXT), 21.0)
        # Tapping TYPE or PATCH opens the patch browser (invisible buttons over the boxes).
        self.add(comp_button(clear_img(116, 28), clear_img(116, 28), 1, 2, 116, 28), "Browser", f"{cx0} {y0 + 17} 116 28", focusable=False)
        self.add(comp_button(clear_img(pw, 30), clear_img(pw, 30), 1, 2, pw, 30), "Browser", f"{cx0 + 130} {y0 + 15} {pw} 30", focusable=False)
        # 1.5: tapped again while the browser is open, they close it.
        self.add(comp_button(clear_img(116, 28), clear_img(116, 28), 0, 2, 116, 28), "Browser", f"{cx0} {y0 + 17} 116 28", focusable=False, inv=[BROWSER_OPEN])
        self.add(comp_button(clear_img(pw, 30), clear_img(pw, 30), 0, 2, pw, 30), "Browser", f"{cx0 + 130} {y0 + 15} {pw} 30", focusable=False, inv=[BROWSER_OPEN])
        # Favourite star for the shown patch (lit when it is one); tap to add or remove it.
        self.strip(star_strip(34), f"{x1 - 134} {y0 + 7} 34 34", 2, "Fav State")
        self.add(comp_button(clear_img(40, 40), clear_img(40, 40), 1, 1, 40, 40), "Favourite", f"{x1 - 137} {y0 + 4} 40 40", focusable=False)
        # status tag (OK / n adj / Error)
        d.rounded_rectangle((x1 - 92, y0 + 14, x1 - 50, y0 + 34), 5, fill=(22, 53, 44))
        self.value_label("Status", f"{x1 - 92} {y0 + 14} 42 20", argb((127, 240, 200)), 12.0)

    def panel(self, rect, r=12):
        self.d.rounded_rectangle(rect, r, fill=PANEL, outline=BORDER, width=1)

    def heading(self, x, y, text, acc, size=14):
        return spaced(self.d, (x, y), text, font(size, "Bold", display=True), ACC[acc] if acc in ACC else acc, spacing=2)

    def note(self, x, y, text, colour=MUTED, size=11, anchor="l"):
        spaced(self.d, (x, y), text, font(size, "Medium"), colour, spacing=0.5, anchor=anchor)

    def caption(self, text, cx, y, colour=LABEL, size=10):
        spaced(self.d, (cx, y), text, font(size, "SemiBold"), colour, spacing=1, anchor="c")

    def well(self, rect):
        self.d.rounded_rectangle(rect, 8, fill=WELL, outline=WELL_EDGE, width=1)

    def tagbox(self, rect):
        self.d.rounded_rectangle(rect, 5, fill=(17, 20, 24), outline=(46, 52, 61), width=1)

    # ---- interactive
    def add(self, ctype, pname, rect, focusable=True, inv=None):
        idx = PI[pname]
        # 1.3: page controls below the header hide while a panel is open, so a focused control's orange
        # Focus outline (drawn above everything) does not show through the panel.
        if int(rect.split()[1]) >= 64 and not any(c.endswith("/%d/Parameter %d" % (NUM_PANELS, PI["Panel"])) for c in (inv or [])):
            inv = (inv or []) + [panel_on(0)] + [g for g in self.gate if g not in (inv or [])]
        self.entries.append(G.entry(pname, ctype, G.obj(("version", 1), ("handleName", "Data")), rect, "Yes" if focusable else "No", "Hide", "Always",
                                    remap=[("Data", "Parameter %d" % idx)], invalidating=inv))

    def knob(self, pname, x, y, cap, acc, size=56, bi=False, group=None):
        key, w, h = comp_knob(size, acc, bi)
        self.add(key, pname, f"{x} {y} {w} {h}")
        self.caption(cap, x + w / 2, y + size + 3)
        self.slot(pname, group)
        return w, h

    def knob_row(self, x0, y, items, acc, width=COL_W - 24, size=56, gidx=None):
        n = len(items)
        step = (width - KNOB_W) / max(1, n - 1)
        for i, it in enumerate(items):
            pn, cap = it[0], it[1]
            bi = it[2] if len(it) > 2 else False
            self.knob(pn, int(x0 + i * step), y, cap, acc, size=size, bi=bi, group=(gidx, i) if gidx is not None else None)

    def box(self, pname, rect, acc, menu=True, size=13.0, group=None, colour=None):
        x0, y0, x1, y1 = rect
        self.tagbox(rect)
        self.add(comp_box(x1 - x0, y1 - y0, acc, menu, size, colour), pname, f"{x0} {y0} {x1 - x0} {y1 - y0}")
        self.slot(pname, group)

    def toggle(self, pname, x, y, acc, w=56, h=26, label="ON", group=None):
        self.add(comp_toggle(acc, w, h, label), pname, f"{x} {y} {w} {h}")
        self.slot(pname, group)

    def seg(self, pname, x, y, labels, acc, bw, bh=34, gap=6, group=None):
        key, w, h = comp_seg(labels, bw, bh, gap, acc)
        self.add(key, pname, f"{x} {y} {w} {h}")
        self.slot(pname, group)

    def seg_inv(self, pname, x, y, labels, acc, bw, bh, gap, inv):
        key, w, h = comp_seg(labels, bw, bh, gap, acc)
        self.add(key, pname, f"{x} {y} {w} {h}", focusable=False, inv=inv)

    def image(self, img, rect):
        self.entries.append(G.entry(img, "Image", G.obj(("version", 2), ("imageType", "Regular"), ("colour", "0"), ("image", img)),
                                    rect, "No", "Show", "Always"))

    def strip(self, img, rect, frames, pname, inv=None):
        self.entries.append(G.entry(img, "Image", G.obj(("version", 2), ("imageType", "FilmStrip"), ("colour", "0"), ("image", img),
                                                        ("numFrames", frames), ("handleName", "Parameter %d" % PI[pname])),
                                    rect, "No", "Hide" if inv else "Show", "Always", invalidating=inv))

    def value_label(self, pname, rect, colour, size=14.0, just="horizontallyCentred verticallyCentred", handle=None, inv=None, style="SemiBold"):
        self.entries.append(G.entry(pname + " text", "Label", lbl("Value", colour, size, just, style=style, handle=handle or "Parameter %d" % PI[pname]),
                                    rect, "No", "Hide", "Always", invalidating=inv))

    def image_inv(self, img, rect, inv):
        self.entries.append(G.entry(img, "Image", G.obj(("version", 2), ("imageType", "Regular"), ("colour", "0"), ("image", img)),
                                    rect, "No", "Hide", "Always", invalidating=inv))

    def envelope(self, rect, name, acc, pnames):
        x0, y0, x1, y1 = rect
        self.well(rect)
        self.entries.append(G.entry(name, "Envelope", env_data(name, acc, [PI[p] for p in pnames]),
                                    f"{x0 + 3} {y0 + 3} {x1 - x0 - 6} {y1 - y0 - 6}", "No", "Show", "Always"))

    def wavetable(self, osc, rect, acc, kind):  # noqa
        x0, y0, x1, y1 = rect
        self.well(rect)
        r = f"{x0} {y0} {x1 - x0} {y1 - y0}"
        # One picture per Osc Table choice (1.2), so the display matches what plays; Patch keeps the column's art.
        for t, tk in enumerate(TABLE_KINDS):
            pick = "IndexedEnabling/%d/%d/Parameter %d" % (t, NUM_TABLE_CHOICES, PI[f"Osc{osc} Table"])
            # Memory: single-frame tables get one picture, the morphing ones 16 (the patch art keeps 48).
            frames = 48 if tk is None else (1 if tk in ("sine", "tri", "sawpure", "square") else 16)
            img = wt_strip(tk or kind, acc, frames)
            self.strip(img, r, frames, f"Osc{osc} WT Pos", inv=[pick])
            # Live View: the same picture driven by the modulated position, drawn on top while Live View is On.
            self.strip(img, r, frames, f"Osc{osc} WT Live", inv=[pick, LIVE_ON])
        # 1.5: your own WAVs (Osc Table 10+) get the YOUR WAV picture, and with WAV Bars On their real shape as bars.
        img = wt_strip("wav", acc, 16)
        self.strip(img, r, 16, f"Osc{osc} WT Pos", inv=[wav_on(osc)])
        self.strip(img, r, 16, f"Osc{osc} WT Live", inv=[wav_on(osc), LIVE_ON])
        wave_bars(self, osc, rect, acc)

    def filter_view(self, rect, acc, cut, model):
        x0, y0, x1, y1 = rect
        self.well(rect)
        r = f"{x0} {y0} {x1 - x0} {y1 - y0}"
        for m in range(8):
            self.strip(filter_strip(MODEL_FAMILY[m], acc), r, 48, cut, inv=["IndexedEnabling/%d/8/Parameter %d" % (m, PI[model])])
        live = {"F1 Cutoff": "F1 Cut Live", "F2 Cutoff": "F2 Cut Live"}[cut]
        for m in range(8):
            self.strip(filter_strip(MODEL_FAMILY[m], acc), r, 48, live, inv=["IndexedEnabling/%d/8/Parameter %d" % (m, PI[model]), LIVE_ON])

    def slot(self, pname, group):
        if group is None or group[0] is None:
            return
        g, r = group
        self.groups[g][r] = pname

    def qbound(self, g, rect):
        x0, y0, x1, y1 = rect
        self.qbounds[g] = f"{x0} {y0} {x1 - x0} {y1 - y0}"

    def finish(self):
        fname = f"bg_{self.fn}_{self.sub}.png"
        self.im.convert("RGB").save(os.path.join(OUT, fname), optimize=True)
        ASSETS.add(fname)
        bg = G.obj(("version", 1), ("focussed", G.obj(("version", 1), ("colour", argb(BG)), ("image", fname))),
                   ("unfocussed", G.obj(("version", 1), ("colour", argb(BG)), ("image", fname))))
        root = G.obj(("version", 2), ("actions", []), ("backgroundData", bg), ("ignoreMousePresses", False), ("disableCoarseDataWheel", False),
                     ("componentsData", self.entries))
        return G.obj(("version", 1), ("tabName", self.name), ("fnKeyIndex", self.fn), ("fnKeySubIndex", self.sub),
                     ("componentDefinition", root), ("qlinkBoundsData", list(self.qbounds)))


def column(p, i, title, acc, sub=None, y0=PANEL_Y0, y1=PANEL_Y1):
    x0 = COL_X[i]; x1 = x0 + COL_W
    p.panel((x0, y0, x1, y1))
    tw = p.heading(x0 + 12, y0 + 12, title, acc)
    if sub:
        p.note(x0 + 22 + tw, y0 + 14, sub)
    p.qbound(i, (x0, y0, x1, y1))
    return x0, x1


PAGES = []
WAVE_KIND = ["saw", "vox", "sub"]

# ============================================================================================ F1 MAIN (the mockup)
p = Page("MAIN", "MAIN", 0)
for o in range(3):
    acc = OSC_ACC[o]; n = o + 1
    x0, x1 = column(p, o, f"OSC {n}", acc)
    table_box(p, n, (x0 + 80, PANEL_Y0 + 9, x1 - 124, PANEL_Y0 + 33), acc)
    p.box(f"Osc{n} Warp Mode", (x1 - 116, PANEL_Y0 + 9, x1 - 12, PANEL_Y0 + 33), acc, size=12.0, colour=(197, 204, 213))
    p.wavetable(n, (x0 + 12, PANEL_Y0 + 44, x1 - 12, PANEL_Y0 + 194), acc, WAVE_KIND[o])
    p.knob_row(x0 + 12, PANEL_Y0 + 208, [(f"Osc{n} WT Pos", "WT POS"), (f"Osc{n} Unison", "UNISON"), (f"Osc{n} Detune", "DETUNE"), (f"Osc{n} Level", "LEVEL")], acc, gidx=o)
x0, x1 = column(p, 3, "FILTER 1", "pink")
p.box("F1 Model", (x1 - 116, PANEL_Y0 + 9, x1 - 12, PANEL_Y0 + 33), "pink", size=12.0, colour=(197, 204, 213))
p.filter_view((x0 + 12, PANEL_Y0 + 44, x1 - 12, PANEL_Y0 + 194), "pink", "F1 Cutoff", "F1 Model")
p.knob_row(x0 + 12, PANEL_Y0 + 208, [("F1 Cutoff", "CUTOFF"), ("F1 Reso", "RESO"), ("F1 Drive", "DRIVE"), ("F1 Blend", "BLEND")], "pink", gidx=3)
# bottom row: modulation envelopes + macros
p.panel((16, 416, 884, 612))
spaced(p.d, (28, 428), "MODULATION", font(11, "SemiBold"), LABEL, spacing=2)
for e, (nm, acc, pre) in enumerate([("AMP", "mint", "Amp"), ("ENV 2", "blue", "Env2"), ("ENV 3", "amber", "Env3")]):
    ex = 28 + e * 286
    p.envelope((ex, 450, ex + 270, 574), nm, acc, [f"{pre} Attack", f"{pre} Decay", f"{pre} Sustain", f"{pre} Release"])
    spaced(p.d, (ex + 2, 582), {"AMP": "ENV 1 · AMP", "ENV 2": "ENV 2", "ENV 3": "ENV 3"}[nm], font(11, "SemiBold"), TEXT, spacing=1)
    p.value_label(f"{pre} Attack", f"{ex + 120} 580 70 18", argb(MUTED), 13.0, "right verticallyCentred", handle="WithPrefix[A ]/Parameter %d" % PI[f"{pre} Attack"])
    p.value_label(f"{pre} Release", f"{ex + 196} 580 74 18", argb(MUTED), 13.0, "right verticallyCentred", handle="WithPrefix[R ]/Parameter %d" % PI[f"{pre} Release"])
p.panel((896, 416, 1264, 612))
spaced(p.d, (908, 428), "MACROS", font(11, "SemiBold"), LABEL, spacing=2)
p.value_label("Quality", "1090 424 72 18", argb(MUTED), 12.0, "right verticallyCentred", handle="WithSuffix[ MODE]/Parameter %d" % PI["Quality"])
p.value_label("Max Voices", "1166 424 88 18", argb(MUTED), 12.0, "right verticallyCentred", handle="WithSuffix[ VOICES]/Parameter %d" % PI["Max Voices"])
p.value_label("Pressure In", "984 424 104 18", argb(ACC["coral"]), 12.0, "left verticallyCentred")   # 1.4: shows pad pressure arriving
for i in range(4):   # 1.4: the captions are the patch's own macro names
    p.knob("Macro %d" % (i + 1), 908 + i * 86, 458, "", "white", size=62)
    p.value_label("Macro %d Name" % (i + 1), f"{908 + i * 86 - 12} {458 + 62 + 1} 86 16", argb(LABEL), 12.0)
p.note(1080, 588, "Names come from the patch  ·  factory: tone · motion · grit · space", MUTED, 10, anchor="c")
PAGES.append(p)

# ============================================================================================ F2 OSC
p = Page("OSC", "OSCILLATORS", 1)
for o in range(3):
    acc = OSC_ACC[o]; n = o + 1
    x0, x1 = column(p, o, f"OSC {n}", acc)
    table_box(p, n, (x0 + 80, PANEL_Y0 + 9, x1 - 124, PANEL_Y0 + 33), acc)
    p.box(f"Osc{n} Warp Mode", (x1 - 116, PANEL_Y0 + 9, x1 - 12, PANEL_Y0 + 33), acc, size=12.0, colour=(197, 204, 213))
    p.wavetable(n, (x0 + 12, PANEL_Y0 + 44, x1 - 12, PANEL_Y0 + 194), acc, WAVE_KIND[o])
    p.knob_row(x0 + 12, PANEL_Y0 + 208, [(f"Osc{n} Transp", "TRANSP", True), (f"Osc{n} Fine", "FINE", True), (f"Osc{n} Warp", "WARP"), (f"Osc{n} Morph", "MORPH")], acc, gidx=o)
x0, x1 = column(p, 3, "SOURCES", "white", "ON / OFF")
for i, (pn, nm, acc) in enumerate([("Osc1 On", "OSC 1", "mint"), ("Osc2 On", "OSC 2", "blue"), ("Osc3 On", "OSC 3", "amber"), ("Noise/Smp On", "NOISE / SAMPLE", "violet")]):
    y = PANEL_Y0 + 52 + i * 66
    p.d.rounded_rectangle((x0 + 12, y, x1 - 12, y + 54), 9, fill=(17, 20, 24), outline=(38, 43, 51))
    p.d.ellipse((x0 + 26, y + 22, x0 + 36, y + 32), fill=ACC[acc])
    spaced(p.d, (x0 + 46, y + 18), nm, font(13, "Bold", display=True), TEXT, spacing=1.5)
    p.toggle(pn, x1 - 86, y + 13, acc, w=62, h=28, group=(3, i))
p.panel((16, 416, 1264, 612))
spaced(p.d, (28, 428), "MIX", font(11, "SemiBold"), LABEL, spacing=2)
p.note(84, 430, "levels, unison and detune of all three oscillators (touch; the Q-Links stay on the panels above)", MUTED, 11)
for o in range(3):
    n = o + 1; acc = OSC_ACC[o]
    gx = 40 + o * 412
    p.d.rounded_rectangle((gx - 12, 456, gx + 386, 600), 10, fill=(19, 22, 26), outline=(38, 43, 51))
    p.d.ellipse((gx, 468, gx + 8, 476), fill=ACC[acc])
    spaced(p.d, (gx + 16, 465), f"OSC {n}", font(11, "Bold", display=True), ACC[acc], spacing=1.5)
    for i, (pn, cap) in enumerate([(f"Osc{n} Level", "LEVEL"), (f"Osc{n} Unison", "UNISON"), (f"Osc{n} Detune", "DETUNE"), (f"Osc{n} WT Pos", "WT POS")]):
        p.knob(pn, gx + 4 + i * 100, 494, cap, acc)
PAGES.append(p)

# ============================================================================================ F3 FILTER
p = Page("FILTER", "FILTERS", 2)
x0, x1 = column(p, 0, "FILTER 1", "pink", "SHAPE")
p.box("F1 Model", (x1 - 116, PANEL_Y0 + 9, x1 - 12, PANEL_Y0 + 33), "pink", size=12.0, colour=(197, 204, 213), group=(0, 0))
p.filter_view((x0 + 12, PANEL_Y0 + 44, x1 - 12, PANEL_Y0 + 194), "pink", "F1 Cutoff", "F1 Model")
p.knob_row(x0 + 12 + 46, PANEL_Y0 + 208, [("F1 Style", "STYLE"), ("F1 Keytrack", "KEYTRK", True), ("F1 Mix", "MIX")], "pink", width=COL_W - 70)
for i, n in enumerate(["F1 Style", "F1 Keytrack", "F1 Mix"]):
    p.groups[0][i + 1] = n
x0, x1 = column(p, 1, "FILTER 2", "violet", "TONE")
p.box("F2 Model", (x1 - 116, PANEL_Y0 + 9, x1 - 12, PANEL_Y0 + 33), "violet", size=12.0, colour=(197, 204, 213))
p.filter_view((x0 + 12, PANEL_Y0 + 44, x1 - 12, PANEL_Y0 + 194), "violet", "F2 Cutoff", "F2 Model")
p.knob_row(x0 + 12, PANEL_Y0 + 208, [("F2 Cutoff", "CUTOFF"), ("F2 Reso", "RESO"), ("F2 Drive", "DRIVE"), ("F2 Blend", "BLEND")], "violet", gidx=1)
x0, x1 = column(p, 2, "FILTER 2", "violet", "SHAPE")
p.d.rounded_rectangle((x0 + 12, PANEL_Y0 + 44, x1 - 12, PANEL_Y0 + 194), 8, fill=WELL, outline=WELL_EDGE)
spaced(p.d, (x0 + 26, PANEL_Y0 + 58), "MODEL", font(10, "SemiBold"), MUTED, spacing=1.5)
p.box("F2 Model", (x0 + 24, PANEL_Y0 + 76, x1 - 24, PANEL_Y0 + 116), "violet", size=17.0, group=(2, 0))
p.note(x0 + 26, PANEL_Y0 + 132, "Analog · Dirty · Ladder · Digital", MUTED, 10)
p.note(x0 + 26, PANEL_Y0 + 148, "Diode · Formant · Comb · Phaser", MUTED, 10)
p.note(x0 + 26, PANEL_Y0 + 168, "Style changes with the model", (110, 118, 128), 10)
p.knob_row(x0 + 12 + 46, PANEL_Y0 + 208, [("F2 Style", "STYLE"), ("F2 Keytrack", "KEYTRK", True), ("F2 Mix", "MIX")], "violet", width=COL_W - 70)
for i, n in enumerate(["F2 Style", "F2 Keytrack", "F2 Mix"]):
    p.groups[2][i + 1] = n
x0, x1 = column(p, 3, "VOICE", "white", "ROUTING · GLIDE")
for i, (pn, nm, acc) in enumerate([("F1 On", "FILTER 1", "pink"), ("F2 On", "FILTER 2", "violet")]):
    y = PANEL_Y0 + 52 + i * 66
    p.d.rounded_rectangle((x0 + 12, y, x1 - 12, y + 54), 9, fill=(17, 20, 24), outline=(38, 43, 51))
    p.d.ellipse((x0 + 26, y + 22, x0 + 36, y + 32), fill=ACC[acc])
    spaced(p.d, (x0 + 46, y + 18), nm, font(13, "Bold", display=True), TEXT, spacing=1.5)
    p.toggle(pn, x1 - 86, y + 13, acc, w=62, h=28, group=(3, i))
p.knob("Glide", x0 + 40, PANEL_Y0 + 208, "GLIDE", "white", group=(3, 2))
y = PANEL_Y0 + 214
spaced(p.d, (x0 + 168, y), "LEGATO", font(10, "SemiBold"), LABEL, spacing=1)
p.toggle("Legato", x0 + 168, y + 22, "white", w=70, h=30, group=(3, 3))
p.panel((16, 416, 884, 612))
spaced(p.d, (28, 428), "FILTER 1", font(11, "SemiBold"), ACC["pink"], spacing=2)
spaced(p.d, (110, 428), "TONE (ALSO ON F1 MAIN)", font(11, "SemiBold"), LABEL, spacing=2)
for i, (pn, cap) in enumerate([("F1 Cutoff", "CUTOFF"), ("F1 Reso", "RESO"), ("F1 Drive", "DRIVE"), ("F1 Blend", "BLEND")]):
    p.knob(pn, 40 + i * 108, 470, cap, "pink", size=62)
p.d.line((486, 440, 486, 596), fill=(38, 43, 51))
spaced(p.d, (504, 428), "FILTER 2", font(11, "SemiBold"), ACC["violet"], spacing=2)
p.note(504, 456, "Each oscillator is routed to Filter 1, Filter 2", MUTED, 12)
p.note(504, 474, "or both, as the patch sets it. The two filters", MUTED, 12)
p.note(504, 492, "run in parallel unless the patch chains them.", MUTED, 12)
p.note(504, 522, "BLEND sweeps low-pass > band-pass > high-pass", TEXT, 12)
p.note(504, 540, "on the Analog, Dirty, Ladder, Digital and", MUTED, 12)
p.note(504, 558, "Diode models.", MUTED, 12)
p.panel((896, 416, 1264, 612))
spaced(p.d, (908, 428), "ENV 2", font(11, "SemiBold"), ACC["blue"], spacing=2)
spaced(p.d, (962, 428), "OFTEN THE FILTER ENVELOPE", font(11, "SemiBold"), LABEL, spacing=2)
p.envelope((908, 450, 1252, 600), "ENV 2", "blue", ["Env2 Attack", "Env2 Decay", "Env2 Sustain", "Env2 Release"])
PAGES.append(p)

# ============================================================================================ F4 ENV / MACROS
p = Page("ENV/MAC", "ENVELOPES · MACROS", 3)
for e, (nm, acc, pre, sub) in enumerate([("ENV 1", "mint", "Amp", "AMP"), ("ENV 2", "blue", "Env2", "MOD"), ("ENV 3", "amber", "Env3", "MOD")]):
    x0, x1 = column(p, e, nm, acc, sub)
    p.envelope((x0 + 12, PANEL_Y0 + 44, x1 - 12, PANEL_Y0 + 194), nm, acc, [f"{pre} Attack", f"{pre} Decay", f"{pre} Sustain", f"{pre} Release"])
    p.knob_row(x0 + 12, PANEL_Y0 + 208, [(f"{pre} Attack", "ATTACK"), (f"{pre} Decay", "DECAY"), (f"{pre} Sustain", "SUSTAIN"), (f"{pre} Release", "RELEASE")], acc, gidx=e)
x0, x1 = column(p, 3, "MACROS", "white", "1 – 4")
for i in range(4):   # 1.4: captions = the patch's macro names
    r, c = divmod(i, 2)
    kw_, _ = p.knob("Macro %d" % (i + 1), x0 + 40 + c * 142, PANEL_Y0 + 56 + r * 134, "", "white", size=76, group=(3, i))
    p.value_label("Macro %d Name" % (i + 1), f"{x0 + 40 + c * 142 - 20} {PANEL_Y0 + 56 + r * 134 + 76 + 1} {kw_ + 40} 16", argb(LABEL), 12.0)
# bottom info strip
p.panel((16, 416, 1264, 612))
spaced(p.d, (28, 428), "HOW VITAL ENVELOPES WORK HERE", font(11, "SemiBold"), LABEL, spacing=2)
p.note(28, 456, "ENV 1 always shapes the volume. ENV 2 and ENV 3 move whatever the patch routes them to (its modulation matrix).", TEXT, 13)
p.note(28, 480, "Drag the handles in the envelope displays, or use the Q-Links: one column per envelope, top to bottom A · D · S · R.", MUTED, 12)
p.note(28, 512, "The macro names come from the patch. Factory patches use  1 TONE  ·  2 MOTION  ·  3 GRIT  ·  4 SPACE;  pad pressure also opens their filter.", MUTED, 12)
for i, acc in enumerate(["mint", "blue", "amber", "white"]):
    p.d.rounded_rectangle((28 + i * 70, 560, 28 + i * 70 + 56, 564), 2, fill=ACC[acc])
PAGES.append(p)

# ============================================================================================ F5 FX
p = Page("FX", "EFFECTS", 4)
fx = [("DISTORTION", "coral", "dist", "Dist On", ("Dist Type", None), [("Dist Drive", "DRIVE", True), ("Dist Mix", "MIX")]),
      ("DELAY", "teal", "delay", "Delay On", ("Delay Time", None), [("Delay Fdbk", "FEEDBACK"), ("Delay Mix", "MIX")]),
      ("REVERB", "blue", "reverb", "Reverb On", None, [("Reverb Size", "SIZE"), ("Reverb Decay", "DECAY"), ("Reverb Mix", "MIX")]),
      ("MOD FX", "violet", "mod", None, None, None)]
for g, (title, acc, icon, onp, menu, knobs) in enumerate(fx):
    x0, x1 = column(p, g, title, acc)
    if onp:
        p.toggle(onp, x1 - 68, PANEL_Y0 + 9, acc, w=56, h=26, group=(g, 0))
    p.well((x0 + 12, PANEL_Y0 + 44, x1 - 12, PANEL_Y0 + 154))
    p.image(fx_icon(icon, acc), f"{x0 + 12} {PANEL_Y0 + 44} {COL_W - 24} 110")
    if g == 3:
        for i, (on, mix, nm) in enumerate([("Chorus On", "Chorus Mix", "CHORUS"), ("Phaser On", "Phaser Mix", "PHASER")]):
            cx = x0 + 12 + i * 140
            spaced(p.d, (cx + 4, PANEL_Y0 + 168), nm, font(10, "SemiBold"), LABEL, spacing=1.5)
            p.toggle(on, cx + 2, PANEL_Y0 + 188, acc, w=56, h=26, group=(3, i * 2))
            p.knob(mix, cx + 58, PANEL_Y0 + 208, "MIX", acc, group=(3, i * 2 + 1))
        continue
    if menu:
        spaced(p.d, (x0 + 14, PANEL_Y0 + 166), "TYPE" if g == 0 else "TIME", font(10, "SemiBold"), MUTED, spacing=1.5)
        p.box(menu[0], (x0 + 60, PANEL_Y0 + 160, x1 - 12, PANEL_Y0 + 190), acc, size=14.0, group=(g, 1))
        p.knob_row(x0 + 12 + 50, PANEL_Y0 + 208, knobs, acc, width=COL_W - 124)
        for i, (pn, *_rest) in enumerate(knobs):
            p.groups[g][2 + i] = pn
    else:
        p.knob_row(x0 + 12, PANEL_Y0 + 208, knobs, acc, width=COL_W - 24)
        for i, (pn, *_rest) in enumerate(knobs):
            p.groups[g][1 + i] = pn
p.panel((16, 416, 1264, 612))
spaced(p.d, (28, 428), "SIGNAL CHAIN", font(11, "SemiBold"), LABEL, spacing=2)
chain = [("OSC 1-3", "mint"), ("FILTERS", "pink"), ("DISTORTION", "coral"), ("CHORUS", "violet"), ("PHASER", "violet"), ("DELAY", "teal"), ("REVERB", "blue"), ("OUT", "white")]
cxs = 28
for k, (nm, acc) in enumerate(chain):
    w = 128
    p.d.rounded_rectangle((cxs, 468, cxs + w, 520), 10, fill=(17, 20, 24), outline=tuple(int(c * 0.55) for c in ACC[acc]), width=1)
    p.d.ellipse((cxs + 12, 489, cxs + 20, 497), fill=ACC[acc])
    spaced(p.d, (cxs + 28, 486), nm, font(11, "Bold", display=True), TEXT, spacing=1.2)
    if k < len(chain) - 1:
        ax = cxs + w + 4
        p.d.line((ax, 494, ax + 18, 494), fill=(80, 88, 100), width=2)
        p.d.polygon([(ax + 18, 489), (ax + 25, 494), (ax + 18, 499)], fill=(80, 88, 100))
    cxs += w + 29
p.note(28, 544, "Vital's EQ, compressor and flanger still run exactly as each patch sets them. The order shown is the default one; patches can reorder effects.", MUTED, 12)
PAGES.append(p)

# ============================================================================================ F6 PATCH
p = Page("PATCH", "PATCHES", 5)
# left: sources
p.panel((16, 76, 296, 612))
spaced(p.d, (30, 90), "SOURCES", font(11, "SemiBold"), LABEL, spacing=2)
for i, (nm, path, on) in enumerate([("Factory", "%d patches + Init · Content/Patches" % (sum(len([f for f in fs if f.endswith(".vital")]) for _, _, fs in os.walk(os.path.join(HERE, "Content", "Patches")))), True), ("Your patches", "<drive>/Warpline/Patches", False),
                                    ("MPC preset list", "every patch is a program", False)]):
    y = 118 + i * 66
    p.d.rounded_rectangle((28, y, 284, y + 54), 8, fill=(31, 42, 39) if on else (19, 22, 26), outline=ACC["mint"] if on else (42, 48, 56))
    spaced(p.d, (40, y + 9), nm, font(13, "SemiBold"), TEXT, spacing=0.5)
    p.note(40, y + 30, path, MUTED, 10)
spaced(p.d, (30, 322), "TYPE", font(10, "SemiBold"), MUTED, spacing=1.5)
spaced(p.d, (140, 322), "GENRE  (tap)", font(10, "SemiBold"), MUTED, spacing=1.5)
p.d.rounded_rectangle((28, 340, 132, 380), 8, fill=(17, 20, 24), outline=(46, 52, 61))
p.d.rounded_rectangle((140, 340, 284, 380), 8, fill=(17, 20, 24), outline=ACC["mint"])
p.add(comp_box(104, 40, "mint", True, 18.0, colour=ACC["mint"]), "Category", "28 340 104 40")
picker_box(p, "Genre", PANEL_GENRES, (140, 340, 284, 380), "mint", 11.0, ACC["mint"])
p.slot("Category", (0, 3))
for i, (c, n) in enumerate(zip(TYPE_CODES, TYPE_NAMES)):
    col_x = 30 + (i % 3) * 86; row_y = 392 + (i // 3) * 18
    spaced(p.d, (col_x, row_y), c, font(11, "Bold", display=True), ACC["mint"], spacing=1)
    p.note(col_x + 24, row_y + 1, n, MUTED, 11)
p.note(28, 490, "Your .vital files go in Warpline/Patches", MUTED, 11)
p.note(28, 506, "at the root of the drive. They get a type", MUTED, 11)
p.note(28, 522, "code from their Vital style or name.", MUTED, 11)
p.note(28, 546, "Banks (.vitalbank) are zip files: rename to", TEXT, 11)
p.note(28, 562, ".zip, extract, copy the folder across.", MUTED, 11)
# middle: browser
p.panel((308, 76, 900, 612))
spaced(p.d, (322, 90), "BROWSE", font(11, "SemiBold"), LABEL, spacing=2)
p.d.rounded_rectangle((322, 116, 886, 200), 12, fill=(19, 22, 26), outline=(46, 52, 61))
p.d.line((390, 117, 390, 199), fill=(46, 52, 61)); p.d.line((818, 117, 818, 199), fill=(46, 52, 61))
p.add(comp_arrow(True, 66, 82), "Prev", "323 117 66 82", focusable=False)
p.add(comp_arrow(False, 66, 82), "Next", "819 117 66 82", focusable=False)
spaced(p.d, (406, 126), "PATCH", font(10, "SemiBold"), MUTED, spacing=2)
p.add(comp_box(410, 50, "mint", True, 31.0, colour=TEXT, show_value=False), "Patch", "398 142 412 50")
p.value_label("Patch Name", "404 142 400 50", argb(TEXT), 31.0)
p.slot("Patch", (0, 0))
p.note(330, 214, "Data wheel or Q-Link 1 = every patch.", MUTED, 10)
p.note(330, 228, "Arrows = next / previous of the chosen TYPE and GENRE.", MUTED, 10)
p.add(comp_button(pill_img(104, 30, "violet", True, "RANDOM"), pill_img(104, 30, "violet", False, "RANDOM"), 1, 1, 104, 30),
      "Random Patch", "782 207 104 30", focusable=False)
# 1.6: MPE opens Warpline's MPE page (sub-page 1 of PATCH, below). The lamp is lit while MPE is on.
p.d.rounded_rectangle((664, 207, 774, 237), 15, fill=(19, 22, 26), outline=(58, 66, 77), width=1)
spaced(p.d, (694, 214), "MPE", font(12, "Bold", display=True), TEXT, spacing=2)
p.d.line((750, 218, 756, 224, 750, 230), fill=MUTED, width=2)
p.strip(led_strip(14, "mint"), "674 215 14 14", 2, "MPE On", inv=[panel_on(0)] + p.gate)
p.entries.append(G.entry("MPE page", "Button", G.button_data(clear_img(118, 38), clear_img(118, 38), 1, 2), "660 203 118 38",
                         "No", "Hide", "Always", remap=[("Data", "CurrentSubTab")], invalidating=[panel_on(0)] + p.gate))
# status
p.d.rounded_rectangle((322, 248, 600, 330), 10, fill=(17, 20, 24), outline=(38, 43, 51))
spaced(p.d, (336, 258), "LOAD STATUS", font(10, "SemiBold"), MUTED, spacing=1.5)
p.value_label("Status", "336 278 250 40", argb(ACC["mint"]), 26.0, "left verticallyCentred")
p.d.rounded_rectangle((608, 248, 886, 330), 10, fill=(17, 20, 24), outline=(38, 43, 51))
spaced(p.d, (622, 258), "QUALITY", font(10, "SemiBold"), MUTED, spacing=1.5)
p.seg("Quality", 622, 282, ["ECO", "HIGH"], "mint", 120, 36, 10, group=(0, 1))
p.note(336, 346, "OK = loaded exactly.   n adj = unison / voices / oversampling were reduced to fit the CPU.", MUTED, 11)
p.note(336, 362, "ECO: no oversampling.  HIGH: 2x oversampling, 2x CPU.  THREAD ON: own core, +6 ms.", (110, 118, 128), 10)
spaced(p.d, (336, 390), "LIVE VIEW", font(10, "SemiBold"), MUTED, spacing=1.5)
p.seg("Live View", 420, 380, ["OFF", "ON"], "mint", 62, 30, 6, group=(0, 3))
spaced(p.d, (580, 390), "ENGINE THREAD", font(10, "SemiBold"), MUTED, spacing=1.5)
p.seg("Engine Thread", 694, 380, ["OFF", "ON"], "violet", 62, 30, 6)
# knobs
p.d.line((322, 420, 886, 420), fill=(38, 43, 51))
for i, (pn, cap, acc, g) in enumerate([("Volume", "VOLUME", "white", (0, 2)), ("Vel Sens", "VELOCITY", "amber", (1, 2)),
                                        ("Max Voices", "MAX VOICES", "mint", (1, 0)), ("Max Unison", "MAX UNISON", "mint", (1, 1))]):
    p.knob(pn, 340 + i * 140, 446, cap, acc, size=76, group=g)
p.qbound(0, (308, 76, 900, 420)); p.qbound(1, (308, 420, 900, 612))
p.note(604, 586, "Vital engine by Matt Tytel  ·  free software, GNU GPL v3  ·  MPC edition by CLVRKE", (110, 118, 128), 10, anchor="c")
# right: scrollable patch list (tap a row to load it; the playing patch's row is outlined)
p.panel((912, 76, 1264, 612))
spaced(p.d, (926, 90), "LIST", font(11, "SemiBold"), LABEL, spacing=2)
p.seg_inv("List Touch", 1048, 84, ["DRAG", "TAP"], "mint", 96, 26, 6, None)
patch_list(p, 922, 116, 332, 54, 9, 19.0, drag="List Drag Page")
PAGES.append(p)


# ============================================================================================ 1.6 MPE (F6, page 2)
# Warpline's own MPE page (the SDK build leaves a skin with an "MPE" tab alone). The SDK's generated page uses MPC
# menu boxes for Channels and Bend Range, and the MPC's menu overlay opens empty for VST2 plugins (seen on the user's
# Live III with MPC 3.11, 2026-12-17; NOTES.md 2026-09-24), so they could not be changed. Here every setting is a
# button you tap, and Q-Links 1-8 turn them. Opened by the MPE button on PATCH; BACK returns. No BIG layout.
def bend_button(p, k, x, y, w=58, h=34):
    p.add(comp_button(pill_img(w, h, "mint", True, str(k), r=7), pill_img(w, h, "mint", False, str(k), r=7), k, 97, w, h),
          "MPE Bend Range", f"{x} {y} {w} {h}", focusable=False)


p = Page("MPE", "MPE · PER-NOTE EXPRESSION", 5, 1)
p.gate = []
# left: MIDI settings
p.panel((16, 76, 636, 612))
p.heading(30, 88, "MIDI SETTINGS", "mint")
p.qbound(0, (20, 112, 632, 462)); p.qbound(1, (20, 478, 632, 556))
spaced(p.d, (30, 126), "MPE", font(10, "SemiBold"), MUTED, spacing=1.5)
p.toggle("MPE On", 30, 142, "mint", w=120, h=40, label="MPE ON", group=(0, 0))
p.note(166, 162, "Also on when you turn MPE on for the track in the MPC.", MUTED, 11)
spaced(p.d, (30, 202), "ZONE", font(10, "SemiBold"), MUTED, spacing=1.5)
p.seg("MPE Zone", 30, 218, ["LOWER", "UPPER"], "mint", 120, 36, 8, group=(0, 1))
p.note(290, 236, "Lower: master channel 1.  Upper: master channel 16.", MUTED, 11)
spaced(p.d, (30, 276), "NOTE CHANNELS", font(10, "SemiBold"), MUTED, spacing=1.5)
p.seg("MPE Channels", 30, 292, [str(c) for c in range(1, 16)], "mint", 34, 34, 5, group=(0, 2))
spaced(p.d, (30, 350), "PITCH BEND RANGE (SEMITONES)", font(10, "SemiBold"), MUTED, spacing=1.5)
for i, k in enumerate([1, 2, 3, 7, 12, 24, 48, 96]):
    bend_button(p, k, 30 + i * 66, 366)
p.d.rounded_rectangle((30, 412, 170, 446), 7, fill=(17, 20, 24), outline=(46, 52, 61))
p.value_label("MPE Bend Range", "30 412 140 34", argb(ACC["mint"]), 17.0)
p.note(186, 430, "Q-Link 4 sets any value from 0 to 96.  The default is 48.", MUTED, 11)
p.slot("MPE Bend Range", (0, 3))
p.d.line((30, 470, 622, 470), fill=(38, 43, 51))
spaced(p.d, (30, 488), "PARAM LOCK", font(10, "SemiBold"), MUTED, spacing=1.5)
p.toggle("MPE Parameter Lock", 30, 506, "amber", w=120, h=36, label="LOCK", group=(1, 0))
p.note(166, 524, "Keeps these settings when a project or patch loads.", MUTED, 11)
# right: performance
p.panel((648, 76, 1264, 612))
p.heading(662, 88, "PERFORMANCE", "violet")
p.qbound(2, (652, 112, 1260, 276)); p.qbound(3, (652, 280, 1260, 350))
spaced(p.d, (662, 126), "PRESS", font(10, "SemiBold"), MUTED, spacing=1.5)
p.toggle("MPE Press On", 662, 142, "violet", w=120, h=40, label="PRESS", group=(2, 0))
p.note(798, 156, "Each note's own pressure, to Vital's aftertouch.", MUTED, 11)
p.note(798, 172, "Factory patches: it opens the filter.", MUTED, 11)
spaced(p.d, (662, 202), "SLIDE", font(10, "SemiBold"), MUTED, spacing=1.5)
p.toggle("MPE Slide On", 662, 218, "violet", w=120, h=40, label="SLIDE", group=(2, 1))
p.note(798, 232, "Each note's own slide (CC 74), to Vital's slide.", MUTED, 11)
p.note(798, 248, "Factory patches: it moves OSC 1's wavetable.", MUTED, 11)
spaced(p.d, (662, 288), "PARAM LOCK", font(10, "SemiBold"), MUTED, spacing=1.5)
p.toggle("MPE Perf Param Lock", 662, 304, "amber", w=120, h=36, label="LOCK", group=(3, 0))
p.note(798, 322, "Keeps Press and Slide when a project or patch loads.", MUTED, 11)
p.d.line((662, 360, 1250, 360), fill=(38, 43, 51))
spaced(p.d, (662, 378), "MPE INPUT", font(10, "SemiBold"), MUTED, spacing=1.5)
p.d.rounded_rectangle((662, 396, 900, 436), 8, fill=(17, 20, 24), outline=(46, 52, 61))
p.value_label("Pressure In", "674 396 220 40", argb(ACC["coral"]), 17.0, "left verticallyCentred")
p.note(916, 408, "CH = the last note's channel, P = press,", MUTED, 11)
p.note(916, 424, "S = slide. CH stays 1: the MPC sends no MPE.", MUTED, 11)
p.note(662, 470, "The MPC sends per-note expression only while MPE is on for the track", TEXT, 11)
p.note(662, 486, "(in the MPC's own track settings). Turning it on there also turns on", MUTED, 11)
p.note(662, 502, "MPE ON and LOCK here.", MUTED, 11)
p.entries.append(G.entry("MPE back", "Button", G.button_data(pill_img(132, 40, "white", True, "BACK"), pill_img(132, 40, "white", False, "BACK"), 0, 2),
                         "1118 556 132 40", "No", "Hide", "Always", remap=[("Data", "CurrentSubTab")], invalidating=[panel_on(0)]))
PAGES.append(p)


# ============================================================================================ 1.1 panels
def panel_shell(p, k, title, acc, sub, art=None):
    """Full-screen panel below the header while Panel = k: blocker, background, title, CLOSE."""
    inv = [panel_on(k)]
    y0 = 64; bw, bh = W, H - y0
    def draw_title(d):
        d.ellipse((32, 26, 42, 36), fill=ACC[acc])
        tw = spaced(d, (52, 20), title, font(15, "Bold", display=True), TEXT, spacing=3)
        if sub:
            spaced(d, (64 + tw, 23), sub, font(11, "Medium"), MUTED, spacing=1.5)
    p.add(comp_button(clear_img(bw, bh), clear_img(bw, bh), k, NUM_PANELS, bw, bh, hide_qlinks=True), "Panel", f"0 {y0} {bw} {bh}", focusable=False, inv=inv)
    if art:   # its own full background (the art is drawn on it)
        name = f"panel_bg_{k}.png"
        if name not in ASSETS:
            im = Image.new("RGBA", (bw, bh), BG + (255,)); d = ImageDraw.Draw(im)
            d.rounded_rectangle((12, 4, bw - 12, bh - 12), 14, fill=(17, 19, 23), outline=BORDER, width=1)
            draw_title(d)
            art(d, im)
            save(im, name)
        p.image_inv(name, f"0 {y0} {bw} {bh}", inv)
    else:     # 1.5: one shared background for the plain panels, plus a small title image (saves ~2.9 MB decoded each)
        name = "panel_bg_plain.png"
        if name not in ASSETS:
            im = Image.new("RGBA", (bw, bh), BG + (255,))
            ImageDraw.Draw(im).rounded_rectangle((12, 4, bw - 12, bh - 12), 14, fill=(17, 19, 23), outline=BORDER, width=1)
            save(im, name)
        p.image_inv(name, f"0 {y0} {bw} {bh}", inv)
        tname = f"panel_title_{k}.png"
        if tname not in ASSETS:
            im = Image.new("RGBA", (760, 44), (0, 0, 0, 0)); draw_title(ImageDraw.Draw(im))
            box = im.getchannel("A").getbbox()
            save(im.crop((0, 0, box[2] + 2, 44)), tname)
        tw_, th_ = Image.open(os.path.join(OUT, tname)).size
        p.image_inv(tname, f"0 {y0} {tw_} {th_}", inv)
    # 1.5: one red CLOSE style in both states. A Button shows off_img while its param != buttonId, which is always
    # while the panel is open, so the old off image made CLOSE a dark grey pill that people missed.
    p.add(comp_button(close_img(130, 38), close_img(130, 38), 0, NUM_PANELS, 130, 38),
          "Panel", f"{W - 162} {y0 + 12} 130 38", focusable=False, inv=inv)
    return inv, y0


def knob_inv(p, pname, x, y, cap, acc, inv, size=56, bi=False):
    key, w, h = comp_knob(size, acc, bi)
    p.add(key, pname, f"{x} {y} {w} {h}", inv=inv)
    return w, h


def box_inv(p, pname, rect, acc, inv, size=14.0, colour=None, menu=False):
    x, y, w, h = rect
    p.add(comp_box(w, h, acc, menu, size, colour), pname, f"{x} {y} {w} {h}", inv=inv)


def toggle_inv(p, pname, x, y, acc, inv, w=70, h=32, label="ON"):
    p.add(comp_toggle(acc, w, h, label), pname, f"{x} {y} {w} {h}", inv=inv)


# ---- ARP
def step_strip(w, h):
    """Arp step cell, 4 frames: Off, On, Accent, Tie."""
    name = f"step_{w}x{h}.png"
    if name in ASSETS:
        return name
    S = 3; col = ACC["amber"]
    strip = Image.new("RGBA", (w, h * 4), (0, 0, 0, 0))
    for f in range(4):
        im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((S, S, w * S - S, h * S - S), 10 * S, fill=(21, 24, 28, 255), outline=(46, 52, 61, 255), width=S)
        if f > 0:
            top = {1: 0.42, 2: 0.12, 3: 0.42}[f]
            box = (6 * S, int(h * S * top), w * S - 6 * S, h * S - 6 * S)
            g = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(g).rounded_rectangle(box, 7 * S, fill=col + (140 if f == 2 else 90,))
            im.alpha_composite(g.filter(ImageFilter.GaussianBlur(3 * S)))
            ImageDraw.Draw(im).rounded_rectangle(box, 7 * S, fill=col + (255,) if f != 3 else tuple(int(c * 0.75) for c in col) + (255,))
            if f == 3:   # tie: joins on to the next step
                ImageDraw.Draw(im).rectangle((w * S - 12 * S, int(h * S * 0.55), w * S, int(h * S * 0.7)), fill=col + (255,))
            label = {1: "", 2: "ACC", 3: "TIE"}[f]
            if label:
                ImageDraw.Draw(im).text((w * S / 2, h * S * (0.24 if f == 3 else 0.05) + 12 * S), label, font=font(11 * S, "Bold"),
                                        fill=(11, 13, 16, 255) if f == 2 else col + (255,), anchor="mm")
        strip.paste(im.resize((w, h), Image.LANCZOS), (0, f * h))
    return save(strip, name)


def bar_img(w, h, rgb, name):
    if name in ASSETS:
        return name
    S = 3
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * S - 1, h * S - 1), min(w, h) * S // 2, fill=rgb + (255,))
    return save(im.resize((w, h), Image.LANCZOS), name)


ARP_MODES = ["UP", "DOWN", "UP/DN", "DN/UP", "RAND", "PLAYED", "CHORD"]


def arp_panel(p):
    inv, y0 = panel_shell(p, PANEL_ARP, "ARPEGGIATOR", "amber", "PLAYS THE NOTES YOU HOLD", art=arp_art)
    acc = "amber"
    toggle_inv(p, "Arp On", 640, y0 + 15, acc, inv, 70, 32, "ON")
    toggle_inv(p, "Arp Latch", 720, y0 + 15, acc, inv, 92, 32, "LATCH")
    # 1.4: CHORD (each played note becomes a chord, also with the arp off) and its voicing
    box_inv(p, "Chord", (896, y0 + 15, 104, 32), "violet", inv, size=14.0, colour=ACC["violet"])
    box_inv(p, "Chord Voicing", (1006, y0 + 15, 100, 32), "violet", inv, size=13.0, colour=TEXT)
    # 1.4: strum, under the chord boxes
    box_inv(p, "Chord Strum", (944, y0 + 55, 100, 30), "violet", inv, size=13.0, colour=ACC["violet"])
    box_inv(p, "Strum Direction", (1050, y0 + 55, 90, 30), "violet", inv, size=13.0, colour=TEXT)
    # mode
    p.d  # (header art is in the panel background)
    key, w, h = comp_seg(ARP_MODES, 112, 40, 8, acc)
    p.add(key, "Arp Mode", f"32 {y0 + 70} {w} {h}", inv=inv)
    # knobs
    for i, (pn, cap, bi) in enumerate([("Arp Rate", "RATE", False), ("Arp Octaves", "OCTAVES", False), ("Arp Gate", "GATE", False),
                                       ("Arp Swing", "SWING", False), ("Arp Accent", "ACCENT", False), ("Arp Length", "LENGTH", False)]):
        knob_inv(p, pn, 40 + i * 138, y0 + 136, cap, acc, inv, size=60)
    for i, pn in enumerate(["Arp Chance", "Arp Deja Vu", "Arp Loop"]):
        knob_inv(p, pn, 900 + i * 118, y0 + 136, "", "violet", inv, size=60)
    # steps
    n = 16; gx0 = 32; gw = W - 64; gap = 8
    cw = (gw - (n - 1) * gap) // n; ch = 132; sy = y0 + 300
    for k in range(n):
        cx = gx0 + k * (cw + gap)
        # play marker under the cell
        p.image_inv(bar_img(cw - 8, 5, ACC["white"], f"playmark_{cw - 8}.png"), f"{cx + 4} {sy + ch + 8} {cw - 8} 5",
                    inv + ["IndexedEnabling/%d/17/Parameter %d" % (k, PI["Arp Position"])])
        p.strip(step_strip(cw, ch), f"{cx} {sy} {cw} {ch}", 4, "Arp Step %d" % (k + 1), inv=inv)
        # length marker: a bar after the last step that plays
        p.image_inv(bar_img(4, ch + 20, ACC["amber"], f"lenmark_{ch + 20}.png"), f"{cx + cw + 2} {sy - 10} 4 {ch + 20}",
                    inv + ["IndexedEnabling/%d/16/Parameter %d" % (k, PI["Arp Length"])])
        p.add(comp_button(clear_img(cw, ch), clear_img(cw, ch), 1, 1, cw, ch), "Step Tap %d" % (k + 1), f"{cx} {sy} {cw} {ch}", focusable=False, inv=inv)


def arp_art(d, im):
    spaced(d, (836, 24), "CHORD", font(11, "SemiBold"), ACC["violet"], spacing=2)
    spaced(d, (884, 63), "STRUM", font(11, "SemiBold"), ACC["violet"], spacing=2)
    d.rounded_rectangle((944, 55, 1044, 85), 8, fill=(17, 20, 24), outline=ACC["violet"])
    d.rounded_rectangle((1050, 55, 1140, 85), 8, fill=(17, 20, 24), outline=(46, 52, 61))
    d.rounded_rectangle((896, 15, 1000, 47), 8, fill=(17, 20, 24), outline=ACC["violet"])
    d.rounded_rectangle((1006, 15, 1106, 47), 8, fill=(17, 20, 24), outline=(46, 52, 61))
    n = 16; gx0 = 32; gw = W - 64; gap = 8
    cw = (gw - (n - 1) * gap) // n; sy = 300
    spaced(d, (32, 54), "MODE", font(10, "SemiBold"), MUTED, spacing=1.5)
    spaced(d, (32, 270), "STEP PATTERN", font(11, "SemiBold"), LABEL, spacing=2)
    d.text((W - 32, 278), "tap a step:  ON  >  ACCENT  >  TIE  >  OFF", font=font(12), fill=MUTED, anchor="rm")
    for k in range(n):
        cx = gx0 + k * (cw + gap)
        d.text((cx + cw / 2, sy + 132 + 30), str(k + 1), font=font(13, "SemiBold"), fill=LABEL if k % 4 == 0 else MUTED, anchor="mm")
    for i, cap in enumerate(["RATE", "OCTAVES", "GATE", "SWING", "ACCENT", "LENGTH"]):
        x = 40 + i * 138
        spaced(d, (x + 36, 136 + 60 + 3), cap, font(10, "SemiBold"), LABEL, spacing=1, anchor="c")
    d.rounded_rectangle((880, 100, W - 32, 252), 12, fill=(21, 24, 28), outline=(38, 43, 51))
    spaced(d, (896, 110), "GENERATE", font(11, "SemiBold"), ACC["violet"], spacing=2)
    d.text((W - 48, 117), "LOOP replays the dice", font=font(11), fill=MUTED, anchor="rm")
    for i, cap in enumerate(["CHANCE", "DEJA VU", "LOOP"]):
        x = 900 + i * 118
        spaced(d, (x + 36, 136 + 60 + 3), cap, font(10, "SemiBold"), LABEL, spacing=1, anchor="c")
    d.text((32, 500), "Hold notes on the pads.  With the sequencer playing, steps lock to the bar.  LATCH keeps them going,"
           "  CHORD plays them all.  CHANCE skips steps at random;  DEJA VU 50% repeats the last LOOP steps' dice.",
           font=font(11), fill=MUTED)


# ---- GRAINZ: four big columns with value-driven particle pictures
GR_FRAMES = 24
def particles(kind, w, h, frames=GR_FRAMES):
    """My own glow-particle pictures; each frame is one value (0..1) so they grow with the control."""
    name = f"gr_{kind}_{w}x{h}.png"
    if name in ASSETS:
        return name
    rnd = random.Random({"grain": 7, "scatter": 11, "space": 5, "mix": 3}[kind])
    S = 2
    strip = Image.new("RGBA", (w, h * frames), (0, 0, 0, 0))
    cx, cy = w * S / 2, h * S / 2
    col = {"grain": (102, 214, 230), "scatter": (255, 179, 92), "space": (181, 156, 255), "mix": (233, 108, 220)}[kind]
    seeds = [(rnd.random(), rnd.random(), rnd.random()) for _ in range(140)]
    for f in range(frames):
        v = f / (frames - 1)
        im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
        d, g = ImageDraw.Draw(im), ImageDraw.Draw(glow)
        if kind == "grain":    # node cloud: more and bigger nodes, linked to their neighbours
            n = int(10 + 70 * v); rad = (0.22 + 0.22 * v) * min(w, h) * S
            pts = []
            for a, b, c in seeds[:n]:
                ang = a * math.tau; r = rad * math.sqrt(b)
                pts.append((cx + r * math.cos(ang) * 1.25, cy + r * math.sin(ang), 1.5 + 4.5 * c * (0.5 + v)))
            for i, (x1, y1, _) in enumerate(pts):
                for x2, y2, _ in pts[i + 1:]:
                    dd = math.hypot(x2 - x1, y2 - y1)
                    if dd < rad * 0.38:
                        d.line((x1, y1, x2, y2), fill=col + (int(110 * (1 - dd / (rad * 0.38))),), width=S)
            for x, y, r in pts:
                g.ellipse((x - r * 2.2 * S, y - r * 2.2 * S, x + r * 2.2 * S, y + r * 2.2 * S), fill=col + (120,))
                d.ellipse((x - r * S, y - r * S, x + r * S, y + r * S), fill=(235, 252, 255, 255))
        elif kind == "scatter":   # triangles thrown further out as SCATTER rises
            n = 40
            for a, b, c in seeds[:n]:
                ang = a * math.tau; r = (0.06 + 0.42 * v * (0.3 + 0.7 * b)) * min(w, h) * S * 1.1
                x, y = cx + r * math.cos(ang) * 1.3, cy + r * math.sin(ang)
                sz = (4 + 9 * c) * S; rot = c * math.tau + v * 2.0
                tri = [(x + sz * math.cos(rot + k * math.tau / 3), y + sz * math.sin(rot + k * math.tau / 3)) for k in range(3)]
                g.polygon(tri, fill=col + (150,))
                d.polygon(tri, outline=col + (255,), fill=col + (int(60 + 140 * c),))
        elif kind == "space":     # concentric spiral rings, more and wider with SPACE
            rings = 2 + int(7 * v)
            for k in range(rings):
                rr = (0.06 + 0.045 * k) * min(w, h) * S * (0.85 + 0.25 * v)
                start = k * 37 + v * 90
                bbox = (cx - rr * 1.3, cy - rr, cx + rr * 1.3, cy + rr)
                a = int(255 * (1 - k / (rings + 1)))
                g.arc(bbox, start, start + 280, fill=col + (140,), width=6 * S)
                d.arc(bbox, start, start + 280, fill=col + (a,), width=2 * S)
                ang = math.radians(start + 280)
                d.ellipse((cx + rr * 1.3 * math.cos(ang) - 3 * S, cy + rr * math.sin(ang) - 3 * S,
                           cx + rr * 1.3 * math.cos(ang) + 3 * S, cy + rr * math.sin(ang) + 3 * S), fill=(255, 255, 255, a))
        else:                     # mix: a magenta double helix, taller and brighter with MIX
            amp = (0.08 + 0.32 * v) * h * S
            for strand in (0, 1):
                prev = None
                for i in range(0, 121):
                    t = i / 120
                    x = w * S * (0.06 + 0.88 * t)
                    y = cy + amp * math.sin(t * math.tau * 2 + strand * math.pi)
                    if prev:
                        g.line((prev, (x, y)), fill=col + (130,), width=6 * S)
                        d.line((prev, (x, y)), fill=col + (int(110 + 145 * v),), width=2 * S)
                    prev = (x, y)
            for i in range(0, 25):
                t = i / 24
                x = w * S * (0.06 + 0.88 * t)
                y1 = cy + amp * math.sin(t * math.tau * 2); y2 = cy + amp * math.sin(t * math.tau * 2 + math.pi)
                d.line((x, y1, x, y2), fill=col + (int(40 + 90 * v),), width=S)
                for y in (y1, y2):
                    d.ellipse((x - 3 * S, y - 3 * S, x + 3 * S, y + 3 * S), fill=(255, 230, 252, 255))
        out = glow.filter(ImageFilter.GaussianBlur(5 * S))
        out.alpha_composite(im)
        strip.paste(out.resize((w, h), Image.LANCZOS), (0, f * h))
    return save(strip, name)


def thin_bar_strip(w, h, acc_rgb, frames=48):
    name = f"thinbar_{w}x{h}_{acc_rgb[0]}.png"
    if name in ASSETS:
        return name
    S = 3
    strip = Image.new("RGBA", (w, h * frames), (0, 0, 0, 0))
    for f in range(frames):
        v = f / (frames - 1)
        im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), h * S // 2, fill=(40, 45, 54, 255))
        if v > 0:
            d.rounded_rectangle((0, 0, max(h * S, int(w * S * v)), h * S - 1), h * S // 2, fill=acc_rgb + (255,))
        strip.paste(im.resize((w, h), Image.LANCZOS), (0, f * h))
    return save(strip, name)


def comp_drag(w, h, acc):
    """Invisible horizontal slider with focus: touch-drag across it, data wheel when focused."""
    key = f"drag_{w}x{h}_{acc}"
    if key not in DEFS:
        DEFS[key] = G.component_definition(G.control_actions("knob overlay"), [focus(acc, w, h), slider_bar(w, h)], "00000000")
    return key


GR_COLS = [("GRAIN", "Grain Size", "grain", (102, 214, 230)), ("SCATTER", "Grain Scatter", "scatter", (255, 179, 92)),
           ("SPACE", "Grain Space", "space", (181, 156, 255)), ("MIX", "Grain Mix", "mix", (233, 108, 220))]


def grain_art(d, im):
    cw = (W - 64 - 3 * 16) // 4
    for i, (title, _pn, _k, rgb) in enumerate(GR_COLS):
        x = 32 + i * (cw + 16)
        d.rounded_rectangle((x, 64, x + cw, 400), 16, fill=(12, 14, 17), outline=(34, 38, 45))
    spaced(d, (32, 420), "DETAIL", font(11, "SemiBold"), LABEL, spacing=2)
    for i, cap in enumerate(["", "POSITION", "PITCH", "", "SPREAD", "", "FEEDBACK"]):   # 0, 3, 5 follow the engine
        x = 40 + i * 140
        if cap:
            spaced(d, (x + 36, 440 + 56 + 3), cap, font(10, "SemiBold"), LABEL, spacing=1, anchor="c")
    spaced(d, (1026, 444), "SYNC", font(10, "SemiBold"), MUTED, spacing=1.5)
    d.rounded_rectangle((1026, 464, 1246, 504), 8, fill=(17, 20, 24), outline=(46, 52, 61))


GR_ENGINES = ["GRAINZ", "PARTICLE", "STRETCH", "LOOP", "SPECTRAL"]
# Column titles: GRAINZ's own engine, and the four texture modes (same parameters, the processor's meaning).
GR_TITLES = {0: ["GRAIN", "SCATTER", "SPACE", "MIX"], 1: ["SIZE", "DENSITY", "REVERB", "MIX"]}
GR_HINTS = ["our own grain cloud: up to 40 grains from the last 1.5 s",
            "grains from the last second: DENSITY centre = few, left = regular, right = random",
            "time stretch / pitch shift: SIZE = window size, DENSITY = diffusion, TEXTURE = filter",
            "looping delay: POSITION = delay time, FREEZE loops it, SIZE = loop length, TEXTURE = filter",
            "spectral: SIZE = warp, DENSITY = refresh / phase blur, TEXTURE = quantise"]


def text_img(text, f, colour, w, h, anchor="c", spacing=1.5):
    safe = "".join(ch for ch in text.lower() if ch.isalnum())[:40]
    name = f"txt_{safe}_{w}x{h}_{colour[0]}{colour[1]}{colour[2]}.png"
    if name in ASSETS:
        return name
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = {"c": w / 2, "l": 0, "r": w}[anchor]
    spaced(d, (x, 0), text, f, colour, spacing=spacing, anchor=anchor)
    return save(im, name)


def grain_mode_on(k):
    return "IndexedEnabling/%d/%d/Parameter %d" % (k, len(GR_ENGINES), PI["Grain Mode"])


def grain_panel(p):
    inv, y0 = panel_shell(p, PANEL_GRAIN, "GRAINZ", "pink", "", art=grain_art)
    toggle_inv(p, "Grain On", 176, y0 + 15, "pink", inv, 70, 32, "ON")
    toggle_inv(p, "Grain Freeze", 254, y0 + 15, "pink", inv, 100, 32, "FREEZE")
    key, w_, h_ = comp_seg(GR_ENGINES, 138, 32, 6, "pink")
    p.add(key, "Grain Mode", f"376 {y0 + 15} {w_} {h_}", inv=inv)
    # per-engine text: column titles, detail captions, a one-line hint
    cwt = (W - 64 - 3 * 16) // 4
    for k in range(len(GR_ENGINES)):
        cond = inv + [grain_mode_on(k)]
        titles = GR_TITLES[0 if k == 0 else 1]
        for i, t in enumerate(titles):
            x = 32 + i * (cwt + 16)
            p.image_inv(text_img(t, font(17, "Bold", display=True), (232, 236, 241), cwt, 24, spacing=5), f"{x} {y0 + 78} {cwt} 24", cond)
        caps = ["DENSITY", "PITCH RND", "REVERSE"] if k == 0 else ["TEXTURE", "", ""]
        for slot, cap in zip((0, 3, 5), caps):
            if cap:
                p.image_inv(text_img(cap, font(10, "SemiBold"), LABEL, 120, 14, spacing=1), f"{40 + slot * 140 + 36 - 60} {y0 + 499} 120 14", cond)
        p.image_inv(text_img(GR_HINTS[k], font(11), MUTED, 860, 16, anchor="l", spacing=0.3), f"120 {y0 + 420} 860 16", cond)
    cw = (W - 64 - 3 * 16) // 4
    for i, (title, pn, kind, rgb) in enumerate(GR_COLS):
        x = 32 + i * (cw + 16)
        pw, ph = cw - 24, 196
        p.strip(particles(kind, pw, ph), f"{x + 12} {y0 + 106} {pw} {ph}", GR_FRAMES, pn, inv=inv)
        p.value_label(pn, f"{x} {y0 + 300} {cw} 50", argb((242, 245, 248)), 38.0, inv=inv, style="Bold")
        p.strip(thin_bar_strip(cw - 60, 6, rgb), f"{x + 30} {y0 + 360} {cw - 60} 6", 48, pn, inv=inv)
        p.add(comp_drag(cw, 336, "pink"), pn, f"{x} {y0 + 64} {cw} 336", inv=inv)
    for i, (pn, bi) in enumerate([(None, False), ("Grain Position", False), ("Grain Pitch", True), (None, False),
                                  ("Grain Spread", False), (None, False), ("Grain Feedback", False)]):
        if pn:
            knob_inv(p, pn, 40 + i * 140, y0 + 440, "", "pink", inv, size=56, bi=bi)
    # Slots 0, 3, 5: GRAINZ's own controls, or TEXTURE in the texture modes (one copy per mode: no "any of" condition).
    for slot, pn in ((0, "Grain Density"), (3, "Grain Pitch Rnd"), (5, "Grain Reverse")):
        knob_inv(p, pn, 40 + slot * 140, y0 + 440, "", "pink", inv + [grain_mode_on(0)], size=56)
    for k in range(1, len(GR_ENGINES)):
        knob_inv(p, "Grain Texture", 40, y0 + 440, "", "pink", inv + [grain_mode_on(k)], size=56)
    box_inv(p, "Grain Sync", (1026, y0 + 464, 220, 40), "pink", inv, 17.0)


# ---- MOD matrix
def amount_strip(w, h, frames=49):
    """Bipolar amount bar: fills from the centre to the value."""
    name = f"amount_{w}x{h}.png"
    if name in ASSETS:
        return name
    S = 3; col = ACC["teal"]; neg = ACC["coral"]
    strip = Image.new("RGBA", (w, h * frames), (0, 0, 0, 0))
    for f in range(frames):
        v = f / (frames - 1) * 2 - 1
        im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((S, S, w * S - S, h * S - S), 8 * S, fill=(17, 20, 24, 255), outline=(46, 52, 61, 255), width=S)
        mid = w * S / 2
        if abs(v) > 0.01:
            x2 = mid + v * (w * S / 2 - 6 * S)
            d.rounded_rectangle((min(mid, x2), 6 * S, max(mid, x2), h * S - 6 * S), 4 * S, fill=(col if v > 0 else neg) + (200,))
        d.line((mid, 4 * S, mid, h * S - 4 * S), fill=(90, 98, 110, 255), width=S)
        strip.paste(im.resize((w, h), Image.LANCZOS), (0, f * h))
    return save(strip, name)


def shape_strip(w, h):
    """LFO shape picture, 5 frames: Sine, Triangle, Saw Up, Saw Down, Square."""
    name = f"lfoshape_{w}x{h}.png"
    if name in ASSETS:
        return name
    S = 3; col = ACC["teal"]
    strip = Image.new("RGBA", (w, h * 5), (0, 0, 0, 0))
    for f in range(5):
        im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        pts = []
        for i in range(201):
            t = i / 200 * 2
            ph = t % 1
            y = {0: math.sin(ph * math.tau), 1: 1 - 4 * abs(ph - 0.5) if True else 0, 2: ph * 2 - 1, 3: 1 - ph * 2,
                 4: 1 if ph < 0.5 else -1}[f]
            if f == 1:
                y = 4 * abs(ph - 0.5) - 1
            pts.append((w * S * (0.06 + 0.88 * i / 200), h * S / 2 - y * h * S * 0.36))
        glow_line(im, pts, col, width=int(2.4 * S), glow=4 * S)
        strip.paste(im.resize((w, h), Image.LANCZOS), (0, f * h))
    return save(strip, name)


def mod_art(d, im):
    spaced(d, (32, 64), "", font(10), MUTED)


def mod_panel(p):
    for k in (PANEL_MOD1, PANEL_MOD2, PANEL_LFO, PANEL_GEN):
        sub = {PANEL_MOD1: "SLOTS 1 - 8", PANEL_MOD2: "SLOTS 9 - 16", PANEL_LFO: "MATRIX LFOs", PANEL_GEN: "RANDOM SOURCES"}[k]
        first = 0 if k == PANEL_MOD1 else 8
        art = {PANEL_LFO: lfo_art, PANEL_GEN: gen_art}.get(k) or (lambda d, im, first=first: mod_rows_art(d, im, first))
        inv, y0 = panel_shell(p, k, "MOD MATRIX", "teal", sub, art=art)
        # tabs
        for j, (lab, val) in enumerate([("1 - 8", PANEL_MOD1), ("9 - 16", PANEL_MOD2), ("LFOs", PANEL_LFO), ("GEN", PANEL_GEN)]):
            p.add(comp_button(pill_img(104, 36, "teal", True, lab), pill_img(104, 36, "teal", False, lab), val, NUM_PANELS, 104, 36),
                  "Panel", f"{560 + j * 112} {y0 + 13} 104 36", focusable=False, inv=inv)
        if k == PANEL_GEN:
            for o in range(2):
                x = 32 + o * 310
                p.strip(gen_meter_strip(200, 300, ("violet", "teal")[o]), f"{x + 52} {y0 + 104} 200 300", 13, f"Gen {o + 1} Out", inv=inv)
            box_inv(p, "Gen Rate", (712, y0 + 104, 160, 40), "violet", inv, 18.0, colour=TEXT)
            for i, pn in enumerate(["Gen Spread", "Gen Bias", "Gen Steps", "Gen Deja Vu", "Gen Length"]):
                cx = 690 + (i % 3) * 186; cy = y0 + 180 + (i // 3) * 150
                knob_inv(p, pn, cx, cy, "", "violet", inv, size=70)
            continue
        if k == PANEL_LFO:
            cw = (W - 64 - 3 * 16) // 4
            for i in range(4):
                x = 32 + i * (cw + 16); n = i + 1
                p.strip(shape_strip(cw - 24, 90), f"{x + 12} {y0 + 104} {cw - 24} 90", 5, f"LFO{n} Shape", inv=inv)
                key, w, h = comp_seg(["SIN", "TRI", "UP", "DN", "SQR"], (cw - 24 - 4 * 4) // 5, 32, 4, "teal")
                p.add(key, f"LFO{n} Shape", f"{x + 12} {y0 + 204} {w} {h}", inv=inv)
                box_inv(p, f"LFO{n} Sync", (x + 100, y0 + 254, cw - 112, 34), "teal", inv, 17.0, colour=TEXT)
                box_inv(p, f"LFO{n} Tempo", (x + 100, y0 + 298, cw - 112, 34), "teal", inv, 17.0, colour=TEXT)
                box_inv(p, f"LFO{n} Mode", (x + 100, y0 + 342, cw - 112, 34), "teal", inv, 17.0, colour=TEXT)
                knob_inv(p, f"LFO{n} Rate", x + (cw - 72) // 2, y0 + 400, "", "teal", inv, size=56)
            continue
        first = 0 if k == PANEL_MOD1 else 8
        for r in range(8):
            s_ = first + r + 1
            y = y0 + 100 + r * 56
            box_inv(p, f"Mod {s_} Source", (100, y, 300, 44), "teal", inv, 18.0, colour=TEXT)
            box_inv(p, f"Mod {s_} Dest", (470, y, 330, 44), "teal", inv, 18.0, colour=TEXT)
            p.strip(amount_strip(406, 44), f"830 {y} 406 44", 49, f"Mod {s_} Amount", inv=inv)
            p.add(comp_box(406, 44, "teal", False, 18.0, TEXT), f"Mod {s_} Amount", f"830 {y} 406 44", inv=inv)


def gen_meter_strip(w, h, acc, frames=13):
    """GEN output: a level column with a glowing marker, one frame per 1/12 of the range."""
    name = f"genmeter_{w}x{h}_{acc}.png"
    if name in ASSETS:
        return name
    col = ACC[acc]
    strip = Image.new("RGBA", (w, h * frames), (0, 0, 0, 0))
    for f in range(frames):
        v = f / (frames - 1)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        top = int(14 + (h - 28) * (1 - v))
        d.rounded_rectangle((w // 2 - 34, top, w // 2 + 34, h - 14), 10, fill=col + (60,))
        glow_line(im, [(w // 2 - 70, top), (w // 2 + 70, top)], col, width=4, glow=6)
        strip.paste(im, (0, f * h))
    return save(strip, name)


def gen_art(d, im):
    for o in range(2):
        x = 32 + o * 310
        d.rounded_rectangle((x, 64, x + 304, H - 64 - 24), 14, fill=(21, 24, 28), outline=(38, 43, 51))
        spaced(d, (x + 14, 76), f"GEN {o + 1}", font(14, "Bold", display=True), ACC[("violet", "teal")[o]], spacing=2)
        d.rounded_rectangle((x + 12, 104, x + 292, 404), 8, fill=WELL, outline=WELL_EDGE)
        d.text((x + 152, 430), "pick GEN %d as a SOURCE in a slot" % (o + 1), font=font(11), fill=MUTED, anchor="mm")
    x0 = 672
    d.rounded_rectangle((x0, 64, W - 32, H - 64 - 24), 14, fill=(21, 24, 28), outline=(38, 43, 51))
    spaced(d, (x0 + 14, 76), "SHARED", font(14, "Bold", display=True), ACC["violet"], spacing=2)
    d.rounded_rectangle((712, 104, 872, 144), 10, fill=(17, 20, 24), outline=(46, 52, 61))
    spaced(d, (x0 + 210, 118), "RATE  (a new value every step)", font(10, "SemiBold"), MUTED, spacing=1)
    for i, cap in enumerate(["SPREAD", "BIAS", "STEPS", "DEJA VU", "LENGTH"]):
        cx = 690 + (i % 3) * 186; cy = 180 + (i // 3) * 150
        spaced(d, (cx + 43, cy + 70 + 4), cap, font(10, "SemiBold"), LABEL, spacing=1, anchor="c")
    for j, t in enumerate(["SPREAD narrow > even > the extremes.  BIAS leans low or high.",
                           "STEPS 0 glides, 100% jumps.  DEJA VU 50% loops LENGTH steps,",
                           "more shuffles that loop, less lets new values in."]):
        d.text((x0 + 18, 462 + j * 20), t, font=font(11), fill=MUTED)


def mod_rows_art(d, im, first):
    spaced(d, (100, 70), "SOURCE", font(10, "SemiBold"), MUTED, spacing=1.5)
    spaced(d, (470, 70), "DESTINATION", font(10, "SemiBold"), MUTED, spacing=1.5)
    spaced(d, (830, 70), "AMOUNT", font(10, "SemiBold"), MUTED, spacing=1.5)
    d.text((W - 32, 76), "drag across a box, or turn the data wheel", font=font(11), fill=MUTED, anchor="rm")
    for r in range(8):
        y = 100 + r * 56
        d.rounded_rectangle((32, y, W - 32, y + 44), 12, fill=(21, 24, 28), outline=(38, 43, 51))
        d.rounded_rectangle((100, y, 400, y + 44), 10, fill=(17, 20, 24), outline=(46, 52, 61))
        d.rounded_rectangle((470, y, 800, y + 44), 10, fill=(17, 20, 24), outline=(46, 52, 61))
        d.line((414, y + 22, 452, y + 22), fill=ACC["teal"], width=2)
        d.polygon([(452, y + 16), (461, y + 22), (452, y + 28)], fill=ACC["teal"])
        d.text((66, y + 22), str(first + r + 1), font=font(18, "Bold"), fill=ACC["teal"], anchor="mm")
    # slot numbers are drawn per page in mod_panel's background (same art for both slot pages, numbers differ)


def lfo_art(d, im):
    cw = (W - 64 - 3 * 16) // 4
    for i in range(4):
        x = 32 + i * (cw + 16)
        d.rounded_rectangle((x, 64, x + cw, H - 64 - 24), 14, fill=(21, 24, 28), outline=(38, 43, 51))
        spaced(d, (x + 14, 76), f"LFO {i + 1}", font(14, "Bold", display=True), ACC["teal"], spacing=2)
        d.rounded_rectangle((x + 12, 104, x + cw - 12, 194), 8, fill=WELL, outline=WELL_EDGE)
        for j, t in enumerate(["SYNC", "TEMPO", "MODE"]):
            spaced(d, (x + 14, 264 + j * 44), t, font(10, "SemiBold"), MUTED, spacing=1.5)
            d.rounded_rectangle((x + 100, 254 + j * 44, x + cw - 12, 288 + j * 44), 8, fill=(17, 20, 24), outline=(46, 52, 61))
        spaced(d, (x + cw / 2, 400 + 56 + 3), "RATE (SYNC = SECONDS)", font(10, "SemiBold"), LABEL, spacing=1, anchor="c")


# ============================================================================================ 1.5 BIG layout
# BIG (header button, "Big UI") shows one section of the page at a time with larger controls: a tab row picks the
# section ("Big Tab", shared by all pages). Same parameters and Q-Links as the normal layout; only the screen differs.
# Displays reuse the normal film strips at a larger size (MPC draws a film-strip frame into the component's bounds).
BIG_Y0 = 138                  # section panel top (the tab row is above it)
BIG_KNOB, BIG_VSIZE = 96, 24.0


def big_tab_img(w, h, acc, on, label):
    name = "bigtab_%dx%d_%s_%s_%s.png" % (w, h, acc, "".join(c for c in label.lower() if c.isalnum()), "on" if on else "off")
    if name in ASSETS:
        return name
    S = 3
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    col = ACC[acc]
    f = font(int(21 * S), "Bold", display=True)
    if on:
        d.rounded_rectangle((S, S, w * S - S, h * S - S), 12 * S, fill=col + (255,))
        spaced(d, (w * S / 2, h * S / 2 - 13 * S), label, f, (11, 31, 24), spacing=2 * S, anchor="c")
    else:
        d.rounded_rectangle((S, S, w * S - S, h * S - S), 12 * S, fill=(21, 24, 28, 255), outline=(46, 52, 61, 255), width=S)
        tw = sum(d.textlength(c, font=f) for c in label) + 2 * S * (len(label) - 1)
        x = (w * S - tw) / 2 + 9 * S
        d.ellipse((x - 20 * S, h * S / 2 - 5 * S, x - 10 * S, h * S / 2 + 5 * S), fill=col + (255,))
        spaced(d, (x, h * S / 2 - 13 * S), label, f, MUTED, spacing=2 * S)
    return save(im.resize((w, h), Image.LANCZOS), name)


def big_cover_img():
    """Opaque cover over the normal page while BIG is on, with the section panel drawn in (one image for every page)."""
    name = "big_cover.png"
    if name not in ASSETS:
        im = Image.new("RGBA", (W, H - 64), BG + (255,))
        ImageDraw.Draw(im).rounded_rectangle((16, BIG_Y0 - 64, W - 16, H - 16 - 64), 14, fill=PANEL, outline=BORDER, width=1)
        save(im, name)
    return name


class BigArt:
    """The section's static art (title, captions, box outlines), drawn on a see-through layer. Saved as small tiles
    holding only what was drawn (1.5: one full-screen image per section cost about 66 MB of decoded images for BIG);
    the panel and the display wells are shared images."""
    def __init__(self):
        self.im = Image.new("RGBA", (W, H - BIG_Y0 + 2), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def y(self, v):
        return v - BIG_Y0

    def tiles(self, prefix, tw=160, th=60):
        """[(file, x, y, w, h)] of the non-empty parts, in screen coordinates."""
        out = []
        for ty in range(0, self.im.size[1], th):
            for tx in range(0, self.im.size[0], tw):
                part = self.im.crop((tx, ty, min(tx + tw, self.im.size[0]), min(ty + th, self.im.size[1])))
                box = part.getchannel("A").getbbox()
                if not box:
                    continue
                part = part.crop(box)
                name = f"{prefix}_{len(out)}.png"
                if name not in ASSETS:
                    save(part, name)
                out.append((name, tx + box[0], BIG_Y0 + ty + box[1], part.size[0], part.size[1]))
        return out


def big_shared_img(name, w, h, fill, outline, radius):
    """A plain rounded box shared by every BIG section (the panel, the display wells)."""
    if name not in ASSETS:
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=fill, outline=outline, width=1)
        save(im, name)
    return name


def big_section(p, sec, inv):
    art = BigArt(); d = art.d; Y = art.y
    acc = sec["acc"]
    ent = lambda e: p.entries.append(e)   # noqa: E731
    gate = inv + [panel_on(0)]
    if sec.get("title"):
        tw = spaced(d, (36, Y(150)), sec["title"], font(28, "Bold", display=True), ACC[acc], spacing=3)
        if sec.get("sub"):
            spaced(d, (52 + tw, Y(160)), sec["sub"], font(15, "SemiBold"), MUTED, spacing=2)
    disp = sec.get("display")
    rx0, rx1, ry = 32, W - 32, 196 if sec.get("display") else 236   # without a display, the row goes under the title
    if disp:
        lx0, ly0, lx1, ly1 = 32, 196, 640, 596
        rx0 = 668
        p.image_inv(big_shared_img("big_well.png", lx1 - lx0, ly1 - ly0, WELL, WELL_EDGE, 12), f"{lx0} {ly0} {lx1 - lx0} {ly1 - ly0}", gate)
        kind = disp[0]
        if kind in ("wt", "flt"):
            dw, dh = 600, 322
            dx, dy = (lx0 + lx1 - dw) // 2, (ly0 + ly1 - dh) // 2
            r = f"{dx} {dy} {dw} {dh}"
            if kind == "wt":
                _, n, wkind = disp
                for t, tk in enumerate(TABLE_KINDS):
                    pick = "IndexedEnabling/%d/%d/Parameter %d" % (t, NUM_TABLE_CHOICES, PI[f"Osc{n} Table"])
                    frames = 48 if tk is None else (1 if tk in ("sine", "tri", "sawpure", "square") else 16)
                    img = wt_strip(tk or wkind, OSC_ACC[n - 1], frames)
                    p.strip(img, r, frames, f"Osc{n} WT Pos", inv=gate + [pick])
                    p.strip(img, r, frames, f"Osc{n} WT Live", inv=gate + [pick, LIVE_ON])
                img = wt_strip("wav", OSC_ACC[n - 1], 16)   # 1.5: your own WAVs, and their bars (WAV Bars)
                p.strip(img, r, 16, f"Osc{n} WT Pos", inv=gate + [wav_on(n)])
                p.strip(img, r, 16, f"Osc{n} WT Live", inv=gate + [wav_on(n), LIVE_ON])
                wave_bars(p, n, (dx, dy, dx + dw, dy + dh), OSC_ACC[n - 1], gate)
            else:
                _, cut, model, facc = disp
                live = {"F1 Cutoff": "F1 Cut Live", "F2 Cutoff": "F2 Cut Live"}[cut]
                for m in range(8):
                    mk = "IndexedEnabling/%d/8/Parameter %d" % (m, PI[model])
                    p.strip(filter_strip(MODEL_FAMILY[m], facc), r, 48, cut, inv=gate + [mk])
                    p.strip(filter_strip(MODEL_FAMILY[m], facc), r, 48, live, inv=gate + [mk, LIVE_ON])
        elif kind == "env":
            _, name, eacc, pre = disp
            ent(G.entry(name + " big", "Envelope", env_data(name, eacc, [PI[f"{pre} {x}"] for x in ("Attack", "Decay", "Sustain", "Release")]),
                        f"{lx0 + 4} {ly0 + 4} {lx1 - lx0 - 8} {ly1 - ly0 - 8}", "No", "Hide", "Always", invalidating=gate))
        elif kind == "icon":
            _, icon, iacc = disp
            iw, ih = 600, 236
            p.image_inv(fx_icon(icon, iacc, iw, ih), f"{(lx0 + lx1 - iw) // 2} {(ly0 + ly1 - ih) // 2} {iw} {ih}", gate)
    # top row: boxes, toggles, segments (label above each)
    items = sec.get("controls", [])
    if items:
        gap = 16
        widths = []
        for it in items:
            if it[0] == "seg":
                widths.append(len(it[3]) * 104 + (len(it[3]) - 1) * 8)
            elif it[0] == "toggle":
                widths.append(130)
            else:
                widths.append(None)
        fixed = sum(w for w in widths if w) + gap * (len(items) - 1)
        nflex = sum(1 for w in widths if w is None)
        flex = min(360, (rx1 - rx0 - fixed) // nflex) if nflex else 0
        x = rx0
        for it, w in zip(items, widths):
            w = w or flex
            kind, pname, label = it[0], it[1], it[2]
            spaced(d, (x, Y(ry - 26)), label, font(15, "SemiBold"), LABEL, spacing=2)
            iacc = it[4] if kind == "seg" and len(it) > 4 else (it[3] if kind == "toggle" and len(it) > 3 else acc)
            if kind in ("box", "table", "picker"):
                d.rounded_rectangle((x, Y(ry), x + w, Y(ry + 52)), 10, fill=(17, 20, 24), outline=(46, 52, 61), width=1)
                d.line((x + w - 34, Y(ry + 21), x + w - 26, Y(ry + 30), x + w - 18, Y(ry + 21)), fill=MUTED, width=2, joint="curve")
                p.add(comp_box(w - 40, 52, acc, kind == "box", 22.0, TEXT, show_value=kind != "table"), pname, f"{x} {ry} {w - 40} 52",
                      focusable=kind == "box", inv=gate)
                if kind == "table":   # 1.5: the name from Osc<n> Table Name (see table_box)
                    p.value_label(f"Osc{it[3]} Table Name", f"{x + 4} {ry} {w - 48} 52", argb(TEXT), 22.0, inv=gate)
                if kind == "table":
                    p.add(comp_button(clear_img(w, 52), clear_img(w, 52), PANEL_TABLES1 + it[3] - 1, NUM_PANELS, w, 52), "Panel",
                          f"{x} {ry} {w} 52", focusable=False, inv=gate)
                elif kind == "picker":
                    p.add(comp_button(clear_img(w, 52), clear_img(w, 52), it[3], NUM_PANELS, w, 52), "Panel",
                          f"{x} {ry} {w} 52", focusable=False, inv=gate)
            elif kind == "toggle":
                p.add(comp_toggle(iacc, 130, 52, "ON"), pname, f"{x} {ry} 130 52", inv=gate)
            elif kind == "seg":
                key, sw, sh = comp_seg(it[3], 104, 52, 8, iacc)
                p.add(key, pname, f"{x} {ry} {sw} {sh}", inv=gate)
            x += w + gap
        ry += 52 + 40
    # knobs: one or more rows, up to 4 per row, centred in the free space
    rows = sec.get("knob_rows") or ([("", acc, sec["knobs"])] if sec.get("knobs") else [])
    if rows:
        free_top, free_bot = ry, 596
        for size in (BIG_KNOB, 72, 56):   # the biggest that fits; 72 and 56 are the normal pages' sizes (shared strips)
            kh = size + 66
            total = len(rows) * kh + (len(rows) - 1) * 14
            if total <= free_bot - free_top:
                break
        vsize = BIG_VSIZE
        y = free_top + max(0, (free_bot - free_top - total) // 2)
        for title, racc, knobs in rows:
            x0 = rx0
            if title:
                d.ellipse((rx0, Y(y + 6), rx0 + 10, Y(y + 16)), fill=ACC[racc])
                spaced(d, (rx0 + 18, Y(y)), title, font(17, "Bold", display=True), ACC[racc], spacing=2)
                x0 = rx0 + 120
            n = len(knobs)
            cw = (rx1 - x0) / n
            for i, k in enumerate(knobs):
                pname, cap = k[0], k[1]
                bi = len(k) > 2 and k[2]
                key, kw, _ = comp_knob(size, racc, bi, vsize, size + 34)
                kx = int(x0 + cw * i + (cw - kw) / 2)
                p.add(key, pname, f"{kx} {y} {kw} {size + 34 + int(vsize + 3)}", inv=gate)
                if cap:
                    spaced(d, (kx + kw / 2, Y(y + size + 6)), cap, font(18, "Bold"), LABEL, spacing=2, anchor="c")
                elif len(k) > 3:   # a name that comes from the patch (macro names)
                    p.value_label(k[3], f"{kx - 30} {y + size + 6} {kw + 60} 24", argb(LABEL), 18.0, inv=gate)
            y += kh + 14
    if sec.get("custom"):
        sec["custom"](p, art, gate)
    if sec.get("note"):
        spaced(d, (36, Y(586)), sec["note"], font(13, "Medium"), MUTED, spacing=1)
    # the art goes under this section's controls (the caller inserts the tiles before them)
    return art.tiles("bigart_%d_%s" % (p.fn, "".join(c for c in sec["tab"].lower() if c.isalnum())))


def big_page(p, sections):
    """Adds the BIG layout to page p: cover, tab row, and each section (shown while its tab is picked)."""
    p.gate = [BIG_ON]
    cover = big_cover_img()
    # Blocker + cover: catch taps on the empty parts and hide the normal page.
    p.add(comp_button(clear_img(W, H - 64), clear_img(W, H - 64), 1, 2, W, H - 64, hide_qlinks=True), "Big UI", f"0 64 {W} {H - 64}", focusable=False)
    p.image_inv(cover, f"0 64 {W} {H - 64}", [BIG_ON, panel_on(0)])
    n = len(sections)
    tw = (W - 32 - 10 * (n - 1)) // n
    for t, sec in enumerate(sections):
        x = 16 + t * (tw + 10)
        p.add(comp_button(big_tab_img(tw, 50, sec["acc"], True, sec["tab"]), big_tab_img(tw, 50, sec["acc"], False, sec["tab"]), t, BIG_TABS, tw, 50),
              "Big Tab", f"{x} 76 {tw} 50", focusable=False)
    for t in range(BIG_TABS):
        sec = sections[min(t, n - 1)]   # a tab number this page doesn't have shows its last section
        inv = [BIG_ON, big_tab(t)]
        start = len(p.entries)
        tiles = big_section(p, sec, inv)
        for i, (name, x, y, w, h) in enumerate(tiles):
            p.entries.insert(start + i, G.entry(name, "Image", G.obj(("version", 2), ("imageType", "Regular"), ("colour", "0"), ("image", name)),
                                                f"{x} {y} {w} {h}", "No", "Hide", "Always", invalidating=inv + [panel_on(0)]))
    p.gate = [BIG_OFF]


# ---- what each page shows in BIG
def osc_section(n, knobs):
    acc = OSC_ACC[n - 1]
    return dict(tab=f"OSC {n}", title=f"OSC {n}", acc=acc, display=("wt", n, WAVE_KIND[n - 1]),
                controls=[("table", f"Osc{n} Table", "TABLE", n), ("box", f"Osc{n} Warp Mode", "WARP")], knobs=knobs)


def env_section(pre, nm, acc, sub):
    return dict(tab=nm, title=nm, sub=sub, acc=acc, display=("env", nm, acc, pre),
                knobs=[(f"{pre} Attack", "ATTACK"), (f"{pre} Decay", "DECAY"), (f"{pre} Sustain", "SUSTAIN"), (f"{pre} Release", "RELEASE")])


MACRO_KNOBS = [("Macro %d" % (i + 1), "", False, "Macro %d Name" % (i + 1)) for i in range(4)]
BIG = {
    "MAIN": [osc_section(n, [(f"Osc{n} WT Pos", "WT POS"), (f"Osc{n} Unison", "UNISON"), (f"Osc{n} Detune", "DETUNE"), (f"Osc{n} Level", "LEVEL")])
             for n in (1, 2, 3)] + [
        dict(tab="FILTER 1", title="FILTER 1", acc="pink", display=("flt", "F1 Cutoff", "F1 Model", "pink"), controls=[("box", "F1 Model", "MODEL")],
             knobs=[("F1 Cutoff", "CUTOFF"), ("F1 Reso", "RESO"), ("F1 Drive", "DRIVE"), ("F1 Blend", "BLEND")]),
        dict(tab="MACROS", title="MACROS", sub="NAMES COME FROM THE PATCH", acc="white", knob_rows=[("", "white", MACRO_KNOBS)])],
    "OSC": [osc_section(n, [(f"Osc{n} Transp", "TRANSP", True), (f"Osc{n} Fine", "FINE", True), (f"Osc{n} Warp", "WARP"), (f"Osc{n} Morph", "MORPH")])
            for n in (1, 2, 3)] + [
        dict(tab="SOURCES", title="SOURCES", sub="ON / OFF", acc="white",
             controls=[("toggle", "Osc1 On", "OSC 1", "mint"), ("toggle", "Osc2 On", "OSC 2", "blue"), ("toggle", "Osc3 On", "OSC 3", "amber"),
                       ("toggle", "Noise/Smp On", "NOISE / SAMPLE", "violet")]),
        dict(tab="MIX", title="MIX", acc="white",
             knob_rows=[(f"OSC {n}", OSC_ACC[n - 1], [(f"Osc{n} Level", "LEVEL"), (f"Osc{n} Unison", "UNISON"), (f"Osc{n} Detune", "DETUNE"), (f"Osc{n} WT Pos", "WT POS")])
                        for n in (1, 2, 3)])],
    "FILTER": [
        dict(tab="FILTER 1", title="FILTER 1", acc="pink", display=("flt", "F1 Cutoff", "F1 Model", "pink"), controls=[("box", "F1 Model", "MODEL")],
             knob_rows=[("", "pink", [("F1 Cutoff", "CUTOFF"), ("F1 Reso", "RESO"), ("F1 Drive", "DRIVE"), ("F1 Blend", "BLEND")]),
                        ("", "pink", [("F1 Style", "STYLE"), ("F1 Keytrack", "KEYTRK", True), ("F1 Mix", "MIX")])]),
        dict(tab="FILTER 2", title="FILTER 2", acc="violet", display=("flt", "F2 Cutoff", "F2 Model", "violet"), controls=[("box", "F2 Model", "MODEL")],
             knob_rows=[("", "violet", [("F2 Cutoff", "CUTOFF"), ("F2 Reso", "RESO"), ("F2 Drive", "DRIVE"), ("F2 Blend", "BLEND")]),
                        ("", "violet", [("F2 Style", "STYLE"), ("F2 Keytrack", "KEYTRK", True), ("F2 Mix", "MIX")])]),
        dict(tab="VOICE", title="VOICE", sub="ROUTING · GLIDE", acc="white",
             controls=[("toggle", "F1 On", "FILTER 1", "pink"), ("toggle", "F2 On", "FILTER 2", "violet"), ("toggle", "Legato", "LEGATO", "white")],
             knobs=[("Glide", "GLIDE")]),
        env_section("Env2", "ENV 2", "blue", "OFTEN THE FILTER ENVELOPE")],
    "ENV/MAC": [env_section("Amp", "ENV 1", "mint", "AMP"), env_section("Env2", "ENV 2", "blue", "MOD"), env_section("Env3", "ENV 3", "amber", "MOD"),
                dict(tab="MACROS", title="MACROS", sub="NAMES COME FROM THE PATCH", acc="white", knob_rows=[("", "white", MACRO_KNOBS)])],
    "FX": [
        dict(tab="DISTORTION", title="DISTORTION", acc="coral", display=("icon", "dist", "coral"),
             controls=[("toggle", "Dist On", "ON", "coral"), ("box", "Dist Type", "TYPE")], knobs=[("Dist Drive", "DRIVE", True), ("Dist Mix", "MIX")]),
        dict(tab="DELAY", title="DELAY", acc="teal", display=("icon", "delay", "teal"),
             controls=[("toggle", "Delay On", "ON", "teal"), ("box", "Delay Time", "TIME")], knobs=[("Delay Fdbk", "FEEDBACK"), ("Delay Mix", "MIX")]),
        dict(tab="REVERB", title="REVERB", acc="blue", display=("icon", "reverb", "blue"),
             controls=[("toggle", "Reverb On", "ON", "blue")], knobs=[("Reverb Size", "SIZE"), ("Reverb Decay", "DECAY"), ("Reverb Mix", "MIX")]),
        dict(tab="MOD FX", title="MOD FX", acc="violet", display=("icon", "mod", "violet"),
             controls=[("toggle", "Chorus On", "CHORUS", "violet"), ("toggle", "Phaser On", "PHASER", "violet")],
             knobs=[("Chorus Mix", "CHORUS MIX"), ("Phaser Mix", "PHASER MIX")])],
}


def patch_browse(p, art, gate):
    d, Y = art.d, art.y
    spaced(d, (36, Y(150)), "PATCH", font(28, "Bold", display=True), ACC["mint"], spacing=3)
    x0, x1, y0, y1 = 32, W - 32, 200, 320
    d.rounded_rectangle((x0, Y(y0), x1, Y(y1)), 16, fill=(19, 22, 26), outline=(46, 52, 61), width=1)
    d.line((x0 + 120, Y(y0 + 1), x0 + 120, Y(y1 - 1)), fill=(46, 52, 61)); d.line((x1 - 120, Y(y0 + 1), x1 - 120, Y(y1 - 1)), fill=(46, 52, 61))
    p.add(comp_arrow(True, 118, 118), "Prev", f"{x0 + 1} {y0 + 1} 118 118", focusable=False, inv=gate)
    p.add(comp_arrow(False, 118, 118), "Next", f"{x1 - 119} {y0 + 1} 118 118", focusable=False, inv=gate)
    pw = x1 - x0 - 280
    p.add(comp_box(pw, 80, "mint", True, 40.0, colour=TEXT, show_value=False), "Patch", f"{x0 + 140} {y0 + 20} {pw} 80", inv=gate)
    p.value_label("Patch Name", f"{x0 + 140} {y0 + 20} {pw} 80", argb(TEXT), 40.0, inv=gate)
    # second row: TYPE, GENRE, RANDOM, status
    y = 380
    for x, w, lab in ((32, 260, "TYPE"), (312, 420, "GENRE")):
        spaced(d, (x, Y(y - 26)), lab, font(15, "SemiBold"), LABEL, spacing=2)
        d.rounded_rectangle((x, Y(y), x + w, Y(y + 60)), 12, fill=(17, 20, 24), outline=ACC["mint"] if lab == "GENRE" else (46, 52, 61), width=1)
    p.add(comp_box(260, 60, "mint", True, 26.0, colour=ACC["mint"]), "Category", f"32 {y} 260 60", inv=gate)
    p.add(comp_box(420, 60, "mint", False, 24.0, ACC["mint"]), "Genre", f"312 {y} 420 60", focusable=False, inv=gate)
    p.add(comp_button(clear_img(420, 60), clear_img(420, 60), PANEL_GENRES, NUM_PANELS, 420, 60), "Panel", f"312 {y} 420 60", focusable=False, inv=gate)
    p.add(comp_button(pill_img(220, 60, "violet", True, "RANDOM"), pill_img(220, 60, "violet", True, "RANDOM"), 1, 1, 220, 60),
          "Random Patch", f"752 {y} 220 60", focusable=False, inv=gate)
    spaced(d, (992, Y(y - 26)), "LOAD STATUS", font(15, "SemiBold"), LABEL, spacing=2)
    d.rounded_rectangle((992, Y(y), W - 32, Y(y + 60)), 12, fill=(17, 20, 24), outline=(38, 43, 51), width=1)
    p.value_label("Status", f"1006 {y} {W - 32 - 1006 - 14} 60", argb(ACC["mint"]), 30.0, "left verticallyCentred", inv=gate)
    spaced(d, (36, Y(486)), "Arrows: next / previous patch of the chosen TYPE and GENRE.   Data wheel or Q-Link 1: every patch.", font(15, "Medium"), MUTED, spacing=1)
    spaced(d, (36, Y(512)), "The LIST tab scrolls the whole list; tap a row to load it.", font(15, "Medium"), MUTED, spacing=1)


def patch_list_big(p, art, gate):
    d, Y = art.d, art.y
    spaced(d, (36, Y(150)), "LIST", font(28, "Bold", display=True), ACC["mint"], spacing=3)
    key, sw, sh = comp_seg(["DRAG", "TAP"], 120, 40, 8, "mint")
    spaced(d, (W - 32 - sw - 150, Y(160)), "LIST TOUCH", font(15, "SemiBold"), LABEL, spacing=2)
    p.add(key, "List Touch", f"{W - 32 - sw} 148 {sw} {sh}", focusable=False, inv=gate)
    patch_list(p, 32, 198, W - 64, 56, 7, 28.0, inv=gate, drag="List Drag Page")


BIG["PATCH"] = [
    dict(tab="BROWSE", acc="mint", custom=patch_browse),
    dict(tab="SOUND", title="SOUND", acc="mint",
         controls=[("seg", "Quality", "QUALITY", ["ECO", "HIGH"]), ("seg", "Live View", "LIVE VIEW", ["OFF", "ON"]),
                   ("seg", "Engine Thread", "ENGINE THREAD", ["OFF", "ON"], "violet")],
         knob_rows=[("", "white", [("Volume", "VOLUME")]), ("", "mint", [("Max Voices", "MAX VOICES"), ("Max Unison", "MAX UNISON")])]),
    dict(tab="LIST", acc="mint", custom=patch_list_big)]
# SOUND: one row, coloured per knob, reads better
BIG["PATCH"][1]["knob_rows"] = None
BIG["PATCH"][1]["knobs"] = [("Volume", "VOLUME"), ("Vel Sens", "VELOCITY"), ("Max Voices", "MAX VOICES"), ("Max Unison", "MAX UNISON")]

for pg in PAGES:
    if pg.name in BIG:   # 1.6: the MPE page has no BIG layout
        big_page(pg, BIG[pg.name])

# The overlays go on top of every page, last, so they cover everything while open.
for pg in PAGES:
    pg.gate = []
    browser_overlay(pg)
    arp_panel(pg)
    grain_panel(pg)
    mod_panel(pg)
    tables_panel(pg)
    genres_panel(pg)
    files_panel(pg)


# ------------------------------------------------------------------------------------------------ write
def overlay(name, typ, data):
    return (name, G.overlay_component(typ, data, argb(BG)))


tabs = [pg.finish() for pg in PAGES]
defs = [G.obj(("key", k), ("value", v)) for k, v in DEFS.items()]
for n, comp in [overlay("knob overlay", "KnobOverlay", G.knob_overlay_data(False)), overlay("knob overlay bipolar", "KnobOverlay", G.knob_overlay_data(True)),
                overlay("menu overlay", "MenuOverlay", G.menu_overlay_data())]:
    defs.append(G.obj(("key", n), ("value", comp)))

# Patch list for the double-tap menu: the plugin rewrites this entry with the real list (factory +
# your own patches) every time it loads, so it only needs to exist here.
# 1.4: the shipped skin carries the factory list (tools/patch_names.json, from `state_dump --choices Patch` on a native
# build without your own patches), so the PATCH box shows names on the first start too, before the plugin's rewrite.
_names_file = os.path.join(HERE, "tools", "patch_names.json")
_patch_names = json.load(open(_names_file)) if os.path.exists(_names_file) else ["Init"]
_patch_names = [n for n in _patch_names if not n.startswith("User ")]   # the empty slots are added below
_patch_names += ["User %d" % (u + 1) for u in range(1000)]               # kUserPatchSlots in Warpline.cpp
repl = [G.obj(("key", "Parameter %d" % PI["Patch"]), ("value", _patch_names))]
for p_ in PARAMS:
    if p_["name"] == "Patch" or p_["name"].startswith("List "):
        continue
    nm = p_["name"]
    if nm in CHOICES:
        repl.append(G.obj(("key", "Parameter %d" % p_["index"]), ("value", list(CHOICES[nm]))))
    elif nm in ("Prev", "Next") or p_["kind"] == "bool":
        repl.append(G.obj(("key", "Parameter %d" % p_["index"]), ("value", ["Off", "On"])))
    elif p_["kind"] == "choice":
        repl.append(G.obj(("key", "Parameter %d" % p_["index"]), ("value", list(p_["choices"]))))

tui = G.obj(("pageData", G.obj(("version", 1),
                               ("componentDefinitions", G.obj(("version", 2), ("importFiles", []), ("localComponentDefinitions", defs))),
                               ("replacementStrings", repl), ("info", G.obj(("version", 1), ("type", "CompleteDescription"))), ("tabs", tabs))))
with open(os.path.join(OUT, "TUI.json"), "w") as f:
    f.write(G.dump_json(tui))

# Q-Links: group g = physical column g (top to bottom 13+g, 9+g, 5+g, 1+g)
qmap = []
for pg in PAGES:
    a = {}
    for g in range(4):
        for r in range(4):
            n = pg.groups[g][r]
            if n: a[13 + g - 4 * r] = PI[n]
    qmap.append(G.obj(("Tab", pg.fn + 1), ("SubTab", pg.sub + 1), ("Bank Direction", "Column"),
                      ("Q-Links", G.Obj(("Q-Link %d" % q, a.get(q, -1)) for q in range(1, 17)))))
prog = [PI[n] for n in ["Osc1 WT Pos", "Osc2 WT Pos", "Osc3 WT Pos", "F1 Cutoff", "F1 Reso", "F1 Drive", "Osc1 Warp", "Osc2 Warp",
                        "Macro 1", "Macro 2", "Macro 3", "Macro 4", "Amp Attack", "Amp Release", "Glide", "Volume"]]
ql = G.obj(("version", 4), ("info", G.obj(("version", 1), ("type", "CompleteDescription"))),
           ("Screen Mode Q-Links", G.obj(("version", 4), ("map", qmap))),
           ("Program Mode Q-Links", G.Obj(("Q-Link %d" % (q + 1), prog[q]) for q in range(16))))
with open(os.path.join(OUT, "Q-Links.json"), "w") as f:
    f.write(G.dump_json(ql))

print("skin: %d tabs, %d components, %d images -> %s" % (len(tabs), len(DEFS), len(ASSETS), OUT))
