# Taking a viral video apart

The aim is the mechanism, so it can be used on another subject. Copying the surface (same sound, same topic, same joke) mostly copies the parts that did not matter.

## Get something you can see

You cannot watch a link. Say so, and ask for one of these:

- **The video file or a screen recording.** Best by far.
- Otherwise a transcript, screenshots of the first seconds, the numbers, the account's usual numbers, and the top comments.

With a file:

```bash
bash $S/setup.sh --footage
python3 $S/teardown.py CLIP DIR      # shots, pace, words with times, DIR/teardown.jpg
```

Open `teardown.jpg` and read the transcript beside it. Never describe a frame or a line you were not given.

## Read the layers

One line for each:

1. **First second:** what is on screen, what is said, what is written. Do the three agree?
2. **Feeling:** awe, laughter, anger, relief, recognition?
3. **The hold:** which question is opened, where it is answered, whether there is a second hook halfway, how often the picture changes
4. **Format and length**
5. **Angle:** what makes this take different from the usual one
6. **Reason to send it:** who sends it to whom? The top comments show this best ("this is literally you").
7. **Circumstances:** account size, a rising sound, a news moment, paid promotion

## Find what carried it

For each layer ask: without this, would it still have worked? Usually one or two layers are left. The sound and the topic get the credit more often than they deserve; the hook and the reason to send it usually earned it.

## Is it a lesson or luck?

- Compare with the account's own typical views, not with other accounts. Five times their usual is a signal. A million views on an account that always gets a million is a normal day.
- One hit is an anecdote. If you can, look at five to ten and keep only what repeats.
- If it was size, timing or luck, say that. A false formula is worse than none.

## Turn it into theirs

Give the mechanism in one sentence, then the same mechanism on their subject as a hook and a scene list, then build it.

> Mechanism: an everyday object does something impossible in frame 0, and the reason comes in the last five seconds. For your bakery: a loaf that is still singing on the counter. Bread crackles as it cools, and the video ends on why.

Learning structure and pace is how everyone gets better. Their footage, script, sound, catchphrase and face stay theirs.

## Their own video flopped

Run the same tool on it and on their best one, and put the two side by side. If they can send the retention graph:

| Where it drops | What it means | Fix |
|---|---|---|
| 0 to 2 s | the promise is weak or invisible | new hook, new frame 0 |
| a cliff in the middle | dead air, or a scene that adds nothing | cut it, add a "but" |
| just before the end | the payoff was given away or comes too late | move it |
| a bump at the end | people rewatch | keep that ending |
