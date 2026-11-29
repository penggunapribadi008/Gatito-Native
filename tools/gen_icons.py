#!/usr/bin/env python3
"""Pembuat katalog ikon tombol Gatito.

Satu sumber ikon (grid 24x24, garis 2px, ujung bulat) dipakai di tiga tempat:
  - pc/assets/icons.json                                  (editor PC, egui)
  - android/.../Icons.kt                                  (app Android, Compose)
  - pc/assets/phone.html (blok ICONS-BEGIN/ICONS-END)     (halaman web cadangan HP)
  - docs/icons.json                                       (website)

Semua path hanya memakai perintah M L C Z (huruf besar), supaya parser kecil di Rust dan JS
cukup sederhana. Jalankan ulang setelah mengubah daftar ikon:  python3 tools/gen_icons.py
"""
import json
import os
import re

K = 0.5522847498


def f(n):
    s = ("%.2f" % n).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def poly(pts, close=False):
    d = "M%s %s" % (f(pts[0][0]), f(pts[0][1]))
    for x, y in pts[1:]:
        d += " L%s %s" % (f(x), f(y))
    return d + (" Z" if close else "")


def line(x1, y1, x2, y2):
    return poly([(x1, y1), (x2, y2)])


def circle(cx, cy, r):
    k = r * K
    return (
        "M%s %s C%s %s %s %s %s %s C%s %s %s %s %s %s C%s %s %s %s %s %s C%s %s %s %s %s %s Z"
        % tuple(map(f, (
            cx + r, cy, cx + r, cy + k, cx + k, cy + r, cx, cy + r,
            cx - k, cy + r, cx - r, cy + k, cx - r, cy,
            cx - r, cy - k, cx - k, cy - r, cx, cy - r,
            cx + k, cy - r, cx + r, cy - k, cx + r, cy,
        )))
    )


def rect(x, y, w, h, r=0):
    if r <= 0:
        return poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], True)
    k = r * (1 - K)
    p = lambda *a: " ".join(f(v) for v in a)
    return " ".join([
        "M" + p(x + r, y), "L" + p(x + w - r, y), "C" + p(x + w - k, y, x + w, y + k, x + w, y + r),
        "L" + p(x + w, y + h - r), "C" + p(x + w, y + h - k, x + w - k, y + h, x + w - r, y + h),
        "L" + p(x + r, y + h), "C" + p(x + k, y + h, x, y + h - k, x, y + h - r),
        "L" + p(x, y + r), "C" + p(x, y + k, x + k, y, x + r, y), "Z",
    ])


def dot(x, y):
    return circle(x, y, 0.6)


def join(*parts):
    return " ".join(parts)


# categoria -> [(id, nama, path)]
CATS = []


def cat(name, items):
    CATS.append((name, items))


cat("Suara", [
    ("volume", "Speaker", join(poly([(11, 5), (6, 9), (2, 9), (2, 15), (6, 15), (11, 19)], True),
                              "M15.5 8.5 C17.2 10.2 17.2 13.8 15.5 15.5", "M19 5 C22.5 8.5 22.5 15.5 19 19")),
    ("music", "Musik", join(circle(8, 18, 3), circle(18, 16, 3), line(11, 18, 11, 6), line(21, 16, 21, 4), line(11, 6, 21, 4))),
    ("mic", "Mic", join(rect(9, 2, 6, 12, 3), "M5 11 C5 14.9 8.1 18 12 18 C15.9 18 19 14.9 19 11", line(12, 18, 12, 22))),
    ("mic_off", "Mic mati", join(rect(9, 2, 6, 12, 3), "M5 11 C5 14.9 8.1 18 12 18 C15.9 18 19 14.9 19 11", line(12, 18, 12, 22), line(3, 3, 21, 21))),
    ("headphones", "Headset", join("M4 15 L4 12 C4 7.6 7.6 4 12 4 C16.4 4 20 7.6 20 12 L20 15", rect(3, 14, 4, 6, 1.5), rect(17, 14, 4, 6, 1.5))),
    ("bell", "Bel", join("M6 16 L6 11 C6 7.7 8.7 5 12 5 C15.3 5 18 7.7 18 11 L18 16 L20 18 L4 18 Z", line(10, 21, 14, 21))),
    ("megaphone", "Corong", join(poly([(3, 10), (3, 14), (7, 14), (17, 19), (17, 5), (7, 10)], True), line(7, 14, 8.5, 20), "M20 9 C21.3 10.5 21.3 13.5 20 15")),
    ("disc", "Piringan", join(circle(12, 12, 9), circle(12, 12, 2.5))),
    ("radio", "Siaran", join(circle(12, 12, 2), "M8 8 C5.8 10.2 5.8 13.8 8 16", "M16 8 C18.2 10.2 18.2 13.8 16 16", "M5 5 C1.5 8.5 1.5 15.5 5 19", "M19 5 C22.5 8.5 22.5 15.5 19 19")),
])

cat("Streaming", [
    ("video", "Video", join(rect(2, 6, 14, 12, 2), poly([(16, 10), (22, 7), (22, 17), (16, 14)], True))),
    ("camera", "Kamera", join("M4 8 L7 8 L9 5 L15 5 L17 8 L20 8 L20 19 L4 19 Z", circle(12, 13, 3.5))),
    ("rec", "Rekam", join(circle(12, 12, 9), circle(12, 12, 3.5))),
    ("play", "Putar", poly([(6, 4), (20, 12), (6, 20)], True)),
    ("pause", "Jeda", join(rect(6, 5, 4, 14, 1), rect(14, 5, 4, 14, 1))),
    ("stop", "Stop", rect(5, 5, 14, 14, 2)),
    ("monitor", "Layar", join(rect(2, 4, 20, 13, 2), line(8, 21, 16, 21), line(12, 17, 12, 21))),
    ("layout", "Scene", join(rect(3, 3, 18, 18, 2), line(3, 9, 21, 9), line(9, 21, 9, 9))),
    ("message", "Chat", poly([(4, 4), (20, 4), (20, 16), (11, 16), (6, 20), (6, 16), (4, 16)], True)),
    ("refresh", "Muat ulang", join("M20 12 C20 7.6 16.4 4 12 4 C9.5 4 7.3 5.1 5.8 6.9 L4 9", "M4 4 L4 9 L9 9",
                                  "M4 12 C4 16.4 7.6 20 12 20 C14.5 20 16.7 18.9 18.2 17.1 L20 15", "M20 20 L20 15 L15 15")),
    ("eye", "Lihat", join("M2 12 C5 6.5 8.5 5 12 5 C15.5 5 19 6.5 22 12 C19 17.5 15.5 19 12 19 C8.5 19 5 17.5 2 12 Z", circle(12, 12, 3))),
    ("coffee", "BRB", join("M4 8 L16 8 L16 15 C16 17.8 13.8 20 11 20 L9 20 C6.2 20 4 17.8 4 15 Z",
                           "M16 10 L18 10 C19.7 10 21 11.3 21 13 C21 14.7 19.7 16 18 16 L16 16",
                           line(7, 3, 7, 5), line(10, 3, 10, 5), line(13, 3, 13, 5))),
])

cat("Seru-seruan", [
    ("smile", "Senyum", join(circle(12, 12, 9), "M8 14 C9 16.5 15 16.5 16 14", dot(9, 9.5), dot(15, 9.5))),
    ("heart", "Hati", "M12 21 C5 15.5 3 12.5 3 9 C3 6.2 5.2 4 8 4 C9.7 4 11.2 4.8 12 6.2 C12.8 4.8 14.3 4 16 4 C18.8 4 21 6.2 21 9 C21 12.5 19 15.5 12 21 Z"),
    ("thumbs_up", "Jempol", join(rect(3, 11, 4, 10, 1), "M7 11 L11 3 C12.7 3 13.8 4.3 13.3 6 L12.7 9 L19 9 C20.4 9 21.3 10.3 21 11.6 L19.6 19 C19.4 20.1 18.5 21 17.3 21 L7 21 Z")),
    ("star", "Bintang", poly([(12, 2), (15.1, 8.6), (22, 9.6), (17, 14.5), (18.2, 21.5), (12, 18.2), (5.8, 21.5), (7, 14.5), (2, 9.6), (8.9, 8.6)], True)),
    ("zap", "Kilat", poly([(13, 2), (4, 14), (11, 14), (10, 22), (20, 10), (13, 10)], True)),
    ("flame", "Api", "M12 22 C7.5 22 5 19 5 15.5 C5 12 8 10.5 8.5 7 C10.5 8.5 11 10 11 11 C12.5 9.5 13 6.5 12 3 C16.5 5.5 19 10 19 15 C19 19 16.5 22 12 22 Z"),
    ("gift", "Hadiah", join(rect(3, 8, 18, 4, 1), "M5 12 L5 21 L19 21 L19 12", line(12, 8, 12, 21),
                            "M12 8 C10 8 8 7 8 5.5 C8 4 9.5 3.5 10.5 4 C11.5 4.5 12 6 12 8 C12 6 12.5 4.5 13.5 4 C14.5 3.5 16 4 16 5.5 C16 7 14 8 12 8")),
    ("trophy", "Piala", join("M7 4 L17 4 L17 10 C17 12.8 14.8 15 12 15 C9.2 15 7 12.8 7 10 Z", "M7 6 L4 6 C4 9 5 10.5 7.5 11",
                             "M17 6 L20 6 C20 9 19 10.5 16.5 11", line(12, 15, 12, 19), "M9 21 L15 21 L14 19 L10 19 Z")),
    ("crown", "Mahkota", join("M3 18 L2 7 L8 12 L12 4 L16 12 L22 7 L21 18 Z", line(3, 21, 21, 21))),
    ("skull", "Tengkorak", join("M12 3 C7.6 3 4.5 6 4.5 10 C4.5 12.5 5.8 14.3 7.5 15.5 L7.5 19 L16.5 19 L16.5 15.5 C18.2 14.3 19.5 12.5 19.5 10 C19.5 6 16.4 3 12 3 Z",
                                circle(9, 11, 1.5), circle(15, 11, 1.5), line(10.5, 19, 10.5, 17), line(13.5, 19, 13.5, 17))),
    ("ghost", "Hantu", join("M5 21 L5 11 C5 7 8 4 12 4 C16 4 19 7 19 11 L19 21 L16.5 18.5 L14 21 L12 18.5 L10 21 L7.5 18.5 Z", dot(9.5, 11), dot(14.5, 11))),
    ("gamepad", "Gamepad", join("M6 9 L18 9 C20.5 9 22 11 22 14 C22 17 21 18.5 19.5 18.5 C18 18.5 17 17.5 16 16 L8 16 C7 17.5 6 18.5 4.5 18.5 C3 18.5 2 17 2 14 C2 11 3.5 9 6 9 Z",
                                line(7, 11.5, 7, 14.5), line(5.5, 13, 8.5, 13), dot(16, 12), dot(18, 14))),
    ("cat", "Kucing", join("M5 10 L4 3 L9 6 C10.3 5.6 13.7 5.6 15 6 L20 3 L19 10 C20.3 11.2 21 12.8 21 14.5 C21 18.6 17 21 12 21 C7 21 3 18.6 3 14.5 C3 12.8 3.7 11.2 5 10 Z",
                           dot(9, 13.5), dot(15, 13.5), "M10.5 17 C11.3 17.8 12.7 17.8 13.5 17")),
    ("sun", "Matahari", join(circle(12, 12, 4), line(12, 2, 12, 4.5), line(12, 19.5, 12, 22), line(2, 12, 4.5, 12), line(19.5, 12, 22, 12),
                             line(4.9, 4.9, 6.7, 6.7), line(17.3, 17.3, 19.1, 19.1), line(4.9, 19.1, 6.7, 17.3), line(17.3, 6.7, 19.1, 4.9))),
    ("moon", "Bulan", "M20 14.5 C19 14.8 18 15 17 15 C12.6 15 9 11.4 9 7 C9 6 9.2 5 9.5 4 C5.7 5.2 3 8.8 3 13 C3 18.5 7.5 21 12 21 C16.2 21 19 18.5 20 14.5 Z"),
])

cat("Sistem", [
    ("keyboard", "Keyboard", join(rect(2, 6, 20, 12, 2.5), dot(6, 10), dot(10, 10), dot(14, 10), dot(18, 10), line(7, 14, 17, 14))),
    ("power", "Power", join(line(12, 3, 12, 12), "M6.3 6.3 C2.7 9.9 2.7 15.7 6.3 19.3 C9.9 22.9 15.7 22.9 19.3 19.3 C22.9 15.7 22.9 9.9 19.3 6.3")),
    ("sliders", "Pengaturan", join(line(4, 6, 7, 6), line(11, 6, 20, 6), line(4, 12, 13, 12), line(17, 12, 20, 12), line(4, 18, 6, 18), line(10, 18, 20, 18),
                                  circle(9, 6, 2), circle(15, 12, 2), circle(8, 18, 2))),
    ("folder", "Folder", "M3 6 C3 5.4 3.4 5 4 5 L9 5 L11 7.5 L20 7.5 C20.6 7.5 21 7.9 21 8.5 L21 18 C21 18.6 20.6 19 20 19 L4 19 C3.4 19 3 18.6 3 18 Z"),
    ("app", "Aplikasi", join(rect(3, 4, 18, 16, 2), line(3, 9, 21, 9), dot(6, 6.5), dot(9, 6.5))),
    ("globe", "Website", join(circle(12, 12, 9), line(3, 12, 21, 12), "M12 3 C15 6 16 9 16 12 C16 15 15 18 12 21 C9 18 8 15 8 12 C8 9 9 6 12 3 Z")),
    ("link", "Tautan", join("M10 14 C8.6 12.6 8.6 10.4 10 9 L13 6 C14.4 4.6 16.6 4.6 18 6 C19.4 7.4 19.4 9.6 18 11 L16.5 12.5",
                            "M14 10 C15.4 11.4 15.4 13.6 14 15 L11 18 C9.6 19.4 7.4 19.4 6 18 C4.6 16.6 4.6 14.4 6 13 L7.5 11.5")),
    ("home", "Rumah", join("M3 11 L12 3 L21 11", "M5 10 L5 20 L19 20 L19 10", "M10 20 L10 14 L14 14 L14 20")),
    ("search", "Cari", join(circle(11, 11, 7), line(16.5, 16.5, 21, 21))),
    ("lock", "Kunci", join(rect(5, 11, 14, 10, 2), "M8 11 L8 8 C8 5.8 9.8 4 12 4 C14.2 4 16 5.8 16 8 L16 11")),
    ("clock", "Jam", join(circle(12, 12, 9), "M12 7 L12 12 L15.5 14")),
    ("calendar", "Kalender", join(rect(3, 5, 18, 16, 2), line(3, 10, 21, 10), line(8, 3, 8, 7), line(16, 3, 16, 7))),
    ("type", "Teks", join("M5 6 L5 4 L19 4 L19 6", line(12, 4, 12, 20), line(9, 20, 15, 20))),
    ("image", "Gambar", join(rect(3, 4, 18, 16, 2), circle(9, 10, 1.5), "M21 16 L16 11 L5 20")),
    ("mail", "Surel", join(rect(2, 5, 20, 14, 2), "M2 7 L12 13 L22 7")),
    ("user", "Pengguna", join(circle(12, 8, 4), "M4 21 C4 16.6 7.6 14 12 14 C16.4 14 20 16.6 20 21")),
    ("flag", "Penanda", join(line(5, 21, 5, 4), "M5 4 L18 4 L15.5 8.5 L18 13 L5 13")),
    ("plus", "Tambah", join(line(12, 5, 12, 19), line(5, 12, 19, 12))),
    ("minus", "Kurang", line(5, 12, 19, 12)),
    ("x", "Silang", join(line(6, 6, 18, 18), line(18, 6, 6, 18))),
    ("check", "Centang", poly([(4, 12.5), (9.5, 18), (20, 6.5)])),
    ("arrow_up", "Panah atas", join(line(12, 20, 12, 4), poly([(6, 10), (12, 4), (18, 10)]))),
    ("arrow_down", "Panah bawah", join(line(12, 4, 12, 20), poly([(6, 14), (12, 20), (18, 14)]))),
    ("arrow_left", "Panah kiri", join(line(20, 12, 4, 12), poly([(10, 6), (4, 12), (10, 18)]))),
    ("arrow_right", "Panah kanan", join(line(4, 12, 20, 12), poly([(14, 6), (20, 12), (14, 18)]))),
])

# Ikon tetap (tidak ada di pemilih): dipakai otomatis oleh aksi Multimedia dan navigasi halaman
FIXED = [
    ("media_playpause", "Play / Pause", join(poly([(3, 5), (11, 12), (3, 19)], True), rect(14, 5, 3, 14, 1), rect(19.5, 5, 3, 14, 1))),
    ("media_next", "Lagu berikutnya", join(poly([(4, 5), (15, 12), (4, 19)], True), line(19, 5, 19, 19))),
    ("media_prev", "Lagu sebelumnya", join(poly([(20, 5), (9, 12), (20, 19)], True), line(5, 5, 5, 19))),
    ("media_volup", "Volume +", join(poly([(10, 5), (5, 9), (1.5, 9), (1.5, 15), (5, 15), (10, 19)], True),
                                    "M14 8.5 C15.7 10.2 15.7 13.8 14 15.5", "M17.5 5 C21 8.5 21 15.5 17.5 19")),
    ("media_voldown", "Volume -", join(poly([(10, 5), (5, 9), (1.5, 9), (1.5, 15), (5, 15), (10, 19)], True), "M14 8.5 C15.7 10.2 15.7 13.8 14 15.5")),
    ("media_mute", "Mute", join(poly([(10, 5), (5, 9), (1.5, 9), (1.5, 15), (5, 15), (10, 19)], True), line(15, 9, 21, 15), line(21, 9, 15, 15))),
    ("chevron_left", "Halaman sebelumnya", poly([(15, 5), (8, 12), (15, 19)])),
    ("chevron_right", "Halaman berikutnya", poly([(9, 5), (16, 12), (9, 19)])),
]

# Ikon bawaan tiap aksi, dipakai kalau tombol belum punya pilihan ikon
DEFAULTS = {
    "hotkey": "keyboard", "vkey": "keyboard", "open": "app", "web": "globe", "text": "type",
    "sound": "volume", "stopsound": "stop",
    "nav:next": "chevron_right", "nav:prev": "chevron_left",
    "media:playpause": "media_playpause", "media:next": "media_next", "media:prev": "media_prev",
    "media:volup": "media_volup", "media:voldown": "media_voldown", "media:mute": "media_mute",
}

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
icons = {}
for _, items in CATS:
    for i, n, d in items:
        icons[i] = d
for i, n, d in FIXED:
    icons[i] = d

data = {
    "cats": [{"name": c, "items": [{"id": i, "name": n} for i, n, _ in its]} for c, its in CATS],
    "icons": icons,
    "defaults": DEFAULTS,
}
ids = [i for _, its in CATS for i, _, _ in its]
assert len(ids) == len(set(ids)), "id ikon ganda"
for d in icons.values():
    assert re.fullmatch(r"[MLCZ0-9 .\-]+", d), d


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


js = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
write(os.path.join(ROOT, "pc/assets/icons.json"), js)
write(os.path.join(ROOT, "docs/icons.json"), js)

# Kotlin
kt = ["// DIBUAT OTOMATIS oleh tools/gen_icons.py, jangan diubah manual.", "package com.streamdeckhp.app", "",
      "object IconData {", "    val paths: Map<String, String> = mapOf("]
for i, d in icons.items():
    kt.append('        "%s" to "%s",' % (i, d))
kt += ["    )", "    val defaults: Map<String, String> = mapOf("]
for k, v in DEFAULTS.items():
    kt.append('        "%s" to "%s",' % (k, v))
kt += ["    )", "}", ""]
write(os.path.join(ROOT, "android/app/src/main/java/com/streamdeckhp/app/Icons.kt"), "\n".join(kt))

# phone.html
ph = os.path.join(ROOT, "pc/assets/phone.html")
with open(ph, encoding="utf-8") as fh:
    html = fh.read()
block = "/*ICONS-BEGIN*/const ICONS=%s;const ICON_DEF=%s;/*ICONS-END*/" % (
    json.dumps(icons, separators=(",", ":")), json.dumps(DEFAULTS, separators=(",", ":")))
if "/*ICONS-BEGIN*/" in html:
    html = re.sub(r"/\*ICONS-BEGIN\*/.*?/\*ICONS-END\*/", lambda m: block, html, flags=re.S)
    with open(ph, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(html)
print("ikon:", len(ids), "pilihan +", len(FIXED), "tetap")
