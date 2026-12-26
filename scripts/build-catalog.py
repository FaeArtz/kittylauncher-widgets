#!/usr/bin/env python3
"""Builds catalog.json from widgets/<id>/widget.owl.

Every widget is checked with owl-check from kittylauncher (load, render, draw canvases), the same way the app
loads it. Permissions and size come from the source itself, not from what the author claims. The app works them
out again after the download and checks the SHA-256 sum.

    scripts/build-catalog.py            # write catalog.json
    scripts/build-catalog.py --check    # only check that catalog.json is up to date (exit 1 if not)

owl-check: environment variable OWL_CHECK (a command), otherwise `cargo run` in the kittylauncher checkout next to
this one (KITTYLAUNCHER, default ../kittylauncher).
"""
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,39}$")
MAX_BYTES = 256 * 1024
MAX_PREVIEW = 512 * 1024
CATEGORY = re.compile(r"^[a-z][a-z &-]{0,19}$")
PNG = b"\x89PNG\r\n\x1a\n"


def owl_check_cmd():
    if os.environ.get("OWL_CHECK"):
        return shlex.split(os.environ["OWL_CHECK"])
    kl = os.environ.get("KITTYLAUNCHER", os.path.join(os.path.dirname(ROOT), "kittylauncher"))
    return ["bash", "-c", f'source {shlex.quote(kl)}/scripts/env.sh && cargo run -q --manifest-path {shlex.quote(kl)}/native/Cargo.toml --example owl-check -p kitty-core -- "$@"', "owl-check"]


def build():
    wdir = os.path.join(ROOT, "widgets")
    ids = sorted(d for d in os.listdir(wdir) if os.path.isdir(os.path.join(wdir, d)))
    problems = []
    files = []
    for i in ids:
        path = os.path.join(wdir, i, "widget.owl")
        if not ID.match(i):
            problems.append(f"{i}: folder name may only use a-z, 0-9 and -, 40 characters at most")
        elif not os.path.isfile(path):
            problems.append(f"{i}: widget.owl is missing")
        elif os.path.getsize(path) > MAX_BYTES:
            problems.append(f"{i}: bigger than {MAX_BYTES // 1024} KB")
        else:
            files.append((i, path))
    if not files:
        return None, problems or ["no widgets found"]
    out = subprocess.run(owl_check_cmd() + [p for _, p in files], capture_output=True, text=True)
    checked = {}
    for line in out.stdout.splitlines():
        r = json.loads(line)
        checked[os.path.abspath(r["file"])] = r
    if len(checked) != len(files):
        problems.append("owl-check did not finish:\n" + out.stderr[-2000:])
        return None, problems
    widgets = []
    for i, path in files:
        r = checked[os.path.abspath(path)]
        if "error" in r:
            where = f" (line {r['line']}, column {r['col']})" if "line" in r else ""
            problems.append(f"{i}: {r['error']}{where}")
            continue
        for k in ("description", "version", "license"):
            if not r.get(k):
                problems.append(f"{i}: meta {{ {k}: … }} is missing")
        data = open(path, "rb").read()
        entry = {
            "id": i,
            "name": r["name"],
            "description": r.get("description", ""),
            "version": r.get("version", ""),
            "license": r.get("license", ""),
            "author": author(data.decode()),
            "size": r.get("size"),
            "owl": r.get("owl"),
            "path": f"widgets/{i}/widget.owl",
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "rights": {k: r.get(k, []) for k in ("commands", "hosts", "pages", "files", "android", "actions")},
        }
        picture = os.path.join(wdir, i, "preview.png")
        if os.path.isfile(picture):
            png = open(picture, "rb").read()
            if not png.startswith(PNG) or len(png) > MAX_PREVIEW:
                problems.append(f"{i}: preview.png has to be a PNG of {MAX_PREVIEW // 1024} KB at most")
            else:
                entry["preview"] = {"path": f"widgets/{i}/preview.png", "bytes": len(png), "sha256": hashlib.sha256(png).hexdigest()}
        shelf = os.path.join(wdir, i, "category")
        if os.path.isfile(shelf):
            category = open(shelf, encoding="utf-8").read().strip()
            if CATEGORY.match(category):
                entry["category"] = category
            else:
                problems.append(f"{i}: category may only use a-z, spaces, & and -, 20 characters at most")
        widgets.append(entry)
    return {"format": 1, "widgets": widgets}, problems


def author(src):
    m = re.search(r'author:\s*"([^"]*)"', src)
    return m.group(1) if m else ""


def main():
    catalog, problems = build()
    for p in problems:
        print("✗", p, file=sys.stderr)
    if problems:
        sys.exit(1)
    text = json.dumps(catalog, ensure_ascii=False, indent=1) + "\n"
    target = os.path.join(ROOT, "catalog.json")
    if "--check" in sys.argv:
        old = open(target, encoding="utf-8").read() if os.path.isfile(target) else ""
        if old != text:
            print("✗ catalog.json is outdated: run scripts/build-catalog.py", file=sys.stderr)
            sys.exit(1)
        print(f"✓ {len(catalog['widgets'])} widgets, catalog.json is up to date")
        return
    open(target, "w", encoding="utf-8").write(text)
    print(f"✓ {len(catalog['widgets'])} widgets → catalog.json")


if __name__ == "__main__":
    main()
