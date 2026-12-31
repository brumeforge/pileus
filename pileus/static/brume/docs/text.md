# Text

Titles, body text, codes and keys, all from plain HTML elements.

Only the secondary text needs a class, `muted`.

- **Use it** everywhere in the interface.
- **Use something else** for an article, a comment or any content that comes from Markdown ([long text](prose.md)), for names and their values ([fact list](facts.md)), or for what has just happened ([message](message.md)).

## Titles

```html
<h2>Section title</h2>
<h3>Block title</h3>
<h4>Title inside a block</h4>
```

The title of the page is an `<h1>` of 24 px. A section has an `<h2>` of 18 px. The next levels have the size of the text, 14 px, in bold.

## Body text

```html
<p>The restore is <strong>permanent</strong>: only the <em>files</em> go back in time.</p>
<p class="muted">Finished at 3:14 AM, in 14 minutes</p>
<p><small class="muted">At least twelve characters.</small></p>
```

## Code and keys

```html
<p>The address <code>203.0.113.77</code> is blocked.</p>
<p>Search: <kbd>Ctrl</kbd> <kbd>K</kbd></p>
```

A block of code keeps its lines. When they are too long, they scroll, and the right edge fades as long as something is left to see.

```html
<pre tabindex="0"><code>rsync --archive --checksum --dry-run /srv/backups/2026-12-27/photos/ /srv/restore/photos/</code></pre>
```

## Separation

A line separates two subjects without a title. Between two ways to do the same thing, use the ["or" separator](separator.md).

```html
<p>Last backup finished last night.</p>
<hr>
<p>Next backup tomorrow at 3:00 AM.</p>
```

## Contract

| Class or attribute | Role |
|---|---|
| `<h1>` to `<h6>` | The level follows the outline of the page, never the size one wants. |
| `<strong>` | An important word, in weight 600. |
| `<em>` | An emphasis, in italics. |
| `<small>` | Small text, 13 px: the hint of a field, a caption. |
| `muted` | Secondary text, in gray. Added to any text element. |
| `<code>` | Code, identifier, IP address. |
| `<kbd>` | A key. One element per key, separated by a space. |
| `<pre tabindex="0"><code>` | Block of code. `tabindex` lets the keyboard scroll it. |
| `<hr>` | Line, with 16 px on each side. |

The other elements have no margin: the space between them comes from the layout.

## Rules

| Rule | | Check |
|---|---|---|
| **TYP-01** | Codes, identifiers and IP addresses are in a fixed-width font, so that I, l and 1, or O and 0, are not confused. | review |
| **TYP-02** | Weight 400 to read, 500 to spot (name, button, current menu entry), 600 for titles. No 700. | review |
| **TYP-03** | Nothing under 13 px. | test |
| **TYP-04** | A single `<h1>` per page, and no level skipped. | `check.py`, review |
| **TYP-05** | Gray text stays useful but secondary: an instruction or an error is never in gray. | review |
| **TYP-06** | Words are written in lowercase, with their accents, never all in capitals. | review |
