# Code snippet: variants and states

The contract and the rules are in [Code snippet](snippet.md): read it first.

## Variants and states

**Several files.** One `snippet` per file, in the order they are written. Their names line up on a single bar: a click opens a file and closes the one before, a second click closes it. On a phone, each file has its own row.

```html
<div class="snippets">
  <div class="snippets-result">
    <div class="field">
      <label for="display-name">Display name</label>
      <input class="input" id="display-name" name="display-name" value="Camille Renaud">
    </div>
  </div>
  <div class="snippet">
    <details name="profile-files">
      <summary id="template-name"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg><code>profile.html</code></summary>
      <pre tabindex="0" id="template-code"><code>&lt;div class="field">
  &lt;label for="display-name">Display name&lt;/label>
  &lt;input class="input" id="display-name" name="display-name" value="{{ user.name }}">
&lt;/div></code></pre>
    </details>
    <button type="button" aria-describedby="template-name" data-copy="template-code" data-copied="Copied"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"/></svg>Copy</button>
    <p class="visually-hidden" role="status"></p>
  </div>
  <div class="snippet">
    <details name="profile-files">
      <summary id="view-name"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg><code>views.py</code></summary>
      <pre tabindex="0" id="view-code"><code>def profile(request):
    return render(request, "profile.html")</code></pre>
    </details>
    <button type="button" aria-describedby="view-name" data-copy="view-code" data-copied="Copied"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"/></svg>Copy</button>
    <p class="visually-hidden" role="status"></p>
  </div>
</div>
```

**Several files, without a result.** The first one is open: a bar of names alone would show nothing.

```html
<div class="snippets">
  <div class="snippet">
    <details name="backup-files" open>
      <summary id="config-name"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg><code>backup.toml</code></summary>
      <pre tabindex="0" id="config-code"><code>[backup]
time = "03:00"
folders = ["/srv/photos", "/srv/documents"]</code></pre>
    </details>
    <button type="button" aria-describedby="config-name" data-copy="config-code" data-copied="Copied"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"/></svg>Copy</button>
    <p class="visually-hidden" role="status"></p>
  </div>
  <div class="snippet">
    <details name="backup-files">
      <summary id="install-name"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg><code>install.sh</code></summary>
      <pre tabindex="0" id="install-code"><code>backup check
backup apply --now</code></pre>
    </details>
    <button type="button" aria-describedby="install-name" data-copy="install-code" data-copied="Copied"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"/></svg>Copy</button>
    <p class="visually-hidden" role="status"></p>
  </div>
</div>
```

**A command.** The code is the content: it stays visible.

```html
<div class="snippet">
  <pre tabindex="0" id="check-code"><code>rsync --archive --checksum --dry-run /srv/backups/2026-12-27/photos/ /srv/restore/photos/</code></pre>
  <button type="button" data-copy="check-code" data-copied="Copied"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"/></svg>Copy</button>
  <p class="visually-hidden" role="status"></p>
</div>
```

**A file, with its name and colors.** Colors are optional: the server or the build tool sets them.

```html
<figure class="snippet">
  <figcaption id="app-name"><code>static/app.css</code></figcaption>
  <pre tabindex="0" id="app-code"><code><span class="muted">/* What the application adds to Brume. */</span>
<span class="code-name">.invoice-total</span> {
  font-weight<span class="muted">:</span> <span class="code-value">600</span><span class="muted">;</span>
}</code></pre>
  <button type="button" aria-describedby="app-name" data-copy="app-code" data-copied="Copied"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#copy"/></svg>Copy</button>
  <p class="visually-hidden" role="status"></p>
</figure>
```
