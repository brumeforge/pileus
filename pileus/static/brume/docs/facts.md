# Fact list

Show what is known about one thing: names and their values.

- **Use it** on the page of an item or in a summary, to read.
- **Use something else** to compare several things ([table](table.md)), or to edit (fields).

## Example

```html
<dl class="facts">
  <div><dt>Application</dt><dd>Photos</dd></div>
  <div><dt>Content</dt><dd>18,204 files, 96.4 GB</dd></div>
  <div><dt>Checksum</dt><dd><code>9f2c41d07be85a3361c0e4d2f7a98b15c6e03d7f24ab9180</code></dd></div>
  <div><dt>Restored by</dt><dd class="muted">Nobody</dd></div>
</dl>
```

## Variants

**With a link or a badge.** The value leads to another page, or gives a state.

```html
<dl class="facts">
  <div><dt>Started by</dt><dd><a href="#example">Camille Roussel</a></dd></div>
  <div><dt>State</dt><dd><span class="badge badge-danger">Failed</span></dd></div>
</dl>
```

## Where to put it

| On the page of one thing, the facts are | Place |
|---|---|
| What one comes for: they tell the thing apart, or say where it stands | Under the title, before the related lists |
| Looked up now and then, beside the work: the lines of an order, a text | In the [side column](split.md). On a phone they come after the main part, however long it is |

If they must be read first on a phone too, they go under the title.

## Contract

| Class or attribute | Role |
|---|---|
| `<dl class="facts">` | Required. |
| `<div>` | Required, one per fact. It holds a `<dt>`, then a `<dd>`. |
| `<dt>` | The name, in gray. Two or three words. |
| `<dd>` | The value. It can hold a [link](link.md), a [code](text.md#code-and-keys) or a [badge](badge.md). |
| `muted` | On the `<dd>` of a missing value. |

When room is short, the value goes under the name. A value that is too long wraps, without being cut.

## Rules

| Rule | | Check |
|---|---|---|
| **FAI-01** | A missing value is written: "Nobody", "Never", "Not provided". No empty cell, no dash. | `check.py`, review |
| **FAI-02** | The order is the same on all the pages of the same kind, the most consulted fact first. | review |
| **FAI-03** | The name does not repeat the title of the page: "Content", not "Content of the backup". | review |
