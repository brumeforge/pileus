# Long text

Lay out a text from Markdown or an editor, with a single class.

- **Use it** for an article, a help page, release notes, a comment.
- **Use something else** for the interface (the elements of [text](text.md)). A button, a data table or a message goes before or after the block, not inside.

## Example

The class goes on the block that holds the text.

```html
<article class="prose">
  <h2>Before you start</h2>
  <p>A restore replaces the current files with those of a past date. Settings do not change: only the <em>files</em> go back in time.</p>
  <ul>
    <li>Tell the people concerned.</li>
    <li>For a single deleted file, look in the trash first. It keeps it for:
      <ul>
        <li>30 days in Photos;</li>
        <li>90 days in Documents.</li>
      </ul>
    </li>
  </ul>
  <h2>From the command line</h2>
  <ol>
    <li>Copy the backup to <code>/srv/restore</code>. The options are in <a href="https://rsync.samba.org/">the rsync manual</a>.</li>
    <li>Check the list on the screen, then remove <code>--dry-run</code>:
      <pre tabindex="0"><code>rsync --archive --checksum --dry-run /srv/backups/2026-12-27/photos/ /srv/restore/photos/</code></pre>
    </li>
  </ol>
  <blockquote><p>What was created during the day is not in the backup yet.</p></blockquote>
</article>
```

## Comment

`prose-small` keeps the size of the interface, 14 px.

```html
<div class="prose prose-small">
  <p>Restore of <strong>Photos</strong> done tonight. Still to do:</p>
  <ul>
    <li><input type="checkbox" checked disabled aria-label="Done"> open the application again</li>
    <li><input type="checkbox" disabled aria-label="To do"> tell the Family group</li>
  </ul>
</div>
```

## Table, image, definitions

```html
<div class="prose">
  <table tabindex="0">
    <thead><tr><th>Backup</th><th>Kept for</th><th>Off-site copy</th><th align="right">Size</th></tr></thead>
    <tbody>
      <tr><td>Every night</td><td>7 days</td><td>No</td><td align="right">1.2 GB</td></tr>
      <tr><td>Every month</td><td>6 months</td><td>Yes, in another country</td><td align="right">91.8 GB</td></tr>
    </tbody>
  </table>
  <figure>
    <img src="/media/stratus.svg" width="96" height="96" alt="Three rows of white clouds, low and even, above hills">
    <figcaption>Stratus, a low and even cloud</figcaption>
  </figure>
  <dl>
    <dt><code>--checksum</code></dt>
    <dd>Compares the content of the files, not only their date.</dd>
    <dt><code>--dry-run</code></dt>
    <dd>Shows the list of copies without touching the disk.</dd>
  </dl>
</div>
```

## Subheadings, quote with its source, rule

From the fourth level down, headings are gray.

```html
<div class="prose">
  <h2>After the restore</h2>
  <h3>Check the files</h3>
  <p>Open a few of them, from different years.</p>
  <h4>Shared folders</h4>
  <p>Ask someone else to open them too.</p>
  <figure>
    <blockquote><p>Test a restore every three months, even when nothing is lost.</p></blockquote>
    <figcaption>Backup guide, Harbor Association</figcaption>
  </figure>
  <hr>
  <p>Updated on December 18, 2026.</p>
</div>
```

## Contract

| Class or attribute | Role |
|---|---|
| `prose` | Required, on the block that holds the text. 16 px, 640 px wide at most. |
| `prose-small` | Added to `prose`. 14 px, for a comment or a note in a screen. |
| `tabindex="0"` | On each `<pre>` and each `<table>`, to add when converting the text: too wide, they scroll, and the keyboard must reach them. |
| `align` | On `<th>` and `<td>`, the alignment that comes from Markdown. A strict security policy would refuse a `style` attribute. |
| `aria-label` | On the box of a task list, to add when converting the text. |

The elements have no class: headings, paragraphs, lists, quotes, code, tables, images, definitions and rules are all styled. The source of a quote goes in a `<figure>`, with `<figcaption>` after `<blockquote>`.

For an image that opens in large, use the [image](image.md) component, which has its place in this block.

A link already visited turns purple.

## Rules

| Rule | | Check |
|---|---|---|
| **PRO-01** | The server cleans the text that a person wrote before showing it: no script, no style, no class. | review |
| **PRO-02** | No component of the interface in the block: the margins of the text would apply to it. | `check.py`, review |
| **PRO-03** | The headings of the text start below the one of the page. If the page already has an `<h1>`, the converter moves them down one level. | review |
| **PRO-04** | An image has an `alt`, as well as `width` and `height` so that the text does not jump while it loads. | `check.py`, axe, review |

## Keyboard and screen readers

Tab reaches the links, then each block of code and each table, which the arrow keys scroll. The right edge fades as long as there is more to see. In a browser that does not know this effect, the block scrolls the same way.
