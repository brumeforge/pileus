# Reel

Leaf through whole screens, each one live and in the color of its logo.

- **Use it** on a [site page](site.md), to show the breadth of a collection in one strip: templates, pages, products.
- **Use something else** to choose or to find ([tiles](tiles.md), which show everything at once), or for photographs ([gallery](gallery.md)).

## Example

```html
<ul class="reel" tabindex="0" aria-label="Example screens">
  <li data-accent="cirrus">
    <a href="#example"><strong>Menu on the left</strong><small>An application with many pages.</small></a>
    <iframe src="page-side.html" title="A page with its menu on the left" data-accent="cirrus" data-logo="/media/cirrus.svg" loading="lazy" inert></iframe>
  </li>
  <li data-accent="pileus">
    <a href="#example"><strong>Site page</strong><small>What a product does, and the first try.</small></a>
    <iframe src="site-home.html" title="The page of a product" data-accent="pileus" data-logo="/media/pileus.svg" loading="lazy" inert></iframe>
  </li>
  <li data-accent="stratocumulus">
    <a href="#example"><strong>Menu at the top</strong><small>A small application, its content in the middle.</small></a>
    <iframe src="page-top.html" title="A page with its menu at the top" data-accent="stratocumulus" data-logo="/media/stratocumulus.svg" loading="lazy" inert></iframe>
  </li>
</ul>
```

Alone in a [`band`](site.md) after its `band-intro`, it reaches both edges of the page, and its first screen lines up with the title.

## Contract

| Class or attribute | Role |
|---|---|
| `<ul class="reel" tabindex="0" aria-label="…">` | Required. Being focusable, it scrolls with the arrow keys. The label says what it holds. |
| `<li data-accent="…">` | One screen, and the color of its ground: the name of a [logo](https://brumeforge.github.io/design-system/docs/logos.md). |
| `<a>` | Required, first. A `<strong>` for the name, a `<small>` for one sentence. The whole surface leads to the page of the screen. |
| `<iframe title="…" loading="lazy" inert>` | Required. The screen, a page of the same site that loads Brume, drawn at 55 % of its size. |
| `data-accent`, `data-logo` | On the `<iframe>`: the color and the logo that the screen keeps, whatever the visitor chooses elsewhere. |

## Rules

| Rule | | Check |
|---|---|---|
| **REE-01** | Another page shows the whole collection at once, and a link leads to it. | review |
| **REE-02** | The next screen is cut by the edge: this is what says that there is more. At least three screens. | review |
| **REE-03** | It never moves by itself. | review |

## Keyboard and screen readers

Each link is a stop of the <kbd>Tab</kbd> key and scrolls into view. The screens are out of reach: nobody has to cross them.
