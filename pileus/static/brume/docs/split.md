# Side column

Keep what goes with a screen beside it, without a page of its own.

- **Use it** on the page of one thing, or on a home page: the main part on the left, the facts, the next steps or the related items on the right.
- **Use something else** for the menu of a section ([page layout](page.md)), or for the parts of a dashboard, which weigh the same ([dashboard](board.md)).

## Example

```html
<div class="split">
  <section aria-labelledby="now">
    <h2 id="now">On loan now</h2>
    <div class="empty">
      <h3>Nothing is out on loan</h3>
      <p>What you lend shows here, with who has it and when it is due back.</p>
      <a class="btn btn-primary" href="#example">Lend an item</a>
    </div>
  </section>
  <section aria-labelledby="left">
    <h2 id="left">Left to set up</h2>
    <ul class="rows">
      <li><div><strong>2 invitations are waiting</strong><p>Sent today</p></div><a class="link" href="#example">View<span class="visually-hidden"> the invitations</span></a></li>
      <li><div><strong>Loans last 2 weeks</strong><p>For every item</p></div><a class="link" href="#example">Change<span class="visually-hidden"> the length of a loan</span></a></li>
    </ul>
  </section>
</div>
```

## Variants

**Narrow.** `split-rail` gives the side 264 px, and the rest to the main column: a table, a long text. Each column can hold several sections.

```html
<div class="split split-rail">
  <div>
    <section aria-labelledby="work">
      <h2 id="work">Work to do</h2>
      <p>Plane the boards, cut the housings, then oil them twice. The wood arrives on Monday, which leaves four days.</p>
    </section>
    <section aria-labelledby="note">
      <h2 id="note">Notes</h2>
      <p class="muted">No notes yet.</p>
    </section>
  </div>
  <div>
    <section aria-labelledby="details">
      <h2 id="details">Details</h2>
      <dl class="facts">
        <div><dt>Customer</dt><dd>Théo Kouassi</dd></div>
        <div><dt>Due</dt><dd><time datetime="2027-01-05">Tue, Jan 5</time></dd></div>
      </dl>
    </section>
  </div>
</div>
```

**That follows the reading.** `split-follow` keeps the side in sight while the main column scrolls. The rule in ink comes from the [front page](front.md).

```html
<div class="split split-rail split-follow">
  <div>
    <p>A tool can be kept for fourteen days. Book it online, then pick it up at the workshop.</p>
    <p>If nobody is waiting for it, you can keep it for a week more.</p>
  </div>
  <aside aria-label="About this text">
    <nav aria-labelledby="parts">
      <h2 class="section-head" id="parts">On this page</h2>
      <ul class="index-list">
        <li><a href="#example">Book</a></li>
        <li><a href="#variants">Keep it longer</a></li>
      </ul>
    </nav>
    <section aria-labelledby="short">
      <h2 class="section-head" id="short">In short</h2>
      <dl class="facts"><div><dt>Length of a loan</dt><dd>14 days</dd></div></dl>
    </section>
  </aside>
</div>
```

**A title beside what it opens.** `split-aside` gives more room to the second part.

```html
<div class="split split-aside">
  <div>
    <h2>Questions</h2>
    <p class="muted">Another one? Write to us.</p>
  </div>
  <div>
    <details class="disclosure">
      <summary><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg>Can I keep a tool for longer?</summary>
      <p>Yes, if nobody is waiting for it. Ask from your loans.</p>
    </details>
  </div>
</div>
```

**A sentence and its action.** `split-end` leaves the button at the end of the line.

```html
<div class="split split-end">
  <div>
    <h2>The workshop opens on Saturday</h2>
    <p>Book a bench before Friday evening.</p>
  </div>
  <div class="actions"><a class="btn btn-primary" href="#example">Book a bench</a></div>
</div>
```

**In three parts.** The side stays beside both parts of the main column. On a narrow screen it comes between them: put first what must be read first.

```html
<div class="split">
  <section aria-labelledby="first">
    <h2 id="first">Today</h2>
    <p>Three items come back today.</p>
  </section>
  <section aria-labelledby="second">
    <h2 id="second">To review</h2>
    <p>Two people asked for more time.</p>
  </section>
  <section aria-labelledby="third">
    <h2 id="third">How a loan goes</h2>
    <p class="muted">Lend it, then take it back within two weeks.</p>
  </section>
</div>
```

## Contract

| Class or element | Role |
|---|---|
| `split` | Required. Holds two or three parts, the side second. Under 900 px, they follow each other in this order. |
| `split-rail` | Added for a narrow side of 264 px. Two parts only. |
| `split-follow` | Added when the side must stay in sight beside a long text, as in an [article](story.md). It must be shorter than the screen. A `<nav>` in it, the list of the parts, goes away once the side is under the text. |
| `split-aside` | Added when the second part needs more room. |
| `split-end` | Added for a sentence, then its [`actions`](actions.md). |
| `<section aria-labelledby="…">` | A part, or a section of a `<div>` that holds several. It starts with an `<h2>` that names it. |

## Rules

| Rule | | Check |
|---|---|---|
| **COL-01** | What must be read or done is in the main column: on a phone, the side comes after it. [Facts](facts.md#where-to-put-it) that must be read first go under the title. | review |
| **COL-02** | The order in the HTML is the order of the keyboard and of a phone. | test |
| **COL-03** | One side column per screen, never a column in a column. | `check.py`, review |

## Common mistakes

- A side column with two lines in it: put them under the title, in the [`page-head`](page.md#title-of-a-screen).
- The main button of the screen in the side column: on a phone, it is at the bottom of the page.
