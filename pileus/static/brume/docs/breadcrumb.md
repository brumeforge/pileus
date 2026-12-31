# Breadcrumb

Place a page from the third level down, and go up to each one above it.

- **Use it** as the first line of the content, above the title, from two levels below an entry of the [menu](nav.md): the backup of a folder, itself in the list of folders.
- **Use something else** a single level below the menu ([back link](back.md)), or for a task over several screens ([steps](steps.md)). On a page of the menu, put nothing.

## Example

The title of the page is "Backup of December 28, 2026". The breadcrumb stops at its parent, and the title, right below, ends the path.

```html
<nav class="breadcrumb" aria-label="Breadcrumb">
  <ol>
    <li><a href="#example">Backups</a></li>
    <li><a href="#example">Family photos</a></li>
  </ol>
</nav>
```

On a phone, only the parent stays, with the arrow of the back link. The first level is in the menu, and the others are climbed one by one.

## Very long names

A name wraps in full, without "…". The chevron then starts the line.

```html
<nav class="breadcrumb" aria-label="Breadcrumb, long names">
  <ol>
    <li><a href="#very-long-names">Backups</a></li>
    <li><a href="#very-long-names">Digitization of the slides and films of Marie-Thérèse and Jean-Baptiste Vasseur-Delacroix</a></li>
    <li><a href="#very-long-names">House documents</a></li>
    <li><a href="#very-long-names">December 28, 2026</a></li>
  </ol>
</nav>
```

## Contract

| Class or attribute | Role |
|---|---|
| `<nav class="breadcrumb" aria-label="Breadcrumb">` | Required, right before the `<h1>`. The name sets it apart from the menu. |
| `<ol>`, `<li>` | Required. One level per `<li>`, from the most general to the parent. |
| `<a href>` | Required, the only child of the `<li>`. The address of a list keeps its filters and its page if the application knows them. |

The chevrons and the arrow of the phone come from the CSS: no icon and no separator to write.

## Rules

| Rule | | Check |
|---|---|---|
| **ARI-01** | At least two links. With only one, use a back link. | `check.py`, review |
| **ARI-02** | The first link is the entry of the menu, which stays marked. No "Home": the brand already leads there. | review |
| **ARI-03** | The last link is the parent. The current page is not in it: its title is right below. | `check.py`, review |
| **ARI-04** | The breadcrumb follows the way the pages are arranged, never the way the person came. A page always has the same one. | review |
| **ARI-05** | Each name is the title of the page it leads to, without being shortened. | review |
| **ARI-06** | A breadcrumb or a back link, never both. The breadcrumb does not replace the menu. | `check.py`, review |

## Keyboard and screen readers

Tab goes from one level to the next, from the most general to the parent. A screen reader announces the name of the breadcrumb and the number of levels, not the chevrons. On a phone, the hidden levels are neither read nor reached: it announces the parent alone.

## Without JavaScript, with htmx

Everything works without a script. Each link loads a real page, like those of the menu.
