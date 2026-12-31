# Deep analysis log (newest on top)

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
