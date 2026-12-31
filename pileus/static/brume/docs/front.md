# Front page

Show what is new in a publication, and lead to the rest.

- **Use it** for the first page of a blog, a journal or a news section.
- **Use something else** for a list of items to manage ([table](table.md), [row list](rows.md)), or for the page of a product ([site page](site.md)).

## Example

One story in front with its photograph, then the latest ones, the subjects and who writes.

```html
<body class="page-top">
  <a class="skip-link" href="#content">Skip to content</a>
  <header class="page-header">
    <a class="brand" href="#home"><img src="/static/logo.svg" width="26" height="26" alt="">Harbor</a>
  </header>
  <main id="content">
    <div class="front">
      <div class="masthead">
        <h1>Notes from the harbor</h1>
        <p class="muted">Four neighbors, one weather station, and a log kept since 2019.</p>
      </div>
      <article class="lead">
        <div>
          <p class="muted">Weather · <time datetime="2026-12-22">December 22, 2026</time></p>
          <h2 class="headline"><a class="title-link" href="#clouds">What the clouds say about tomorrow</a></h2>
          <p class="standfirst">A thin veil, high overhead, is often the first edge of the rain.</p>
          <p class="byline"><span class="avatar" aria-hidden="true">CR</span><span><strong>Camille Roussel</strong><small>4 min read</small></span></p>
        </div>
        <img src="/media/halo-colorado.webp" width="1600" height="900" alt="A raised fingertip hides the sun, which is circled by a wide pale ring in a deep blue sky">
      </article>
      <section aria-labelledby="latest">
        <h2 class="section-head" id="latest">Latest notes</h2>
        <ul class="stories">
          <li>
            <p class="muted"><time datetime="2026-12-18">Dec 18</time><span>Clouds</span></p>
            <div>
              <h3><a class="title-link" href="#still-cloud">The cloud that stands still while the wind blows</a></h3>
              <p>It forms at the crest of a wave in the air, downwind of the hills.</p>
              <p class="muted">Théo Kouassi · 3 min read</p>
            </div>
            <img src="/media/lenticular-vrana.webp" width="1600" height="823" alt="A long, smooth cloud lit orange above a lake and dark mountains, mirrored in the water" loading="lazy">
          </li>
          <li>
            <p class="muted"><time datetime="2026-12-09">Dec 9</time><span>Tides</span></p>
            <div>
              <h3><a class="title-link" href="#tides">Three winters of tides</a></h3>
              <p>What the marks on the quay say, and what they hide.</p>
              <p class="muted">Camille Roussel · 8 min read</p>
            </div>
          </li>
        </ul>
        <p><a class="link" href="#older">Older notes<svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#arrow-right"/></svg></a></p>
      </section>
      <section aria-labelledby="subjects">
        <h2 class="section-head" id="subjects">Subjects</h2>
        <ul class="index-list" aria-label="Subjects">
          <li><a href="#weather">Weather</a><span class="muted">41<span class="visually-hidden"> notes</span></span></li>
          <li><a href="#boats">Boats</a><span class="muted">22<span class="visually-hidden"> notes</span></span></li>
          <li><span class="muted">Birds</span><span class="muted">0<span class="visually-hidden"> notes</span></span></li>
        </ul>
      </section>
      <section aria-labelledby="people">
        <h2 class="section-head" id="people">Who writes</h2>
        <ul class="bylines">
          <li class="byline"><span class="avatar" aria-hidden="true">CR</span><span><strong>Camille Roussel</strong><small>Weather, tides</small></span></li>
          <li class="byline"><span class="avatar" aria-hidden="true">TK</span><span><strong>Théo Kouassi</strong><small>Boats</small></span></li>
        </ul>
      </section>
    </div>
  </main>
</body>
```

The photographs are by NathanScientific and otrow_photography (CC0), from Wikimedia Commons.

## Contract

| Class or element | Role |
|---|---|
| `front` | Required, in `<main>`. Spaces the parts: put no margin between them. |
| `masthead` | Optional, first: the `<h1>` and what the publication is about. |
| `lead` | Optional, an `<article>`: a `<div>` with the text, then the `<img>`. On a phone, the image goes first. |
| `headline`, `standfirst` | The large title and the summary, as in an [article](story.md). |
| `title-link` | On a link that is a title: it stays in ink, and is underlined on hover. |
| `section-head` | On the title of a part: a rule in ink holds it. |
| `stories` | The list. In each `<li>`: a `<p>` with the date and the subject, a `<div>` with the title, the summary and the author, then the image. Without an image, the text takes its room. |
| `index-list` | Names and their counts. A name without anything to read is not a link. |
| `bylines` | A list of [`byline`](avatar.md). |

## Rules

| Rule | | Check |
|---|---|---|
| **UNE-01** | One story in front, chosen by a person. The others go from the most recent to the oldest. | review |
| **UNE-02** | The title is the link, not the whole block: the text can be selected. | review |
| **UNE-03** | The alternative text says what the photograph shows, not the title again. | review |
| **UNE-04** | Each image has its `width` and `height`: the page does not move when it arrives. | `check.py`, review |
