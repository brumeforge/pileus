# Gallery

Look through several images, find them by name and open them in large.

- **Use it** for an album, screenshots, attachments that are images.
- **Use something else** for an image alone in a text ([image](image.md)), or when the name and the actions matter more than the image ([row list](rows.md)).

## Example

The thumbnails all have the same size. The edges of an image are cut: it shows whole once open.

```html
<ul class="gallery" data-viewer="viewer">
  <li><a href="/media/lenticular-vrana.webp" data-file="WebP, 132 KB"><img src="/media/lenticular-vrana.webp" width="1600" height="823" alt="" loading="lazy"><span>Lenticular cloud, Lake Vrana</span></a></li>
  <li><a href="/media/young-woman.webp" data-file="WebP, 46 KB"><img src="/media/young-woman.webp" width="780" height="873" alt="" loading="lazy"><span>Study of a Young Woman</span></a></li>
  <li><a href="/media/cirrus.svg" data-file="SVG, 2 KB"><img src="/media/cirrus.svg" width="512" height="512" alt="" loading="lazy"><span>Cirrus</span></a></li>
  <li><a href="/media/lenticularis.svg" data-file="SVG, 1 KB"><img src="/media/lenticularis.svg" width="512" height="512" alt="" loading="lazy"><span>2026-08-24_lenticularis_final-version_retouched.svg</span></a></li>
  <li><a href="/media/cumulonimbus.svg" data-file="SVG, 3 KB"><img src="/media/cumulonimbus.svg" width="512" height="512" alt="" loading="lazy"><span>Cumulonimbus</span></a></li>
</ul>

<dialog class="viewer" id="viewer" aria-labelledby="viewer-title">
  <header>
    <div aria-live="polite">
      <h2 id="viewer-title"></h2>
      <p data-viewer-count="Image {index} of {total}"></p>
    </div>
    <div class="actions">
      <a class="btn btn-quiet" download data-viewer-file="Download ({file})"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#download"/></svg>Download</a>
      <button class="btn" type="button" command="close" commandfor="viewer" autofocus>Close</button>
    </div>
  </header>
  <footer>
    <button class="btn" type="button" data-viewer-step="-1"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#arrow-left"/></svg>Previous</button>
    <button class="btn" type="button" data-viewer-step="1">Next<svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#arrow-right"/></svg></button>
  </footer>
</dialog>
```

## Variants and states

**A single image.** It keeps the size of a thumbnail. Here, the name does not say what one sees: the `alt` does.

```html
<ul class="gallery" data-viewer="viewer">
  <li><a href="/media/stratus.svg" data-file="SVG, 4 KB"><img src="/media/stratus.svg" width="512" height="512" alt="Three rows of white clouds, low and even, above hills"><span>IMG_2041.svg</span></a></li>
</ul>
```

**Loading or not found.** A gray ground keeps the place, and the name stays readable under it.

```html
<ul class="gallery" data-viewer="viewer">
  <!-- The first file is not an image: it shows what a missing thumbnail looks like. -->
  <li><a href="/media/altostratus.svg" data-file="SVG, 3 KB"><img src="/media/big-buck-bunny.vtt" width="512" height="512" alt=""><span>Altostratus</span></a></li>
  <li><a href="/media/cumulus.svg" data-file="SVG, 2 KB"><img src="/media/cumulus.svg" width="512" height="512" alt=""><span>Cumulus</span></a></li>
</ul>
```

**No image.** An [empty state](empty.md) takes the place of the list.

## Contract

| Element, class or attribute | Role |
|---|---|
| `<ul class="gallery">` | Required. |
| `data-viewer="…"` | The `id` of the viewer, written once per page. Its contract is in the page of the [image](image.md#contract). |
| `<li><a href="…">` | Required. The whole file, not the thumbnail. |
| `data-file` | Required on the link: the format and the size of the whole file. |
| `<img>` | Required, first child of the link: a reduced version, with `width` and `height`. `loading="lazy"` beyond the first screen. |
| `alt` | Empty if the name is enough. Otherwise, what one sees: it is read before the name, then in large. |
| `<span>` | Required: the name, under the thumbnail. It is also the title in large. |

## Rules

| Rule | | Check |
|---|---|---|
| **GAL-01** | Each image has a visible name, which tells it from the others. | `check.py`, review |
| **GAL-02** | The name wraps, it is never cut. | test |
| **GAL-03** | At least two thumbnails per row, even at 320 px. | test |
| **GAL-04** | In large, the "Previous" and "Next" buttons do not move: at the end, they become unavailable. | test |
| **GAL-05** | A long gallery is split into pages or groups. | review |

## Keyboard and screen readers

Tab goes from one thumbnail to the next, Enter opens. In large, the left and right arrows change the image, and the new title is announced. On closing, the focus goes to the last image seen.

## Without JavaScript, with htmx

Each link opens its file in the tab. Thumbnails added later count from the next opening.
