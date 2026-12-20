#!/usr/bin/env python3
"""make_presets.py - 1.6: the MPC preset files (.xpl) for Warpline's factory patches, in folders by type and by genre.

The MPC lists a plugin's Presets/*.xpl in its preset browser as bank > group > folder > name (docs/presets.md in the
MPC Plugin SDK 1.2). Every factory patch gets one file in group "Type" (folder = its type: Bass, Pad, ...) and one
in group "Genre" for each of its genres (Content/Genres.txt). 0000-Init.xpl comes first: the MPC's default sound.

The files are tiny: each holds only a reference to its patch ("WLP1" + the path under Content/Patches), no parameter
values and no patch data. Warpline's loadExtraState() finds the patch by that path and loads it as if you had tapped
it in the list, so the arp, GRAINZ, MPE and other settings stay as they are. (The SDK's own tools/presets.py stores a
copy of the plugin's whole state in every preset, which for Warpline would be the patch itself: hundreds of MB.)

The format is the SDK's (docs/presets.md section 4): <pluginstate> XML, <state64> = a JUCE FBCh bank around the
framework's "MPCP" chunk. BUILD.bat runs this before every build; build-extra.json "extraDirs" copies Presets/ into
the plugin folder. Usage: python tools/make_presets.py [project folder]   (writes <project>/Presets/)
Part of Warpline. GPLv3 (see LICENSE).
"""
import base64
import json
import os
import shutil
import struct
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATCHES = os.path.join(ROOT, "Content", "Patches")
OUT = os.path.join(ROOT, "Presets")

# Folder names: no hyphens (the MPC splits file names at them) and none of / \ : * ? " < > |
GENRE_FOLDERS = {
    "Trap / Rage": "Trap & Rage", "Hip-Hop": "Hip Hop", "R&B / Soul": "R&B & Soul", "EDM": "EDM",
    "House / Techno": "House & Techno", "Pop": "Pop", "Synthwave / Retro": "Synthwave & Retro",
    "Ambient / Cinematic": "Ambient & Cinematic", "Lo-Fi / Chill": "Lo Fi & Chill", "UK Garage": "UK Garage",
    "DnB / Jungle": "DnB & Jungle", "Breakcore": "Breakcore",
}
BAD = '/\\:*?"<>|'


def clean(name):
    name = name.replace("-", " ")
    for c in BAD:
        name = name.replace(c, " ")
    return " ".join(name.split()).rstrip(".")[:60]


def chunk(rel):
    """The framework state: MPCP, version 2, no parameters, extra state = WLP1 + u32 length + path (UTF-8)."""
    p = rel.encode("utf-8")
    extra = b"WLP1" + struct.pack("<I", len(p)) + p
    return b"MPCP" + struct.pack("<II", 2, 0) + struct.pack("<I", len(extra)) + extra


def bank(info, data):
    """JUCE's FBCh bank around the chunk (big-endian header, 160 bytes)."""
    uid = int.from_bytes(info["uid"].encode("ascii"), "big")
    head = b"FBCh" + struct.pack(">IiiI", 1, uid, info["vst_version"], 1) + bytes(128) + struct.pack(">I", len(data))
    body = head + data
    return b"CcnK" + struct.pack(">I", len(body)) + body


def xpl(info, name, rel):
    state = base64.b64encode(bank(info, chunk(rel))).decode("ascii")
    esc = name.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n\n<pluginstate>\n'
            '  <version file="1" date="2026-12-17-12-00"/>\n'
            '  <PLUGIN name="{n}" format="VST" category="{cat}" manufacturer="{m}" version="{v}" file="VST:{n}"\n'
            '          uid="{uid:08x}" isInstrument="1" fileTime="0" infoUpdateTime="0" numInputs="0" numOutputs="2" isShell="0"/>\n'
            '  <preset>{p}</preset>\n  <state64>{s}</state64>\n</pluginstate>\n').format(
        n=info["name"], cat=info["category"], m=info["manufacturer"], v=info["version"],
        uid=int.from_bytes(info["uid"].encode("ascii"), "big"), p=esc, s=state)


def main():
    with open(os.path.join(ROOT, "plugin.json"), encoding="utf-8") as f:
        pj = json.load(f)
    a, b, c = (int(x) for x in pj["version"].split("."))
    info = dict(name=pj["name"], manufacturer=pj["manufacturer"], category=pj.get("category", "Synth"),
                version=pj["version"], uid=pj["uid"], vst_version=a * 1000 + b * 100 + c)

    patches = []   # (type folder, file name, rel path)
    for folder in sorted(os.listdir(PATCHES)):
        d = os.path.join(PATCHES, folder)
        if not os.path.isdir(d):
            continue
        for fn in sorted(os.listdir(d), key=str.lower):
            if fn.lower().endswith(".vital"):
                patches.append((folder, fn, folder + "/" + fn))
    genres = {}
    gpath = os.path.join(ROOT, "Content", "Genres.txt")
    if os.path.isfile(gpath):
        with open(gpath, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "|" not in line:
                    continue
                fn, gs = line.split("|", 1)
                genres[fn] = [g.strip() for g in gs.split(",") if g.strip()]

    files = [("Init", "")]   # (file stem without number, rel path)
    for folder, fn, rel in patches:   # by type: the name without its two-letter type code
        stem = fn[:-6]
        shown = stem[3:] if len(stem) > 3 and stem[2] == " " else stem
        files.append(("Type-%s-%s" % (clean(folder), clean(shown)), rel))
    for g, gf in GENRE_FOLDERS.items():   # by genre: the name with its type code, in the genre's order
        for folder, fn, rel in patches:
            if g in genres.get(fn, []):
                files.append(("Genre-%s-%s" % (clean(gf), clean(fn[:-6])), rel))
    unknown = sorted({g for gs in genres.values() for g in gs} - set(GENRE_FOLDERS))
    if unknown:
        print("make_presets: genres with no folder (add them to GENRE_FOLDERS):", ", ".join(unknown))
        return 1

    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    width = max(4, len(str(len(files) - 1)))
    for i, (stem, rel) in enumerate(files):
        name = stem.rsplit("-", 1)[-1]
        path = os.path.join(OUT, "%0*d-%s.xpl" % (width, i, stem))
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(xpl(info, name, rel))
    print("make_presets: %d preset files in Presets/ (%d by type, %d by genre, Init)"
          % (len(files), len(patches), len(files) - len(patches) - 1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
