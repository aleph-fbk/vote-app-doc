#!/usr/bin/env python3
"""Build static/fonts/inter/inter-symbols.woff2: the symbols the diagrams use that
the site's Inter subsets (latin, latin-ext, greek from Fontsource) leave out,
cut from the full Inter 4 Regular (Debian/Ubuntu package fonts-inter, OFL).

    python3 tools/diagrams/make_symbol_font.py

assets/css/diagram-card.css declares it as "Inter Variable" with the same unicode-range.
"""
import os
from fontTools import subset
from fontTools.ttLib import TTFont

SRC = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "static", "fonts", "inter",
                   "inter-symbols.woff2")
# em/en/thin spaces, ‖ ′ ″, arrows, ≈ ≠ ≤ ≥, circled 1-20
RANGES = [(0x2002, 0x2003), (0x2009, 0x2009), (0x2016, 0x2016), (0x2032, 0x2033), (0x2190, 0x2195),
          (0x2248, 0x2248), (0x2260, 0x2260), (0x2264, 0x2265), (0x2460, 0x2473), (0x27F5, 0x27F7)]

if __name__ == "__main__":
    have = TTFont(SRC).getBestCmap()
    cps = [c for a, b in RANGES for c in range(a, b + 1) if c in have]
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = ["*"]
    opts.name_IDs = ["*"]
    opts.notdef_outline = True
    font = subset.load_font(SRC, opts)
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=cps)
    sub.subset(font)
    subset.save_font(font, OUT, opts)
    print(OUT, os.path.getsize(OUT), "bytes,", len(cps), "glyphs")
    print("unicode-range:", ",".join(f"U+{a:04X}" if a == b else f"U+{a:04X}-{b:04X}" for a, b in RANGES))
