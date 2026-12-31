# Conversations

Choose a conversation from who wrote, when, and the first words.

- **Use it** for mails, messages, requests: what one recognizes from a person and a few words.
- **Use something else** for items compared by their figures ([table](table.md)), or for a few settings ([row list](rows.md)).

## Example

A dot and bold text mark what is unread. The one that is open has the color of the selection.

```html
<div class="convos">
  <h3 id="today">Today</h3>
  <ul aria-labelledby="today">
    <li data-unread><a href="#example">
      <span class="convo-who"><span class="visually-hidden">Unread. </span><span>Priya Raman</span></span>
      <time datetime="2026-12-29T10:42">10:42 AM</time>
      <span class="convo-subject"><span>Crane moved to Thursday, 7:30 AM</span></span>
      <span class="convo-extract">The operator cannot do Wednesday after all.</span>
    </a></li>
    <li><a href="#example" aria-current="true">
      <span class="convo-who"><span>Oluwaseun Adebayo-Fitzgerald</span><span class="convo-count">4<span class="visually-hidden"> messages</span></span></span>
      <time datetime="2026-12-29T09:15">9:15 AM</time>
      <span class="convo-subject"><span>Revised berth plan for the winter</span><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#paperclip"/></svg><span class="visually-hidden">, has attachments</span></span>
      <span class="convo-extract">I have moved Marigold to bay 6, so the surveyor can walk all around.</span>
    </a></li>
  </ul>
  <h3 id="yesterday">Yesterday</h3>
  <ul aria-labelledby="yesterday">
    <li><a href="#example">
      <span class="convo-who"><span>Noor Haddad</span></span>
      <time datetime="2026-12-28T12:05">12:05 PM</time>
      <span class="convo-subject"><span>Lunch on Friday?</span></span>
      <span class="convo-extract">The café by the lock is open again.</span>
    </a></li>
    <li><a href="#example">
      <span class="convo-who"><span class="convo-draft">Draft</span> <span>Priya, Tomasz</span></span>
      <time datetime="2026-12-28T09:40">9:40 AM</time>
      <span class="convo-subject"><span>Winter opening hours</span></span>
      <span class="convo-extract">From January 4 the yard opens at 8:00 AM and the office at</span>
    </a></li>
  </ul>
</div>
```

## With avatars

For a chat: a person or a group, then the last words. No subject.

```html
<div class="convos">
  <ul aria-label="Conversations">
    <li><a href="#example" aria-current="true">
      <span class="avatar avatar-group" aria-hidden="true">H</span>
      <span class="convo-who"><span>haul-out</span></span>
      <time datetime="2026-12-29T10:44">10:44 AM</time>
      <span class="convo-extract">Jonas: Moisture meter is charged, I will bring it.</span>
    </a></li>
    <li data-unread><a href="#example">
      <span class="avatar" aria-hidden="true">PR</span>
      <span class="convo-who"><span class="visually-hidden">Unread. </span><span>Priya Raman</span></span>
      <time datetime="2026-12-29T10:50">10:50 AM</time>
      <span class="convo-extract">Can you cover the gate at seven on Thursday?</span>
    </a></li>
  </ul>
</div>
```

## Contract

| Class or element | Role |
|---|---|
| `convos` | Required, around the titles and the lists. On the `pane-body` in [two panes](panes.md). |
| `<h3>` | Optional: the day, or the kind of conversation. It stays at the top while its list scrolls. Names its `<ul>`. |
| `<li><a>` | A conversation: one link, that opens it. |
| `convo-who` | Required: the name, in a `<span>`. One line, cut at the end. |
| `<time>` | Required: the hour for today and yesterday, the day before that. |
| `convo-subject` | The subject, in a `<span>`. A `paperclip` icon after it says that there are files, with the words for a screen reader. |
| `convo-extract` | Required: the first words, or the last ones in a chat, after the name of who wrote them. |
| `convo-count` | Optional: how many messages. |
| `convo-draft` | Optional: a message that has not left. |
| `data-unread` | On the `<li>` of what is not read. "Unread." is written before the name, in a `visually-hidden`. |
| `aria-current="true"` | On the link of the open one. |

## Rules

| Rule | | Check |
|---|---|---|
| **CNV-01** | Unread is said in words, not only by the dot and the weight. | test |
| **CNV-02** | The most recent comes first, in each part. | review |
| **CNV-03** | The first words are those of the message, not its greeting or its header. | review |
| **CNV-04** | A long name or subject is cut, never the hour. | test |
