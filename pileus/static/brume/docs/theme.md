# Theme switch

Choose between the theme of the device, light and dark.

- **Use it** once per page, in the [page layout](page.md), right before the account. On a public site, without an account, in the [footer](footer.md).
- **Use something else** in a page of settings, where there is plenty of room: a [segmented control](segmented.md), see below.

## Example

```html
<div class="theme" data-theme-switch hidden>
  <button class="btn btn-quiet" type="button" popovertarget="theme">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#device-desktop"/></svg>
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#sun"/></svg>
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#moon"/></svg>
    <span>Theme</span>
  </button>
  <div id="theme" popover>
    <fieldset>
      <legend class="visually-hidden">Theme</legend>
      <label><input type="radio" name="theme" value="auto"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#device-desktop"/></svg><span>Auto<small>Follows your device</small></span></label>
      <label><input type="radio" name="theme" value="light"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#sun"/></svg>Light</label>
      <label><input type="radio" name="theme" value="dark"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#moon"/></svg>Dark</label>
    </fieldset>
  </div>
</div>
```

In the bar at the top, the button only shows its icon: [screen with the menu at the top](page.md#menu-at-the-top). In the menu on the left and on a phone, it is a line like the others: [screen with the menu on the left](page-side.md#menu-on-the-left).

## Variants and states

**In a page of settings.** The three choices stay visible. A page can have both presentations: they stay in agreement.

```html
<fieldset class="field" data-theme-switch hidden>
  <legend>Theme</legend>
  <div class="segmented">
    <label><input type="radio" name="theme-setting" value="auto">Auto</label>
    <label><input type="radio" name="theme-setting" value="light">Light</label>
    <label><input type="radio" name="theme-setting" value="dark">Dark</label>
  </div>
</fieldset>
```

**An action that changes the theme**, in the [quick search](search.md): a button with `data-set-theme`, which is `auto`, `light` or `dark`. It adds to the switch, without replacing it. Here is the button alone.

```html
<button class="btn" type="button" data-set-theme="dark">Use the dark theme</button>
```

**The main color.** For a site that shows several applications, such as this documentation: an application keeps the color of its logo. The choice also changes the logo, in the `brand` and in the tab. A part of the page with its own `data-accent` keeps its color and its logo.

```html
<div class="theme" data-accent-switch hidden>
  <button class="btn btn-quiet" type="button" popovertarget="accent">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#palette"/></svg>
    <span>Main color</span>
  </button>
  <div id="accent" popover>
    <fieldset>
      <legend class="visually-hidden">Main color</legend>
      <label><input type="radio" name="accent" value="cumulus"><img src="/media/cumulus.svg" width="18" height="18" alt="">Cumulus</label>
      <label><input type="radio" name="accent" value="cirrus"><img src="/media/cirrus.svg" width="18" height="18" alt="">Cirrus</label>
      <label><input type="radio" name="accent" value="pileus"><img src="/media/pileus.svg" width="18" height="18" alt="">Pileus</label>
    </fieldset>
  </div>
</div>
```

## Contract

| Class or attribute | Role |
|---|---|
| `data-theme-switch` and `hidden` | Required, on the element that holds the whole switch. `brume.js` removes `hidden` and ticks the current option. |
| `data-accent-switch` and `hidden` | The same, for the main color. The value of each option is the one of `data-accent`, and its image is the logo. |
| `<div class="theme">` | Required for the button and its panel. |
| `<button class="btn btn-quiet" popovertarget="…">` | Required, first child. Holds the three icons `device-desktop`, `sun`, `moon`, in this order, then "Theme" in a `<span>`. The CSS only shows the icon of the current choice. |
| `<div id="…" popover>` | Required, right after the button. Same value as `popovertarget`, unique in the page. |
| `<legend class="visually-hidden">` | Required. Names the group for a screen reader. |
| `value` | `auto`, `light` and `dark`, no other value. |
| `name` | The same for the three options, **different for each switch of the page**: otherwise the browser makes a single group of them and ticks only one option for all. |

The choice is kept in the browser, under the key `brume-theme`. It does not go to the server. In an old browser, the panel opens in the middle of the screen.

## Rules

| Rule | | Check |
|---|---|---|
| **THM-01** | The three options, in the order Auto, Light, Dark. Auto is the default choice. | `check.py`, review |
| **THM-02** | Each option is written in full: an icon alone does not say "Auto". | review |
| **THM-03** | The theme changes at once and the panel stays open, to compare. | test |
| **THM-04** | No button that goes from one theme to the next at each click: the choices do not show, and the new one is not announced reliably. | review |
| **THM-05** | A choice applies at once to the other open tabs, and to a page found again with the Back button. | test |

## Keyboard and screen readers

Enter or Space opens the panel, Tab leads to the ticked option, the arrow keys change the theme at once. Escape closes the panel and gives the focus back to the button; on a phone, the menu stays open behind. Tab after the options also closes the panel, so as not to go behind it.

The button is called "Theme" and announces whether it is open. The current choice is read in the panel.

## Without JavaScript, with htmx

Without a script, the switch stays hidden and the page follows the device. Brought later by htmx, it works with nothing to initialize. Keep `hidden` in the answer.
