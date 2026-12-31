# Quick search: in a page

The contract and the rules are in [Quick search](search.md): read it first.

## In a page

The button goes in the menu of the [page layout](page.md), after the entries. In this screen, each result also has a **technical name on the right**: a `<code>` after the text, which can be typed too. The search of this documentation shows the class of each component this way.

```html
<body class="page-top">
  <a class="skip-link" href="#content">Skip to content</a>
  <header class="page-header">
    <a class="brand" href="#home"><img src="/static/logo.svg" width="26" height="26" alt="">Harbor</a>
    <button class="btn" type="button" popovertarget="menu">
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#menu-2"/></svg>
      Menu
    </button>
    <div class="page-menu" id="menu" popover>
      <nav class="nav" aria-label="Main">
        <ul>
          <li><a href="#applications" aria-current="page">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#apps"/></svg>
            Applications
          </a></li>
          <li><a href="#groups">
            <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#users-group"/></svg>
            Groups
          </a></li>
        </ul>
      </nav>
      <button class="btn search-open" type="button" command="show-modal" commandfor="search-dialog">
        <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#search"/></svg>
        Search
        <kbd>Ctrl K</kbd>
      </button>
      <a class="account" href="#account">
        <span class="avatar" aria-hidden="true">CR</span>
        Camille Roussel
      </a>
    </div>
  </header>
  <main id="content">
    <h1>Applications</h1>
    <p>Search opens an application by its name or by its identifier.</p>
  </main>
  <dialog class="dialog search" id="search-dialog" closedby="any" aria-label="Quick search">
    <div class="search-field">
      <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#search"/></svg>
      <input type="text" role="combobox" aria-expanded="false" aria-controls="search-dialog-list" aria-autocomplete="list" aria-label="Application" placeholder="Search" autocomplete="off" spellcheck="false" autofocus>
      <button class="btn btn-quiet" type="button" command="close" commandfor="search-dialog">Close</button>
    </div>
    <div role="listbox" id="search-dialog-list" aria-label="Results">
      <div role="group" aria-label="Applications">
        <a role="option" href="#calendar"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#calendar"/></svg><span><strong>Shared calendar</strong><small>Meetings and days off</small></span><code>calendar-web</code></a>
        <a role="option" href="#documents"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#file-text"/></svg><span><strong>Documents</strong><small>Files of each group</small></span><code>docs-storage</code></a>
      </div>
    </div>
    <div class="search-none" role="status"><p hidden><strong>Nothing for “<span></span>”</strong> Try another word, or use the menu.</p></div>
  </dialog>
</body>
```
