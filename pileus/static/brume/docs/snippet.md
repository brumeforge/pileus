# Code snippet

Show code and copy it at once, alone or under its result.

- **Use it** in documentation or a help page: an example and its code, a command to run, a file to copy.
- **Use something else** for a word or a value ([code in the text](text.md#code-and-keys)), in a [long text](prose.md) from Markdown (a plain `<pre>`), or for a secret shown only once ([codes to keep](codes.md)).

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

## Variants and states

**Several files.** One `snippet` per file, in the order they are written. Their names line up on a single bar: a click opens a file and closes the one before, a second click closes it. On a phone, each file has its own row.

```html
<div class="snippets">
  <div class="snippets-result">
    <div class="field">
      <label for="display-name">Display name</label>
      <input class="input" id="display-name" name="display-name" value="Camille Renaud">
    </div>
  </div>
  <div class="snippet">
    <details name="profile-files">
      <summary id="template-name"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg><code>profile.html</code></summary>
      <pre tabindex="0" id="template-code"><code>&lt;div class="field">
  &lt;label for="display-name">Display name&lt;/label>
  &lt;input class="input" id="display-name" name="display-name" value="{{ user.name }}">
&lt;/div></code></pre>
    </details>
    <button type="button" aria-describedby="template-name" data-copy="template-code" data-copied="Copied"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"/></svg>Copy</button>
    <p class="visually-hidden" role="status"></p>
  </div>
  <div class="snippet">
    <details name="profile-files">
      <summary id="view-name"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg><code>views.py</code></summary>
      <pre tabindex="0" id="view-code"><code>def profile(request):
    return render(request, "profile.html")</code></pre>
    </details>
    <button type="button" aria-describedby="view-name" data-copy="view-code" data-copied="Copied"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"/></svg>Copy</button>
    <p class="visually-hidden" role="status"></p>
  </div>
</div>
```

**Several files, without a result.** The first one is open: a bar of names alone would show nothing.

```html
<div class="snippets">
  <div class="snippet">
    <details name="backup-files" open>
      <summary id="config-name"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg><code>backup.toml</code></summary>
      <pre tabindex="0" id="config-code"><code>[backup]
time = "03:00"
folders = ["/srv/photos", "/srv/documents"]</code></pre>
    </details>
    <button type="button" aria-describedby="config-name" data-copy="config-code" data-copied="Copied"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"/></svg>Copy</button>
    <p class="visually-hidden" role="status"></p>
  </div>
  <div class="snippet">
    <details name="backup-files">
      <summary id="install-name"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg><code>install.sh</code></summary>
      <pre tabindex="0" id="install-code"><code>backup check
backup apply --now</code></pre>
    </details>
    <button type="button" aria-describedby="install-name" data-copy="install-code" data-copied="Copied"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"/></svg>Copy</button>
    <p class="visually-hidden" role="status"></p>
  </div>
</div>
```

**A command.** The code is the content: it stays visible.

```html
<div class="snippet">
  <pre tabindex="0" id="check-code"><code>rsync --archive --checksum --dry-run /srv/backups/2026-12-27/photos/ /srv/restore/photos/</code></pre>
  <button type="button" data-copy="check-code" data-copied="Copied"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"/></svg>Copy</button>
  <p class="visually-hidden" role="status"></p>
</div>
```

**A file, with its name and colors.** Colors are optional: the server or the build tool sets them.

```html
<figure class="snippet">
  <figcaption id="app-name"><code>static/app.css</code></figcaption>
  <pre tabindex="0" id="app-code"><code><span class="muted">/* What the application adds to Brume. */</span>
<span class="code-name">.invoice-total</span> {
  font-weight<span class="muted">:</span> <span class="code-value">600</span><span class="muted">;</span>
}</code></pre>
  <button type="button" aria-describedby="app-name" data-copy="app-code" data-copied="Copied"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"/></svg>Copy</button>
  <p class="visually-hidden" role="status"></p>
</figure>
```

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
