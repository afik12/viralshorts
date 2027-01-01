# Clips from AI video tools

For people who have Veo, Kling, Runway, Luma or similar and want realistic shots in the video. You write the prompts, they generate and send the files, you edit them in. Nothing here is needed for a normal video from this skill.

## When

- Good for: shots nobody can film, a mood, a two-to-four-second cutaway.
- Bad for: a real product, place or person they have. Film that; a generated version looks fake and costs trust.
- Never: a real person's face or voice, a known character, or a made-up event shown as news.

## Which tool

These change every few months. Search before recommending one. As of late 2026, roughly:

| Need | Usually |
|---|---|
| Sound and speech made together with the picture | Veo |
| Several connected shots, movement copied from a reference, lower cost | Kling |
| Exact camera moves, the same character across shots, restyling real footage | Runway |
| Atmosphere, light, landscapes; no sound | Luma |
| A presenter reading a script, many languages | HeyGen, Synthesia |

Free plans often add a watermark or forbid commercial use. Tell them to check before they pay or post.

## The prompt

One shot, one movement, up to 8 seconds, described the way a director would:

> **Subject and action** (specific, physical), **place and time of day**, **camera** (shot size, movement, angle), **light and mood**, **style**, **sound** (or "no speech, no music"), vertical 9:16 with the subject in the upper middle of the frame, no text, no logos.

Weak: "octopus, cinematic, 4k, amazing."

Better: "A small reddish-brown octopus walks across a sandy sea floor on two arms, the other arms curled up. Low camera at floor height, tracking slowly beside it. Late-afternoon light in shafts through blue water, fine sand drifting. Natural documentary look. Sound: muffled underwater hum, no speech, no music. Vertical 9:16, octopus in the upper middle, no text."

Habits that save money: try ideas on the cheapest setting and render only the winner in high quality; for the same character twice, start from the same still image; expect about one usable clip in three. Check hands, faces, writing and physics before using it.

## Into the video

Put the file in `assets/` and use it as a silent picture under the narration:

```json
{ "id": "walk", "say": "It gets up and walks.", "clip": "assets/octopus-walk.mp4", "from": 0.5, "cut": "zoom" }
```

Add a title or a number in that scene's `<section>` as usual. Two to four generated clips among drawn scenes keep a video alive. A video made only of them starts to feel generic.

Realistic generated pictures must carry the platform's AI label when posted.
