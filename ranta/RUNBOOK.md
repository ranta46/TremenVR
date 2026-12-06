# Ranta daily run (cloud only, never the PC) - from 2026-12-06
One new episode per day -> posted 18:43 JST to every connected network of Metricool brand "ranta" (blogId 7113179).
Files: ranta/CANON.md (read all), LEARNINGS.md, references.md, ip_scorecard.md, story_log.json, episodes.json, hypotheses.json,
ranta_engine.py, ranta_sound.py, build.py, episodes/ (ep16 = the best old episode, ep38 = latest; code style reference).
Build: python3 build.py episodes/epNN.py --check / --preview 0,1,2,... / full build -> out/ (16x9, 9x16, poster, meta).
Videos: ranta-videos repo, path ranta/ranta_epNN_9x16.mp4 (crf 27, 128k aac). Use the commit-sha raw URL.
Never change ranta_engine.py drawing of Ranta or the canon rules except through CANON.md's "Claude evolves" section.
