# Legal pages (PLAN X5) - DRAFTS for the owner to review
Written by Claude 2026-12-24 from what the games actually do today (checked in the code, not guessed):
- saves: localStorage only (Paint Parade `pp2`, Lantern House `rl1`, Gloamrun its save key); no accounts, no cookies set by us
- stats: anonymous event counters - Abacus (abacus.jasoncameron.dev, namespace tremenvr-play, keys pp.v1.* / rl.v1.* / gl.v1.*) in all 3 games; GoatCounter (thehush.goatcounter.com) in Paint Parade
- hosting: GitHub Pages; fonts self-hosted (Fredoka, OFL); Gloamrun share = the device's own share sheet
- no ads, no IAP, no chat, no user content upload
Not legal advice. These are drafts so launch day is fast; the owner (with a guardian while under 18) decides and publishes.

| file | use |
|---|---|
| privacy_policy_en.md / privacy_policy_ja.md | one policy for all 3 games; Google Play / itch / CrazyGames ask for a privacy URL |
| terms_en.md / terms_ja.md | terms of use incl. a "videos and fan art welcome" section (helps creators stream us) |
| html/privacy.html, html/terms.html | same texts, EN + JA on one page, ready to host (build: python3 build_html.py) |

## Before you publish (OWNER)
1. Fill every [[...]]: operator name (guardian while under 18), studio e-mail, date, court, e-mail retention period.
2. Re-check the code facts above are still true (Claude re-checks on launch day: grep for fetch/localStorage/goatcounter/abacus).
3. Host: copy html/ into the paintparade repo (e.g. https://ranta46.github.io/paintparade/privacy.html) and link it from each game's menu + store pages.
4. Google Play "Data safety" answers today: data collected = none linked to the user; "App activity: other actions" only as anonymous counts - re-check at submission.

## MUST update before these go live (Claude does it in the same change)
- ads (ad network = data collection, consent banner for EU, ad-ID disclosure, COPPA "child-directed" setting)
- in-app purchases (payment provider, refunds, Japanese 特定商取引法に基づく表記 page needed for direct sales)
- accounts / cloud saves / leaderboards with names / any chat
- any new analytics service or change of the counters
