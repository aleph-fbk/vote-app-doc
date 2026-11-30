# Vote App documentation

The Vote App documentation site, built with [Hugo](https://gohugo.io/) and the [Hextra theme](https://imfing.github.io/hextra/). It follows the Aleph web template: inline search, a slide-in navigation panel, the Inter font, a small set of reusable icons, and zoomable diagram cards drawn from Python.

## Requirements

- **Hugo Extended 0.152.2 or later.** The Extended edition is recommended for the theme’s asset pipeline. Follow the [official Hugo installation guide](https://gohugo.io/installation/) for your operating system.
- **Go 1.25.7 or later** to resolve the Hugo theme module. Install Go using the [official Go instructions](https://go.dev/doc/install).
- Internet access on the first build so Hugo can download the theme module and the search library.

Check the tools are available:

```sh
hugo version
go version
```

## Run the site locally

Open a terminal in the project directory and start Hugo’s development server:

```sh
hugo server --buildDrafts --disableFastRender
```

`--disableFastRender` makes Hugo rebuild every page on each change. Without it, pages you are not looking at can keep old content. If the browser still shows old output after a failed build, or after you added a new folder under `assets/`, stop the server and start it again.

Open [http://localhost:1313/](http://localhost:1313/) in your browser. Hugo rebuilds the site when you save changes. Stop the server with `Ctrl+C`.

To create a production-style output in `public/`, run:

```sh
hugo --cleanDestinationDir
```

## Add and organize content

Create a page inside the relevant section:

```sh
hugo new content content/protocol/my-page.md
```

New pages start as drafts. The local server includes drafts; to publish a page in a regular build, set `draft: false` in its front matter.

Useful files to edit:

- `hugo.yaml` — site title, description, header links, and theme settings.
- `content/_index.md` — homepage overview, resources and links to the main sections.
- `content/protocol/`, `content/bulletin_board/`, `content/performance/` — the three sections.
- `data/icons.yaml` — reusable SVG icons.
- `static/images/` — site logo and light/dark logo variants (`params.navbar.logo` in `hugo.yaml`).
- `static/favicon-aleph.png` — browser tab icon (`layouts/_partials/favicons.html`).

Update the homepage cards when you add, remove, or rename a main section.

To give the homepage a larger lead paragraph, wrap it as `<p class="home-lead">…</p>`.

## Images

If an image appears only on one page, bundle it with that page. See [Hugo](https://gohugo.io/content-management/page-bundles/#leaf-bundles), [Hextra](https://imfing.github.io/hextra/docs/guide/organize-files/#add-images) guides.

If an image is clear to read in light or dark mode, rather than creating a new one for the other mode consider applying a color inversion filter. For example, rather than

```markdown
![circuit](/images/Hadgate.png)
```
use

```markdown
<img class="light-invertible" src="../images/Hadgate.png" alt="Hadamard gate circuit"/>
```

If the image was created with dark mode in mind, use `class="dark-invertible"` instead.

Bonus points: make the background transparent, rather than white (or other solid color).

## Bibliography

To add bibliographic references with a uniform style throughout, use [pandoc](https://github.com/jgm/pandoc) and [CSL](https://github.com/citation-style-language/styles) to generate footnote markdown.

Create or modify `.bib` files in `assets/bib/`. Check the readme in that folder for more details.
By way of example, use

```bash
pandoc -t markdown_strict --citeproc nocite.md -o bib-out.md --bibliography standards.bib --csl=apa-no-ampersand.csl
```

## Site layout and style

What the template adds on top of Hextra, and where it lives:

| Feature | Files |
| --- | --- |
| FBK-blue header (solid dark in dark mode), inline search box in the header | `assets/css/custom.css` (top), `layouts/partials/search.html`, `static/js/inline-search.js` |
| Navigation burger on desktop: the sidebar is hidden and slides in over the page (FBK blue in light mode). Phones keep Hextra’s own menu. | `layouts/_partials/navbar-title.html`, `assets/js/site-nav.js`, the inline script in `layouts/partials/custom/head-end.html`, `custom.css` (“Desktop navigation burger”) |
| Institution links (Aleph, FBK) move from the header to the page footer on phones | `layouts/partials/custom/footer.html`, `custom.css` (“Institutional logos”); a menu item takes part when it has `mobileFooter: true` in `hugo.yaml` |
| Inter font, self-hosted | `static/fonts/inter/`, `assets/css/fonts.css`; the family is set in `custom.css` (`--hx-font-sans`) |
| Site title in regular weight, not bold | `.site-title` in `custom.css` |
| Header across the full screen, page content `wide` (90rem) | `params.navbar.width` and `params.page.width` in `hugo.yaml` |
| Short crossfade between pages | `@view-transition` in `custom.css` |
| Stylesheets never served stale by the dev server | `layouts/_partials/head.html` (adds a content hash `?v=` to the development stylesheet links) |
| Zoomable diagram cards | see [Diagrams](#diagrams) |

Two files are copies of Hextra v0.13.0 templates with small changes: `layouts/_partials/head.html` and `layouts/_partials/navbar-title.html`. Each says at the top what it changes. If you upgrade Hextra, copy the new upstream file and apply the change again.

### Header links and icons

Header links are the `menus.main` entries in `hugo.yaml`. An entry with `params.icon` shows the icon of that name from `data/icons.yaml` (Aleph and FBK logos, white and colour). To add an icon, add a line `name: <svg …>…</svg>` to `data/icons.yaml`. Use `fill="currentColor"` or white so it shows on the blue header. Then point a menu entry at it.

The phone layout hides the institution logos in the header by their title. If you add an institution link with `mobileFooter: true`, also add its name to the two `nav > a:is([title="Aleph"], …)` selectors in `custom.css`.

## Diagrams

A **diagram card** is an interactive figure. It shows an overview diagram. Clicking a step box zooms into that box until the step’s own detail diagram fills the card, with a caption under it. Back or Esc zooms out. On narrow screens and with reduced motion, the detail opens below the card instead. `tools/diagrams/example.py` draws a complete example card (a Schnorr signature): run it and add `{{< diagram-card "example" >}}` to any page to try it, then remove both again.

The SVGs are generated by small Python scripts, not drawn by hand. Each SVG carries only classes, and `assets/css/diagram-card.css` gives the colours. As a result, light and dark mode both work, and every card uses the same palette.

### Files

| Path | What |
| --- | --- |
| `tools/diagrams/diagram.py` | Drawing helpers: the `D` class, `rich()`, `write_card()`. Import it; do not run it directly. |
| `tools/diagrams/voting.py` | Generates the “Voting phases” card on the Protocol Description page (one view per phase, one detail per actor). Messages and positions are in `MSGS` and `ACTORS`; phase colours in `custom.css` (“Voting diagram”). |
| `tools/diagrams/example.py` | Generates the example card. Copy this script to start a new card. |
| `tools/diagrams/make_symbol_font.py` | Rebuilds `static/fonts/inter/inter-symbols.woff2` (run it only if you need new symbols, see below) |
| `assets/diagrams/<card>/` | Generated: `card.json`, `overview.svg`, one `<step>.svg` per step |
| `static/figures/<card>-overview.svg` | Generated: a self-contained copy of the overview (colours and font embedded), for `<img>` / Markdown images |
| `layouts/_shortcodes/diagram-card.html` | The shortcode that puts a card on a page |
| `assets/css/diagram-card.css`, `assets/js/diagram-card.js` | Card styling (the palette) and the zoom. They load only on pages that use the shortcode (`layouts/partials/custom/head-end.html`). |

The generator needs Python 3 and, for the self-contained copies, `fontTools` with Brotli (`pip install fonttools brotli`). The generated files are committed, so building the site needs neither.

### Make a new card

1. Copy the example: `cp tools/diagrams/example.py tools/diagrams/mycard.py`. Set `CARD_NAME = "mycard"`.
2. Draw the overview in `overview()` (see “Drawing” below). Give each box that should zoom a `step="<id>"`.
3. Write one function per step id. Each draws a `D(CARD_NAME, "<id>", 760, h, "<description>")` and calls `d.write()`. The detail is drawn inside the clicked box, so about 760 wide reads at roughly 1:1.
4. Fill in `CARD`: `title`, `eyebrow` (small label above the title), `summary`, `source`, `views` (normally `[{"id": "overview", "label": "Overview"}]`), and one `steps` entry `{id, title, caption}` per step. Several boxes may share a step id, for example an input drawn in two places. To offer several pictures in one card (buttons above it), list more `views`, each with its own `D(CARD_NAME, "<view id>", …)`; `voting.py` does this, one view per phase. With `"picker": "stepper"` the view buttons become a numbered timeline: give each step view a `"num"` and a `"color"` (palette name `fn`, `cc`, `fs`, `pv` or `pf`); a view without them, such as "All", stays a plain button, and clicking the active step again returns to it. `legend` entries can also be custom: `{"box": "circ", "label": "authority"}` draws a rounded box in that colour, `{"key": "art", "label": "actor"}` reuses a swatch, `{"line": "<edge class>", "label": …}` draws a line.
5. Run the generator from the repository root:

   ```sh
   python3 tools/diagrams/mycard.py
   ```

6. Put the card on a page:

   ```markdown
   {{< diagram-card "mycard" >}}
   {{< diagram-card "mycard" "bare" >}}   <!-- without eyebrow and summary -->
   {{< diagram-card "mycard" "plain" >}}  <!-- no banner; the title shows only while zoomed -->
   ```

   The overview is also available as an ordinary image: `![…](/figures/mycard-overview.svg)`.
7. Restart `hugo server` the first time: it often misses a new folder under `assets/diagrams/`.

A link to `#<card>-<step>` (for example `#example-commit`) opens the page with that step zoomed in.

### Drawing

Coordinates are SVG user units, with the origin at the top left. A drawing has three layers, drawn in order: `d.lanes` (backgrounds), `d.edges`, then `d.nodes`.

```python
d = D("mycard", "overview", 900, 400, "Accessible description of the whole picture")
d.lanes.append('<rect x="104" y="8" width="696" height="158" rx="12" class="lane"/>')   # grey lane
d.text(120, 32, "Prover · F_{p}", "b", "start")          # bold lane title
d.node(8, 44, 80, 44, "priv", "witness")                 # private input
d.node(216, 40, 110, 44, "func", "Commit", step="commit")   # clickable step
d.edge([(88, 66), (216, 66)], "priv")                    # straight edge
d.edge([(326, 62), (400, 62), (400, 120)], "out", "R", 360, 55, "middle")   # bend + label
d.write()
d.write_static("mycard-overview.svg")                    # overview only
```

`node(x, y, w, h, kind, label, sub=(), step=None, vertical=False, extra="")`. `sub` is a string or a list of smaller grey lines under the label. `extra` is raw SVG added to the node’s group.

| `kind` | Shape | Use for |
| --- | --- | --- |
| `func` | green rounded box | a step (bold label) |
| `art` | plain box | a public value |
| `priv` | dashed orange box | a private value / witness |
| `circ` | blue trapezoid | a circuit or constraint system |
| `fs` | pink box | a Fiat–Shamir transcript |
| `proof` | amber “document” shape | the proof / signature |

`edge(points, kind, lab=None, lx=0, ly=0, anchor="start", halo=False)`. `points` is a polyline, and its bends are rounded. `lab` is a small label at `(lx, ly)`. With `halo=True` the edge gets a white underlay, so it reads as passing *over* an edge drawn earlier.

| `kind` | Line | Meaning |
| --- | --- | --- |
| `out` | solid dark | output / data flow |
| `priv` | solid orange | private input |
| `link` | dashed dark | same value / shared commitment |
| `abs` | solid pink | absorbed into the transcript |
| `sq` | dotted pink | challenge squeezed from the transcript |

`text(x, y, s, cls="", anchor="middle", layer=None)`. Use `cls="b"` for bold and `"lab"` for a small grey label. `layer=d.edges` puts the text under the boxes.

The legend under the card is chosen by `CARD["legend"]`, from the keys `func art priv circ fs proof out in link shared abs sq`. List only what the card draws. Without `legend`, the card shows all of them except `link` and `shared`.

**A transcript bar that is clickable over its whole length.** This pattern comes from `example.py`. Draw the bar once in `lanes` with class `fadebar`, so it fades with the lanes while zooming. Then draw a `fs` node as the tab, with an invisible `class="hit"` rectangle over the whole bar:

```python
d.lanes.append('<g class="n k-fs fadebar"><rect x="104" y="182" width="696" height="36" rx="6" class="sh"/></g>')
d.node(104, 182, 120, 36, "fs", "T_{FS}", step="fs", extra=(
    f'<text x="520" y="205" text-anchor="middle" class="lab">{rich("① R  ② pk, m  →  c")}</text>'
    '<rect x="104" y="182" width="696" height="36" rx="6" class="hit"/>'))
```

### Text and symbols

- `rich()` is applied to every label. `x_{i}` gives a subscript, `2^{128}` a superscript, and two or more spaces become an em space (SVG would otherwise collapse them). This keeps gaps in lists such as `"① R  ② pk  →  c"`.
- Inter covers Latin, Greek, ① – ⑳, arrows (← → ↔), ≤ ≥ ≈ ≠, ‖ and primes. The extra symbols come from `inter-symbols.woff2`. Not covered: ⇄, ∈, blackboard bold (𝔾, ℤ). Write ↔, “in”, “Z_{q}” instead, or add the code points to `RANGES` in `make_symbol_font.py`. Then run it (it needs the system Inter, the `fonts-inter` package on Debian/Ubuntu) and copy the printed `unicode-range` into the last `@font-face` in `assets/css/fonts.css`.
- Avoid combining accents (r̃, B̄, g̃): Inter renders them badly. Use primes (r′) or another letter. Precomposed letters (Â, Ā) are fine.
- Little bold: step names and lane titles only.

### Layout conventions

These are the conventions of the cards on the age-verification site. They keep cards consistent with each other; they are not rules of the code.

- The overview stays minimal: step names only, no formulas or “click here” hints. Formulas, sizes, encodings and sources go in the details and their captions.
- Overview about 900 wide. Inputs in a left column (private dashed orange, public plain). Steps in aligned columns. The proof at the right.
- One transcript bar if the protocol has one shared transcript. One small bar per transcript if it has several.
- Number what is absorbed (① ② …) in the bar text, and draw every number again next to its arrow or box.
- Group sub-proofs that form one part of the proof with a dashed outline: `d.lanes.append('<rect … class="grp"/>')`.
- Name the source of each card (paper, spec version, library commit) in `CARD["source"]`, and check every formula against it.
- After a change, regenerate, reload the page, and click through every step in light and dark mode.
