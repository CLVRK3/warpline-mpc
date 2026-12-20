#!/usr/bin/env python3
"""patch_sdk_build.py - gives the MPC Plugin SDK's tools/build.py the build-extra.json support Warpline needs (the
Vital engine's include folders, -lpthread for the arm builds, files for VST/). The official SDK has no such setting.
It also makes SDK 1.2's tools/host-sim/host_sim.cpp build on Windows (it used POSIX getline()).
BUILD.bat runs this before every build, so a fresh SDK (1.2 or later) works without doing anything by hand.
Running it again changes nothing. Usage: python patch_sdk_build.py <sdk>/tools/build.py
Part of Warpline. GPLv3 (see LICENSE).
"""
import sys

MARK = "def load_build_extra(project):"
LOADER = '''def load_build_extra(project):
    """Optional per-project build settings in build-extra.json (never copied to the MPC), added by Warpline's
    tools/patch_sdk_build.py:
         {"includeDirs": ["src/include"],      # extra -I, relative to the project
          "armLinkFlags": ["-lpthread"],       # extra linker flags for the arm32/arm64 builds
          "vstFiles": ["halo_pad.conf"],       # files copied into the output's VST/ folder
          "extraDirs": ["Presets"]}            # folders copied into the plugin folder as they are"""
    path = os.path.join(project, "build-extra.json")
    if not os.path.isfile(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except ValueError as e:
        raise BuildError("build-extra.json is not valid JSON: %s\\n  (%s)" % (e, path))
    if not isinstance(data, dict):
        raise BuildError("build-extra.json must contain a JSON object (%s)" % path)
    for key in ("includeDirs", "armLinkFlags", "vstFiles"):
        v = data.get(key, [])
        if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
            raise BuildError("build-extra.json \\"%s\\" must be a list of strings (%s)" % (key, path))
    return data


'''
# (anchor, text to put after the anchor's line)
EDITS = [
    ("        self.sources = find_sources(project)\n",
     "        self.extra = load_build_extra(project)\n"),
    ('        flags.append("-I" + os.path.join(self.project, "src"))\n',
     '        for d in self.extra.get("includeDirs", []):\n'
     '            flags.append("-I" + os.path.normpath(os.path.join(self.project, d)))\n'),
    ('            flags.append("-Wl,-s")\n        return flags\n',
     None),   # special: insert before "return flags"
    ("        n_content = copy_content(project, out_dir)\n",
     '        for rel in builder.extra.get("vstFiles", []):\n'
     '            src = os.path.join(project, rel)\n'
     '            if not os.path.isfile(src):\n'
     '                raise BuildError("build-extra.json vstFiles: %s not found" % src)\n'
     '            os.makedirs(os.path.join(out_dir, "VST"), exist_ok=True)\n'
     '            shutil.copyfile(src, os.path.join(out_dir, "VST", os.path.basename(rel)))\n'),
]


HS_MARK = "static bool readStdinLine(std::string& out)"
HS_EDITS = [
    ("#include <vector>\n",
     "#include <vector>\n\n"
     "// Added by Warpline's tools/patch_sdk_build.py: getline() is POSIX, so SDK 1.2's host_sim did not build on Windows.\n"
     + HS_MARK + "\n"
     "{\n"
     "    out.clear();\n"
     "    char buf[4096];\n"
     "    while (std::fgets(buf, sizeof buf, stdin))\n"
     "    {\n"
     "        out += buf;\n"
     "        if (!out.empty() && out.back() == '\\n') return true;\n"
     "    }\n"
     "    return !out.empty();\n"
     "}\n"),
    ("    char* line = nullptr;\n    size_t cap = 0;\n    ssize_t len;\n", "    std::string text;\n"),
    ("    while ((len = getline(&line, &cap, stdin)) >= 0)\n", "    while (readStdinLine(text))\n"),
    ("        std::string text(line, (size_t)len);\n", ""),
    ("    std::free(line);\n", ""),
]


def patch_host_sim(path):
    """SDK 1.2's tools/host-sim/host_sim.cpp uses POSIX getline(), so it fails to build on Windows and the build falls
    back to an old params.json (then the MPE page is missing). Replaces it with a portable line reader."""
    import os
    if not os.path.isfile(path):
        return 0
    with open(path, "r", encoding="utf-8") as f:
        s = f.read()
    if HS_MARK in s or "getline(&line, &cap, stdin)" not in s:
        return 0   # already patched, or a newer SDK that fixed it
    for old, new in HS_EDITS:
        if s.count(old) != 1:
            print("patch_sdk_build: this SDK's host_sim.cpp has changed (%r); not changed." % old.strip())
            return 1
        s = s.replace(old, new, 1)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(s)
    print("patch_sdk_build: made %s build on Windows" % path)
    return 0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "tools/build.py"
    import os
    rc = patch_host_sim(os.path.join(os.path.dirname(os.path.abspath(path)), "host-sim", "host_sim.cpp"))
    if rc:
        return rc
    with open(path, "r", encoding="utf-8") as f:
        s = f.read()
    if MARK in s:
        return patch_extra_dirs(path, s)   # already patched (1.6 adds extraDirs to older patches)
    anchor = "def find_sources(project):"
    if anchor not in s:
        print("patch_sdk_build: %s does not look like the SDK's build.py; not changed" % path)
        return 1
    s = s.replace(anchor, LOADER + anchor, 1)
    for old, add in EDITS:
        if s.count(old) != 1:
            print("patch_sdk_build: this SDK's build.py has changed (%r); not changed. Ask for an updated Warpline." % old.strip())
            return 1
        if add is None:
            s = s.replace(old, '            flags.append("-Wl,-s")\n        flags.extend(self.extra.get("armLinkFlags", []))\n'
                               '        return flags\n', 1)
        else:
            s = s.replace(old, old + add, 1)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(s)
    print("patch_sdk_build: added build-extra.json support to %s" % path)
    return patch_extra_dirs(path, s)


DIRS_MARK = 'builder.extra.get("extraDirs", [])'
DIRS_ANCHOR = '        make_presets(project, out_dir, native_ok, args.no_presets)\n'   # after it: it clears Presets/
DIRS_CODE = (
    '        # build-extra.json "extraDirs": project folders copied into the plugin folder as they are (Warpline: Presets/)\n'
    '        for rel in ' + DIRS_MARK + ':\n'
    '            src = os.path.join(project, rel)\n'
    '            if not os.path.isdir(src):\n'
    '                raise BuildError("build-extra.json extraDirs: %s not found" % src)\n'
    '            dst = os.path.join(out_dir, os.path.basename(os.path.normpath(rel)))\n'
    '            if os.path.isdir(dst):\n'
    '                shutil.rmtree(dst)\n'
    '            shutil.copytree(src, dst)\n')


def patch_extra_dirs(path, s):
    """1.6: "extraDirs" in build-extra.json (Warpline's Presets/ folder of MPC preset files)."""
    if DIRS_MARK in s:
        return 0
    if s.count(DIRS_ANCHOR) != 1:
        print("patch_sdk_build: this SDK's build.py has changed (extraDirs); not changed. Ask for an updated Warpline.")
        return 1
    s = s.replace(DIRS_ANCHOR, DIRS_ANCHOR + DIRS_CODE, 1)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(s)
    print("patch_sdk_build: added build-extra.json extraDirs to %s" % path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
