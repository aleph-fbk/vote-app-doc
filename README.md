# Vote App documentation

The Vote App documentation site, built with [Hugo](https://gohugo.io/). The look (blue header, inline search, slide-in navigation, Inter font, homepage masthead) comes from the [Aleph theme](https://github.com/mscuro-fbk/aleph-theme). This repository adds the content, the ballot icon, and zoomable diagram cards drawn from Python.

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
- `assets/css/custom.css` — this site's own styles, loaded after the theme's.
- `static/icons/vote-ballot*` — the ballot icon (`layouts/_partials/favicons.html`); the same ballot is drawn in the header by `layouts/_partials/navbar-title.html`.

The homepage title and `description` (in `content/_index.md`) fill the blue masthead. Update the homepage cards when you add, remove, or rename a main section.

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

## Theme

The theme is a Hugo module. The site is rebuilt with its newest release on every push to `main` and once a week (`.github/workflows/publish.yaml`).

- **Same version on your computer:** `hugo mod get -u github.com/mscuro-fbk/aleph-theme`
- **Change a part of it:** copy its file from the theme to the same path here. Your copy wins but no longer gets updates, so prefer `assets/css/custom.css` where that is enough.
- `layouts/_partials/navbar-title.html` is such a copy: the theme's file plus the ballot mark. If the theme changes that file, copy it again and put the mark back.
- Header links are `menus.main` in `hugo.yaml`; their icons come from the theme's `data/icons.yaml`.

## Diagrams

The voting-phases diagram on the Protocol page is a **diagram card**: an interactive figure (phase buttons, click an actor to zoom into it). Its files are generated, not drawn by hand, and are committed here, so building the site needs no Python:

- `assets/diagrams/voting/`: `card.json` and the SVGs;
- `layouts/_shortcodes/diagram-card.html`, `assets/css/diagram-card.css`, `assets/js/diagram-card.js`: what shows them (`{{< diagram-card "voting" "plain" >}}`);
- `static/fonts/inter/inter-symbols.woff2`: the extra symbols the diagrams use (①, arrows, ≤);
- the phase colours at the end of `assets/css/custom.css`.

The Python that generates them is kept outside this repository, in `diagram-cards/` next to it. To change the diagram, edit `voting.py` there and run it from this folder: `python3 ../diagram-cards/voting.py`.
