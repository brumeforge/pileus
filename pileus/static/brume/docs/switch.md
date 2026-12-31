# Switch

Turn a setting on or off, with an immediate effect.

- **Use it** for an independent setting, applied and saved as soon as it is switched.
- **Use something else** as soon as there is a save button ([checkbox](check.md)), or to choose between two options that each have a name ([segmented control](segmented.md)).

## Example

```html
<label class="switch"><input type="checkbox" role="switch" name="new-device" checked><span>Sign-in from a new device<span class="hint">By email, to camille@example.org</span></span></label>
<label class="switch"><input type="checkbox" role="switch" name="summary"><span>Weekly summary<span class="hint">On Monday morning</span></span></label>
```

## Disabled

The explanation says why, whether the setting is on or off.

```html
<label class="switch"><input type="checkbox" role="switch" checked disabled><span>Password change<span class="hint">Always sent, for your security</span></span></label>
<label class="switch"><input type="checkbox" role="switch" disabled><span>Text messages<span class="hint">Add a phone number first</span></span></label>
```

## Contract

| Class or attribute | Role |
|---|---|
| `<label class="switch">` | Required. Holds the control, then the label. |
| `role="switch"` | Required. Draws the switch, announced as "on" or "off". |
| `checked` | The setting is on: no class to add. |
| `<span>` | Required around the label as soon as it holds more than text. |
| `hint` | The explanation, in this `<span>`. |

## Rules

| Rule | | Check |
|---|---|---|
| **CHP-06** | The switch acts at once. With a save button, use a checkbox. | review |
| **CHP-19** | The label names the setting and does not change with the state. No "On" or "Off" next to it. | review |
| **CHP-20** | If the save fails, the switch goes back to its position and a message says why. | review |

## Keyboard and screen readers

Space switches. The result is announced in a `role="status"` area already in the page: "Setting saved."

## Without JavaScript, with htmx

Without a script, nothing is sent on a change. Put the switch in a `<form>` with a submit button in a `<noscript>`.

With htmx, the request is sent on the change (`hx-trigger="change"`). If the answer replaces the switch, give it a stable `id`, otherwise the focus is lost.
