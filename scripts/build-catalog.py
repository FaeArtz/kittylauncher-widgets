#!/usr/bin/env python3
"""Baut catalog.json aus widgets/<id>/widget.owl.

Jedes Widget wird mit owl-check aus kittylauncher geprüft (laden, rendern, Canvases zeichnen), so wie die App
es lädt. Rechte und Größe kommen aus dem Quelltext selbst, nicht aus Angaben der Autor*innen; die App rechnet
sie nach dem Download noch einmal nach und prüft die SHA-256-Summe.

    scripts/build-catalog.py            # catalog.json neu schreiben
    scripts/build-catalog.py --check    # nur prüfen, ob catalog.json aktuell ist (Exit 1 sonst)

owl-check: Umgebungsvariable OWL_CHECK (Befehl), sonst `cargo run` im kittylauncher-Checkout daneben
(KITTYLAUNCHER, Standard ../kittylauncher).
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
            problems.append(f"{i}: Ordnername nur a-z, 0-9 und -, höchstens 40 Zeichen")
        elif not os.path.isfile(path):
            problems.append(f"{i}: widget.owl fehlt")
        elif os.path.getsize(path) > MAX_BYTES:
            problems.append(f"{i}: größer als {MAX_BYTES // 1024} KB")
        else:
            files.append((i, path))
    if not files:
        return None, problems or ["keine Widgets gefunden"]
    out = subprocess.run(owl_check_cmd() + [p for _, p in files], capture_output=True, text=True)
    checked = {}
    for line in out.stdout.splitlines():
        r = json.loads(line)
        checked[os.path.abspath(r["file"])] = r
    if len(checked) != len(files):
        problems.append("owl-check lief nicht durch:\n" + out.stderr[-2000:])
        return None, problems
    widgets = []
    for i, path in files:
        r = checked[os.path.abspath(path)]
        if "error" in r:
            where = f" (Zeile {r['line']}, Spalte {r['col']})" if "line" in r else ""
            problems.append(f"{i}: {r['error']}{where}")
            continue
        for k in ("description", "version", "license"):
            if not r.get(k):
                problems.append(f"{i}: meta {{ {k}: … }} fehlt")
        data = open(path, "rb").read()
        widgets.append({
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
            "rights": {k: r.get(k, []) for k in ("commands", "hosts", "files", "android", "actions")},
        })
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
            print("✗ catalog.json ist nicht aktuell: scripts/build-catalog.py ausführen", file=sys.stderr)
            sys.exit(1)
        print(f"✓ {len(catalog['widgets'])} Widgets, catalog.json aktuell")
        return
    open(target, "w", encoding="utf-8").write(text)
    print(f"✓ {len(catalog['widgets'])} Widgets → catalog.json")


if __name__ == "__main__":
    main()
