#!/usr/bin/env python3
"""Drawing helpers for diagram cards (layouts/_shortcodes/diagram-card.html).

Not run directly: a card generator (see example.py) imports it, draws one SVG
per view with D, and calls write_card() for card.json. See README.md,
"Diagrams", for the whole workflow.

    D(card, name, w, h, label)       one drawing -> assets/diagrams/<card>/<name>.svg
      .lanes / .edges / .nodes       three layers, drawn in that order (raw SVG strings)
      .node(x, y, w, h, kind, label, sub=(), step=None, vertical=False, extra="")
            kind: func (step, green), art (public value), priv (private value, dashed
            orange), circ (circuit, blue trapezoid), fs (transcript, pink), proof (π shape)
            step: makes the box clickable; it zooms into assets/diagrams/<card>/<step>.svg
      .edge(points, kind, lab=None, lx=0, ly=0, anchor="start", halo=False)
            kind: out (output), priv (private input), link (dashed), abs (absorb into the
            transcript), sq (challenge out of the transcript, dotted)
      .text(x, y, s, cls="", anchor="middle", layer=None)    cls: "b" bold, "lab" small grey
      .write()                       the themed SVG (classes only; CSS gives the colours)
      .write_static(fname)           self-contained copy in static/figures/ for <img>
    rich(s)                          "R_{x}" / "2^{128}" -> sub/superscript; 2+ spaces -> em space
    write_card(card, data)           assets/diagrams/<card>/card.json

The SVGs carry classes only, no colours: assets/css/diagram-card.css themes them
(Okabe–Ito palette, light and dark). Elements with data-step are the clickable
steps; assets/js/diagram-card.js wires them up.
"""
import json, os, re
from html import escape

SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
STATIC = os.path.join(SITE, "static", "figures")

# Light Okabe–Ito palette, the same values as assets/css/diagram-card.css. Used
# only for the standalone SVGs, which cannot see the page's CSS.
PAL = dict(ink="#121417", mut="#5e6670", ln="#2f3640", ground="#f5f7f9", frame="#dde2e8",
           art="#ffffff", artL="#2f3640", fn="#d9f2ea", fnL="#009e73", cc="#dcebf6", ccL="#0072b2",
           pv="#fbe5d6", pvL="#d55e00", fs="#f7e6f0", fsL="#b85c90", pf="#fdf0d2", pfL="#b77f00")
STANDALONE_CSS = """
text{{font-family:'Inter Embedded',Inter,'Helvetica Neue',Helvetica,Arial,sans-serif;fill:{ink};font-size:13px}}
.sub,.lab{{font-size:10.5px;fill:{mut}}} .b{{font-weight:600}}
.lane{{fill:{ground};stroke:{frame}}} .sh{{stroke-width:1.4}}
.k-art .sh{{fill:{art};stroke:{artL}}} .k-priv .sh{{fill:{pv};stroke:{pvL};stroke-dasharray:5 3}}
.k-func .sh{{fill:{fn};stroke:{fnL}}} .k-circ .sh{{fill:{cc};stroke:{ccL}}}
.k-fs .sh{{fill:{fs};stroke:{fsL}}} .k-proof .sh{{fill:{pf};stroke:{pfL};stroke-width:1.6}}
.e{{fill:none;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}} .e-out{{stroke:{ln}}} .e-priv{{stroke:{pvL};stroke-width:1.7}}
.e-link{{stroke:{ln};stroke-dasharray:5 3}} .e-abs{{stroke:{fsL}}} .e-sq{{stroke:{fsL};stroke-dasharray:0.1 3.6;stroke-width:1.9}}
.mk-out{{fill:{ln}}} .mk-priv{{fill:{pvL}}} .mk-fs{{fill:{fsL}}}
.c-pv{{fill:{pv};stroke:{pvL};stroke-width:.6}} .c-data{{fill:{art};stroke:{artL};stroke-width:.6}}
.c-ext{{fill:{cc};stroke:{ccL};stroke-width:.6}} .tree{{stroke:{ln};stroke-width:1.1;fill:none}}
.tnode{{fill:{art};stroke:{ln};stroke-width:1.1}}
.e-halo{{fill:none;stroke:#fff;stroke-width:6}}
.grp{{fill:none;stroke:{mut};stroke-width:1;stroke-dasharray:4 3}}
.go,.step.link{{display:none}} .hit{{fill:none;stroke:none}}
.step[data-step="fs"]:has(>.hit)>.sh{{fill:none;stroke:none}}
""".format(**PAL)


# An <img> SVG cannot load the page's web fonts, so the static copies carry their
# own Inter: the site's woff2 files (latin, latin-ext, greek, symbols) subset to
# the characters each picture uses, base64-embedded. A few KB per picture.
def _font(name):
    """A font file from this site's static/fonts/inter/, or else from the theme's
    (Hugo keeps modules in its cache: `hugo config mounts` says where)."""
    path = os.path.join(SITE, "static", "fonts", "inter", name)
    if os.path.exists(path):
        return path
    import subprocess
    out = subprocess.run(["hugo", "config", "mounts"], cwd=SITE, capture_output=True, text=True).stdout
    for d in re.findall(r'"dir": "([^"]+)"', out):
        p = os.path.join(d, "static", "fonts", "inter", name)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(f"{name}: not in static/fonts/inter/ nor in the theme")


FONTS = ("inter-latin-wght-normal.woff2", "inter-latin-ext-wght-normal.woff2",
         "inter-greek-wght-normal.woff2", "inter-symbols.woff2")


def embedded_fonts(svg):
    import base64, io
    from fontTools import subset
    from fontTools.ttLib import TTFont
    from html import unescape
    text = unescape(re.sub(r"<[^>]+>", "", re.sub(r"<style>.*?</style>", "", svg, flags=re.S)))
    left = {ord(c) for c in text if not c.isspace() or c in "\u2002\u2003\u2009"} | {0x20}
    out = []
    for path in map(_font, FONTS):
        cmap = TTFont(path).getBestCmap()
        cps = sorted(c for c in left if c in cmap)
        if not cps:
            continue
        left -= set(cps)
        opts = subset.Options()
        opts.flavor = "woff2"
        opts.layout_features = ["*"]
        font = subset.load_font(path, opts)
        sub = subset.Subsetter(opts)
        sub.populate(unicodes=cps)
        sub.subset(font)
        buf = io.BytesIO()
        subset.save_font(font, buf, opts)
        data = base64.b64encode(buf.getvalue()).decode()
        rng = ",".join(f"U+{c:04X}" for c in cps)
        out.append("@font-face{font-family:'Inter Embedded';font-weight:100 900;"
                   f"src:url(data:font/woff2;base64,{data}) format('woff2');unicode-range:{rng}}}")
    return "".join(out)


def rich(s):
    """'R_{sig}' -> sub/superscript tspans (dy-based, works in every browser)."""
    out, last = [], 0
    for m in re.finditer(r"([_^])\{([^}]*)\}", s):
        out.append(escape(s[last:m.start()]))
        d = 4 if m.group(1) == "_" else -5
        out.append(f'<tspan dy="{d}" font-size="72%">{escape(m.group(2))}</tspan><tspan dy="{-d}">​</tspan>')
        last = m.end()
    out.append(escape(s[last:]))
    # SVG collapses runs of spaces: two or more become an em space, so numbered
    # lists like "① R_hash  ② R_sig" keep their gaps
    return re.sub(r" {2,}", "\u2003", "".join(out))


KIND = {"pf": "proof"}   # drawing kind -> colour class


def rounded(pts, r=12):
    """Polyline -> path with each bend rounded by a quadratic curve. The radius
    shrinks on short segments so a bend never eats more than half of one."""
    def f(v):
        return f"{v:.1f}".rstrip("0").rstrip(".")
    if len(pts) < 3:
        return "M" + " L".join(f"{f(a)},{f(b)}" for a, b in pts)
    out = [f"M{f(pts[0][0])},{f(pts[0][1])}"]
    for (x0, y0), (x1, y1), (x2, y2) in zip(pts, pts[1:], pts[2:]):
        l1 = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5
        l2 = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** .5
        k = min(r, l1 / 2, l2 / 2)
        ax, ay = x1 - (x1 - x0) / l1 * k, y1 - (y1 - y0) / l1 * k
        bx, by = x1 + (x2 - x1) / l2 * k, y1 + (y2 - y1) / l2 * k
        out.append(f"L{f(ax)},{f(ay)} Q{f(x1)},{f(y1)} {f(bx)},{f(by)}")
    out.append(f"L{f(pts[-1][0])},{f(pts[-1][1])}")
    return " ".join(out)


class D:
    """One SVG drawing. `card` is the card's folder name (assets/diagrams/<card>/),
    `name` the file name without .svg: "overview" for the main view, a step id
    for a step's detail. `label` is the accessible description (aria-label)."""

    def __init__(self, card, name, w, h, label):
        self.card, self.name = card, name
        self.id = f"{card}-{name}"          # prefix for marker ids, unique on the page
        self.w, self.h, self.label = w, h, label
        self.lanes, self.edges, self.nodes = [], [], []

    def text(self, x, y, s, cls="", anchor="middle", layer=None):
        (layer if layer is not None else self.nodes).append(
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{cls}">{rich(s)}</text>')

    def node(self, x, y, w, h, kind, label, sub=(), step=None, vertical=False, extra=""):
        if isinstance(sub, str):
            sub = [sub]
        g = []
        if kind == "func":
            g.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" class="sh"/>')
        elif kind == "fs":
            g.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" class="sh"/>')
        elif kind == "circ":
            i = 10
            g.append(f'<polygon points="{x+i},{y} {x+w-i},{y} {x+w},{y+h} {x},{y+h}" class="sh"/>')
        elif kind == "proof":
            g.append(f'<path d="M{x},{y} H{x+w} V{y+h-8} Q{x+w*.75},{y+h-18} {x+w/2},{y+h-8} '
                     f'T{x},{y+h-8} Z" class="sh"/>')
        else:   # art, priv, pf: rectangles
            g.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" class="sh"/>')
        cx = x + w / 2
        if vertical:
            cy = y + h / 2
            g.append(f'<text x="{cx}" y="{cy}" dy="4" text-anchor="middle" '
                     f'transform="rotate(-90 {cx} {cy})">{rich(label)}</text>')
        else:
            cy = y + h / 2 - (5 if kind == "proof" else 0)
            top = cy - len(sub) * 7 + 4
            bold = ' class="b"' if kind in ("func", "proof", "pf") else ""
            g.append(f'<text x="{cx}" y="{top}" text-anchor="middle"{bold}>{rich(label)}</text>')
            for k, s in enumerate(sub):
                g.append(f'<text x="{cx}" y="{top+15+k*13}" text-anchor="middle" class="sub">{rich(s)}</text>')
        body = "".join(g) + extra
        if step:
            self.nodes.append(f'<g class="n k-{KIND.get(kind, kind)} step" data-step="{step}" tabindex="0" role="button" '
                              f'aria-label="Show {escape(label)} details">{body}</g>')
        else:
            self.nodes.append(f'<g class="n k-{KIND.get(kind, kind)}">{body}</g>')

    def edge(self, pts, kind, lab=None, lx=0, ly=0, anchor="start", halo=False):
        mk = {"out": "out", "priv": "priv", "abs": "fs", "sq": "fs", "link": "out"}[kind]
        d = rounded(pts)
        if halo:   # a card-coloured underlay, so a crossing reads as passing over
            self.edges.append(f'<path d="{d}" class="e-halo"/>')
        self.edges.append(f'<path d="{d}" class="e e-{kind}" marker-end="url(#{self.id}-{mk})"/>')
        if lab:
            self.text(lx, ly, lab, "lab", anchor, layer=self.edges)

    def raw(self, s, layer="nodes"):
        getattr(self, layer).append(s)

    def write(self):
        defs = "".join(
            f'<marker id="{self.id}-{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6.5" '
            f'markerHeight="6.5" orient="auto-start-reverse"><path d="M0.5,1.5 L9.5,5 L0.5,8.5 L2.5,5 Z" '
            f'class="mk-{k}"/></marker>'
            for k in ("out", "priv", "fs"))
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" class="dsvg" '
               f'role="img" aria-label="{escape(self.label)}"><defs>{defs}</defs>\n'
               + "\n".join(self.lanes + self.edges + self.nodes) + "\n</svg>\n")
        out = os.path.join(SITE, "assets", "diagrams", self.card)
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, self.name + ".svg"), "w") as f:
            f.write(svg)
        return svg

    def write_static(self, fname, svg=None):
        """Self-contained copy for <img>: palette baked in, no clickable bits."""
        svg = svg or self.write()
        svg = svg.replace("<defs>", f"<style>{embedded_fonts(svg)}{STANDALONE_CSS}</style><defs>", 1)
        os.makedirs(STATIC, exist_ok=True)
        with open(os.path.join(STATIC, fname), "w") as f:
            f.write(svg)


def write_card(card, data):
    """card.json: title, summary, views, steps with captions, legend, source."""
    out = os.path.join(SITE, "assets", "diagrams", card)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "card.json"), "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print("wrote", os.path.normpath(out))
