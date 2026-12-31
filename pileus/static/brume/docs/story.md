# Article

Read one story, from its title to the next one.

- **Use it** for a text that is read for itself, from start to end: a blog, a journal, an announcement.
- **Use something else** for a documentation ([reading page](reading.md)), or for a text written inside the application ([long text](prose.md)).

## Example

The title, the summary and the author, then the text, its note and the way to the next story.

```html
<body class="page-top">
  <a class="skip-link" href="#content">Skip to content</a>
  <header class="page-header">
    <a class="brand" href="#home"><img src="/static/logo.svg" width="26" height="26" alt="">Harbor</a>
  </header>
  <main id="content">
    <header class="story-head">
      <h1 class="headline">What the clouds say about tomorrow</h1>
      <p class="standfirst">A thin veil, high overhead, is often the first edge of the rain.</p>
      <p class="byline"><span class="avatar" aria-hidden="true">CR</span><span><strong>Camille Roussel</strong><small><time datetime="2026-12-22">December 22, 2026</time> · 4 min read</small></span></p>
    </header>
    <article>
      <div class="prose prose-reading">
        <p>On the morning of December 14, the sun over the harbor wore a ring. By teatime it was raining.</p>
        <h2>Why the ring comes first</h2>
        <p>The clouds reach you from the highest down: the veil, then the gray sheet, then the rain.<sup><a id="ref-1" href="#note-1" aria-label="Note 1">1</a></sup></p>
      </div>
      <section class="prose prose-small footnotes" aria-labelledby="notes">
        <h2 id="notes">Notes and sources</h2>
        <ol>
          <li id="note-1">Our own log, from January to December 2026. <a href="#ref-1" aria-label="Back to the text, note 1">Back</a></li>
        </ol>
      </section>
      <nav class="pager" aria-label="Other notes">
        <a href="#still-cloud" rel="prev"><span class="muted"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#arrow-left"/></svg>Previous · December 18</span>The cloud that stands still while the wind blows</a>
        <a href="#frost" rel="next"><span class="muted">Next · December 27<svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#arrow-right"/></svg></span>Frost on the pontoons</a>
      </nav>
    </article>
  </main>
</body>
```

A photograph goes between the head and the text, as an [image](image.md). For a long article, a [`split-follow`](split.md) keeps the list of its parts in sight.

## Contract

| Class or element | Role |
|---|---|
| `story-head` | Required: the title, the summary, the [`byline`](avatar.md) with the author, the date and the length. |
| `headline` | On the title: 40 px, 30 on a phone. Also on the first story of a [front page](front.md). |
| `standfirst` | The summary, in one or two sentences. |
| `prose-reading` | Added to [`prose`](prose.md): a larger text. |
| `<sup><a>` | The mark of a note, with an `aria-label` that says "Note". Its `id` lets the note lead back to it. |
| `footnotes` | Added to a `prose prose-small`, after the text: the notes, in a numbered list. |
| `pager` | A `<nav>` with a name. `rel="prev"` and `rel="next"` place its two links; one can be missing. |

## Rules

| Rule | | Check |
|---|---|---|
| **ART-01** | The author, the date and the length come before the text. | review |
| **ART-02** | A note adds a source or a detail. What must be known is in the text. | review |
| **ART-03** | A note leads back to its mark. | test |
| **ART-04** | "Previous" is the older story, "Next" the newer one. | review |
