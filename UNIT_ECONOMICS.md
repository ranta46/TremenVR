# Unit economics + in-game purchase funnel (owner order 2026-12-23)

> TOP RULE: read CUSTOMER_VALUE.md first. The purpose of everything here is to maximise the customer's experience value; the items below are means, not the goal.
Owner: "In future I want a clear reason to pay for game ads. Make each game's own purchase path strong."
Every game dev task reads this file. Goal: before any ad money is spent, each game can show on its own data:
  predicted LTV per install  >=  CPI / 0.5   (rule of thumb from 2026 benchmarks: CPI should be 30-70% of projected LTV)
If that is not true, the fix is the game (retention, offers), never more ad money.

## 1. The numbers we must be able to compute per game (cohort by first-open day)
- D1, D7, D30 retention (ret-d1, ret-w1, ret-m1 events).
- Payer conversion = buyers / installs; ARPPU; ARPDAU = (IAP + ad revenue) / DAU.
- Rewarded-ad views per DAU (ad-done) x eCPM estimate.
- LTV(D7), LTV(D30), predicted LTV(D60/D90) = ARPDAU x sum of retention curve.
- Funnel to first purchase: open -> core loop done -> chapter 1 done -> shop-open -> offer-view -> offer-tap -> purchase.
2026 reference points (casual puzzle; check again before deciding): Tier-1 CPI iOS $2.50-6.00 / Android $1.20-3.00; payer conversion >2% strong, 3-5% top; ARPDAU health floor >$0.15 (ads) / >$0.30 (IAP); casual hybrid D7 ROAS 25-50%, D90 90-140%; casual puzzle Android retention D1 28-32%, D7 9-12%.

## 2. Shared monetization events (all games, abacus keys <game>.v1.<event>)
shop-open, offer-view-<id>, offer-tap-<id>, price-<tier>-tap, ad-want-<place>, ad-done-<place>, buy-intent-<id>, buy-<id> (later, real),
plus cohort keys: open, core-done, ch1-done, ret-d1, ret-w1, ret-m1.
Until the owner has payment/ad accounts: offers are shown honestly as "Coming soon - tap to get it first" (fake-door test).
A tap records buy-intent with the price shown. Never take money, never pretend a purchase happened, never mislead.
This gives intent-to-pay rates per offer and price BEFORE launch.

## Prices: follow PRICING.md (intent tests with rotated price tiers before real money).

## 3. The offer ladder (every game; fair, no pay-to-win; works for a young/cute audience)
1. Rewarded ads first (opt-in only, placed where the player WANTS more): extra try, double reward, skip wait, reveal a clue.
2. First-purchase "Starter pack" (very low price, huge value: exclusive cosmetic for the character + soft currency), offered after chapter 1, valid 48 h.
3. Chapter / Night pass (story revenue = the core of the strategy): early access to the next chapter + a character scene; free players still get it later.
4. Character cosmetics shop (outfits, colours, home decorations) - the IP merch inside the game.
5. Season pass (free + paid track) once there are 3+ chapters.
6. Supporter pack ("thank-you scene" from the character) for fans who just want to support.
Rules: no paid random draws (deterministic shards only), no energy walls in the first 3 days, interstitial ads never during story moments, an ad-free purchase option.

## 4. When the owner can spend on ads (decision checklist)
- 2+ weeks of cohorts with >= 300 installs each; D1 >= 30%, D7 >= 10%.
- Fake-door intent: offer-tap / chapter-1 finishers >= 5% for at least one offer.
- After real monetization: D7 ROAS from organic cohorts implies D90 ROAS >= 100% at the expected CPI.
- Then a small test budget (owner approves each spend) to measure real CPI by country/creative; scale only if predicted LTV >= CPI / 0.5.
The weekly report of each game shows this checklist with current values.
