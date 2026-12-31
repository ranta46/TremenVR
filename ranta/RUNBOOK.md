# Ranta daily run (cloud only, never the PC) - from 2026-12-06
One new episode per day -> posted 18:43 JST to every connected network of Metricool brand "ranta" (blogId 7113179).
Files: ranta/CANON.md (read all), LEARNINGS.md, references.md, ip_scorecard.md, story_log.json, episodes.json, hypotheses.json,
ranta_engine.py, ranta_sound.py, build.py, episodes/ (ep16 = the best old episode, ep38 = latest; code style reference).
Build: python3 build.py episodes/epNN.py --check / --preview 0,1,2,... / full build -> out/ (16x9, 9x16, poster, meta).
Videos: ranta-videos repo, path ranta/ranta_epNN_9x16.mp4 (crf 27, 128k aac). Use the commit-sha raw URL.
Never change ranta_engine.py drawing of Ranta or the canon rules except through CANON.md's "Claude evolves" section.

## YOUTUBE ZERO-VIEW RULE (added 2026-12-18, owner: "obsess over results")
Fact on 12-18: Ranta YouTube Shorts 12-06..12-15 got 0-6 views each, 7 subscribers flat, while Hush on the same settings gets 800-1,100 per short.
This is distribution, not story quality alone: YouTube is barely showing the shorts. Never call it "data lag" after 48 h.
Every run, read YTVP06 for the last 7 Ranta shorts. While the median stays under 20 views, change ONE thing per day on the YouTube post only (own createScheduledPost), in this order, and log it in ip_scorecard.md:
 1. Title = curiosity hook only + " #shorts" (no "Ranta Ep.N", no other hashtags); description 1 plain sentence, no URL.
 2. Hook in the first 0.5 s: open on the most surprising frame (cold open from the peak), not the calm meeting.
 3. Time 12:xx JST instead of 18:43, category ENTERTAINMENT.
 4. Length test: 12-15 s micro cut (microclip.py) instead of the full episode.
Keep any change that lifts the median above 20. If all 4 fail, report to the owner in Japanese (conclusion first) that the channel looks limited and ask them to check YouTube Studio (Content > Restrictions, Settings > Channel > Feature eligibility).

## CURRENT RULES FROM DEEP ANALYSIS (read every run; newest first)
- 2026-12-31 R1 NO STATIC CARDS AT THE END (moved here from paintparade/ranta/DESIGN.md, where this video run never read it). Evidence: ep59/60/63 frame sheets: 16.0-19.7 s of ep63 (20.0 s) = RANTA title card + episode card on black = 18-20 % dead screen; YouTube Ranta Shorts ep39-63 got 0-6 views each, IG skip 34-51 % on the non-hits. Rule: the story (THE SHARE + payoff) runs to the end; no RANTA title card, no episode card. Episode name + "Who is next? A or B" go in the caption and as small text over the last 2 s of MOVING footage. Keep the 1.0 s Lanternfold ident unchanged (owner rule), nothing else static. Test: next 6 episodes' IG skip rate and avg watch vs ep58-63 (median skip 38.8 %, avg watch 7.2 s).
  Implemented 2026-12-31 (ep64): set END_CARD = False and END_TEXT = ("Who is next?",) in the episode; DUR = story only (engine + build.py support it). Default for all episodes from ep64.
- 2026-12-31 R2 SECOND 0 IS NOT THE TEMPLATE. Evidence: ep59 (IG 1,151) and ep60 (IG 138) have the SAME audio for the first 5 s (identical 100 ms RMS curve: fade-in from -40 dB, first hit at 2.5 s) and the same Ranta pose 0-3 s; ep50 (IG 1,196, skip 24.9 %, best skip of December) opens with the scarf already flying through the frame. Rule: frame 0 shows the partner's problem IN MOTION (falling, sliding, shaking), a sound hit (bonk/whoosh/squeak, >= -16 dB) inside the first 0.3 s, no fade-in; the first 3 s must differ from the previous episode (pose, camera, partner position). Test: IG skip rate <= 35 % on 3 of the next 6.
  Found 2026-12-31: ranta_sound.Score.write() had a 1.0 s fade-in on EVERY episode (frame-0 peak -25 dB). Removed (0.01 s); ep64 frame-0 peak -9.6 dB. Check with: ffmpeg -t 0.3 -i out/<v>.mp4 -af volumedetect -f null -
- 2026-12-31 NOTE (not a rule): IG is bimodal - 7 of 24 December reels got 1,090-1,230 views, the rest 105-490; no hit since ep59 (12-26). Gag-on-Ranta alone does not explain it (ep60 donut lands on his head at 6 s = 138 views). Next deep analysis: compare caption first line + posting minute of hits vs misses.

## LANTERNFOLD STUDIO (from 2026-12-07, owner approved)
Ranta is a Lanternfold Studio original (shared studio of all our IPs; channels stay separate).
- build.py brands every output with lanternfold.py: small lantern watermark + 1.0 s ident at the end. Never change it.
- ranta_engine.draw_egg hides one tiny folded-paper lantern in every episode (position seeded by EP_NO; set EGG_POS to choose).
  Make sure it is inside the vertical frame for >= 1.5 s; log its place in story_log. Reply when a fan finds it; never reveal it first.
- Captions end with "A Lanternfold Studio original." (+ #lanternfold), after the episode's own hook.
- Review: compare completion / loop rate with the weeks before 2026-12-07; if the ident clearly hurts, shorten it (keep the chime).

## SPREAD ENGINE (from 2026-12-10, owner's order: one scene / one word spreads - build systems for it)
S1 SIGNATURE (fixed forever): "THE SHARE" - at the peak Ranta touches its flame to the partner's and a small spark jumps across,
   with the same 2-note "ting-ting" every episode (ranta_sound Score.share_ting(t)), and the end card says "Glow on." Ranta never speaks; this gesture + sound is
   its line. Hashtag #glowon on every post. Comment ritual: "Type GLOW to pass it on."
S2 THE MOMENT: every episode sets MOMENT = (t0, t1, "1-4 easy words") on its 3-6 s zero-context beat (usually THE SHARE or the
   funniest beat). build.py then also makes out/ranta_epNN_moment.mp4 (clean, same sound, the word big, loops).
S3 POST THE MOMENT 2 days later on X, Threads, Bluesky, Pinterest, FB/IG Stories (+ TikTok/YT/IG only within the +-2 h /
   max-4-a-day rule). Text: the word + "Full episode on our page." + #glowon.
S4 Captions end with the ritual comment; first comment too where Metricool allows it.
S5 Weekly 6-10 s "sound" post of THE SHARE ting + music: "Use this sound when you help a friend."
S6 Trend jack: at least one episode a week uses a live short-format trend (format only, never copied material).
S7 Spread score in ip_scorecard.md: (shares + saves) / views and comments / views per post; repeat and escalate the week's best.

## Game tie-in (2026-12-23, Ranta's Lantern House M1 is playable)
G1 The game's 10 friends (Mug, Mitten, Cookie, Teacup, Snow Globe, Scarf, Teddy, Rice Cake, Bell, Teapot; chapter 2 since 12-24: Sock, Bauble, Bun, Slipper, Music Box; chapter 3-4: Clock, Book, Key, Pinecone, Candy Cane, Snow Boot, Wool Hat, Jam Jar) are canon partners: when an episode uses one, draw it in the same look as the game (cozy thing with a face) and say in the caption "Ranta's friend <name> lives in the Lantern House."
G2 Every post's caption ends with the line: "Play: ranta46.github.io/paintparade/ranta" (links with ?s=<network> where a link is clickable: yt, tt, ig, th, bs, fb, pin, x).
G3 (2026-12-24) The game can now make a 6 s 9:16 'house lights up' movie (Share -> Make a little movie): friends go from icy to warm one by one, Ranta's flame dips to 0.32 and comes back 1.35. Same grammar as the shorts; when a short ends on the house, use the same order (cold shelf -> light passes -> warm shelf) so viewers recognise the game.
G5 (2026-12-25) Chapter 12 friends Kettle, Candle, Donut, Rubber Duck (all cozy winter objects = partner rule) are canon partners like G1; a short with one of them may end on 'Play: ranta46.github.io/paintparade/ranta' + 'Find <name> in Chapter 12.'
G6 (2026-12-25) Chapter 13 friends Cupcake, Thermos, Jelly, Rice Ball (fan-vote pool, cozy winter objects) and Big Bear (big, gentle, cold because its coat lost a big red button) are canon partners like G1; the BIG BUTTON beat (press a coat button, the tiles next to it turn) and 'give back the button' are good short hooks; end on 'Play: ranta46.github.io/paintparade/ranta'.
G7 (2026-12-25) Chapter 14 friends Pancake, Muffin, Soup Pot, Ice Cream (fan-vote winners, cozy winter food) and Big Ship (a blue ship stuck in the sea ice; warm = lit portholes, smoke, 'Toot, toot!') are canon partners like G1; the DRIFT beat (turn a ship's wheel, the ice row slides) and the little compass that points north (ch15 hook) can be used in shorts. End on 'Play: ranta46.github.io/paintparade/ranta'.
G7 (2026-12-25) Winter visitor Ice Lantern (a little lantern made of ice from the far north; blue-white flame when warm; it is NOT Ranta and never replaces Ranta) is in the game Dec 25 - Jan 7 only: a short with Ice Lantern as the cold partner may end on "Play: ranta46.github.io/paintparade/ranta" + "Ice Lantern is here until Jan 7."
G8 (2026-12-26) Chapter 15 friends Waffle, Marshmallow, Lollipop, Pretzel (fan-vote pool, cozy winter sweets) and Ice House (a small dome house of ice blocks in the far north; warm = blue-white windows, twinkling icicles) are canon partners like G1. Ice Lantern lives in the Ice House (it is NOT Ranta). The COLD beat (in the far north light gets weak; little ice lamps make it strong again) fits a short: Ranta's glow fades in the cold, an ice lamp lights, the glow goes on. End such a short with 'Play: ranta46.github.io/paintparade/ranta' + 'Find the Ice House in Chapter 15.'
G4 (2026-12-25) The game has a weekly vote 'Who should Ranta help next?' (3 cold objects per week: wk of 12-21 Cupcake / Ice Cream / Thermos; then Jelly / Little Pie / Toast; Rice Ball / Pudding / Popsicle; Lunch Box / Egg / Noodle Bowl - since 12-25 Donut, Candle, Kettle, Rubber Duck are game friends, chapter 12). When play_data works.rl has vote-<id> counts, prefer the top-voted object as a short's partner and say in the caption "You voted, Ranta came!" (A1). Any day: a short may end with "Who is next? Vote in the game."
G9 (2026-12-26) Game "Snow Month" set (Dec 26 - Jan 31): players earn a Blue scarf for Ranta, a snowflake garland and warm red mittens by winning puzzles. The scarf is an optional game cosmetic only: CANON Ranta in shorts stays WITHOUT a scarf (no canon change). Shorts may show the red mittens as a cozy partner and end with "Play: ranta46.github.io/paintparade/ranta".
G10 (2026-12-28) Friend landing link: when the short's cold partner is a game friend, every CLICKABLE play link (Threads, Bluesky, X, Facebook, Pinterest, YouTube description, IG first comment/bio) uses ranta46.github.io/paintparade/ranta/?f=<id>&s=<network> so the game opens on that same cold friend ('<Name> is cold! Tap Ranta'). Ids: mug mitten cookie teacup globe scarf teddy cake bell teapot sock bauble bun slipper cane boot ltree snowman sled cloud flake kettle candle donut duck cupcake pancake icecream marsh icehouse (full list = FR ids in paintparade/ranta/index.html). Caption text line G2 stays 'Play: ranta46.github.io/paintparade/ranta'. Tracked as rl land-f-<id>.
G11 (2026-12-28) Chapter 16 friends Croissant (?f=croissant), Gingerbread Man (?f=gman), Dumpling (?f=dumpling), Honey Pot (?f=honey) - the winners of the fan-vote pool, cozy warm winter foods - and Big Lantern (?f=biglamp; a very old, big square lantern on a mountain top with a green-gray roof; it is NOT Ranta and never replaces Ranta; warm = it lights the stars) are canon partners like G8. A short with one of them stuck/cold ends with "Play: ranta46.github.io/paintparade/ranta" and its clickable link uses ?f=<id>&s=<network> (G10). New vote pool: Sweet Potato, Little Orange, Chestnut, Tea Bag, Little Pie, Toast, Pudding, Popsicle, Lunch Box, Egg, Noodle Bowl.
