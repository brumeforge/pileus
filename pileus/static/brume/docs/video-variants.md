# Video: variants and states

The contract and the rules are in [Video](video.md): read it first.

## Variants and states

**Paused.** The bar stays.

**On a phone.** The volume, then the total length and the mute button give up their place, so that the buttons fit on one line.

**Vertical video.** The picture is whole, on a dark ground, and never takes more than three quarters of the screen.

**Without captions.** Remove the `<track>` and its button. Only for a video whose sound says nothing.

```html
<figure class="player">
  <figcaption>
    <strong>Big Buck Bunny, without captions</strong>
    <p>An excerpt of the film. © 2008, Blender Foundation / www.bigbuckbunny.org, CC BY 3.0</p>
  </figcaption>
  <div class="player-screen">
    <video controls playsinline preload="metadata" width="640" height="360" poster="/media/big-buck-bunny.webp" src="/media/big-buck-bunny.webm"></video>
    <button class="btn" type="button" data-player="start" hidden><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#player-play"/></svg>Play video</button>
    <div class="player-bar" role="group" aria-label="Playback controls" hidden>
      <input type="range" step="any" value="0" aria-label="Position" data-position="{at} of {duration}">
      <button class="btn btn-icon" type="button" data-player="play" data-label="Pause" aria-label="Play"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#player-play"/></svg></button>
      <span class="player-time"></span>
      <div class="player-options">
        <select class="input" aria-label="Speed">
          <option value="0.75">0.75×</option>
          <option value="1" selected>1×</option>
          <option value="1.25">1.25×</option>
          <option value="1.5">1.5×</option>
          <option value="2">2×</option>
        </select>
        <button class="btn btn-quiet btn-icon" type="button" data-player="mute" data-label="Unmute" aria-label="Mute"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#volume"/></svg></button>
        <input type="range" min="0" max="100" step="5" value="100" aria-label="Volume" data-player="volume">
        <button class="btn btn-quiet btn-icon" type="button" data-player="fullscreen" data-label="Exit full screen" aria-label="Full screen"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#maximize"/></svg></button>
      </div>
    </div>
    <p class="player-error" hidden>This browser cannot play the video. <a href="/media/big-buck-bunny.webm" download>Download it (WebM, 532 KB)</a></p>
  </div>
</figure>
```

**Cannot be played.** `brume.js` shows the sentence in place of the controls, with the file to download.

```html
<figure class="player">
  <figcaption>
    <strong>Big Buck Bunny, unreadable file</strong>
    <p>An excerpt of the film. © 2008, Blender Foundation / www.bigbuckbunny.org, CC BY 3.0</p>
  </figcaption>
  <div class="player-screen">
    <!-- This file is not a video: it shows what happens when the browser cannot play one. -->
    <video controls playsinline preload="metadata" width="640" height="360" poster="/media/big-buck-bunny.webp" src="/media/big-buck-bunny.vtt"></video>
    <button class="btn" type="button" data-player="start" hidden><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#player-play"/></svg>Play video</button>
    <div class="player-bar" role="group" aria-label="Playback controls" hidden>
      <input type="range" step="any" value="0" aria-label="Position" data-position="{at} of {duration}">
      <button class="btn btn-icon" type="button" data-player="play" data-label="Pause" aria-label="Play"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#player-play"/></svg></button>
      <span class="player-time"></span>
    </div>
    <p class="player-error" hidden>This browser cannot play the video. <a href="/media/big-buck-bunny.webm" download>Download it (WebM, 532 KB)</a></p>
  </div>
</figure>
```
