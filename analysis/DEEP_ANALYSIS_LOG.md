# Deep analysis log (newest on top)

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
