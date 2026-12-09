#!/usr/bin/env python3
"""Tambah animasi ombak berjalan ke profile-night-view.svg.

Dipakai oleh workflow .github/workflows/profile-3d.yml sesudah action
github-profile-3d-contrib me-regenerate SVG-nya, supaya animasinya tidak
hilang tiap ada update harian. Jangan edit SVG hasil generate langsung,
edit script ini.

Cara kerja: tiap blok hari (<g transform="translate(X Y)"> berisi 3 rect
isometrik) diberi satu elemen SMIL <animate> opacity yang berdenyut
0.4 -> 1 -> 0.4 selama 6 detik, repeat selamanya. Delay tiap blok
di-stagger mengikuti urutan kronologis file (blok pertama = hari
paling lama, blok terakhir = hari ini), jadi denyutnya tampak seperti
ombak cahaya yang berlari dari ujung lama ke ujung baru kota, lalu
mengulang. Idempotent: animasi lama (data-wave="running") dihapus dulu
sebelum inject ulang.
"""

import re
import sys
from pathlib import Path

SVG_PATH = Path(__file__).with_name("profile-night-view.svg")

DUR = 6.0
VALUES = "0.4;1;0.4"

# Blok hari: <g transform="translate(X Y)"> yang berisi rect atas
# isometrik (skewY(-30) skewX(40.89)). Pola ini unik untuk blok hari,
# tidak kena radar chart / donut / label.
BLOCK_RE = re.compile(
    r'(<g transform="translate\([0-9.]+ [0-9.]+\)">)'
    r'(?=<rect[^>]*skewY\(-30\) skewX\(40\.89\))'
)

# Animasi hasil inject sebelumnya, dihapus dulu biar idempotent.
OLD_RE = re.compile(r'<animate data-wave="running"[^>]*>\s*</animate>\s*')


def main() -> int:
    svg = SVG_PATH.read_text(encoding="utf-8")
    svg = OLD_RE.sub("", svg)

    blocks = list(BLOCK_RE.finditer(svg))
    if not blocks:
        print("tidak ada blok hari yang ketemu", file=sys.stderr)
        return 1

    n = len(blocks)
    step = DUR / n
    out = []
    last = 0
    for i, m in enumerate(blocks):
        begin = i * step - DUR
        out.append(svg[last:m.end()])
        out.append(
            f'<animate data-wave="running" attributeName="opacity" '
            f'values="{VALUES}" dur="{DUR:.0f}s" '
            f'begin="{begin:.2f}s" repeatCount="indefinite">'
            f"</animate>"
        )
        last = m.end()
    out.append(svg[last:])
    SVG_PATH.write_text("".join(out), encoding="utf-8")
    print(f"animasi ombak: {n} blok, dur {DUR:.0f}s, {SVG_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
