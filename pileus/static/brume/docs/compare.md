# Comparison

Slide a line between two views of the same screen: day and night, before and after.

- **Use it** when both views have the same content at the same place, and only the look changes.
- **Use something else** when the difference is in the figures ([table](table.md)), or to try a screen in several sizes ([screen preview](preview.md)).

## Example

```html
<div class="compare">
  <iframe src="page-side.html" title="The screen in the light theme" data-theme="light" inert></iframe>
  <iframe src="page-side.html" title="The same screen in the dark theme" data-theme="dark" inert></iframe>
  <input type="range" min="0" max="100" value="55" aria-label="Share of the light theme" hidden>
  <span aria-hidden="true"><svg class="icon"><use href="/static/brume/icons.svg#sun"/></svg><svg class="icon"><use href="/static/brume/icons.svg#moon"/></svg></span>
</div>
```

## Contract

| Class or attribute | Role |
|---|---|
| `compare` | Required. Its first two children are the views, two [live screens](site.md#a-live-screen). |
| `data-theme` | On an `<iframe>`: the screen keeps this theme, `light` or `dark`. |
| `<input type="range" hidden>` | Required, after the views. Its value is the share of the first one, from 0 to 100. The whole surface slides it, and the script shows it. |
| `<span aria-hidden="true">` | Required, last. The line and its handle: two [icons](https://brumeforge.github.io/design-system/docs/icons.md), one for each view. |

## Rules

| Rule | | Check |
|---|---|---|
| **CMP-01** | The `aria-label` of the slider names the view that it measures: "Share of the light theme". | `check.py`, review |
| **CMP-02** | Both views show at first: a value between 30 and 70. | review |
| **CMP-03** | The text around says what changes. The line only shows it. | review |

## Keyboard and screen readers

One stop of the <kbd>Tab</kbd> key. The arrows move the line, <kbd>Home</kbd> and <kbd>End</kbd> show one view alone.

## Without JavaScript

Only the first view shows, whole: nothing would slide, and a live screen keeps its theme with the script.
