# Profitable Nonsense: how to make one week's videos

English YouTube channel, youtube.com/@profitablenonsense, channel ID UCsRt3u7_ktxK5wFDZ82poIA. Short animated stories: a business decision that looks like nonsense, then the money that explains it. Each week: one 16:9 film of 3 to 5 minutes and two vertical Shorts cut from it.

## Rules that never bend
- Every number comes from a primary source opened in this run (annual report, 10-K, 20-F, court filing, official statistics). Two independent readings for the numbers the story rests on. Recalculate every sum in code. A number that cannot be confirmed is left out.
- The film shows a small source note on screen where a number appears, and the description lists the sources. Estimates, rounding and own math are called that.
- Quotes: only documented ones, short, with who said it and when. No invented quotes. Say "is said to have" when the attribution is only popular.
- Fair to companies: facts and arithmetic, no accusations. No advice to buy shares. No medicine, politics, wars, crime cases or private people.
- All drawings are original and generic. No real logos, no real product designs, no mascots or known characters, no faces of real people. Company names in plain type are fine.
- The owner stays anonymous: no personal name, email or country anywhere, also not in this public repository or its commits (commit as media <media@users.noreply.github.com>).
- Each film gets its own idea, structure, palette, sets and mix. YouTube does not pay for mass-produced, repetitive videos. Do not reuse the scenes of an earlier film with new numbers.
- If a check below fails and cannot be fixed, schedule nothing and say so.

## 1. Set up
`git clone --depth 1 --branch tools https://github.com/staurosfuture-gif/F` then `bash setup.sh`. The studio lands in /home/claude: `video` (Costco), `video2` (Ferrari), `video3` (gift cards), `brand` (mascot, colours), `shorts`, `tts_test` (voice). Read film.js of two of them before drawing: they show the level of finish to reach or beat. `bash new.sh 04` starts a new folder.

## 2. Pick the story (LOG.md)
One question a stranger would click on, one surprising mechanism, one honest twist, one last line that lands. Write the research notes with a link for each number.

## 3. Script (tts.py)
- 480 to 620 words, 9 to 12 scenes of 12 to 35 s. Open with the odd fact in the first sentence, no greeting. Short spoken sentences, plain words, one number at a time, spelled out as it is said. Give the counterargument a scene. End on a line that answers the opening question.
- Avoid: "not just X, it's Y", "here's the thing", "let that sink in", rhetorical filler, lists of three for rhythm.
- Voice af_heart, speed 0.885. The list P holds (scene, text, pause after). Run `python3 tts.py`, then `python3 align.py`: all paragraphs must align. Add missing words to `extra` in ARPAbet. Times go to audio/timeline.json.

## 4. Draw (film.js)
- 1920x1080, 30 fps, canvas code. Each scene is SC.sN(c, t). Cues come from spoken words, `q('word', nth)`, never typed seconds. sfx cues: S(time, 'name', gain), names as in FX in mix.py.
- Kit: video/kit.js (hotdog, sign, coin, cup, receipt, bill), video3/xkit.js (person, tags, boxes, store, banknotes), video2/film.js (cars, plates, bars), brand/mascot.js (coin, colours). Draw new objects for the new story.
- Something changes on screen at least every 3 s. Charts are to scale and start at zero. Smallest text 28 px. Text never runs over its box or another object.
- `node stills.js stills/a.jpg 1 4 8 ...` makes a contact sheet. Look at every scene at 3 or more moments, and at full size where text is dense. Fix, look again.

## 5. Render and mix
- Put this film's scene names in renderall.sh and list.txt. `bash renderall.sh`, then `python3 mix.py` after rewriting level() and the chord section for this film (it names scenes and spoken words).
- Join: `ffmpeg -y -f concat -safe 0 -i list.txt -i audio/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart out/video.mp4`.
- thumb.js: 1280x720 PNG under 2 MB, at most 4 big words, one object, readable at 160 px wide, and it does not repeat the title.

## 6. Shorts (shorts/shorts.py)
Optional per Short: `hold` (seconds kept after the last word; lower it when the last frame shows the next scene) and `trim`. Write a config like shorts/cfg.json: two parts of the film that work alone, 25 to 55 s, starting with a hook and ending on a payoff. Segments are paragraph index ranges in timeline.json. `python3 shorts.py cfg.json`. Look at 4 frames of each.

## 7. Check before anything is scheduled
- Full decode without errors, length equals the timeline, -16 to -14 LUFS, peak under -1 dB, no silent stretch over 2.5 s.
- Look at 12 frames of the final file and at the thumbnail.
- Read the script against the notes once more, number by number. Nobody hears the audio before release, so also transcribe the final audio with a speech model if one can be installed, and compare it with the script.

## 8. Upload
- Branch `media` (`--depth 1 --branch media`), folder vNN: video.mp4, thumb.png, short1.mp4, short2.mp4. Files under 95 MB. Push, then use raw.githubusercontent.com links with the full commit hash, and check that size and sha256 match.
- Metricool createScheduledPost, brand 9268796, network youtube, time zone Europe/Athens, autoPublish true, privacy public, category EDUCATION, madeForKids false, isAiGeneratedContent true.
- First call getScheduledPosts for the next 60 days. The film goes to the first Saturday at 18:00 with no film on it. Its Shorts go to the Tuesday and the Thursday after it at 18:00 (type short, no thumbnail). Never two posts in one slot, never a second copy of a post. If three films are already waiting, make nothing and end.
- Title under 60 characters, true to the film. Description: two opening sentences, what it is about, chapters (first 0:00, each at least 10 s), sources, notes on own math. About 10 tags. Read the posts back with getScheduledPosts.

## 9. Close
Add the film to LOG.md on branch `tools`, update the ideas, improve this playbook when something went wrong, push. Tell the owner in Greek, in a few lines: title, date, the story in one sentence, a link to the film file, anything to check, and that he can stop it before that date by writing in the chat or deleting it in Metricool's calendar.
