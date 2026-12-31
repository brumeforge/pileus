# Video

Watch a video in the page, with its captions.

- **Use it** for a film, a demonstration, a recorded screen.
- **Use something else** if the picture adds nothing ([audio](audio.md)), or if nothing moves ([image](image.md)).

## Example

A single button at first. Then the bar lies over the picture and fades after three seconds without a move; the captions then go down to the edge.

```html
<figure class="player">
  <figcaption>
    <strong>Big Buck Bunny</strong>
    <p>An excerpt of the film. © 2008, Blender Foundation / www.bigbuckbunny.org, CC BY 3.0</p>
  </figcaption>
  <div class="player-screen">
    <video controls playsinline preload="metadata" width="640" height="360" poster="/media/big-buck-bunny.webp" src="/media/big-buck-bunny.webm">
      <track kind="captions" srclang="en" label="English" src="/media/big-buck-bunny.vtt" default>
    </video>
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
        <button class="btn btn-quiet btn-icon" type="button" data-player="captions" aria-pressed="true" aria-label="Captions"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#badge-cc"/></svg></button>
        <button class="btn btn-quiet btn-icon" type="button" data-player="fullscreen" data-label="Exit full screen" aria-label="Full screen"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#maximize"/></svg></button>
      </div>
    </div>
    <p class="player-error" hidden>This browser cannot play the video. <a href="/media/big-buck-bunny.webm" download>Download it (WebM, 532 KB)</a></p>
  </div>
  <details>
    <summary><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg>Transcript</summary>
    <div class="prose prose-small">
      <p>A big gray rabbit comes out of its burrow, stretches and yawns. It walks into the sun, breathes in and smiles.</p>
      <p>It passes under a tree, comes close to the daisies, sniffs them, then bends over the meadow. Nobody speaks: there is only music.</p>
    </div>
  </details>
</figure>
```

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

## Contract

The bar is the one of the [audio](audio.md#contract), with the playback slider first. In addition:

| Element, class or attribute | Role |
|---|---|
| `player-screen` | Required. Holds the video and what lies over it. |
| `<video controls playsinline preload="metadata" src="…">` | Required, with `width`, `height` and `poster`. Without `playsinline`, an iPhone goes full screen by itself. |
| `<track kind="captions" default>` | The captions, in WebVTT. `brume.js` writes them above the bar. |
| `data-player="start"`, `hidden` | Required, on the first [button](btn.md). |
| `data-player="captions"`, `aria-pressed="true"` | Captions shown or not. `badge-cc` icon. |
| `data-player="fullscreen"` | Full screen. `maximize` icon. It goes away where the browser refuses it. |
| `<p class="player-error" hidden>` | Required: a sentence and the file, with its format and its size. |

## Rules

| Rule | | Check |
|---|---|---|
| **VID-01** | Nothing starts by itself. | `check.py`, review |
| **VID-02** | A video with speech has its captions and its transcript. | review |
| **VID-03** | The bar does not fade when paused, nor under the pointer, nor under the focus of the keyboard. | test |
| **VID-04** | The captions never go under the bar and are never cut. | test |
| **VID-05** | The place of the video is kept before it arrives, and if it does not arrive. | test |
| **VID-06** | The [tooltip](tooltip.md) of an icon goes under the bar. It covers the slider only if there is no room below, as in full screen. | test |

## Keyboard and screen readers

The keys are those of the [audio](audio.md#keyboard-and-screen-readers). Tab brings the bar back. Escape leaves full screen.

With a finger, a first touch brings the bar back, the next one pauses.

On an iPhone, full screen is the one of the system, with its own controls.

## Without JavaScript, with htmx

The player of the browser shows, with the captions and full screen. Inserted later by htmx, the player works with nothing to set.

The index of the file must be at the start, otherwise Safari may get stuck when one moves forward in the video. Without encoding again, with `ffmpeg`: `-c copy -cues_to_front 1` for a WebM, `-c copy -movflags +faststart` for an MP4.

The security policy and the server must meet the same conditions as for the [audio](audio.md#without-javascript-with-htmx).
