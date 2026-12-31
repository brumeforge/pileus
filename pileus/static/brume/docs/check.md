# Checkbox and radio

Tick one or more options, or pick a single one, in a form to save.

- **Use it** to accept something or choose several options (checkbox), or to pick a single one among two to four (radio button).
- **Use something else** when the effect is immediate ([switch](switch.md)), from five options on (a select, see [field](field.md)), or to change a view ([segmented control](segmented.md)).

## Example

```html
<fieldset class="field">
  <legend>Applications</legend>
  <label class="check"><input type="checkbox" name="apps" value="photos" checked>Photos</label>
  <label class="check"><input type="checkbox" name="apps" value="documents">Shared documents</label>
</fieldset>
```

## Variants and states

```html
<div class="table table-plain">
  <table>
    <caption class="visually-hidden">States of the checkbox and of the radio button</caption>
    <thead>
      <tr><th scope="col">Control</th><th scope="col">Not ticked</th><th scope="col">Ticked</th><th scope="col">In error</th><th scope="col">Disabled</th><th scope="col">Disabled, ticked</th></tr>
    </thead>
    <tbody>
      <tr>
        <th scope="row">Checkbox</th>
        <td data-label="Not ticked"><label class="check"><input type="checkbox" name="view-box-off">Email</label></td>
        <td data-label="Ticked"><label class="check"><input type="checkbox" name="view-box-on" checked>Email</label></td>
        <td data-label="In error"><label class="check"><input type="checkbox" name="view-box-error" aria-invalid="true">Email</label></td>
        <td data-label="Disabled"><label class="check"><input type="checkbox" name="view-box-disabled" disabled>Email</label></td>
        <td data-label="Disabled, ticked"><label class="check"><input type="checkbox" name="view-box-kept" checked disabled>Email</label></td>
      </tr>
      <tr>
        <th scope="row">Radio button</th>
        <td data-label="Not ticked"><label class="check"><input type="radio" name="view-radio-off">Daily</label></td>
        <td data-label="Ticked"><label class="check"><input type="radio" name="view-radio-on" checked>Daily</label></td>
        <td data-label="In error"><label class="check"><input type="radio" name="view-radio-error" aria-invalid="true">Daily</label></td>
        <td data-label="Disabled"><label class="check"><input type="radio" name="view-radio-disabled" disabled>Daily</label></td>
        <td data-label="Disabled, ticked"><label class="check"><input type="radio" name="view-radio-kept" checked disabled>Daily</label></td>
      </tr>
    </tbody>
  </table>
</div>
```

**Radio buttons**, with an explanation under the label.

```html
<fieldset class="field">
  <legend>The invitation expires in</legend>
  <label class="check"><input type="radio" name="expiry" value="7" checked><span>7 days<span class="hint">A reminder is sent the day before.</span></span></label>
  <label class="check"><input type="radio" name="expiry" value="30"><span>30 days<span class="hint">For a person who is away at the moment.</span></span></label>
</fieldset>
```

**Optional**, a group says so in its legend, like any [field](field.md).

```html
<fieldset class="field">
  <legend>Interests <span class="optional">(optional)</span></legend>
  <label class="check"><input type="checkbox" name="interests" value="music">Music</label>
  <label class="check"><input type="checkbox" name="interests" value="sports">Sports</label>
</fieldset>
```

**Alone**, a checkbox needs no `<fieldset>`.

```html
<label class="check"><input type="checkbox" name="remember">Stay signed in on this device</label>
```

**In error**, in a group. Each checkbox of the group has `aria-invalid`.

```html
<fieldset class="field" aria-describedby="groups-error">
  <legend>Groups</legend>
  <label class="check"><input type="checkbox" id="groups" name="groups" value="volunteers" aria-invalid="true">Volunteers</label>
  <label class="check"><input type="checkbox" name="groups" value="treasury" aria-invalid="true">Treasury</label>
  <p class="error" id="groups-error">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
    Choose at least one group
  </p>
</fieldset>
```

**Alone and in error**, it sits in a `field`, which places the message.

```html
<div class="field">
  <label class="check"><input type="checkbox" name="charter" required aria-invalid="true" aria-describedby="charter-error"><span>I accept the <a href="#example">charter</a> of the space</span></label>
  <p class="error" id="charter-error">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
    Accept the charter to continue
  </p>
</div>
```

**Disabled.** The explanation says why.

```html
<label class="check"><input type="checkbox" checked disabled><span>Monthly report<span class="hint">Required for the people who manage the space.</span></span></label>
```

## Contract

| Class, element or attribute | Role |
|---|---|
| `<label class="check">` | Required, one per option. It holds the control, then the label. |
| `<span>` | Required around the label as soon as it holds more than text: an explanation, a link. |
| `hint` | The explanation, in this `<span>`. |
| `<fieldset class="field">` and `<legend>` | Required for a group. The legend is the question. |
| `name` | The same for all the options of a group. |
| `checked` | Draws the tick or the dot: no class to add. |
| `<div class="field">` | Required around a single checkbox that can be refused. |
| `aria-invalid="true"` | On each control of the group. `aria-describedby` names the message: on the `<fieldset>`, or on the single checkbox. |

The partial state, "some of the rows are selected", is set in JavaScript with `indeterminate = true`. HTML cannot write it. The checkbox that selects all the rows of a [table](table.md) shows it.

In a table, the label of a checkbox is in `visually-hidden`: "Select Camille Roussel".

## Rules

| Rule | | Check |
|---|---|---|
| **CHP-16** | The label of a checkbox is affirmative: ticking means yes. | review |
| **CHP-17** | A group of radio buttons has an option ticked from the start, unless none can be assumed. | review |
| **CHP-18** | A checkbox that commits the person (accept, consent) is never ticked in advance. | review |

## Common mistakes

```html
<!-- Wrong: without a <span>, the link leaves the sentence and makes a column of its own -->
<label class="check"><input type="checkbox" name="terms">I accept the <a href="/terms">terms</a></label>

<!-- Right -->
<label class="check"><input type="checkbox" name="terms"><span>I accept the <a href="/terms">terms</a></span></label>
```

## Keyboard and screen readers

Space ticks a checkbox. In a group of radio buttons, Tab leads to the ticked option and the arrow keys change the option. The focus outline of a radio button stays visible after a click, so that it does not disappear in Safari after an arrow key. The whole label can be clicked.

## Without JavaScript, with htmx

Everything works without a script. With `brume.js`, the error of a group goes away at the first choice.
