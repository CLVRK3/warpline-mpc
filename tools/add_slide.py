#!/usr/bin/env python3
"""add_slide.py - 1.6: adds "MPE slide moves OSC 1 through its wavetable" (slide -> osc_1_wave_frame, 0.25) to the
factory patches in Content/Patches, in each patch's first free modulation slot, leaving everything else as it is.
Slide only moves while MPE is on (MPC pads that sense position, or an MPE controller), so the patches sound as before
without it. tools/make_factory.cpp has the same routing in its house style. Running it twice changes nothing.
Part of Warpline. GPLv3 (see LICENSE).
"""
import glob
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AMOUNT = 0.25
LAST_SLOT = 48                 # slots 49-64 belong to Warpline's mod matrix

changed = 0
files = sorted(glob.glob(os.path.join(ROOT, "Content", "Patches", "*", "*.vital")))
for path in files:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    s = data["settings"]
    mods = s["modulations"]
    if any(m.get("source") == "slide" for m in mods):
        continue   # the patch already uses slide
    free = next((i for i, m in enumerate(mods[:LAST_SLOT]) if not m.get("source")), None)
    if free is None:
        print("no free slot:", os.path.basename(path))
        continue
    mods[free] = {"destination": "osc_1_wave_frame", "source": "slide"}
    n = free + 1
    s["modulation_%d_amount" % n] = AMOUNT
    for k in ("bipolar", "bypass", "power", "stereo"):
        s["modulation_%d_%s" % (n, k)] = 0.0
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(json.dumps(data, separators=(",", ":"), sort_keys=True, ensure_ascii=False))
    changed += 1
print("%d of %d patches given MPE slide" % (changed, len(files)))
