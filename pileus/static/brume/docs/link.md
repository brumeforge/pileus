# Link

Lead to a page, a file or another site.

- **Use it** to go somewhere.
- **Use something else** to act: save, delete, resend a code. That is a [button](btn.md), and `btn-link` makes it look like a link.

## In a sentence

No class. The link is underlined, because color alone does not set it apart from the text well enough.

```html
<p>Three files were not copied. They will be <a href="#in-a-sentence">tomorrow night</a>.</p>
```

## Alone

On its own line, under a block or in a list of links. It is slightly bolder, and underlined on hover only.

```html
<a class="link" href="#in-a-sentence">See the 214 changed files</a>
```

## File to download

The text gives the format and the size.

```html
<a class="link" href="/media/stratus.svg" download><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#download"/></svg>Download the logo (SVG, 4 KB)</a>
```

## Another site

The link opens in the same tab, without an icon: its text says where it leads.

```html
<p>The options are in <a href="https://rsync.samba.org/">the rsync manual</a>.</p>
```

It opens in a new tab only if the person would lose what they typed by leaving the page. The icon and a hidden text then say so.

```html
<p>The options are in <a href="https://rsync.samba.org/" target="_blank" rel="noopener">the rsync manual<svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#external-link"/></svg><span class="visually-hidden"> (new tab)</span></a>.</p>
<a class="link" href="https://rsync.samba.org/" target="_blank" rel="noopener">Rsync manual<svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#external-link"/></svg><span class="visually-hidden"> (new tab)</span></a>
```

## Contract

| Class or attribute | Role |
|---|---|
| `<a href>` | Required. In a sentence, it has no class. |
| `link` | For a link that stands alone. Never in a sentence. |
| `icon` | Optional. `download` before the text, `external-link` after it. In a sentence (a `<p>` or a long text), the icon always comes last: it takes the size of the text and stays with the last word. |
| `target="_blank"` | Only with `rel="noopener"`, the icon and the hidden text "(new tab)". |
| `download` | The browser saves the file instead of opening it. |

A visited link changes color only in a [long text](prose.md), where it helps to know what has been read.

## Rules

| Rule | | Check |
|---|---|---|
| **LIE-01** | The text says where the link leads, even read outside its sentence. Never "click here" or "learn more". | `check.py`, review |
| **LIE-02** | In a sentence, a link is always underlined. | axe |
| **LIE-03** | A link to another site names it. | review |
| **LIE-04** | A file to download gives its format and its size. | review |
| **LIE-05** | A link leads somewhere. An `<a>` without `href`, or to `#`, is a button written wrong. | `check.py` |
