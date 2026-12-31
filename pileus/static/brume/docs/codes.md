# Codes to keep

Show codes to store in a safe place, and copy them at once.

- **Use it** for recovery codes, an API key, a secret that is shown only once.
- **Use something else** for a value that can be read again at any time ([code in the text](text.md#code-and-keys)).

## Example

```html
<ul class="codes" id="spare-codes">
  <li><code>7KQF-4MRN</code></li>
  <li><code>X2PD-9HTW</code></li>
  <li><code>B6VC-3JLG</code></li>
  <li><code>N8RY-5SKE</code></li>
</ul>
<div class="actions">
  <button class="btn" type="button" data-copy="spare-codes" data-copied="Codes copied">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"/></svg>
    Copy the codes
  </button>
  <p class="visually-hidden" role="status"></p>
</div>
```

## Variants

**A single long code.** It takes the full width, and wraps when room is short.

```html
<ul class="codes" id="api-key">
  <li><code>hbr_4f9c1e7a2d8b6035c1fa97e04b3d82c6a5f01e9d7b48c236</code></li>
</ul>
<div class="actions">
  <button class="btn" type="button" data-copy="api-key" data-copied="Key copied">
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"/></svg>
    Copy the key
  </button>
  <p class="visually-hidden" role="status"></p>
</div>
```

## Contract

| Class or attribute | Role |
|---|---|
| `<ul class="codes">` | Required. One `<li>` per code, in two columns at most. A code that is too long wraps. |
| `<code>` | Required. Tells I, l and 1 apart. |
| `data-copy` | On the button: the `id` of what to copy. One code per line goes to the clipboard. |
| `data-copied` | Required with `data-copy`. The label of the button once the copy is done. |
| `<p class="visually-hidden" role="status">` | Required, empty, just after the button. `brume.js` writes the same label in it for screen readers. |

## Rules

| Rule | | Check |
|---|---|---|
| **COD-01** | Say what the codes are for and whether they will be shown again. | review |
| **COD-02** | Codes shown only once are in a [dialog](dialog.md) that only a button closes, or on a page that asks to confirm. | review |
| **COD-03** | The label changes only if the copy succeeded. | test |

## Keyboard and screen readers

Tab leads to the button. Once the copy is done, it is announced, and the focus stays in place.

## Without JavaScript, with htmx

Without a script, the button is not shown: the codes can be selected. Inserted later, it works with nothing to set.

Outside HTTPS, the browser closes its clipboard to pages: `brume.js` then uses the older method. If that one fails too, the codes stay selected and the label does not change.
