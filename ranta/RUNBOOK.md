# Ranta daily run (cloud only, never the PC) - from 2026-12-06
One new episode per day -> posted 18:43 JST to every connected network of Metricool brand "ranta" (blogId 7113179).
Files: ranta/CANON.md (read all), LEARNINGS.md, references.md, ip_scorecard.md, story_log.json, episodes.json, hypotheses.json,
ranta_engine.py, ranta_sound.py, build.py, episodes/ (ep16 = the best old episode, ep38 = latest; code style reference).
Build: python3 build.py episodes/epNN.py --check / --preview 0,1,2,... / full build -> out/ (16x9, 9x16, poster, meta).
Videos: ranta-videos repo, path ranta/ranta_epNN_9x16.mp4 (crf 27, 128k aac). Use the commit-sha raw URL.
Never change ranta_engine.py drawing of Ranta or the canon rules except through CANON.md's "Claude evolves" section.

## LANTERNFOLD STUDIO (from 2026-12-07, owner approved)
Ranta is a Lanternfold Studio original (shared studio of all our IPs; channels stay separate).
- build.py brands every output with lanternfold.py: small lantern watermark + 1.0 s ident at the end. Never change it.
- ranta_engine.draw_egg hides one tiny folded-paper lantern in every episode (position seeded by EP_NO; set EGG_POS to choose).
  Make sure it is inside the vertical frame for >= 1.5 s; log its place in story_log. Reply when a fan finds it; never reveal it first.
- Captions end with "A Lanternfold Studio original." (+ #lanternfold), after the episode's own hook.
- Review: compare completion / loop rate with the weeks before 2026-12-07; if the ident clearly hurts, shorten it (keep the chime).
