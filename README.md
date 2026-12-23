# Vote App documentation

The [Vote App documentation site](https://aleph.fbk.eu/vote-app-doc/), built with [Quarto 2](https://github.com/quarto-dev/q2). The design comes from the [Aleph theme](https://github.com/mscuro-fbk/quarto-aleph-theme), included in `_extensions/mscuro-fbk/aleph/`.

## Requirements

Quarto 2, whose command is `q2`. Install it with `pipx install quarto2`, or see [the other ways](https://github.com/quarto-dev/q2#installing). Quarto 1 (the `quarto` command) will refuse to build this site.

## Run the site locally

```sh
q2 preview --static
```

The site opens in your browser and reloads when you save a page. Without `--static` the preview has no search box. `q2 render` builds the site into `_site/`.

## Files

- `index.qmd`: the homepage.
- `protocol/`, `bulletin_board/`, `performance/`: the three sections. A new page also needs a line under `sidebar:` in `_quarto.yml`.
- `_quarto.yml`: title, logo, header links, sidebar, references.
- `bib/references.bib`: the references, cited in a page as `[@key]`.
- `assets/`: the ballot logo and the voting diagram.
- `.github/workflows/publish.yaml`: publishes the site. `.github/check-links.py` looks for broken links first; run it yourself with `python3 .github/check-links.py _site`.

How to write notes, tables, maths and the rest is in the [template's guide](https://github.com/mscuro-fbk/quarto-aleph-template/blob/main/guide/writing.qmd).

## The voting diagram

On the Protocol page, selecting a phase or an actor highlights its messages and lists them under the drawing. A link can do the same, as the phase names in the text do: `#voting-4` selects phase 4, `#voting-er` the Electoral Roll.

**To change it, edit `assets/voting-diagram.svg`.** It holds the drawing and all its texts, and a comment at the top explains the format. Open the file in a browser to check it.

The files next to it rarely need changes: `voting-diagram.lua` puts the drawing and the phase buttons on the page with `{{< voting-diagram >}}`, `voting-diagram.js` makes it interactive and lists the messages, and `voting-diagram.css` holds the rest of the design and the dark colours.

## Publish

Every push to `main` publishes the site, unless it has a broken link. The Quarto version is fixed in the workflow; change it on purpose, after `q2 render` works locally with the new one.

## Theme updates

The theme is a copy, so it never changes by itself. To get the newest release:

```sh
q2 add mscuro-fbk/quarto-aleph-theme
```

Check the site with `q2 preview --static`, then commit `_extensions/`.
