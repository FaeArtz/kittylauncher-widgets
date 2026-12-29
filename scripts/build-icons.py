#!/usr/bin/env python3
"""Checks icons/<id>/icons.txt and writes icons.json. Needs nothing but Python.

    scripts/build-icons.py            # check everything, write icons.json
    scripts/build-icons.py --check    # only check the packs, write nothing
    scripts/build-icons.py --from-png <folder> "<pack name>"    # turn small PNGs into a pack (needs Pillow)
"""
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ID = re.compile(r"[a-z0-9][a-z0-9-]{0,39}")
HEAD = re.compile(r"\[([a-z0-9][a-z0-9-]{0,39})\]((?:\s+[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z0-9_]+)+)*)")
COLOR = re.compile(r"color:\s*([A-Za-z0-9#])\s+#?([0-9a-fA-F]{6})")
NEEDED = ("name", "author", "version", "license")
KEYS = NEEDED + ("about", "style")
STYLES = ("plain", "shaded", "cat")
MAX_BYTES = 256 * 1024
MAX_ICONS = 500
LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"


class Bad(Exception):
    pass


def read(text):
    """The same rules as PixelPack.parse in the app. Returns (info, icon names)."""
    lines = [l.strip() for l in text.split("\n")]
    info, colors, icons, i = {}, {"#"}, [], 0
    while i < len(lines):
        line = lines[i]
        if not line or line.startswith("//"):
            i += 1
            continue
        head = HEAD.fullmatch(line)
        if not head:
            if icons:
                raise Bad(f"line {i + 1}: expected [name] and then the picture")
            color = COLOR.fullmatch(line)
            key = line.split(":")[0]
            if color:
                colors.add(color[1])
            elif key in KEYS and ":" in line:
                info[key] = line.split(":", 1)[1].strip()[:200]
            else:
                raise Bad(f"line {i + 1}: don't know what to do with \"{line[:30]}\"")
            i += 1
            continue
        name = head[1]
        if name in icons:
            raise Bad(f"line {i + 1}: {name} is there twice")
        rows = []
        for l in lines[i + 1:]:
            if not l or l.startswith("["):
                break
            rows.append(l)
        n = len(rows)
        if not 8 <= n <= 32:
            raise Bad(f"line {i + 1}: {name} has {n} rows, it needs 8 to 32")
        for y, row in enumerate(rows):
            if len(row) != n:
                raise Bad(f"line {i + 2 + y}: {name} is {n} rows high, so this row needs {n} characters, not {len(row)}")
            for c in row:
                if c != "." and c not in colors:
                    raise Bad(f"line {i + 2 + y}: color {c} is not set at the top")
        icons.append(name)
        i += 1 + n
    for k in NEEDED:
        if not info.get(k):
            raise Bad(f"the {k}: line is missing")
    if info.get("style", "plain") not in STYLES:
        raise Bad("style is plain, shaded or cat")
    if not 1 <= len(icons) <= MAX_ICONS:
        raise Bad(f"{len(icons)} icons, it needs 1 to {MAX_ICONS}")
    return info, icons


def build():
    base = os.path.join(ROOT, "icons")
    packs, problems = [], []
    for i in sorted(d for d in os.listdir(base) if os.path.isdir(os.path.join(base, d))):
        try:
            path = os.path.join(base, i, "icons.txt")
            if not ID.fullmatch(i):
                raise Bad("folder name may only use a-z, 0-9 and -, 40 characters at most")
            if os.listdir(os.path.join(base, i)) != ["icons.txt"] or os.path.islink(path):
                raise Bad("the folder needs exactly one file, icons.txt")
            data = open(path, "rb").read()
            if len(data) > MAX_BYTES:
                raise Bad(f"bigger than {MAX_BYTES // 1024} KB")
            info, icons = read(data.decode("utf-8"))
        except (Bad, UnicodeDecodeError) as e:
            problems.append(f"{i}: {e}")
            continue
        packs.append({
            "id": i, "name": info["name"], "about": info.get("about", ""), "author": info["author"], "version": info["version"],
            "license": info["license"], "icons": len(icons), "path": f"icons/{i}/icons.txt", "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        })
    return {"format": 1, "packs": packs}, problems


def from_png(folder, name):
    from PIL import Image
    palette, out = {}, []
    for f in sorted(os.listdir(folder)):
        if not f.lower().endswith(".png"):
            continue
        title = re.sub(r"[^a-z0-9]+", "-", f[:-4].lower()).strip("-")
        im = Image.open(os.path.join(folder, f)).convert("RGBA")
        if im.width != im.height or not 8 <= im.width <= 32:
            raise Bad(f"{f} is {im.width}x{im.height}, it has to be square, 8 to 32 pixels")
        rows = []
        for y in range(im.height):
            row = ""
            for x in range(im.width):
                r, g, b, a = im.getpixel((x, y))
                color = f"{r:02x}{g:02x}{b:02x}"
                if a < 128:
                    row += "."
                    continue
                if color not in palette:
                    if len(palette) == len(LETTERS):
                        raise Bad(f"more than {len(LETTERS)} colors in all pictures together")
                    palette[color] = LETTERS[len(palette)]
                row += palette[color]
            rows.append(row)
        out.append("\n".join([f"[{title}]"] + rows))
    head = [f"name: {name}", "author: ", "version: 1.0", "license: "] + [f"color: {l} {c}" for c, l in palette.items()]
    print("\n".join(head) + "\n\n" + "\n\n".join(out))


def main():
    if "--from-png" in sys.argv:
        at = sys.argv.index("--from-png")
        if len(sys.argv) < at + 3:
            sys.exit(__doc__)
        try:
            return from_png(sys.argv[at + 1], sys.argv[at + 2])
        except Bad as e:
            sys.exit(f"✗ {e}")
    catalog, problems = build()
    for p in problems:
        print("✗", p, file=sys.stderr)
    if problems:
        sys.exit(1)
    if "--check" not in sys.argv:
        with open(os.path.join(ROOT, "icons.json"), "w", encoding="utf-8") as f:
            f.write(json.dumps(catalog, ensure_ascii=False, indent=1) + "\n")
    print(f"✓ {len(catalog['packs'])} icon packs")


if __name__ == "__main__":
    main()
