#!/usr/bin/env python3
"""Example diagram card: a Schnorr signature made non-interactive with Fiat–Shamir.

    python3 tools/diagrams/example.py

Writes assets/diagrams/example/ (card.json, overview.svg, one SVG per step) and
static/figures/example-overview.svg (a self-contained copy for <img>).
content/content/example-diagram.md shows the card with {{< diagram-card "example" >}}.

Copy this file to start a new card: rename CARD_NAME, redraw overview(), add
one function per step, and list the steps in CARD.
"""
import diagram as dg
from diagram import D, rich

CARD_NAME = "example"


# ---- overview: the one picture with clickable steps ------------------------
# Step boxes carry only their name; what each step does is in its zoomed detail.
def overview():
    d = D(CARD_NAME, "overview", 900, 240,
          "Schnorr signature: commit to a random k, absorb R, pk and m into the Fiat–Shamir transcript "
          "to get the challenge c, respond with z = k + c·sk. The signature is (R, z).")
    d.lanes.append('<rect x="104" y="8" width="696" height="158" rx="12" class="lane"/>')
    d.text(790, 156, "Signer · group of order q, generator G", "b", "end")

    # inputs, left column: private dashed orange, public plain
    d.node(8, 100, 80, 44, "priv", "sk")
    d.node(8, 178, 80, 44, "art", "pk, m")

    # step boxes (clickable: step= names the detail SVG to zoom into)
    d.node(216, 40, 110, 44, "func", "Commit", step="commit")
    d.node(520, 40, 110, 44, "func", "Respond", step="respond")
    d.node(820, 40, 72, 108, "proof", "σ", step="sigma")

    # the Fiat–Shamir bar: drawn once to fade with the lanes while zooming, then the
    # tab with an invisible hit area over the whole bar, so all of it is clickable
    d.lanes.append('<g class="n k-fs fadebar"><rect x="104" y="182" width="696" height="36" rx="6" class="sh"/></g>')
    d.node(104, 182, 120, 36, "fs", "T_{FS}", step="fs", extra=(
        f'<text x="520" y="205" text-anchor="middle" class="lab">{rich("① R  ② pk, m  →  c")}</text>'
        '<rect x="104" y="182" width="696" height="36" rx="6" class="hit"/>'))

    # edges: absorb into the transcript (solid pink), challenge out of it (dotted pink)
    d.edge([(271, 84), (271, 182)], "abs")
    d.text(277, 172, "①", "lab", "start", layer=d.edges)
    d.edge([(88, 200), (104, 200)], "abs")
    d.text(96, 192, "②", "lab", "middle", layer=d.edges)
    d.edge([(550, 182), (550, 84)], "sq")
    d.text(544, 172, "c", "lab", "end", layer=d.edges)
    # k stays private (orange); sk passes over the ① arrow, so it gets a halo
    d.edge([(326, 62), (520, 62)], "priv", "k", 423, 55, "middle")
    d.edge([(88, 122), (600, 122), (600, 84)], "priv", halo=True)
    # outputs into σ
    d.edge([(271, 40), (271, 24), (856, 24), (856, 40)], "out", "R", 700, 18, "middle")
    d.edge([(630, 62), (820, 62)], "out", "z", 725, 55, "middle")
    d.write()
    d.write_static("example-overview.svg")   # same picture, colours baked in


# ---- details: one per step, ~760 wide so they show near 1:1 -----------------
def commit():
    d = D(CARD_NAME, "commit", 760, 220,
          "Commit: sample k uniformly from Z_q and send R = k·G.")
    d.node(40, 40, 160, 56, "priv", "k ← Z_{q}", "uniform, fresh per signature")
    d.node(300, 40, 160, 56, "func", "R = k·G")
    d.node(560, 40, 160, 56, "art", "R", "into the transcript and σ")
    d.edge([(200, 68), (300, 68)], "priv")
    d.edge([(460, 68), (560, 68)], "out")
    d.node(40, 130, 680, 60, "art", "why k must stay secret and fresh",
           ["two signatures with the same k give z − z′ = (c − c′)·sk, so anyone can solve for sk"])
    d.write()


def respond():
    d = D(CARD_NAME, "respond", 760, 220,
          "Respond: z = k + c·sk mod q, from the private k and sk and the challenge c.")
    d.node(40, 20, 120, 44, "priv", "k")
    d.node(40, 88, 120, 44, "priv", "sk")
    d.node(40, 156, 120, 44, "fs", "c", "from T_{FS}")
    d.node(300, 76, 180, 68, "func", "z = k + c·sk", "mod q")
    d.node(600, 88, 120, 44, "art", "z")
    d.edge([(160, 42), (240, 42), (240, 96), (300, 96)], "priv")
    d.edge([(160, 110), (300, 110)], "priv")
    d.edge([(160, 178), (240, 178), (240, 124), (300, 124)], "sq")
    d.edge([(480, 110), (600, 110)], "out")
    d.write()


def fs():
    d = D(CARD_NAME, "fs", 760, 200,
          "Fiat–Shamir: the challenge is a hash of everything sent so far, c = H(R ‖ pk ‖ m) mod q.")
    ev = [("① absorb", "R"), ("② absorb", "pk, m"), ("squeeze", "c = H(R ‖ pk ‖ m)")]
    for k, (a, b) in enumerate(ev):
        x = 40 + k * 240
        d.node(x, 30, 200, 52, "fs", a, b)
        if k:
            d.edge([(x - 40, 56), (x, 56)], "out")
    d.node(40, 120, 680, 56, "art", "why pk and m are absorbed",
           ["m binds the signature to the message; pk (key prefixing) binds it to one key, as in EdDSA and BIP-340"])
    d.write()


def sigma():
    d = D(CARD_NAME, "sigma", 760, 200,
          "The signature σ = (R, z); the verifier recomputes c and checks z·G = R + c·pk.")
    d.node(40, 30, 200, 80, "proof", "σ = (R, z)")
    d.node(300, 30, 200, 60, "fs", "c = H(R ‖ pk ‖ m)", "recomputed")
    d.node(560, 30, 160, 60, "func", "z·G = R + c·pk ?")
    d.edge([(240, 60), (300, 60)], "out")
    d.edge([(500, 60), (560, 60)], "out")
    d.node(40, 130, 680, 50, "art", "correct because", ["z·G = (k + c·sk)·G = R + c·pk"])
    d.write()


CARD = {
    "eyebrow": "Example",
    "title": "Schnorr signature",
    "summary": "A Σ-protocol proof of knowledge of sk, made non-interactive by Fiat–Shamir and bound to m.",
    "source": "Schnorr, Efficient Signature Generation by Smart Cards, J. Cryptology 4 (1991), with the "
              "key-prefixed challenge H(R ‖ pk ‖ m) of EdDSA and BIP-340; an example for this template.",
    # only the legend keys this card draws (see layouts/_shortcodes/diagram-card.html)
    "legend": ["func", "art", "priv", "fs", "proof", "out", "in", "abs", "sq"],
    "views": [{"id": "overview", "label": "Overview"}],
    "steps": [
        {"id": "commit", "title": "Commit",
         "caption": "The signer samples a fresh k uniformly from Z_q and sends R = k·G. R hides k (discrete "
                    "logarithm) and fixes it before the challenge is known."},
        {"id": "fs", "title": "Fiat–Shamir transcript",
         "caption": "The verifier's random challenge is replaced by a hash of the transcript: R, then the public "
                    "key and the message (Schnorr's original hashes only R and m; adding pk is key prefixing). Absorbing m "
                    "is what turns the proof of knowledge into a signature on m."},
        {"id": "respond", "title": "Respond",
         "caption": "z = k + c·sk mod q. Since k is uniform and used once, z reveals nothing about sk."},
        {"id": "sigma", "title": "The signature σ",
         "caption": "σ = (R, z). The verifier recomputes c from R, pk and m and accepts if z·G = R + c·pk."},
    ],
}

if __name__ == "__main__":
    overview(); commit(); respond(); fs(); sigma()
    dg.write_card(CARD_NAME, CARD)
