# Screen preview

Try a whole screen inside a page, at several sizes, in both themes and in several colors.

- **Use it** to let someone judge a screen before they choose or publish it: a template, a page being edited, an email.
- **Use something else** for one component ([tiles](tiles.md)), or for an image of a screen ([image](image.md)).

## Example

```html
<div class="preview">
  <div class="preview-tools" data-preview="shop-screen">
    <select class="input" data-preview-page aria-label="Page">
      <option value="page-top.html" selected>Menu at the top</option>
      <option value="page-side.html">Menu on the left</option>
    </select>
    <fieldset class="segmented" data-preview-width>
      <legend class="visually-hidden">Size</legend>
      <label><input type="radio" name="shop-width" value="" checked>Desktop</label>
      <label><input type="radio" name="shop-width" value="768">Tablet</label>
      <label><input type="radio" name="shop-width" value="390">Phone</label>
    </fieldset>
    <fieldset class="segmented" data-preview-theme>
      <legend class="visually-hidden">Theme</legend>
      <label><input type="radio" name="shop-theme" value="auto" checked>Auto</label>
      <label><input type="radio" name="shop-theme" value="light">Light</label>
      <label><input type="radio" name="shop-theme" value="dark">Dark</label>
    </fieldset>
    <div class="theme theme-accent" data-preview-accent>
      <button class="btn" type="button" popovertarget="shop-accent"><img src="/media/cumulus.svg" width="18" height="18" alt=""><span class="visually-hidden">Main color:</span> <span>Cumulus</span><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-down"/></svg></button>
      <div id="shop-accent" popover>
        <fieldset>
          <legend class="visually-hidden">Main color</legend>
          <label><input type="radio" name="shop-accent" value="cumulus" checked><img src="/media/cumulus.svg" width="18" height="18" alt="">Cumulus</label>
          <label><input type="radio" name="shop-accent" value="cirrus"><img src="/media/cirrus.svg" width="18" height="18" alt="">Cirrus</label>
          <label><input type="radio" name="shop-accent" value="pileus"><img src="/media/pileus.svg" width="18" height="18" alt="">Pileus</label>
        </fieldset>
      </div>
    </div>
  </div>
  <iframe id="shop-screen" src="page-top.html" title="Example screen"></iframe>
</div>
```

## Contract

| Class or attribute | Role |
|---|---|
| `preview` | Required. The tools, then the screen. |
| `<iframe id="…" title="…">` | Required. A page of the same site that loads Brume. `src` is the first page. |
| `preview-tools`, `data-preview` | The tools, and the `id` of the `<iframe>`. Each one below is optional. |
| `data-preview-page` | On a `<select>`: the address of each page. It follows the links used inside the screen. |
| `data-preview-width` | On a [segmented control](segmented.md): the width in pixels, or empty for all the room. |
| `data-preview-theme` | On a segmented control: `auto`, `light` or `dark`. `auto` takes the theme of the page around. A choice made inside the screen, with its own switch, stays in it. |
| `<div class="theme theme-accent" data-preview-accent>` | A button and its panel: one option per logo, with its image and its name. The screen takes the main color and the logo, in its `brand` and its tab. |

## Rules

| Rule | | Check |
|---|---|---|
| **PRV-01** | The screen is the real page, never an image of it. | review |
| **PRV-02** | A tool changes the screen only, never the page around it. | test |
| **PRV-03** | A width larger than the room is not reached: the screen never scrolls the page sideways. | test |
| **PRV-04** | The title of the `<iframe>` names the screen. | `check.py`, test |

## Keyboard and screen readers

The tools come first, then the content of the screen. The name of the color button gives its role, and the option that is checked gives the choice.

## Without JavaScript

The tools do not show, and the first page does, at full width. Give a link to the page itself next to it.
