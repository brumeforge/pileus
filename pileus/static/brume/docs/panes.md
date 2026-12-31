# Two panes

Go through a list and read what is open, without losing one's place.

- **Use it** for a mailbox, a chat, a queue of requests: many items opened one after the other.
- **Use something else** when an item is compared or edited at length: a [table](table.md) that leads to a page.

The list and what is open scroll each on its own, and take the whole window. Under 700 px, one shows at a time: the page of the list shows the list, the page of a message shows the message.

## Examples

**A mailbox**, with a long title and what one can do at the end.

```html
<body class="page-side">
  <a class="skip-link" href="#content">Skip to content</a>
  <header class="page-header">
    <a class="brand" href="#home"><img src="/static/logo.svg" width="26" height="26" alt="">Harbor</a>
    <button class="btn" type="button" popovertarget="menu"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#menu-2"/></svg>Menu</button>
    <div class="page-menu" id="menu" popover>
      <nav class="nav" aria-label="Main">
        <ul>
          <li><a href="/messages" aria-current="page"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#inbox"/></svg>Inbox <span class="nav-count">1</span></a></li>
          <li><a href="/archive"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#archive"/></svg>Archive</a></li>
        </ul>
      </nav>
      <a class="account" href="#account"><span class="avatar" aria-hidden="true">AM</span>Alex Morgan</a>
    </div>
  </header>
  <main class="panes" id="content" data-reading>
    <h1 class="visually-hidden">Mail</h1>
    <section class="pane pane-list" aria-labelledby="list-title">
      <header class="pane-head">
        <h2 id="list-title">Inbox</h2>
        <p class="muted">1 unread</p>
      </header>
      <div class="pane-body convos">
        <ul aria-labelledby="list-title">
          <li data-unread><a href="/messages/42">
            <span class="convo-who"><span class="visually-hidden">Unread. </span><span>Priya Raman</span></span>
            <time datetime="2026-12-29T10:42">10:42 AM</time>
            <span class="convo-subject"><span>Crane moved to Thursday, 7:30 AM</span></span>
            <span class="convo-extract">The operator cannot do Wednesday after all.</span>
          </a></li>
          <li><a href="/messages/42" aria-current="true">
            <span class="convo-who"><span>Oluwaseun Adebayo-Fitzgerald</span><span class="convo-count">2<span class="visually-hidden"> messages</span></span></span>
            <time datetime="2026-12-29T09:15">9:15 AM</time>
            <span class="convo-subject"><span>Revised berth plan for the winter</span><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#paperclip"/></svg><span class="visually-hidden">, has attachments</span></span>
            <span class="convo-extract">I have moved Marigold to bay 6, so the surveyor can walk all around.</span>
          </a></li>
          <li><a href="/messages/42">
            <span class="convo-who"><span>Noor Haddad</span></span>
            <time datetime="2026-12-28T12:05">12:05 PM</time>
            <span class="convo-subject"><span>Lunch on Friday?</span></span>
            <span class="convo-extract">The café by the lock is open again.</span>
          </a></li>
        </ul>
      </div>
    </section>
    <section class="pane pane-read" aria-labelledby="subject">
      <header class="pane-head">
        <a class="back pane-back" href="/messages"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#arrow-left"/></svg>Back to Inbox</a>
        <form class="actions" method="post">
          <button class="btn btn-quiet btn-icon" type="submit" name="do" value="archive" aria-label="Archive"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#archive"/></svg></button>
        </form>
      </header>
      <div class="pane-body" tabindex="0" role="group" aria-label="Messages in this conversation">
        <div class="pane-title">
          <h2 id="subject">Revised berth plan for the winter</h2>
          <p class="muted">2 messages</p>
        </div>
        <ol class="thread thread-ruled">
          <li>
            <span class="avatar" aria-hidden="true">AM</span>
            <header><h3>Alex Morgan</h3><time datetime="2026-12-22T17:40">Dec 22, 5:40 PM</time></header>
            <div class="prose prose-small"><p>Looks right to me, apart from Marigold.</p></div>
          </li>
          <li>
            <span class="avatar" aria-hidden="true">OA</span>
            <header><h3>Oluwaseun Adebayo-Fitzgerald</h3><time datetime="2026-12-29T09:15">Today, 9:15 AM</time></header>
            <div class="prose prose-small"><p>Marigold goes to bay 6, so the surveyor can walk all around.</p></div>
          </li>
        </ol>
        <form class="actions pane-end" method="get">
          <button class="btn" type="submit" name="answer" value="sender"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#arrow-back-up"/></svg>Reply</button>
          <button class="btn" type="submit" name="answer" value="forward"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#arrow-forward-up"/></svg>Forward</button>
        </form>
      </div>
    </section>
  </main>
</body>
```

**A chat** opens at its end, and the message is written under it.

```html
<body class="page-side">
  <a class="skip-link" href="#content">Skip to content</a>
  <header class="page-header">
    <a class="brand" href="#home"><img src="/static/logo.svg" width="26" height="26" alt="">Harbor</a>
    <button class="btn" type="button" popovertarget="menu"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#menu-2"/></svg>Menu</button>
    <div class="page-menu" id="menu" popover>
      <nav class="nav" aria-label="Main">
        <ul>
          <li><a href="/messages" aria-current="page"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#messages"/></svg>Conversations</a></li>
          <li><a href="/archive"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#bookmark"/></svg>Saved</a></li>
        </ul>
      </nav>
      <a class="account" href="#account"><span class="avatar" aria-hidden="true">AM</span>Alex Morgan</a>
    </div>
  </header>
  <main class="panes" id="content" data-reading>
    <h1 class="visually-hidden">Chat</h1>
    <section class="pane pane-list" aria-labelledby="list-title">
      <header class="pane-head">
        <h2 id="list-title">Conversations</h2>
      </header>
      <div class="pane-body convos">
        <ul aria-labelledby="list-title">
          <li><a href="/messages/42" aria-current="true">
            <span class="avatar avatar-group" aria-hidden="true">H</span>
            <span class="convo-who"><span>haul-out</span></span>
            <time datetime="2026-12-29T10:44">10:44 AM</time>
            <span class="convo-extract">Jonas: Moisture meter is charged, I will bring it.</span>
          </a></li>
          <li data-unread><a href="/messages/42">
            <span class="avatar" aria-hidden="true">PR</span>
            <span class="convo-who"><span class="visually-hidden">Unread. </span><span>Priya Raman</span></span>
            <time datetime="2026-12-29T10:50">10:50 AM</time>
            <span class="convo-extract">Can you cover the gate at seven on Thursday?</span>
          </a></li>
        </ul>
      </div>
    </section>
    <section class="pane pane-read" aria-labelledby="subject">
      <header class="pane-head">
        <a class="btn btn-quiet btn-icon pane-back" href="/messages" aria-label="Back to conversations"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#arrow-left"/></svg></a>
        <div class="pane-name">
          <h2 id="subject">haul-out</h2>
          <p class="muted">12 members</p>
        </div>
      </header>
      <div class="pane-body pane-latest" tabindex="0" role="group" aria-label="Messages in haul-out">
        <ol class="thread">
          <li>
            <span class="avatar" aria-hidden="true">AM</span>
            <header><h3>Alex Morgan</h3><time datetime="2026-12-29T09:02">9:02 AM</time></header>
            <p>The lift has to start by 7:30. Anyone against meeting at seven?</p>
          </li>
          <li>
            <span class="avatar" aria-hidden="true">JL</span>
            <header><h3>Jonas Lindqvist</h3><time datetime="2026-12-29T10:44">10:44 AM</time></header>
            <p>Moisture meter is charged, I will bring it.</p>
          </li>
        </ol>
      </div>
      <form class="composer" method="post">
        <label class="visually-hidden" for="answer">Message to haul-out</label>
        <textarea id="answer" name="message" rows="1" placeholder="Message haul-out" required></textarea>
        <div>
          <button class="btn btn-quiet btn-icon" type="submit" name="add" value="file" formnovalidate aria-label="Attach a file"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#paperclip"/></svg></button>
          <button class="btn btn-primary" type="submit" data-busy="Sending"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#send"/></svg>Send</button>
        </div>
      </form>
    </section>
  </main>
</body>
```

## Contract

| Class or element | Role |
|---|---|
| `panes` | Required on `<main>`. Holds a hidden `<h1>`, then the two panes. |
| `data-reading` | On `<main>`, in the page of an item. When narrow, only the reading pane shows; without it, only the list. |
| `pane pane-list` | The list, a `<section>` with a name. Often [conversations](convos.md). |
| `pane pane-read` | What is open, or an [empty state](empty.md) in the page of the list. |
| `pane-head` | At the top of each pane, and stays there. With a [quick search](search.md), a `<div>` holds the title and its action, and the button of the search comes under it. The `<dialog>` goes after `<main>`: in a pane that is hidden, it could not open. |
| `pane-back` | A link to the list, first in the head of `pane-read`. Only shows when narrow. |
| `pane-name` | The name of what is open and one line about it, both cut at the end. |
| `pane-body` | What scrolls. In `pane-read`: `tabindex="0"`, `role="group"` and a name, so that the keyboard can scroll it. |
| `pane-title` | For a long title: first in `pane-body`, instead of `pane-name`. |
| `pane-latest` | Added to a `pane-body` that opens at its end, such as a chat. It holds one element. |
| `pane-end` | [`actions`](actions.md) after a [thread](thread.md), in line with its text. |

## Rules

| Rule | | Check |
|---|---|---|
| **VOL-01** | The item that is open has its own page, the list too. The Back button of the browser goes from one to the other. | test |
| **VOL-02** | The page itself never scrolls: only the panes do. | test |
| **VOL-03** | The list says which item is open, with `aria-current`. | review |
| **VOL-04** | With nothing open, the reading pane holds an [empty state](empty.md) that says what to do. | review |
