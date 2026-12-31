# Field with suggestions

Choose a value in a long list by typing a few letters.

- **Use it** to choose a single value, in a form, among about twenty options or more: country, time zone, person, department.
- **Use something else** up to about twenty options (a [native select](field.md)) or up to four ([radio buttons](check.md)), to narrow down a list on screen ([filters](filters.md)), or to open a page or run an action ([quick search](search.md)).

Do not use `<datalist>`: its suggestions do not follow the zoom of the page, some screen readers do not read them, and it accepts a text that is not in the list.

## Example

A native select, and `data-suggest`. The script turns it into a field where one types.

```html
<div class="field">
  <label for="country">Country</label>
  <select class="input" id="country" name="country" data-suggest="No country matches “{text}”" required>
    <option value="">Choose a country</option>
    <option value="BE">Belgium</option>
    <option value="CA">Canada</option>
    <option value="CI" data-words="Ivory Coast">Côte d’Ivoire</option>
    <option value="GQ">Equatorial Guinea</option>
    <option value="FR">France</option>
    <option value="DE">Germany</option>
    <option value="GR">Greece</option>
    <option value="GP">Guadeloupe</option>
    <option value="GN">Guinea</option>
    <option value="GW">Guinea-Bissau</option>
    <option value="IT">Italy</option>
    <option value="JP">Japan</option>
    <option value="LU">Luxembourg</option>
    <option value="MA">Morocco</option>
    <option value="NL" data-words="Holland">Netherlands</option>
    <option value="PG">Papua New Guinea</option>
    <option value="SN">Senegal</option>
    <option value="ZA">South Africa</option>
    <option value="GS">South Georgia and the South Sandwich Islands</option>
    <option value="KR">South Korea</option>
    <option value="ES">Spain</option>
    <option value="CH">Switzerland</option>
    <option value="GB" data-words="England Scotland Wales Great Britain">United Kingdom</option>
    <option value="US" data-words="USA America">United States</option>
  </select>
</div>
```

## Variants

**Options under titles**, with `<optgroup>`. The current value is ticked when the list opens.

```html
<div class="field">
  <label for="timezone">Time zone</label>
  <select class="input" id="timezone" name="timezone" data-suggest="No time zone matches “{text}”" required>
    <optgroup label="Europe">
      <option value="Europe/Athens">Athens (UTC+2)</option>
      <option value="Europe/Brussels">Brussels (UTC+1)</option>
      <option value="Europe/Lisbon">Lisbon (UTC)</option>
      <option value="Europe/Paris">Paris (UTC+1)</option>
    </optgroup>
    <optgroup label="Americas">
      <option value="America/Cayenne">Cayenne (UTC−3)</option>
      <option value="America/Martinique">Fort-de-France (UTC−4)</option>
      <option value="America/Montreal" data-words="Quebec Toronto">Montreal (UTC−5)</option>
      <option value="America/Miquelon">Saint-Pierre (UTC−3)</option>
    </optgroup>
    <optgroup label="Indian Ocean">
      <option value="Indian/Mayotte" selected>Mayotte (UTC+3)</option>
      <option value="Indian/Reunion">Réunion (UTC+4)</option>
    </optgroup>
  </select>
</div>
```

**Optional.** Without `required`, the option without a value is chosen like the others. Emptying the field does the same.

```html
<div class="field">
  <label for="referent">Contact person <span class="optional">(optional)</span></label>
  <p class="hint" id="referent-hint">Receives the access requests.</p>
  <select class="input" id="referent" name="referent" data-suggest="Nobody matches “{text}”" aria-describedby="referent-hint">
    <option value="">None</option>
    <option value="12">Anne-Sophie Vandenbroucke-Delacourt</option>
    <option value="7">Camille Roussel</option>
    <option value="31">Inès Carpentier</option>
    <option value="4" selected>Noé Lambert</option>
    <option value="9">Sacha Morel</option>
  </select>
</div>
```

**An option left out.** With `disabled`, an option stays in the HTML but is not offered. The hint says why, if people may look for it.

```html
<div class="field">
  <label for="room">Meeting room</label>
  <p class="hint" id="room-hint">The Library is closed until January 15.</p>
  <select class="input" id="room" name="room" data-suggest="No room matches “{text}”" aria-describedby="room-hint" required>
    <option value="">Choose a room</option>
    <option value="1">Attic</option>
    <option value="2">Garden room</option>
    <option value="3" disabled>Library</option>
    <option value="4">Workshop</option>
  </select>
</div>
```

## States

**In error.** Like any [field](field.md): the server sends back `aria-invalid` and the message. Both go away as soon as a value is chosen.

```html
<div class="field">
  <label for="service">Department</label>
  <select class="input" id="service" name="service" data-suggest="No department matches “{text}”" required aria-invalid="true" aria-describedby="service-error">
    <option value="">Choose a department</option>
    <option value="2">Accounting</option>
    <option value="3">Building maintenance</option>
    <option value="4">Community life</option>
    <option value="1">Reception</option>
  </select>
  <p class="error" id="service-error">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
    Choose a department from the list
  </p>
</div>
```

**Disabled.** The hint says why.

```html
<div class="field">
  <label for="delivery">Delivery country</label>
  <p class="hint" id="delivery-hint">Set by the delivery contract.</p>
  <select class="input" id="delivery" name="delivery" data-suggest="No country matches “{text}”" disabled aria-describedby="delivery-hint">
    <option value="FR">France</option>
  </select>
</div>
```

## Contract

All that holds for a select in a [field](field.md), and:

| Element or attribute | Role |
|---|---|
| `data-suggest` | Required, on the `<select class="input">`. The sentence to show when nothing matches; `{text}` is replaced by what is typed. |
| `id` | Required. The script gives it to the field that it creates: the label and the [error summary](errors.md) lead there. In the code of the application, find the select by its `name`. |
| `<option value="">` | Comes first; leave it out if a value is always chosen. Its text shows in the empty field. With `required`, it is not offered. |
| `data-words` | Optional, on an `<option>`: other words that lead to it, separated by spaces. They are not shown. |
| `<optgroup label="…">` | Optional: a title above its options. |
| `disabled` or `hidden` on an option | It is not offered. |

The script creates the rest, including the class `suggest`: do not write it. The native select stays in the page, hidden. It is what the form sends, and it emits `input` and `change` each time the value changes.

Each word typed must start a word of the name or of `data-words`, whatever the accents and the capitals. The names that start with what is typed come first, and so does the title that holds them.

## Rules

| Rule | | Check |
|---|---|---|
| **SUG-01** | What the field shows at rest is what will be sent. A text that matches nothing gives way to the previous choice. | test |
| **SUG-02** | Leaving the field chooses the highlighted line, as in a native select. | test |
| **SUG-03** | Hovering does not change the highlighted line: leaving the field must not choose what the mouse crossed. | test |
| **SUG-04** | Two options never have the same text: "Saint-Denis (Réunion)", not "Saint-Denis" twice. | review |
| **SUG-05** | What people type and the name does not say goes in `data-words`. | review |
| **SUG-06** | Beyond a thousand options, the list weighs on each page load: have people choose a region, a team or an initial first. | review |

## Keyboard and screen readers

The focus stays in the field. The list opens as soon as one types, with <kbd>↓</kbd>, <kbd>↑</kbd> or a click, not when the focus merely arrives. The arrow keys go from one line to the next and around the list; the line is announced with its rank. <kbd>Enter</kbd> and <kbd>Tab</kbd> choose it, <kbd>Esc</kbd> closes and brings back the previous choice. In a [dialog](dialog.md), a first <kbd>Esc</kbd> closes the list alone.

On arrival in the field, its text is selected: typing replaces it. The sentence of `data-suggest` is announced.

## Without JavaScript, with htmx

Without a script, it is a native select, which sends the same thing.

A field inserted by htmx works at once. The `hx-…` attributes go on the select. An answer can replace a select already in place or its options, for example the cities of a country: target it by its `name`, since its `id` has moved to the field. The field also follows the attributes that the application changes on the select, such as `disabled`.
