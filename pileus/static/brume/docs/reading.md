# Reading page

Read a long page, see what it holds and go on to the next one.

- **Use it** for a documentation, a help page, a long article.
- **Use something else** for a few paragraphs in a screen of the application: the [long text](prose.md) alone.

## Example

The text keeps a width that reads well. From 1,280 px up, the list of the titles stays on the right. Below that, it goes away: the text comes first.

```html
<body class="page-top">
  <a class="skip-link" href="#content">Skip to content</a>
  <header class="page-header">
    <a class="brand" href="#home"><img src="/static/logo.svg" width="26" height="26" alt="">Harbor</a>
  </header>
  <main id="content">
    <div class="reading">
      <article>
        <div class="prose">
          <h1>First loan</h1>
          <p>A tool can be kept for fourteen days. Book it online and pick it up at the workshop.</p>
          <h2 id="book">Book</h2>
          <p>Choose the tool, then the day you pick it up. The booking is held for two days.</p>
        </div>
        <div class="message message-info">
          <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#info-circle"/></svg>
          <div>
            <p><strong>The workshop is closed on Mondays</strong></p>
            <p>A pickup planned that day moves to Tuesday.</p>
          </div>
        </div>
        <div class="prose">
          <h2 id="return">Return</h2>
          <p>Bring the tool back clean, with its accessories. A late return blocks the next booking.</p>
        </div>
        <nav class="reading-next" aria-label="Next pages">
          <a class="link" href="#account"><small>Previous</small>Open an account</a>
          <a class="link" href="#group"><small>Next</small>Share a loan</a>
        </nav>
      </article>
      <nav class="contents" aria-labelledby="contents">
        <p id="contents">On this page</p>
        <ul>
          <li><a href="#book">Book</a></li>
          <li><a href="#return">Return</a></li>
        </ul>
      </nav>
    </div>
  </main>
</body>
```

## Variants

**First page, or a short one.** With fewer than two titles, there is no list. The link to the next page stays on the right, even alone.

```html
<div class="reading">
  <article>
    <div class="prose">
      <p>Anyone who lives in the area can borrow a tool. An account is enough.</p>
    </div>
    <nav class="reading-next" aria-label="Next page">
      <a class="link" href="#variants"><small>Next</small>Open an account</a>
    </nav>
  </article>
</div>
```

## Contract

| Class or element | Role |
|---|---|
| `reading` | Required, in `<main>`. Holds the article, then the list of the titles. |
| `<article>` | Required. Its blocks follow each other 16 px apart. The text goes in `prose` blocks, the other components between them. |
| `reading-next` | Optional, at the end of the article. One or two [links](link.md) standing alone, with their direction in a `<small>`. The next page is always on the right. |
| `contents` | Optional, on a `<nav>`, from two titles up. One link for each `<h2>`, in the order of the page. |

## Rules

| Rule | | Check |
|---|---|---|
| **LIR-01** | The list repeats the titles word for word. | review |
| **LIR-02** | Nothing is only in the list: it does not show on a narrow screen. | review |
| **LIR-03** | A line of text is never wider than 720 px. | test |

## Without JavaScript, with htmx

Everything works without a script. The list is written in the HTML, it is not built in the page.
