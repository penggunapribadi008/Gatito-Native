#!/usr/bin/env python3
"""Membuat docs/index.html dari tools/site.template.html.
Pakai:  python3 tools/build_site.py [https://github.com/PEMILIK/NAMA-REPO]
Versi diambil dari pc/Cargo.toml, ikon dari pc/assets/icons.json (jalankan tools/gen_icons.py dulu kalau ikon berubah).
"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
repo = sys.argv[1] if len(sys.argv) > 1 else "https://github.com/penggunapribadi008/Gatito-Native"
ver = re.search(r'^version = "(.+)"', open(os.path.join(ROOT, "pc/Cargo.toml"), encoding="utf-8").read(), re.M).group(1)
icons = json.load(open(os.path.join(ROOT, "pc/assets/icons.json"), encoding="utf-8"))["icons"]
t = open(os.path.join(ROOT, "tools/site.template.html"), encoding="utf-8").read()
t = t.replace("/*ICONS*/", "const ICONS=" + json.dumps(icons, separators=(",", ":")) + ";")
t = t.replace("__VERSION__", ver).replace("__REPO_URL__", repo.rstrip("/"))
open(os.path.join(ROOT, "docs/index.html"), "w", encoding="utf-8", newline="\n").write(t)
print("docs/index.html dibuat, versi", ver, "repo", repo)
