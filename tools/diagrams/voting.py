#!/usr/bin/env python3
"""The voting-phases diagram card on the Protocol Description page.

    python3 tools/diagrams/voting.py

Writes assets/diagrams/voting/: card.json, one view per phase (overview.svg =
all phases, ph1.svg … ph5.svg) and one detail per actor (wbb.svg, rt.svg, …).
content/protocol/_index.md shows it with {{< diagram-card "voting" >}}.

Redrawn from static/images/high-level-voting-protocol.svg (draw.io, 2024-04-15):
same actors, same messages and numbering 1a–5d. Two simplifications: the two
3a arrows (request PIN reminder, set up ruse PIN) are one arrow, and so are the
two 3c arrows (display and verify PIN reminder / ruse PIN).
Phase colours: the diagram-card palette (green, blue, purple, vermillion, amber),
close to the original; the CSS is in assets/css/custom.css ("Voting diagram").
"""
import diagram as dg
from diagram import D, rich
from html import escape

CARD_NAME = "voting"
W, H = 900, 720            # every view has the same size, so switching views does not jump

PHASES = {1: "Setup", 2: "Enrollment", 3: "Credential management", 4: "Voting", 5: "Tallying"}
PHASE_COLOR = {1: "fn", 2: "cc", 3: "fs", 4: "pv", 5: "pf"}   # diagram-card palette names
PHASE_SHORT = {   # one line under each phase in the "rail" picker
    1: "keys and credentials created and published",
    2: "eID login; credential and PIN delivered",
    3: "ruse PINs and PIN reminders",
    4: "encrypt, cast, hash on the WBB",
    5: "mix, filter, count, publish with proofs",
}
PHASE_SUMMARY = {
    1: "keys are generated and published; the Registration Tellers create and publish the public part of every voting credential",
    2: "the voter authenticates with eID, the Electoral Roll checks eligibility, the device receives the credential (ACC) and a PIN to verify",
    3: "the voter can set up ruse PINs or ask for a PIN reminder; both are delivered exactly as in phase 2",
    4: "the voter votes with a valid or ruse PIN; the device encrypts and casts the ballot; its hash goes on the WBB",
    5: "ballots are published, mixed and filtered, counted, and the result is published with proofs of correctness",
}

# actor id -> (x, y, w, h, name, role)
ACTORS = {
    "wbb":   (8, 8, 884, 44, "Web Bulletin Board", "public service"),
    "rt":    (40, 220, 140, 52, "Registration Tellers", "authority"),
    "er":    (40, 470, 140, 52, "Electoral Roll", "authority"),
    "vd":    (360, 220, 200, 80, "Voting Device", "voter's app"),
    "voter": (370, 460, 180, 60, "Voter", "user"),
    "bb":    (630, 300, 120, 52, "Ballot Boxes", "authority"),
    "tt":    (750, 430, 130, 52, "Tabulation Tellers", "authority"),
}
# three groups of actors, each in a colour of the diagram-card palette (box classes k-*)
GROUP = {"rt": "auth", "er": "auth", "bb": "auth", "tt": "auth", "wbb": "public", "vd": "voter", "voter": "voter"}
GROUP_CLASS = {"auth": "circ", "public": "proof", "voter": "func"}     # blue, amber, green
GROUP_LABEL = {"auth": "authority", "public": "public service", "voter": "voter side"}
SHORT = {"wbb": "WBB", "rt": "RT", "er": "ER", "vd": "Device", "voter": "Voter", "bb": "BB", "tt": "TT"}

# id, from, to, both directions?, polyline, (label x, y, anchor), message
MSGS = [
    ("1a", "tt", "er", False, [(770, 482), (770, 548), (110, 548), (110, 522)], (440, 543, "middle"),
     "send the vote encryption public key"),
    ("1b", "rt", "er", False, [(110, 272), (110, 470)], (116, 380, "start"),
     "send the registration public key"),
    ("1c", "er", "wbb", False, [(40, 496), (20, 496), (20, 52)], (26, 300, "start"),
     "publish the number of eligible voters and the election public keys"),
    ("1d", "wbb", "rt", False, [(75, 52), (75, 220)], (81, 140, "start"),
     "get the election public keys and the number of eligible voters"),
    ("1e", "rt", "wbb", False, [(145, 220), (145, 52)], (151, 140, "start"),
     "publish the public ACCs (public parts of the voting credentials)"),
    ("2a", "wbb", "vd", False, [(375, 52), (375, 220)], (381, 140, "start"),
     "get the election public keys"),
    ("2b", "voter", "vd", False, [(385, 460), (385, 300)], (389, 395, "start"),
     "authenticate (eID)"),
    ("2c", "vd", "er", False, [(360, 285), (300, 285), (300, 496), (180, 496)], (306, 400, "start"),
     "authentication; the Electoral Roll checks eligibility"),
    ("2d", "rt", "vd", True, [(180, 238), (360, 238)], (270, 232, "middle"),
     "authenticated delivery of the voter's ACC"),
    ("2e", "vd", "voter", True, [(420, 300), (420, 460)], (424, 355, "start"),
     "display and verify the PIN"),
    ("3a", "voter", "vd", False, [(490, 460), (490, 300)], (494, 355, "start"),
     "request a PIN reminder, or set up a ruse PIN"),
    ("3b", "rt", "vd", True, [(180, 260), (360, 260)], (270, 276, "middle"),
     "authenticated delivery of the PIN reminder or ruse PIN"),
    ("3c", "vd", "voter", True, [(455, 300), (455, 460)], (459, 395, "start"),
     "display and verify the PIN reminder or ruse PIN"),
    ("4a", "voter", "vd", False, [(525, 460), (525, 300)], (529, 395, "start"),
     "vote with the valid or a ruse PIN"),
    ("4b", "vd", "vd", False, [(440, 220), (440, 192), (510, 192), (510, 220)], (475, 186, "middle"),
     "encrypt the vote"),
    ("4c", "vd", "bb", False, [(560, 272), (600, 272), (600, 326), (630, 326)], (580, 266, "middle"),
     "send the encrypted ballot"),
    ("4d", "bb", "wbb", False, [(660, 300), (660, 52)], (654, 140, "end"),
     "publish the hash of the encrypted ballot"),
    ("5a", "bb", "wbb", False, [(720, 300), (720, 52)], (726, 140, "start"),
     "publish the encrypted ballots"),
    ("5b", "wbb", "tt", False, [(790, 52), (790, 430)], (796, 240, "start"),
     "get the encrypted ballots"),
    ("5c", "tt", "tt", False, [(820, 482), (820, 512), (860, 512), (860, 482)], (840, 526, "middle"),
     "tally: mix, set aside duplicate, malformed and invalid ballots, count"),
    ("5d", "tt", "wbb", False, [(860, 430), (860, 52)], (854, 240, "end"),
     "publish the election result with proofs of correctness"),
]

ROLE = {
    "wbb": "The authoritative public record of the election. Only authorised entities can publish on it, anyone "
           "can read it, and nothing published can be deleted or altered.",
    "rt": "Authorities that hold a private database. Together they generate a voting credential for every "
          "eligible voter, publish its public part, and deliver it (and PIN reminders or ruse PINs) to the device.",
    "er": "Checks that a user is eligible, assigns a pseudonymous identifier and issues the single-use tokens "
          "needed to cast ballots.",
    "tt": "Authorities that hold a private database. After the voting period they verifiably mix the ballots, "
          "set aside duplicate, malformed and invalid ones, count the rest and publish the result with proofs "
          "of correctness.",
    "bb": "Verify cast IDs, collect encrypted ballots, check that they are well formed and timestamp them on the WBB.",
    "vd": "The voter's app: it fetches the election keys, receives the credential, shows and verifies PINs, "
          "encrypts the ballot and casts it.",
    "voter": "An eligible voter. They authenticate with eID, verify their PIN, can set up ruse PINs against a "
             "coercer, and vote. Re-voting is allowed: only the last ballot cast with the valid PIN counts.",
}


def phase(mid):
    return int(mid[0])


def pill(d, x, y, mid):
    """Phase-coloured tag with the message id, e.g. "2d"; (x, y) = left end of its centre line."""
    k = phase(mid)
    d.raw(f'<rect x="{x}" y="{y - 10}" width="30" height="20" rx="10" class="ph-tag ph{k}"/>')
    d.text(x + 15, y + 4, mid, "")


def markers(d):
    d.raw("<defs>" + "".join(
        f'<marker id="{d.id}-ph{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6.5" markerHeight="6.5" '
        f'orient="auto-start-reverse"><path d="M0.5,1.5 L9.5,5 L0.5,8.5 L2.5,5 Z" class="mk-ph{k}"/></marker>'
        for k in PHASES) + "</defs>", layer="lanes")


def actors(d):
    for aid, (x, y, w, h, name, role) in ACTORS.items():
        d.node(x, y, w, h, "func", name, role, step=aid)   # rounded box with a bold name ...
        d.nodes[-1] = d.nodes[-1].replace("k-func", "k-" + GROUP_CLASS[GROUP[aid]], 1)   # ... in its group's colour


def flows(d, only=None):
    """All messages; with `only` = a phase, the others are drawn faint and unlabelled."""
    for mid, a, b, both, pts, (lx, ly, anc), _ in MSGS:
        k = phase(mid)
        on = only is None or k == only
        path = dg.rounded(pts)
        if not on:
            d.edges.insert(0, f'<path d="{path}" class="e e-dim"/>')
            continue
        start = f' marker-start="url(#{d.id}-ph{k})"' if both else ""
        d.edges.append(f'<path d="{path}" class="e e-ph{k}" marker-end="url(#{d.id}-ph{k})"{start}/>')
        d.edges.append(f'<text x="{lx}" y="{ly}" text-anchor="{anc}" class="lab ph-t{k}">{mid}</text>')


def view(name, label, only=None):
    d = D(CARD_NAME, name, W, H, label)
    markers(d)
    flows(d, only)
    actors(d)
    d.lanes.append(f'<line x1="8" y1="572" x2="892" y2="572" class="sep"/>')
    if only is None:   # the five phases, one line each
        for i, k in enumerate(PHASES):
            y = 600 + i * 24
            d.raw(f'<rect x="12" y="{y - 10}" width="30" height="20" rx="10" class="ph-tag ph{k}"/>')
            d.text(27, y + 4, str(k))
            d.text(52, y + 4, PHASES[k], "b", "start")
            d.text(230, y + 4, PHASE_SUMMARY[k], "sub", "start")
    else:              # the messages of this phase
        rows = [m for m in MSGS if phase(m[0]) == only]
        for i, (mid, a, b, both, *_rest, msg) in enumerate(rows):
            y = 600 + i * 24
            pill(d, 12, y, mid)
            arrow = "↔" if both else "→"
            route = SHORT[a] if a == b else f"{SHORT[a]} {arrow} {SHORT[b]}"
            d.text(52, y + 4, route, "", "start")
            d.text(190, y + 4, msg, "", "start")
    d.write()


def actor_detail(aid):
    rows = [m for m in MSGS if aid in (m[1], m[2])]
    h = 40 + len(rows) * 26
    d = D(CARD_NAME, aid, 760, h, f"Messages of the {ACTORS[aid][4]}: " + "; ".join(f"{m[0]} {m[6]}" for m in rows))
    d.text(14, 18, "phase", "lab", "start")
    d.text(60, 18, "with", "lab", "start")
    d.text(170, 18, "message", "lab", "start")
    for i, (mid, a, b, both, *_rest, msg) in enumerate(rows):
        y = 40 + i * 26
        pill(d, 14, y, mid)
        if a == b:
            route = "(own step)"
        elif both:
            route = "↔ " + SHORT[b if a == aid else a]
        elif a == aid:
            route = "→ " + SHORT[b]
        else:
            route = "← " + SHORT[a]
        d.text(60, y + 4, route, "", "start")
        d.text(170, y + 4, msg, "", "start")
    d.write()


CARD = {
    "eyebrow": "Vote App",
    "title": "Voting phases",
    "summary": "Who sends what to whom, phase by phase. Pick a phase to see its messages; click an actor to see "
               "everything it sends and receives.",
    "source": "Redrawn from the project's high-level protocol diagram (draw.io, April 2024); protocol as in "
              "Longo et al. (E-Vote-ID 2022) and Bitussi et al. (E-Vote-ID 2023).",
    "legend": [{"box": GROUP_CLASS[g], "label": GROUP_LABEL[g]} for g in GROUP_CLASS],
    # the phase picker is a timeline; colours as in custom.css ("Voting diagram")
    "picker": "stepper",
    "views": [{"id": "overview", "label": "All phases"}] +
             [{"id": f"ph{k}", "num": k, "color": PHASE_COLOR[k],
               "label": "Credentials" if k == 3 else PHASES[k], "desc": PHASE_SHORT[k]} for k in PHASES],
    "steps": [{"id": aid, "title": ACTORS[aid][4], "caption": ROLE[aid]} for aid in ACTORS],
}

def build(name, picker):
    global CARD_NAME
    CARD_NAME = name
    view("overview", "Vote App: the five phases of the protocol and the messages between the actors.")
    for k in PHASES:
        view(f"ph{k}", f"Phase {k}, {PHASES[k]}: " + "; ".join(
            f"{m[0]} {m[6]}" for m in MSGS if phase(m[0]) == k), only=k)
    for aid in ACTORS:
        actor_detail(aid)
    dg.write_card(name, dict(CARD, picker=picker))


if __name__ == "__main__":
    build("voting", "band")
