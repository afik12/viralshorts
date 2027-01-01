# Captions, the layer on top, and drawn videos

In a video with the cookie (a project with `scenes.py`) Blender makes the picture and this file is only for the captions, the sound, and an optional `scenes.html`: whatever stands in the `<section>` of a scene floats on top of its 3D picture. In their own clips, and in a drawn video without Blender (`short.py new DIR --flat --look ink`, only when they ask for one), `scenes.html` holds the whole picture. `assets/example-octopus` and `assets/example-trees` are drawn videos; the second has three openings.

## Contents
1. script.json  2. Timing  3. Animation  4. Ready-made pieces  5. Drawing with code  6. Sound  7. Something is wrong

The canvas is 1080 x 1920. The page is offline, so pictures and clips must be files in `assets/`. Keep everything that must be read between y 240 and y 1200, and x 60 to 1020. Captions sit near y 1325. Above y 220, below y 1560, and on the right edge from y 1010 down, the apps draw their own buttons.

## 1. script.json

| Field | Meaning |
|---|---|
| `look` | colours of captions and layer: `toy` (always, with the cookie), `ink` `deep` `neon` `paper` `candy` for the others |
| `theme` | override colours or fonts: `{"accent": "#ff7a00", "bg": "#101010", "head": "Montserrat"}` |
| `voice`, `speed` | see SKILL.md; two voices can be mixed: `"am_michael+am_fenrir"` |
| `music` | a mood, or `{"mood": "sneaky", "db": -18, "change": {"night": "wonder"}}` (default -15; higher is louder; `change` switches the mood at a scene) |
| `view` | 3D only: `{"exposure": 0.2, "bloom": 0.4}` brightens the picture or makes lights glow more |
| `sfx` | `"none"` turns off every sound effect; `sfx_db` moves them all |
| `captions` | `{"style": "pill"\|"pop"\|"box"\|"plain"\|"none", "y": 0.69, "words": 3, "chars": 15, "upper": true, "size": 92}`. `pill` is the channel's: words arrive as they are spoken, the spoken one on yellow, a `*word*` on red |
| `cover` | the second to use for `cover.jpg` |
| `hooks` | the other openings, written like scenes, each with its own `<section>`. An optional `last` replaces the final scene in that version. `stills` compares all openings in `out/hooks.jpg`, `render --pick ID` makes one of them as `out/short-<id>.mp4`, `--all` every one |

Per scene: `id`, `say`, `cut`, `hold` (extra seconds after the voice, default 0.1), `dur` (length when there is no voice, or the least length), `push` (slow zoom, default 0.035, in 3D 0), `captions: false`, `capY` (0 to 1), `speed`, `clock: true` (the scene shows time since the start of the video, such as a live counter drawn from `s.T`; without it a finished scene is reused even if it has moved). For video: `clip`, `from`, `to`, `fit` (`cover` or `blur`), `focus` (0 left to 1 right), `zoom`, `words`.

A clip without `say` keeps its own sound and needs `from` and `to`. A clip with `say` is a silent picture.

## 2. Timing

`data-at` counts from the start of the scene:

- `data-at="0.4"` seconds
- `data-at="word:copper"` when that word is spoken; `word:copper-0.1` a touch earlier; `word:heart#2` the second time
- `data-at="end-0.5"`

Without `data-in` an element is there from the first frame of its scene. A visual that lands about 0.1 s before its word feels right on time.

`data-stagger="0.12"` on a parent brings its `data-in` children in one after another.

## 3. Animation

| Attribute | Values |
|---|---|
| `data-in` | `pop` `zoom` `slam` (hits and shakes the picture) `rise` `drop` `left` `right` `spin` `fade` `wipe` `grow` (bar from the left) `growy` `draw` (SVG line draws itself) `type` (typewriter) `words` (each word appears as it is spoken) |
| `data-dur` | seconds, if the default feels wrong |
| `data-out` + `data-out-at` | `pop` `rise` `drop` `left` `right` `fade` |
| `data-loop` | `float` `pulse` `beat` (heartbeat, `data-bpm`) `sway` `spin` `shake` `wiggle` `kb` (slow zoom on photos) `drift`; combine with a space |
| `data-count` | `"0:90"` counts up, with `data-prefix`, `data-suffix`, `data-count-dur` |
| `data-sfx` | a sound at that moment, see section 6 |

The engine owns `translate`, `scale` and `opacity` of an animated element. Use `transform` or a wrapper for your own fixed placement. CSS transitions and `@keyframes` do not run: every frame is drawn from its time.

## 4. Ready-made pieces

- Boxes: `.safe` (centred column above the captions), `.fill`, `.row`, `.abs`
- Type: `.stat` 380 px, `.big` 190 px, `.mid` 120 px, `.small` 60 px; `.hl` and `.hl2` colours, `.mark` highlighter, `.outline`, `.soft` shadow
- Pieces: `.card`, `.chip`, `.bar > i`, `.line`, `.sticker` (shadow for drawings), `img.cover`, `.shade` (darkens a photo behind text)
- Backgrounds, all moving: `<div class="bg glow">`, `grid`, `dots`, `rays`, `stripes`. In your own CSS, `var(--t)` is the time in seconds.
- Colours: `var(--bg) var(--fg) var(--accent) var(--accent2)`

A photo behind text: `<img class="cover" data-loop="kb" src="assets/x.jpg"><div class="shade"></div>`.

## 5. Drawing with code

`scene('id', s => { ... })` runs on every frame of that scene. Draw from `s.t` alone, and never use `Date`, `Math.random` or timers, or frames will not match.

```html
<section id="quit"><canvas id="c4" width="1080" height="1920" class="fill"></canvas></section>
<script>scene('quit', s => {
  const c = document.getElementById('c4').getContext('2d'); c.clearRect(0, 0, 1080, 1920);
  const k = s.ease.out(s.clamp((s.t - s.word('quits')) / .2));   // 0 -> 1 on the word
  c.fillStyle = k > .5 ? '#789' : '#ff3b5c'; c.beginPath(); c.arc(540, 640, s.lerp(200, 150, k), 0, 7); c.fill();
});</script>
```

`s` has: `t` seconds in the scene, `d` its length, `p` progress 0 to 1, `T` time in the whole video (for ambient movement, or for a live counter in a scene with `clock: true`; time everything else with `t` or `word`), `frame`, `el`, `word(text, nth)`, `lerp`, `clamp`, `rnd(seed)`, and `ease.in/out/io/back/spring`.

For a character that lives through the whole video, write one function with a pose and a mood and call it from each scene. Give it a dark outline, two shades of one colour, a highlight, and eyes that look at what matters. `assets/example-octopus/scenes.html` has one, with water, bubbles, a heartbeat line and a seamless loop.

## 6. Sound

`data-sfx`: `pop` `whoosh` `hit` `ding` `tick` (runs along with a count) `click` `riser` (builds up and ends at that moment) `heart` `stop` (power-down) `glitch`, and all the toy sounds in `blender.md`, section 10.

`whip`, `up` and `zoom` cuts bring their own whoosh, `flash` and `slam` a hit. Three to six sounds in a video are plenty. A sound with no visible cause is noise. For a sound without a picture use an empty `<i data-in="fade" data-at="word:stops" data-sfx="stop"></i>`.

Music ducks under the voice by itself, and the file is levelled to -14 LUFS.

## 7. Something is wrong

- **"the word ... is not spoken in this scene"**: `data-at` must use a word from that scene's `say`, as it is shown.
- **"the very first frame is empty"**: remove `data-in` from the hook's main element.
- **"nothing moves for 1.6 s"**: add a loop, a count or a second beat there.
- **A word is mispronounced**: respell it, `[Kubernetes|koo ber net eez]`.
- **Captions cover the drawing**: `"capY": 0.76` for that scene, or move the drawing up.
- **Text on a busy picture**: `.outline`, `.shade`, or put it in a `.card`.
- **Too long**: cut a scene before you raise the speed; above 1.2 it sounds rushed.
- **Only something small changed**: run `render` again; finished scenes are reused.
