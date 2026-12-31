# Audio

Listen to a recording without leaving the page.

- **Use it** for a meeting, a voice message, an excerpt.
- **Use something else** if the recording is mostly there to be kept: a [link](link.md#file-to-download).

## Example

The shape of the sound shows the silences, and a click jumps to any place in it. The settings are below.

```html
<figure class="player">
  <figcaption>
    <strong>Goldberg Variations, Aria</strong>
    <p>Johann Sebastian Bach, played by Kimiko Ishizaka</p>
  </figcaption>
  <audio controls preload="metadata" src="/media/aria.mp3"></audio>
  <div class="player-bar" role="group" aria-label="Playback controls" hidden>
    <button class="btn btn-icon" type="button" data-player="play" data-label="Pause" aria-label="Play"><svg class="icon" aria-hidden="true"><use href="/static/brume/icons.svg#player-play"/></svg></button>
    <div class="player-wave">
      <svg viewBox="-0.5 0 96 100" preserveAspectRatio="none" aria-hidden="true"><path d="M0 48v4M1 48v4M2 48v4M3 48v4M4 48v4M5 37v26M6 38v23M7 43v13M8 48v4M9 48v4M10 32v35M11 36v28M12 40v20M13 41v17M14 27v45M15 23v53M16 38v23M17 44v12M18 30v40M19 26v48M20 37v25M21 40v20M22 37v26M23 37v25M24 35v29M25 37v25M26 42v15M27 45v9M28 45v10M29 41v18M30 44v12M31 46v7M32 48v4M33 6v87M34 5v89M35 33v34M36 41v17M37 35v29M38 7v85M39 5v89M40 18v63M41 17v66M42 34v32M43 8v83M44 19v62M45 22v55M46 0v100M47 5v89M48 18v64M49 30v39M50 35v29M51 40v20M52 36v28M53 41v18M54 43v13M55 43v13M56 36v28M57 37v26M58 35v30M59 26v48M60 33v34M61 39v22M62 42v15M63 40v20M64 28v43M65 34v31M66 40v20M67 43v13M68 34v31M69 33v34M70 43v13M71 46v7M72 40v20M73 38v24M74 37v25M75 36v27M76 29v41M77 28v43M78 32v36M79 39v22M80 44v11M81 47v6M82 47v5M83 45v10M84 44v11M85 35v30M86 23v53M87 22v55M88 34v32M89 21v57M90 26v47M91 35v30M92 38v24M93 43v13M94 43v13M95 47v5"/></svg>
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
    <div><p>This browser cannot play the recording. <a href="/media/aria.mp3" download>Download it (MP3, 304 KB)</a></p></div>
  </div>
</figure>
```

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

## Contract

| Element, class or attribute | Role |
|---|---|
| `<figure class="player">` | Required. |
| `<figcaption>` | Required: the name in a `<strong>` and, if needed, a line in a `<p>`. |
| `<audio controls preload="metadata" src="…">` | Required. `controls` serves without a script, `brume.js` removes it. |
| `player-bar`, `hidden` | Required. The bar only shows if it can work. |
| `data-player` | On an icon button: `play`, required, with `player-play`, or `mute` with `volume`. |
| `<input type="range" data-player="volume">` | Optional: the volume, from 0 to 100, right after the `mute` button. The attributes are those of the example. |
| `aria-label`, `data-label` | On these buttons: the action, then the one that replaces it once done. The [tooltip](tooltip.md) shows the first one. |
| `data-position` | Required, on the playback slider: the sentence read at each move. `{at}` and `{duration}` take their value. |
| `player-time` | Required, empty: `brume.js` writes the time gone and the length in it. |
| `player-wave` | Optional. Around the slider, with the shape of the sound in an `<svg>`. |
| `<select class="input">` | Optional: the speed. The values are those of the example. |
| `player-options` | Around the speed, the mute button and the volume. |
| `player-error` | Required, with `hidden`: a [message](message.md) and the file to download, with its format and its size. |
| `<details>` | The transcript, in a [long text](prose.md) with `prose-small`. |

## The shape of the sound

The server computes it once, when the file arrives: 96 vertical lines, centered, 4 to 100 high. The horizontal position is the rank of the line. With `ffmpeg`:

```python
import array, subprocess

def wave(path, bars=96):
    """Return the `d` attribute of the <path>."""
    command = ["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "8000", "-f", "s16le", "-"]
    samples = array.array("h", subprocess.run(command, capture_output=True, check=True).stdout)
    size = max(len(samples) // bars, 1)
    slices = [samples[i * size : (i + 1) * size] or [0] for i in range(bars)]
    levels = [(sum(s * s for s in part) / len(part)) ** 0.5 for part in slices]
    loudest = max(levels) or 1
    heights = [max(4, round(level / loudest * 100)) for level in levels]
    return "".join(f"M{i} {(100 - h) // 2}v{h}" for i, h in enumerate(heights))
```

## Rules

| Rule | | Check |
|---|---|---|
| **AUD-01** | Nothing starts by itself. | `check.py`, review |
| **AUD-02** | Only one recording plays at a time. | test |
| **AUD-03** | A recording that holds speech has its transcript. | review |
| **AUD-04** | Each icon says its name in a [tooltip](tooltip.md), which follows the action. | test |
| **AUD-05** | The line and the shape of the sound have the same height: nothing moves when the second one arrives. | test |
| **AUD-06** | The file to download states its format and its size (LIE-04). | review |
| **AUD-07** | At zero, the sound is muted. The mute button gives back the volume from before the last gesture. | test |

## Keyboard and screen readers

On the playback slider, the arrows go forward or back by five seconds, Home and End go to both ends. On the volume slider, they change the level by 5%. Tab goes from the play button to its slider, to the speed, to the mute button, then to the volume.

The mute button and the volume go away when there is little room: a phone has its own keys. On an iPhone, a page cannot change the volume, and `brume.js` hides its slider.

## Without JavaScript, with htmx

The player of the browser shows. Inserted later by htmx, the player works with nothing to set.

A strict security policy must allow `media-src 'self'`. The server must answer partial requests (`Range`), otherwise some browsers cannot move forward in the file. nginx and Caddy do; a development server, not always.
