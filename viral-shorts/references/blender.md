# The toy studio in Blender

## Contents
1. What these videos live from  2. A scene  3. The picture: where things go  4. The host  5. Sets  6. Props and people  7. Drawings cut out of plastic  8. Moving things  9. Camera  10. Light, sound, music  11. Building your own toy  12. Something is wrong

`assets/example-titanic` is a complete video: its `script.json` and `scenes.py` show almost everything below in use. Open it before you write your first scenes.

## 1. What these videos live from

Taken from the seven videos of @BlipLab3D (30 December 2026), whose manner the person chose. Learn how they work. Their red robot, sets and scripts stay theirs; ours is the cookie.

- **The host is in nearly every shot and reacts.** He looks at the thing, his face changes on the word, his hands do something, his body jumps, shrinks or gets hit. A host who only stands and talks is a slide.
- **Every idea becomes a toy.** Not a word on a sign: a price is a scale that tips, a call for help is rings leaving a mast, "stale" is a cracker so hard that the cookie loses a piece of himself.
- **One joke of the body per scene.** The number falls on his head. The bill slides in and he turns red.
- **One set, one main colour per idea**, and a new one every 3 to 6 seconds. Bright and dark sets take turns.
- **The picture never stands still.** Slow push in, a whip to the next place, a fast move closer on the punch line.
- **He speaks for himself once or twice.** "I'm a cookie. I took that personally."
- **The mood may turn.** The joke stops when the story gets serious: he takes off his hat, the music changes, one light goes on.
- Theirs run 50 to 63 seconds. This channel's numbers favour shorter ones: 25 to 40.

## 2. A scene

`scenes.py` has one function per scene id. Nothing needs importing.

```python
@scene('stale')
def stale(s):                                             # "And it went stale in 1912."
    studio(s, 'teal')                                     # the set comes first
    h = s.host(mood='excited', hands='front', hat='chef')
    h.bite('stale'); h.mood('stale+0.1', 'shocked')       # times are spoken words
    y = sign(s, '1912', at=(0, -.1, 2.34), size=.66, post=0)
    y.drop('1912', 6, sfx='hit')                          # falls from 6 up, lands on the word
    s.shot(0, on=(0, 0, 1.2), w=3.5); s.shot('1912-0.1', on=(0, 0, 1.68), w=4.2, dur=.2)
```

A time is a number of seconds from the start of the scene, or `'word'`, `'word-0.1'`, `'word+0.3'`, `'word#2'` (the second time), `'end-0.5'`. Put the action 0.05 to 0.1 s before its word. Call the moves of one thing in the order they happen. `s.dur` is the length, `s.T` an array with the time of every frame.

Helpers used by several scenes (the hero object, a room) are ordinary functions above them.

## 3. The picture: where things go

One unit is the radius of the cookie: he is 2 wide and about 2.3 high, 3 with a hat. X goes right, Z up, the floor is z = 0, negative Y comes towards the viewer.

`s.shot(0, on=(x, y, z), w=4.5)` means: look at this point, 4.5 units fit across. The point sits at 42% from the top.

| w | shows |
|---|---|
| 2.4 to 2.9 | his face, for a reaction |
| 3.4 to 3.8 | him, whole |
| 4.2 to 4.8 | him and one object beside him |
| 5 to 6.5 | a ship, a stage, a crowd |

- The picture is 1.78 × w high. Keep faces and words between 12% and 64% of it. Captions sit at 70%, and the apps cover the top 11%, the bottom 19% and the right edge below the middle.
- Two things side by side: x = -0.8 and +1.1 with w = 4.5. Turn the host towards the object (`turn=-20` looks left).
- **The floor hides whatever is below z = 0.** Something that should rise from below comes from the side or from above instead.
- A row of heads in the foreground (`y=-7`, size .78, `turn=180`) fills the space under the captions and gives depth.
- The hero object of the video appears in frame 0, at least a quarter of the width.

## 4. The host

`h = s.host(x=0, y=0, z=0, size=1, turn=0, mood='neutral', hands='rest', hat=None, wear=[...], look=(0, 0), talk=True)`

His mouth follows the real sounds of the voice, he blinks, breathes and leans into the `*words*` by himself. `talk=False` when somebody else is meant to speak or he has his mouth full.

- **Moods:** neutral happy excited proud smug worried scared sad angry furious suspicious shocked curious thinking sleepy asleep disgusted innocent love grin laughing hurt
- **Hands:** rest down up cheer shrug hips think cheek cover front side point pointup camera wave thumb salute fists hold mouth behind. `side='L'` or `'R'` (as seen on screen) moves one hand, `to=(x, z)` sends it somewhere.
- **Acting:** `h.mood(t, 'shocked')` `h.look(t, 'left' | 'camera' | 'upright' | thing | (x, z))` `h.hands(t, 'cheek')` `h.point(t, 'left' | thing)` `h.tilt(t, side=-7, fwd=6)` `h.nod(t)` `h.shake_head(t)` `h.shiver(t)` `h.wave(t)` `h.clap(t)` `h.hop(t, .3)` `h.walk(t, to_x, dur=1)` `h.enter(t, 'left' | 'right' | 'below' | 'above')` `h.bite(t)` (a bite vanishes, crumbs fly; three times at most) `h.crumbs(t)`
- **Hats:** tophat bowler fedora cowboy pith crown tricorne bicorne helmet knight aviator sailor captain police chef judge viking graduate santa nightcap party hardhat beret detective pharaoh laurel astronaut headphones
- **More to wear:** glasses shades monocle moustache beard bowtie tie scarf medal eyepatch cape
- `hat = h.wear('bowler')` returns the hat, so it can fly off, drop or be taken off: `hat.to('one', pos=(.62, -.62, .2), dur=.5)`. Something he carries gets `parent=h.body`; in front of his mouth is about `(0, -.85, .7)`.

Dress him for the story: that is what tells the viewer when and where they are. A mood lasts at least half a second, and two or three changes per scene are plenty.

He is drawn in `scripts/host3d.py`. When the person wants him changed (colour of the shoes, the eyes), change it there and it holds for every video.

## 5. Sets

Call one first; it brings floor, background and light. All take colours: a name from the palette or a hex code.

| Set | For |
|---|---|
| `studio(s, 'teal')` | objects, explanations, jokes. `glow` = brightness of the wall |
| `night(s, 'navy', rim=, rim2=, stars=)` | mystery, danger, the serious moment; glossy floor with reflections |
| `room(s, wall, 'diamond' \| 'stripe' \| 'dots' \| None, second=, wood=)` | homes, museums, auctions, courts, hotels |
| `theatre(s, curtain=)` | announcements, trials, case files, reveals |
| `outdoors(s, 'grass' \| 'sand' \| 'snow' \| 'street', 'day' \| 'sunset' \| 'night' \| 'storm')` | everything outside. Flowers, stones, snow heaps or cobbles come with it (`bits=False`: without) |
| `sea(s, sky='night', height=.12)` | paper-theatre waves; a deck is a `rbox` with `planks` on top |
| `table(s, back='navy', cloth=)` | a small thing on a table at night, with `blur=.5` in the shot |
| `space(s)` | space, dreams |

On top of a set: `cloud` `motes` (stars, dust, city lights) `moon` `beam_cone(s, from, to, r)` (visible light) `glow_disc(s, at, r, colour)` (sunrise, halo).

Palette: teal mint deepteal cookie cream choc orange red brick pink purple blue sky navy night yellow lime green forest grass white grey stone steel black wood darkwood sand gold paper skin skin2 skin3 snow sea.

## 6. Props and people

`sign(s, 'TXT\nTXT', at, size, board=, post=)` `tag(s, 'TXT', at)` `s.text('$23,000', .8, 'yellow', at, glow=.45)` (words standing in the scene) `paper(s, title=, stamp=)` `envelope(s, txt=)` `calendar(s, 'JAN', 14)` `clock(s, speed=)` `coin` `crate(label=)` `barrel` `plinth` `bell_jar` `tombstone` `tree(kind='pine')` `house(lit=)` `rock` `flag(colors=, txt=)` `cannon` `bed` `desk` `lamp` `bars` (prison) `frame` `steamer(funnels=, .smoke(), .bob())` `rowboat(people=)` `iceberg` `balance(.tip(t, deg), .left, .right)` `bin_` `gavel` `paddle` `book(s, at, txt='LAWS', open_=)` `hat(s, 'crown', at)` (any hat of section 4 as a thing of its own)

People are wooden pegs: `peg(s, at, size, body colour, skin, hat, face='smile' | 'sad' | 'angry' | 'shock', turn=)`, and `crowd(s, 24, hats=(...), jump=.2)`.

In the air: `burst(s, t, at, kind='confetti' | 'coins' | 'stars' | 'hearts' | 'dust' | 'sparks')` `fall(s, 80, 'snow' | 'rain' | 'leaves' | 'money')` `smoke(s, t, at)` `trail(s, points, t, dur)` (a line that draws itself: routes, rays).

Every prop takes `at`, the place where its lower edge stands, and `size=`.

## 7. Drawings cut out of plastic

For anything else there are 3,100 flat drawings that become thick plastic toys:

```bash
python3 $S/short.py prop DIR --find ship cow cheese     # names
python3 $S/short.py prop DIR cow cheese-wedge           # -> DIR/assets/*.json
```

`cutout(s, 'cow', 1.8, at=(1.4, .3, 0), depth=.3)`. `colors={'#9b9b9b': 'red'}` swaps a colour; `prop` prints which ones there are. They look best facing the camera, turned by 25 degrees at most. The hero of a story deserves a real 3D toy (section 11), not a cut-out.

**Maps** work the same way, with countries and US states as thick pieces of a puzzle:

```bash
python3 $S/short.py map DIR border Canada usa                       # -> DIR/assets/border.json
python3 $S/short.py map DIR war state:Ohio state:Michigan=#2b6fe8   # a colour of your own
```

`m = cutout(s, 'border', 4.2, at=(0, 0, .4), depth=.25)`, and `m.spot(-79.4, 43.7)` is where a city lies (longitude, latitude): put a `ball`, a `flag` or a `peg` there, or draw the route with `trail(s, [m.spot(...), m.spot(...)], t, dur)`. The borders are today's, so for a country that no longer exists show a ship, a flag or a wagon instead.

## 8. Moving things

Every prop is a Thing: `.to(t, pos=, rot=, size=, dur=.5, ease=, arc=)` `.pop(t)` (springs into place, not there before) `.show(t)` `.hide(t)` `.away(t)` `.drop(t, h)` (falls, lands on t) `.jelly(t)` (wobbles like rubber) `.hop(t)` `.wobble(t, deg)` `.shake(t)` `.turn(t, deg, dur, axis)` `.spin(per_sec)` `.float()` `.sway()` `.pulse()` `.drive('x', lambda t: ...)`.

`pop`, `drop`, `hop` bring their own sound; change it with `sfx='...'` or `sfx=None`. Easing: `lin out io back spring in in2`. `g = s.group(at=...)` holds several things that move together; add to it with `g.add(...)` or `parent=g`.

## 9. Camera

`s.shot(t, on=, w=, dur=0)`: `dur=0` cuts, `dur>0` travels. Also `yaw`, `pitch` (0 to 10 is normal), `roll`, `lens`, `at` (height of the point in the picture), `blur` (0 to 1, background out of focus). `s.cam.push(.08)` creeps in over the whole scene, `s.cam.orbit(10)` circles, `s.cam.shake(t, .08)` for hits.

`"cut"` in script.json is done by the camera itself: `whip` swings to the next place, `up` tilts, `zoom` rushes in, all with motion blur. `punch`, `flash` and `glitch` are added on top. Leave a third of the cuts plain.

## 10. Light, sound, music

- Sets are lit. For one more light: `s.light(at, to, power, colour, size, kind='AREA' | 'SPOT' | 'POINT')`, about 300 to 900 for an area or spot. It can change: `l = s.light(..., power=0); l.set('sunrise', 1500, 1.0)`, `l.flicker()`. For a dramatic scene turn `key=` of the set down and the `rim` up.
- `s.sfx('crunch', t)`: pop whoosh hit ding tick click riser heart stop glitch boing crunch thud boom splash bell squeak sparkle shutter drum knock paper coin trumpet gulp wind ticktock applause fall zip scratch morse horn. `riser`, `drum` and `fall` end at their moment. Three to eight in a video of 30 seconds, each with a visible cause.
- Music moods and a change in the middle: `"music": {"mood": "sneaky", "change": {"night": "wonder"}}`, where `night` is a scene id and `"none"` is silence.

## 11. Building your own toy

Meshes, standing on z = 0 unless it says otherwise: `rbox(w, d, h, r)` box with soft edges · `cyl(r, h, r2)` cylinder or cone · `pill(r, h)` · `ball(r, sx, sy, sz)` centred · `ring(R, r)` lies flat · `tube(points, r)` · `lathe(round_profile([(radius, z), ...], .05))` turned shapes such as cups, bells, vases · `plate(outline, depth, soft)` thick flat shape from `star()` `circle()` `heart()` `arrow()` `rrect(w, h, r)` or your own list of (x, z), centred in depth · `slab(outline, depth)` the same for a ragged outline · `blob([((x, y, z), r), (a, b, r)])` soft melted shapes · `text_mesh('TXT', size)`.

`fuse([(mesh, at, rot, size), ...])` makes one mesh of several, and `many(s, mesh, [(x, y, z, size, turn), ...], colour)` puts a hundred copies into the scene: a field of tents, a street of lamps, an army of hats.

`g.add(mesh, colour, kind, at=, rot=, size=)`, with kind: plastic gloss clay matte rubber metal gold glass glow choc fabric wood planks paper. `rough=`, `coat=`, `bump=`, `glow=` override. Small lights and windows are `glow`.

What makes it look like a toy and not like a model: few big parts, everything rounded (`soft` at least .02), proportions exaggerated, two or three colours, one detail that tells what it is (the four funnels, the red stripe, the stamp on the paper). Real brand names and logos stay off.

## 12. Something is wrong

- **"the word ... is not spoken in this scene":** times use the words as they are shown, so `$23,000`, not `twenty`.
- **A thing is missing:** it is under the floor, behind the wall (rooms end at y = 2.6), or out of the picture. Look at `motion`.
- **A child is in the wrong place:** with `parent=`, `at` counts from the parent.
- **Too bright or washed out:** `key=.8`, `glow=.6`, or a darker colour. Colours come out lighter than the code says.
- **Text on a busy wall:** `tag`, `sign`, or `glow=.5`.
- **The previews are grainy:** they are meant to be. The final pictures are sharper and have more reflections.
- **A scene takes very long to build:** more than about 300 single things. `motes` with `drift=0` and more than 90 pieces become one.
- **Only one scene changed:** everything else is reused, also on the computer.
