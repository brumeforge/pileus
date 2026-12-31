# Code snippet

Show code and copy it at once, alone or under its result.

- **Use it** in documentation or a help page: an example and its code, a command to run, a file to copy.
- **Use something else** for a word or a value ([code in the text](text.md#code-and-keys)), in a [long text](prose.md) from Markdown (a plain `<pre>`), or for a key or a secret to keep or to type ([codes to keep](codes.md)).

## Example

The result is always visible. The code unfolds on demand, and can be copied while folded.

```html
<div class="snippets">
  <div class="snippets-result">
    <button class="btn btn-primary" type="button">Save profile</button>
  </div>
  <div class="snippet">
    <details>
      <summary><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg>HTML code</summary>
      <pre tabindex="0" id="save-code"><code>&lt;button class="btn btn-primary" type="button">Save profile&lt;/button></code></pre>
    </details>
    <button type="button" data-copy="save-code" data-copied="Copied"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"/></svg>Copy</button>
    <p class="visually-hidden" role="status"></p>
  </div>
</div>
```

## More examples

In other files. Open one only if you need what it shows:

- [Variants and states](snippet-variants.md#variants-and-states): Several files; Several files, without a result; A command; A file, with its name and colors

## Contract

| Element, class or attribute | Role |
|---|---|
| `snippet` | Required. One code and its button. On a `<figure>` if it has a visible title, otherwise on a `<div>`. |
| `snippets` | Brings together a result and one or more `snippet` in the same frame. From two on, the names share a bar: no class to add. |
| `snippets-result` | The result, first child of `snippets`. |
| `<details>` and `<summary>` | Fold the code. The label is "HTML code", or the name of the file in a `<code>`. `open` to show it unfolded. |
| `name` | Required on the `<details>` of several files: the same for all, unique in the page. Only one file is open at a time. |
| `<figcaption>` | The title of a code that is always visible, first. |
| `<pre tabindex="0" id="…"><code>` | Required. The `id` is unique in the page. The code starts right after `<code>`, without a line break, and its `<` and `&` are escaped. |
| `code-name`, `code-value`, `muted` | Optional, on `<span>`: a tag, a selector or a command; a value; punctuation and comments. The rest keeps the color of the text. |
| `<button type="button">` | Required, after the code, without a class: the `copy` icon, then "Copy". |
| `data-copy`, `data-copied` | The `id` of the `<pre>`, and the label shown for two seconds once the copy is made. |
| `aria-describedby` | On the button, as soon as the code has a name: the `id` of the `<summary>` or the `<figcaption>`. |
| `<p class="visually-hidden" role="status">` | Required, empty, right after the button. `brume.js` announces the copy there. |

## Rules

| Rule | | Check |
|---|---|---|
| **EXT-01** | Nothing is open under a result, even with several files. Without a result, the code is visible, or the first file open. | review |
| **EXT-02** | The code shown is the one that makes the result, and it is complete: copied as is, it works. | review |
| **EXT-03** | A command is written without a prompt (`$`), which would be copied with it. | `check.py`, review |
| **EXT-04** | With several files, each one has its name, extension included. | review |
| **EXT-05** | "Copied" only shows if the copy succeeded. | test |

## Keyboard and screen readers

Enter or Space unfolds the code. Tab then leads to the code, which the arrow keys scroll, then to the button. The copy is announced and the focus stays in place.

With several files, "Copy" only appears on the bar once the file is open.

On a phone, the button of a command without a title shrinks to its icon. A screen reader still reads "Copy".

## Without JavaScript, with htmx

Without a script, the code unfolds and can be selected; the button is not shown. Inserted later, the snippet works without setup.

Outside HTTPS, `brume.js` unfolds the code, selects it and copies it the old way. If that fails too, the code stays unfolded and selected.
