# Deep analysis log (newest on top)

## 2027-01-02 17:50 JST - deep analysis 6 (short delta run, 6 h after #5: Metricool 3 brands TT/IG + public YT Shorts pages of all 3 channels + live game counters (abacus, in the browser) + cloud frame sheet Plink "NOT a blob" vs "day 1" + all 3 games played headless on the current main)
Method: built-in browser (pane hidden) for YouTube pages and counters only, one tab, no canvases; games headless in the cloud on the same files as the deploy (GitHub Pages host is blocked from the cloud shell). Metricool rows still end 01-01 (no new post synced since run 5) -> no new TT/IG numbers. YouTube Studio for Plink: 403 on this Google account (second account not signed in) -> public pages only. Part C not repeated (run 4 did it 24 h ago, nothing in this run's data asks for a new comparison). Books / stickers / goods: still not live (LINKS.md empty) - nothing to view as a buyer.

### Scorecard (numbers / monthly revenue signals / liking)
| IP | Numbers | Revenue signals | Liking |
|---|---|---|---|
| Gloamrun | YT Film 54 927 (926 at 18.5 h -> +1 in 6 h = burst over); Film 55 3 views at 40 min; re-cuts 0-2; TT/IG unchanged from run 5 | game: open 35 (+1), first-tap 5, night-1-start 13, n1-ask 0, night-1-done 0; notap-5s 14 vs auto-title 5 / auto-intro 4 / auto-start 3 (all since 12-31); no store live | unchanged |
| Ranta | YT all Shorts 0-5 (ep65 "No views"); IG/TT unchanged (ep63 TT 419, ep64 332) | rl open 10, first-tap 1 (no change) | TT 26 likes ep63/64 |
| Plink | YT "day 1" 865 (+1 in 6 h), "NOT a blob" No views at ~20 h; IG blob 30 / skip 78.6 %; TT blob 23 | pp new 21 (+1), tap1 4 (+1), tap-any2 2 (+1), left-b1 3; board-1 1 | unchanged |

### Findings
1. YouTube life of a Short is ~18-24 h for both Gloamrun and Plink: Film 54 926 -> 927 and Plink day1 864 -> 865 over the last 6 h; older Shorts flat for weeks. A day without a new film = ~0 new views. -> RUNBOOK_3D DATA RULE 6, Plink GOALS update (judge at 24 h).
2. Plink "NOT a blob" (pp_blob, 24 s): frame sheet shows 3 setup lines over a still board until ~8 s and the viewer's job only at 16 s - breaks all three parts of the 01-02 TALK rule, and got YouTube 0 views (~20 h), IG skip 78.6 %, TT 23 = worst of the week. Confirms the rule (clip was rendered before it).
3. Gloamrun game funnel: since 12-31, 14 page loads sat 5 s visible with no tap, but only 5 reached auto-title, which fires at 1.4 s of GAME time. Game time is dt capped at 0.05 s/frame, so on phones under 20 fps the title waits longer (5 fps = 5.6 s); frameless preview bots would also inflate notap-5s. Not provable from counts alone -> shipped a wall-clock fallback + a frame-rate diagnostic.
4. Ranta YouTube: still 0-5 on every Short (RUNBOOK zero-view rule already active; needs the owner's second Google account in Studio, as logged 01-01). No new Ranta numbers this run.
5. Fresh-eyes play (headless, no taps, 390x844) of the current main: Gloamrun title -> night 1 at 1.5 s, "How many steps?" at ~7 s, Rook answers, HIDE auto-starts; Plink demo paints, TAP TO PAINT moves below the board after the demo (today's 16:46 change works); Ranta zero-tap start reaches puzzle 1 at ~16 s. 0 page errors in all three.

### Shipped to live works
- Gloamrun game (TheHush index.html, commit b524f7f + GAME_DEVLOG): 2.2 s wall-clock fallback starts night 1 from a fresh-save title when no tap (same path as auto-title; new event auto-title-wall); notap-5s now also sends notap-5s-f0 / -flo / -fok (frames in the first 5 s) so the next run can tell slow phones from bots. Tested headless: normal fps unchanged (no double start, reaches n1-ask), simulated 5 fps starts night 1 at 2.2 s (was ~5.6 s), 0 errors, save key unchanged. Events added to tools/vr_collect.py (also auto-title, missing before).

### Rules added (future production)
- TheHush RUNBOOK_3D DATA RULE 6: YouTube life ~18-24 h; keep every 17:01 slot filled with a finished new film, never hold one back; judge films at 24 h vs 926.
- paintparade GOALS.md: 01-02 TALK rule kept, evidence added (NOT a blob 0 YT views), judge Plink Shorts at 24 h.
- Ranta: nothing new (no new data). No character look/personality change.

### Next run checks
gl notap-5s-f0/flo/fok and auto-title-wall (slow phones or bots?) - if flo is a real share, raise the dt cap for night 1; Film 55 at 24 h vs 926 and Studio stayed-to-watch vs 35.1 %; Plink next TALK/EPISODE at 24 h vs 300 YT; Ranta ep66+ TikTok vs 180 (R5).

## 2027-01-02 11:40 JST - deep analysis 5 (Metricool 3 brands x TT/IG/YT + YouTube Studio Hush (Film 54) + public YT pages of Hush/Plink + live game counters (abacus, read in the browser) + cloud frame/audio sheets of Plink TALK day1 vs nye, Ranta ep64 vs ep65, Plink EPISODE audio + Gloamrun night 1 played headless)
Method: built-in browser (pane hidden -> game timers throttled there, so play was judged headless with Playwright on the same files, then the deployed file was checked in the pane), one tab, no canvases left. Own videos: 18-frame sheets + 100 ms RMS with ffmpeg in the cloud from ranta-videos (zero PC GPU load). Metricool: rows still end 01-01 (no 01-02 post synced yet; YouTube rows end 12-29), so YouTube numbers came from Studio / public pages. Part C not repeated (run 4 did 3 top Shorts 18 h ago; no new comparable needed by this run's findings). Books / stickers / goods: still not live (launch_kit STATUS: owner upload pending) - nothing to view as a buyer, no dashboards.

### Scorecard (numbers / monthly revenue signals / liking)
| IP | Numbers | Revenue signals | Liking |
|---|---|---|---|
| Gloamrun | YT Film 54 926 views in 18.5 h (engaged 352, Shorts feed 97.6 %, stayed 35.1 %, avg 0:17 / 0:24); re-cuts Night 3/4 still 0; TT 65-97 (Five Steps N2 250 / 12 likes); IG Night 6 (Film 55) 178 / skip 30.5 % | game (cumulative): open 34, first-tap 5, night-1-start 13, n1-ask 0, night-1-done 0, src-yt 12; no store live | YT 5 likes on Film 54; IG 0-1, TT 1-12 |
| Ranta | IG ep64 410 / ep65 197 (~17 h); TT ep63 419, ep64 332 (26 likes each), ep65 88; YT channel 0-2 | rl open 10, first-tap 1, left-notap-s3 2 | TT 26 likes on ep63/64 = best of 3 IPs |
| Plink | YT "day 1 of 2027" 864 (channel best), other 12-29..01-01 Shorts 46-84; IG day1 110 / skip 70.7 % / avg 4.0 s (best since 12-24), "message for YOU" 10 / 90 %, "NOT a blob" 30; TT 23-152 | pp new 20, tap1 3, tap-any2 1 (the 01-01 fix fired once), left-b1 2 | IG likes 0-1, TT 0-5 |

### Findings
1. Gloamrun YouTube - CAUSE CONFIRMED: Film 54 (first new film since 12-25) = 926 views in 18.5 h vs 0-2 for every re-cut 12-26..01-01 -> the reach collapse was the missing new footage (GPU outage), not a channel throttle (DATA RULE 3 (c) threshold >= 300 / 48 h passed in 18 h). New weak point is the first second: 64.9 % swiped away, but those who stay watch 70 %.
2. Gloamrun game - NOBODY HAS EVER REACHED THE FIRST QUESTION: night-1-start 13, n1-ask 0, night-1-done 0; no-tap leavers 2 (<3 s) / 5 (3-10 s) / 3 (10-30 s). Headless fresh-eyes sheet: night 1 was 8.4 s of watching (title 1.4 s + intro 1.2 s + COUNT card 1.6 s + 3 slow steps, Hush small and far) before "How many steps?", and the ask then waited forever; HIDE / LIGHTS OUT cards never auto-started for watchers. With Film 54 now sending YouTube traffic (src-yt 12 of 34 opens) this is the biggest live leak. FIXED (see Shipped).
3. Plink - same TALK template, 13x apart on YouTube: day1 (15.5 s, one job line + board filling at 5 s) YT 864 / IG skip 70.7 % vs nye (26.9 s, 3 setup lines, grey board until 8 s) YT 66 / IG 90 %. Length + time-to-job is the visible difference. The chord bed (run 3) works in the 01-02 EPISODE renders (never below -38 dB in 0-6 s); the 12-31 TALK files still had -120 dB gaps (rendered before the fix).
4. Ranta - ep63/ep64 (problem ON Ranta at frame 0: steam on his glass, hat on his flame) are the only TikToks above 180 since 12-19 (419 / 332, 26 likes each); ep65 (boot BESIDE him, R4 warm ending applied) TT 88 / 6 likes. Early read -> test rule R5.
5. Games: Plink tap-any2 fired once (the 01-01 dead-tap fix reached one real player); Ranta 3 new opens, 0 new taps - left for the Ranta game run (traffic ~1/day).

### Shipped to live works
- Gloamrun game (TheHush index.html, commit d4683f1 + GAME_DEVLOG): fresh night 1 only (`n===1 && !SAVE.done.length`) - intro 0.5 s, COUNT card 0.6 s, first step 0.3-0.5 s, watcher gaps 0.6-0.75 s, Hush starts at scale 0.5 -> ask at ~6 s (was ~8.4 s); after 4.5 s without an answer ROOK HELPS answers and the night goes on; every night-1 beat card auto-starts after 2.4 s for non-tappers. New events n1-auto-ans / n1-watch-win (tools/vr_collect.py). Saves, replays and later nights unchanged. Tested headless 390x844 (watcher reaches ROOK HELPS -> HIDE with HOLD! hint -> assist -> LIGHTS OUT; tapper path; reload keeps the save; 0 page errors) and the deployed file confirmed live in the browser (new code served, loads, no page errors; the hidden pane throttles play timers).

### Rules added (future production)
- TheHush RUNBOOK_3D DATA RULE 5: new footage confirmed as the YouTube fix -> one NEW film every YouTube day, re-cuts never; face-first opener test raised to 2 of the next 4 films, judged by Studio stayed-to-watch vs 35.1 % and 24 h views vs 926.
- paintparade GOALS.md DATA RULE 01-02: TALK clips <= 16 s, the one job + board filling by 5.0 s (aim 1.0 s), max one setup line.
- TremenVR ranta/RUNBOOK.md R5: the cold/stuck thing sits ON Ranta at frame 0 (test 4 episodes vs TT 180).
- No character look/personality change (no data for one).

### Next run checks
Gloamrun n1-ask / n1-auto-ans / night-1-done / first-tap after Films 55-57 on YouTube; Film 55 (YT 01-02 17:01) and Film 57 Studio stayed-to-watch vs 35.1 %; Plink next TALK/EPISODE Shorts vs 300 YT / 72 % IG skip; Ranta ep66+ TikTok vs 180 (R5); whether 55/56 stay off consecutive YouTube days (DATA RULE 4).

## 2027-01-01 17:40 JST - deep analysis 4 (Metricool 3 brands x TT/IG/YT + public YT pages + 3 top Shorts FRAME + AUDIO in the browser + own films/episodes from ranta-videos in the cloud + games in the browser and headless)
Method: built-in browser (pane hidden -> game timers throttled; games judged by JS state + headless Playwright of the same files), one tab, canvases removed after each sheet. Own videos: 18-frame sheets + 100 ms RMS with ffmpeg in the cloud (Films 45/54/55/56, Ranta ep63/64) and a new pairwise template check (audio envelope + 2 fps picture corr, Films 43-56). Metricool has not synced any 01-01 post yet (rows end 12-31), so the numbers are those of run 3; this run spent its budget on Part C + content-level checks. YouTube Studio not reopened (read 6 h ago). Note: at the start of this run a localStorage.clear() ran on the ranta46.github.io origin in the browser pane (meant to give a fresh-player view) - it reset any game saves kept in that pane for Gloamrun / Plink / Ranta; later tests only removed the Plink test save.

### Scorecard (numbers / monthly revenue signals / liking)
| IP | Numbers | Revenue signals | Liking |
|---|---|---|---|
| Gloamrun | YT public: re-cuts 0-2 (Night 1-5 + Five Steps N2 = 0-1); Film 54 not on YouTube yet at 17:40 (queued 17:01); TT 65-92; IG 26-145 | game open 30 / first-tap 4 (cumulative), no store live | IG likes 0-1, TT 1-6 |
| Ranta | unchanged since run 3 (ep64 IG 374, TT ep63 417/26 likes); YT channel still 0-3 | rl open 7 / first-tap 1 | TT likes/view best of 3 IPs |
| Plink | YT public decays 513 -> 291 -> 201 -> 84 -> 46/67, 01-01 Short 'no views' yet; IG 5-118, skip 73.5-90.7 %; TT 44-141 | pp new 18 -> tap1 2 (11 %), the one 12-31 tapper left mid board 1 | IG likes 0-1, TT 0-5 |

### Findings
1. Plink game - DEAD TAPS (cause found at the content level): the tutorial says 'Tap anywhere to send a blob' and TAP TO PAINT sits on the picture, but after the first tap only the blob columns take taps; a naive picture-tapper (headless, 390x844) sent 1 blob and then 60 taps did nothing, with no hint pointing to the blobs. Matches the only new tapper of 12-31 (b1-tap3 -> b1-half -> left-b1). FIXED (see Shipped).
2. Gloamrun - TEMPLATE REPEAT in the stock: Films 55 (Red Mitten) and 56 (Thin Ice) are one template with a new prop - same shot list and cut times, audio envelope corr 0.87 / picture 0.62 = the closest pair of Films 43-56 (others <= 0.71 audio; 48->49 0.71 = Film 49 the weakest PC film of its week; 50/51 0.61/0.61 still 720/771 on YouTube). Both are queued for YouTube on consecutive days (01-02, 01-03) right after YouTube buried near-duplicate re-cuts. Risk, not proven -> a check + rule, not a block.
3. Gloamrun top works (Part C): 'Ovophobia: The Yolk Is Watching You' (35K in 1 day, 8 s) and a toothy-monster loop (1.1M, 10 s): creature face >= 60 % of frame 0 with eye contact, zero text, sustained low drone never below -22 dB, a new escalation every 1.5-2.5 s, loop. Ours: 25-28 s, wide still + 2-line burned hook at 0-1.5 s, Hush face at 2.0 s, a dip to -44..-48 dB at 1.6-1.7 s (Films 55/56). (Ideas only, nothing copied.)
4. Ranta top work (Part C): 'A Red Scarf, A Heart Full of Kindness' (264K, 16 s): the whole problem + helper in frame 0, no text, soft bed from 0.0 s, one warm colour enters a cold world at 8 s, ends on a warm lit house. Same search: dozens of 'cozy kindness story' Shorts at 0-300 views -> the genre look does not carry; the visible cold->warm change does. ep64 frame sheet: problem on screen at 0 s (good), payoff = Ranta's flame grows but the blue background never changes; ~1 s Lanternfold ident at the end (allowed).
5. Games (fresh eyes): Gloamrun title clear (PLAY big, Hush + 'STEP 1'), PLAY -> a second 'COUNT / TAP TO BEGIN' card (everyone who tapped reached night-1-start, so not a leak); Ranta title shows 'Mug is cold! Tap Ranta' + hand at 1 s + Play at 1.5 s (verified via sceneT/TN.pb in the live page); 0 console errors. Share meta (og:image/title/description) present on all three pages.
6. Books / stickers / goods: still not live (owner upload pending) - nothing to view as a buyer, no dashboards.

### Shipped to live works
- Plink! Paint Parade (paintparade index.html, commits e5c497c + devlog): on the tutorial board a tap above the blobs that hits nothing sends the most useful blob (front colour with the most exposed pixels, else a slot, else the best column) + Plink 'Yes! Or tap a blob below!' once after 3 taps; on later story boards a dead tap on the picture makes Plink say 'Tap a blob below!' once per board. New events tap-any2 / dead-tap (added to tools/vr_collect.py). Saves untouched (flags S.ta2 / S.dt1 only). Tested headless (naive tapper clears board 1 in ~4.5 s instead of sticking at 1 blob; board 2 pointer + column play; returning reload; 0 page errors) and on the DEPLOYED page in the browser (picture taps sent 3 blobs, the bubble showed, only a benign navigator.vibrate notice).

### Rules added (future production)
- TheHush RUNBOOK_3D DATA RULE 4: (a) `film3d/similarity.py NEW LAST_POSTED` before every YouTube post; exit 1 (audio >= 0.75 or picture >= 0.65) = never on consecutive YouTube days - applies now to Films 55/56; Film 57 must change opener shot, camera order and score bed. (b) test in 1 of the next 4 films: frame 0 = Hush face close into the lens, hook to the caption, no dip below -30 dB in 0-3 s; judge IG skip vs 33.6-49.5 %, TT vs 250.
- TremenVR ranta/RUNBOOK.md R4: the payoff changes the background from cold to warm (windows/snow/house light up) and holds >= 1.5 s; keep R2 frame 0. Test IG views of the next 4 episodes vs median 143.
- paintparade ip/PLINK_GAME_DESIGN.md: NO DEAD TAPS on boards 1-2 of any chapter/mode.
- No character look/personality change (no data for one).

### Next run checks
Film 54 YouTube views at 48 h (>= 300 = GPU-outage cause); whether Films 55/56 went out on consecutive YouTube days and their views; pp tap-any2 / dead-tap / ch1-board-1 vs tap1 and left-b1; ep65+ IG (R3/R4); first Plink clip with the chord bed (RMS no -120 dB in 0-5 s).

## 2027-01-01 11:40 JST - deep analysis 3 (Metricool 3 brands x TT/IG/YT + YouTube Studio Hush + public YT pages + cloud frame/audio sheets + 1 top Short in the browser + games headless)
Method: frame sheets (same 18 timestamps, 9 columns) and 100 ms RMS made in the cloud with ffmpeg from the posted mp4s in ranta-videos (zero PC GPU load). Browser pane (hidden) used only for YouTube Studio (Hush), the public Shorts pages of Ranta and Paint Parade, and one top Short (canvas removed after). Studio for Ranta/Paint Parade = 403 on this account (second Google account not switched). Games played headless (Playwright) from the repos = the deployed main branch (github.io is not reachable from the cloud). Part C: only one top Short this run (Plink niche); Hush/Ranta top works left to the daily research runs.

### Scorecard (numbers / monthly revenue signals / liking)
| IP | Numbers (12-24..01-01) | Revenue signals | Liking |
|---|---|---|---|
| Gloamrun | YT Studio: re-cuts 12-28..12-31 = 0-2 views (Night 3/4 re-cuts 0); TT 65-92 flat (incl. new Film 54 = 70 in <16 h); IG 26-145, skip 37-46 % (was 28-30 % on 12-26/27) | game: cumulative open 28 / first-tap 3; 12-31 +2 opens, +1 tap; no store live | IG likes 0-1, TT 1-6 |
| Ranta | YT public page: ep59-64 = 0-3 views (dead since Halloween); TT ep63 thermos 417 (26 likes) = best since 12-24, others 71-180; IG ep64 374 at <1 day, ep59 1,151 still the Dec high | rl: 1 open/day, 0 taps (left-notap-s3); no store live | TT likes/view up to 6 % (best of 3 IPs) |
| Plink | YT public: 45-291 on Talk/NY Shorts (only IP whose YT still distributes); TT 44-158; IG skip 64.9-91.8 %, avg watch 1.5-3.5 s | pp: 2 new/day, 1 tap1, left mid-board 1; no store live | IG likes ~0, TT 0-5, 0 comments on open asks |

### Findings
1. Plink - WHY viewers leave in 3 s: DEAD AIR + A STILL SCREEN. 100 ms RMS: TALK nye (12-31, IG skip 80 %, 1.6 s avg watch) and BLOB (01-01) drop to digital silence (-120 dB) at ~1.9 s and ~2.3 s, right between the first two lines, while the game window stays grey and still for 0-7.4 s and Plink holds one pose 2-8 s (only the bubble text changes). Best reel of the period, plink_story_b ("49 grey pixels", skip 64.9 %): board popping, score climbing from frame 0, audio never below -20 dB in 0-5 s. Worst, plink_flash_reveal (91.8 %): washed-out finished board at 0 s, then a dark "10 SECONDS EARLIER" card at 1.5 s. Cause in code: plinktalk's music = sparse beat ticks (cut.soundtrack), nothing sustained, and grey beats have no pops.
2. Plink top work (Part C): "Hungry Blob's Matcha Feast" (YouTube Short, 9.5M, 10 s): the blob fills ~80 % of the frame, lifts the cake to camera at 1.5 s, crisp eating hits every 1-2.5 s, no text, no talk, last frame = first frame (loop). In the same search, "Meet <name>! the little blob" intro Shorts got 1-29 views -> an intro/message premise is not a hook; an action is. (Idea only; nothing copied.)
3. Ranta: ep64 is the first episode with R1 (no end cards) + R2 (no fade-in, opens at -16 dB) - IG 374 in <1 day vs ep63 145 (old template, 4 s of cards); early, judge 01-03. ep63 still won TikTok (417 / 26 likes) with a warm gag ON Ranta (steam fogs his glass). YouTube Ranta is dead at channel level (0-3 per Short for ~2 months); the YouTube AI-content flag is ruled out as the cause (Gloamrun has the same flag and got 700-1,000 per Short in December).
4. Gloamrun: the 12-31 re-cut rules are working as written (Night 5 re-cut kept off YouTube/TikTok on 01-01). Re-cuts are now fading on Instagram too (skip 37-46 % vs 28-30 %, avg watch 6.8-8.6 s vs 13 s). Film 54 (first new film since 12-25, GPU back 12-31 17:08) = the test of the GPU-outage cause on YouTube 01-01 17:01. Frame sheet: Hush fills the frame by 0.5 s (passes), frame 0 tiny far Hush, 0.7 s brand card at the end.
5. Games (fresh eyes, headless, 390x844): Gloamrun title -> auto Night 1 at 1.4 s -> "How many steps? Tap 3!" with hand by ~8 s (the dark frames at 5-7 s are the mechanic: it only steps in the dark); Plink "TAP TO PAINT!" at 1 s, first reward (combo + score) within 2-3 taps, board cleared in ~10 s, reward screen with Next / Share / Save; Ranta title + "Tap Ranta" hand at 1 s, Play button at 1.5 s. 0 console errors on all three. No confusion point or dead end found in the first minute; the bottleneck is traffic (1-2 visitors/day), so no game change this run.
6. Books / stickers / goods: still not live (launch_kit STATUS: owner upload pending) - nothing to view as a buyer, no dashboards.

### Shipped
- Production (affects every future Plink Talk/Blob clip, incl. already-written variants): paintparade marketing/plinktalk.py - soft sustained chord bed (~-32 dB, same chords/tempo as the soundtrack, ducked under the voice, faded by "hush" beats, 30 ms crossfades = no clicks). Tested numerically (bed alone -34.5..-28.8 dB per 100 ms, max sample step 0.004); a full test render could not run in the cloud (voice engine/model not installed here), py_compile OK.
- Live works: none this run (see finding 5).

### Rules added (future production)
- paintparade GOALS.md DATA RULE 01-01: (1) no dead air, a sound event every <= 1.0 s in 0-5 s; (2) the game window is popping by 1.0 s, Plink changes pose every <= 1.5 s in 0-6 s; (3) no text/time-jump card in the first 3 s. Test IG skip <= 70 % on 3 of the next 6. + marketing/RUNBOOK.md note.
- TremenVR ranta/RUNBOOK.md R3: keep R1/R2, judge on IG + TikTok (not YouTube), one warm gag on Ranta per episode; owner to open Ranta's YouTube Studio for the next run.
- TheHush RUNBOOK_3D DATA RULE 3: re-cuts max 1/day and IG-side only; Film 54 YouTube test with a 48 h threshold (>= 300 = GPU-outage cause confirmed).
- No character look/personality change (no data for one).

### Next run checks
Film 54 YouTube views/impressions (Studio); ep64-66 IG skip vs 40 %; first Plink clip rendered with the chord bed (RMS must show no -120 dB in 0-5 s) and its IG skip; BLOB 01-01 21:40 result for the frame-0 rule.

## 2026-12-31 17:40 JST - deep analysis 2 (Metricool all 3 brands x IG/TT/YT + local frame/audio sheets + games)
Method note: the built-in browser pane was HIDDEN, so games/videos in it run throttled (timers froze mid-tutorial = false bugs). Frame + audio sheets were made in the cloud with ffmpeg from the posted mp4s in ranta-videos (same 18 timestamps, 9 columns, 100 ms RMS), games played headless (Playwright) from the repos. Zero load on the PC GPU. YouTube Studio not re-read (read this morning). Part C (top works) skipped this run; the daily research runs cover it.

### Scorecard (numbers / revenue signals / liking)
| IP | Numbers (Dec, Metricool) | Revenue signals | Liking |
|---|---|---|---|
| Gloamrun | YT ~670-1,180/short until 12-25, then 0-312; TT ~250 median -> ~80 since 12-26; IG 52-361 (hits 919-1,448 were 12-12/14/18) | game opens 0-12/day, first-tap 0 on 12-28..30; books not live yet | likes 0-4/post IG, 1-9 TT; comments ~1 (ours) |
| Ranta | YT 0-6 every short (since Halloween); TT flat 132-237; IG bimodal 7 x 1,090-1,230 vs 105-490, no hit since 12-26 | rl opens 0-2/day, first-tap 0; books not live | TT likes 3-17/post (best of the 3 IPs per view); IG 0-22 |
| Plink | YT: Plink-talk shorts 158-513, gameplay 0-4; TT 37-344; IG 30-607 with SKIP 58-95 % on every reel | pp new 1-2/day, tap1 0 (ua-bot seen); no store | likes ~0 IG, 0-7 TT |

### Findings
1. Gloamrun: the drop after 12-25 is on TikTok too (median ~250 -> ~80) = consistent with the GPU outage -> re-cuts cause found at 16:50. IG is mixed, so re-cuts can still go there. Frame sheets: Film 45 (IG 1,234) opens on scale + loud hit at 0.6 s + Hush face > 1/2 frame by 3 s; Film 53 (IG 109, 49 % skip) opens on a small dim framed eye.
2. Ranta: the 12-31 'no static end card' rule was written into paintparade/ranta/DESIGN.md (the GAME doc), not the video run's TremenVR ranta/RUNBOOK.md - ep60-63 still end on 3.7 s of RANTA/episode cards (18-20 % of the video). ep59 (1,151) and ep60 (138) have byte-identical-looking first 5 s (same RMS curve, same poses): the opener is a template with a fade-in from -40 dB; ep50 (best skip 24.9 %) opens in motion.
3. Plink: worst first 3 s of the three IPs - IG skip 58-95 %, avg watch 1.4-4.4 s on all 37 reels. 'Plink's number 1 wish' frame 0 = full game board with tiny Plink. Today's TALK format makes Plink big (good) but frame 0 has a sleepy face and no bubble until 0.5 s.
4. Games (headless): Gloamrun title -> PLAY -> 'How many steps? Tap 3!' by 8 s even with no tap (fine). Plink 'TAP TO PAINT!' at 1 s (fine). Ranta title showed its Play button only after the self-playing demo (~5-7 s) while data shows leavers at 3-10 s (left-notap-s10).
5. Books/stickers: none live yet (owner upload pending per launch_kit) - nothing to look at as a buyer; no dashboards.

### Shipped to live works
- Ranta's Lantern House (paintparade/ranta): Play button from 1.5 s on the title; early tap starts the story at once; demo/tap-Ranta paths unchanged; new events title-play-early-view/-tap (added to tools/vr_collect.py). Tested headless (4 paths), saves untouched. Deployed page checked in the built-in browser: new code live, 0 console errors (pane hidden -> rAF ran at ~1/10 speed, sceneT 0.59 after 7 s, so the timed button was judged from the headless run of the same file).

### Rules added (future production)
- TremenVR ranta/RUNBOOK.md: R1 no RANTA/episode cards (story to the end, keep the 1.0 s ident), R2 frame 0 in motion + sound hit <= 0.3 s, first 3 s differ per episode; note on IG bimodality (gag-on-Ranta disproved by ep60).
- paintparade GOALS.md: Plink frame 0 = face >= 1/3, eyes wide/mouth open, bubble already on, sound <= 0.2 s; test IG skip <= 60 %.
- TheHush RUNBOOK_3D 'Current rules': DATA RULE 2 - re-cuts skip TikTok as well as YouTube; Hush face >= 1/2 width by 3 s, never open on a small framed object.
- paintparade/ranta/DESIGN.md: pointer that the video rule lives in the Ranta RUNBOOK.
- No character look/personality change.

## 2026-12-31 - first run with real data (YouTube Studio + public pages + frame sheets)

### UPDATE 2026-12-31 16:50 - likely cause of the Hush drop FOUND
The PC Blender GPU broke mid-render on 12-25 15:44 (film 54, frames 228-544 empty) and has stayed broken (every PC run since logs "GPU still broken, waiting for Blender reopen"). No new film since film 53 (posted 12-25). From 12-26 the posting task could only re-cut footage from films already posted -> YouTube saw near-duplicate uploads -> 0 impressions. Timeline matches exactly (good until 12-25, collapse from 12-26).
Fix: owner restarts Blender (pending). Rule added to RUNBOOK: never post a re-cut of already-posted footage to YouTube Shorts.

### Biggest finding: YouTube Shorts distribution collapsed on all three channels
YouTube is not even testing most new Shorts (0 impressions, not "swiped away").
- Rook/Hush (Studio, read 2026-12-31): Dec 14-25 Shorts got 180-1,130 views each (typical ~670).
  Since Dec 26: 0, 2, 0, 360, 0, 2, 0, 0 views. (CORRECTION: the Hush channel has posted 2 Shorts/day since Nov 27, including the good Dec 14-25 period, so posting frequency did NOT change on Dec 26.) "Stop or go" (Dec 27): 0 views, 0 unique viewers, no traffic source at all. No notices or restrictions on any video.
- Ranta (public page): 3 Halloween Shorts "...lost its light" got 1.2K-1.6K. The ~35 Shorts after them: 0-6 views each.
- Paint Parade (public page): gameplay-recording Shorts ("The rows got me on board 6", "So satisfying"): 0-4 views. Character Shorts where Plink talks to the viewer ("How did Plink end up here?" 513, "Plink ranks his 6 best friends" 291, "Plink picked YOU to help" 200): the only ones that get views.

### Frame comparison (Ranta)
- WIN "A falling jellyfish loses its light" (1.6K, 29.5s): one continuous story to 23s - jellyfish dims, Ranta tilts and gives its flame (12-14s), pink glow payoff (18-20s); only ~1 static title card at the end.
- LOSE "Why is this thermos hanging up there?" (0, 20.0s): story ends at ~14s, then 16-20s is static cards (RANTA title, episode card, LANTERNFOLD logo) = 30% of the video is dead screen, and the loop restarts from a logo. Caption text is tiny.

### Hypotheses to test (in priority order)
1. Cause of the Hush drop after Dec 25 is still unknown (cadence was unchanged). Candidates to check next run: changes made around Dec 25-27 in RUNBOOK 'Current rules' (Night-series format, title template, voice, end cards), near-identical titles/frames. Do NOT cut cadence without evidence.
2. Static end cards kill completion and loop rate, which lowers future tests. Test: no static end card; last frame flows into the first frame.
3. Plink: gameplay screen recordings are not watched; character-led stories are.
