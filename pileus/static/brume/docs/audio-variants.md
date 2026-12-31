# Audio: variants and states

The contract and the rules are in [Audio](audio.md): read it first.

## Variants and states

**With speech.** The transcript follows, folded.

```html
<figure class="player">
  <figcaption>
    <strong>First words on the Moon</strong>
    <p>Neil Armstrong, July 20, 1969. NASA</p>
  </figcaption>
  <audio controls preload="metadata" src="/media/one-small-step.mp3"></audio>
  <div class="player-bar" role="group" aria-label="Playback controls" hidden>
    <button class="btn btn-icon" type="button" data-player="play" data-label="Pause" aria-label="Play"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#player-play"/></svg></button>
    <div class="player-wave">
      <svg viewBox="-0.5 0 96 100" preserveAspectRatio="none" aria-hidden="true"><path d="M0 37v25M1 36v27M2 35v29M3 35v30M4 35v29M5 34v32M6 33v33M7 33v34M8 33v34M9 33v34M10 33v34M11 32v35M12 33v34M13 33v33M14 34v32M15 5v89M16 14v71M17 8v83M18 19v62M19 17v66M20 28v43M21 34v31M22 28v44M23 38v23M24 38v24M25 37v26M26 36v28M27 35v29M28 35v29M29 35v30M30 34v32M31 34v32M32 34v31M33 34v32M34 34v32M35 33v33M36 33v33M37 34v32M38 34v32M39 32v35M40 32v35M41 33v34M42 34v32M43 33v34M44 32v35M45 33v34M46 33v33M47 33v34M48 32v36M49 32v36M50 33v33M51 34v32M52 32v35M53 32v36M54 33v34M55 34v32M56 33v33M57 32v35M58 32v35M59 34v32M60 34v31M61 14v71M62 6v87M63 24v52M64 25v49M65 0v100M66 26v48M67 26v48M68 23v53M69 19v61M70 34v32M71 35v30M72 37v25M73 37v25M74 38v23M75 38v24M76 38v24M77 38v24M78 38v24M79 37v25M80 37v25M81 38v23M82 14v71M83 26v48M84 40v19M85 40v19M86 34v32M87 12v76M88 14v72M89 30v39M90 19v61M91 14v72M92 17v66M93 23v54M94 32v36M95 37v25"/></svg>
      <input type="range" step="any" value="0" aria-label="Position" data-position="{at} of {duration}">
    </div>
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
    </div>
  </div>
  <div class="message message-danger player-error" hidden>
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
    <div><p>This browser cannot play the recording. <a href="/media/one-small-step.mp3" download>Download it (MP3, 121 KB)</a></p></div>
  </div>
  <details>
    <summary><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#chevron-right"/></svg>Transcript</summary>
    <div class="prose prose-small">
      <p>I’m going to step off the LM now.</p>
      <p>That’s one small step for man, one giant leap for mankind.</p>
    </div>
  </details>
</figure>
```

**Without the shape of the sound.** A line of the same height takes its place: for a file that is not analyzed yet, or that the server cannot analyze. Only the slider changes in the HTML.

```html
<figure class="player">
  <figcaption>
    <strong>Kimiko-Ishizaka_Open-Goldberg-Variations_BWV-988_track-01.mp3</strong>
    <p>Added yesterday by Anne-Sophie Vandenbroucke</p>
  </figcaption>
  <audio controls preload="metadata" src="/media/aria.mp3"></audio>
  <div class="player-bar" role="group" aria-label="Playback controls" hidden>
    <button class="btn btn-icon" type="button" data-player="play" data-label="Pause" aria-label="Play"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#player-play"/></svg></button>
    <input type="range" step="any" value="0" aria-label="Position" data-position="{at} of {duration}">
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
    </div>
  </div>
  <div class="message message-danger player-error" hidden>
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
    <div><p>This browser cannot play the recording. <a href="/media/aria.mp3" download>Download it (MP3, 304 KB)</a></p></div>
  </div>
</figure>
```

**The essentials.** The speed, the mute button and the volume are optional. For a short excerpt, the play button and the time are enough.

```html
<figure class="player">
  <figcaption>
    <strong>Excerpt of the Aria</strong>
  </figcaption>
  <audio controls preload="metadata" src="/media/aria.mp3"></audio>
  <div class="player-bar" role="group" aria-label="Playback controls" hidden>
    <button class="btn btn-icon" type="button" data-player="play" data-label="Pause" aria-label="Play"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#player-play"/></svg></button>
    <input type="range" step="any" value="0" aria-label="Position" data-position="{at} of {duration}">
    <span class="player-time"></span>
  </div>
  <div class="message message-danger player-error" hidden>
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
    <div><p>This browser cannot play the recording. <a href="/media/aria.mp3" download>Download it (MP3, 304 KB)</a></p></div>
  </div>
</figure>
```

**Waiting for the network.** The play button spins, like any waiting [button](btn.md), but it can still pause. `brume.js` sets and removes `aria-busy`.

```html
<figure class="player">
  <figcaption>
    <strong>Goldberg Variations, Aria</strong>
  </figcaption>
  <!-- `aria-busy` and `preload="none"` are only here to keep this example waiting. -->
  <audio controls preload="none" src="/media/aria.mp3"></audio>
  <div class="player-bar" role="group" aria-label="Playback controls" hidden>
    <button class="btn btn-icon" type="button" data-player="play" data-label="Pause" aria-label="Play" aria-busy="true"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#player-play"/></svg></button>
    <input type="range" step="any" value="0" aria-label="Position" data-position="{at} of {duration}">
    <span class="player-time"></span>
  </div>
  <div class="message message-danger player-error" hidden>
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
    <div><p>This browser cannot play the recording. <a href="/media/aria.mp3" download>Download it (MP3, 304 KB)</a></p></div>
  </div>
</figure>
```

**Unknown length.** For a live sound, or a recording whose file does not give its length, only the time gone shows, without a slider.

**Cannot be played.** `brume.js` replaces the bar with the message, which offers the file.

```html
<figure class="player">
  <figcaption>
    <strong>Goldberg Variations, Aria</strong>
  </figcaption>
  <!-- This file is not a sound: it shows what happens when the browser cannot play one. -->
  <audio controls preload="metadata" src="/media/big-buck-bunny.vtt"></audio>
  <div class="player-bar" role="group" aria-label="Playback controls" hidden>
    <button class="btn btn-icon" type="button" data-player="play" data-label="Pause" aria-label="Play"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#player-play"/></svg></button>
    <input type="range" step="any" value="0" aria-label="Position" data-position="{at} of {duration}">
    <span class="player-time"></span>
  </div>
  <div class="message message-danger player-error" hidden>
    <svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#alert-circle"/></svg>
    <div><p>This browser cannot play the recording. <a href="/media/aria.mp3" download>Download it (MP3, 304 KB)</a></p></div>
  </div>
</figure>
```
