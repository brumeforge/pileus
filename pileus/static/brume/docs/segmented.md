# Segmented control

Pick one of two to four options, all visible, with an immediate effect.

- **Use it** to change a view or a filter: a period, a result, the theme.
- **Use something else** in a form to save (radio buttons), from five options on or if the labels are long (a select), to turn a setting on or off (a switch), or to change page (links).

## Example

```html
<fieldset class="segmented">
  <legend class="visually-hidden">Period</legend>
  <label><input type="radio" name="period" value="1" checked>24 hours</label>
  <label><input type="radio" name="period" value="7">7 days</label>
  <label><input type="radio" name="period" value="30">30 days</label>
</fieldset>
```

## Variants and states

**Visible title.** The group is then a [field](field.md), and the track a `<div>`.

```html
<fieldset class="field">
  <legend>Result</legend>
  <div class="segmented">
    <label><input type="radio" name="result" value="" checked>All</label>
    <label><input type="radio" name="result" value="ok">Successful</label>
    <label><input type="radio" name="result" value="failed">Failed</label>
  </div>
</fieldset>
```

**Disabled.** A sentence says why, and `aria-describedby` ties it to the group.

```html
<fieldset class="field" disabled aria-describedby="frequency-why">
  <legend>Frequency of the summary</legend>
  <p class="hint" id="frequency-why">Turn on emails first.</p>
  <div class="segmented">
    <label><input type="radio" name="frequency" value="day" checked>Every day</label>
    <label><input type="radio" name="frequency" value="week">Every week</label>
  </div>
</fieldset>
```

**A single option disabled.**

```html
<fieldset class="field" aria-describedby="history-why">
  <legend>History</legend>
  <p class="hint" id="history-why">It starts four months ago.</p>
  <div class="segmented">
    <label><input type="radio" name="history" value="1" checked>1 month</label>
    <label><input type="radio" name="history" value="3">3 months</label>
    <label><input type="radio" name="history" value="12" disabled>1 year</label>
  </div>
</fieldset>
```

**Long labels.** The options wrap when room is short.

```html
<fieldset class="segmented">
  <legend class="visually-hidden">Requests</legend>
  <label><input type="radio" name="requests" value="" checked>All the requests</label>
  <label><input type="radio" name="requests" value="waiting">Waiting for an answer</label>
  <label><input type="radio" name="requests" value="accepted">Recently accepted</label>
  <label><input type="radio" name="requests" value="refused">Refused</label>
</fieldset>
```

**Views already in the page.** `data-views` names what holds them: the choice shows the parts with its value, and hides the others.

```html
<fieldset class="segmented" data-views="logo-tiles">
  <legend class="visually-hidden">View of the logos</legend>
  <label><input type="radio" name="logo-view" value="logo" checked>Logo</label>
  <label><input type="radio" name="logo-view" value="sizes">Sizes</label>
</fieldset>
<ul class="tiles" id="logo-tiles">
  <li>
    <div class="tiles-view" aria-hidden="true" data-view="logo"><img src="/media/cumulus.svg" width="88" height="88" alt=""></div>
    <div class="tiles-view" aria-hidden="true" data-view="sizes" hidden><div><img src="/media/cumulus.svg" width="40" height="40" alt=""> <img src="/media/cumulus.svg" width="24" height="24" alt=""> <img src="/media/cumulus.svg" width="16" height="16" alt=""></div></div>
    <div><strong>Cumulus</strong><small>Heaped, with a flat base</small></div>
  </li>
  <li>
    <div class="tiles-view" aria-hidden="true" data-view="logo"><img src="/media/pileus.svg" width="88" height="88" alt=""></div>
    <div class="tiles-view" aria-hidden="true" data-view="sizes" hidden><div><img src="/media/pileus.svg" width="40" height="40" alt=""> <img src="/media/pileus.svg" width="24" height="24" alt=""> <img src="/media/pileus.svg" width="16" height="16" alt=""></div></div>
    <div><strong>Pileus</strong><small>A cap on a growing cloud</small></div>
  </li>
</ul>
```

## Contract

| Element, class or attribute | Role |
|---|---|
| `segmented` | Required. Draws the track, on every ground. On a `<fieldset>`, or on a `<div>` in a `<fieldset class="field">` if the title is visible. |
| `<legend class="visually-hidden">` | Required, first child. Names the choice for a screen reader. Always hidden in the track: a visible title goes in a `field`. |
| `<label>` | One per option. It holds the radio button, then the label. |
| `<input type="radio">` | The same `name` for all the options of the group, unique in the page. |
| `checked` | On the current option. It is what draws the pill: no class to add. |
| `disabled` | On the `<fieldset>` for the whole group, or on an `<input>` for one option. |
| `data-views` | On the `segmented`: the `id` of what holds the views. Each part of a view has `data-view`, with the `value` of its option. All but those of the checked option are `hidden`. |
| `data-theme-switch` and `hidden` | Only for the [theme switch](theme.md), which `brume.js` shows and fills in. |

## Rules

| Rule | | Check |
|---|---|---|
| **SEG-01** | Two to four options, of one or two words if possible. Wrapping is a fallback, not a layout. | `check.py`, review |
| **SEG-02** | One option is checked from the start, and it is the one that applies. | `check.py`, review |
| **SEG-03** | The legend names what is chosen: "Period", not "Choose". | review |
| **SEG-04** | A disabled choice keeps its checked option, and a sentence says why it is disabled. | review |

## Keyboard and screen readers

Tab leads to the checked option. The arrow keys change the option **and choose it at once**: the effect must therefore be quick and harmless. The focus outline surrounds the whole option, even after a click: in Safari, the CSS no longer tells the keyboard from the mouse after an arrow key.

## Without JavaScript, with htmx

A choice between views already in the page does not show without a script: the first view stays.

Without a script, the choice only leaves when the form is sent: put the group in a `<form method="get">` with a submit button. The filter is then in the URL (TAB-02).

With htmx, the request is sent on the change. Keep the group out of the fragment that is replaced. If it has to be in it, the answer checks the chosen option and each `<input>` has a stable `id`, otherwise the focus is lost.
