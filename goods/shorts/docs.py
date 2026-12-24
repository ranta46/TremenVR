#!/usr/bin/env python3
"""Writes launch_kit/social/GOODS_SHORTS.md (posting sheet: files, EN/JA captions with ?s=goods-short-<kind>-<ip> links,
order per IP lane, platform notes) + product.json from the build/qa logs.   python3 docs.py
Links: launch_kit/LINKS.md rows goods-line_anim-<ip> (stickers), goods-line_emoji_anim-<ip> (emoji), goods-newyear-<ip> (shop = IP home)
-> filled in when the owner adds the URL, else a <store link> placeholder. Re-run after LINKS.md changes.
"""
import os, json, datetime
import shorts as P
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
LINKS = os.path.join(ROOT, "launch_kit", "LINKS.md")
OUT = os.path.join(ROOT, "launch_kit", "social", "GOODS_SHORTS.md")
LINKROW = {"stickers": "goods-line_anim-{ip}", "emoji": "goods-line_emoji_anim-{ip}", "shop": "goods-newyear-{ip}"}

def links():
    out = {}
    for line in open(LINKS, encoding="utf-8"):
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) >= 3 and c[0].startswith("goods-") and c[2].startswith("http"): out[c[0].split()[0]] = c[2]
    return out

def main():
    L = links(); log = json.load(open(os.path.join(HERE, "source", "build_log_standard.json")))
    qa = json.load(open(os.path.join(HERE, "qa_standard.json")))
    rows = {(r["ip"], r["kind"]): r for r in log["shorts"]}
    md = ["# Goods promo shorts (X27) - posting sheet", "",
          f"Built {log['date']} by goods/shorts (v{log['version']}, qa {qa['fails']} FAILS / {qa['warns']} WARNS). Nothing is posted by Claude: the owner posts after the product is live.", "",
          "## How to post",
          "- Same MP4 on Instagram Reels, YouTube Shorts and TikTok (9:16 1080x1920, H.264 + AAC, 11-14 s, loops seamlessly). Files: launch_kit/social/goods_shorts/<ip>/.",
          "- Post a short only when its product is live (LINE review done / store page up). Put the store URL in launch_kit/LINKS.md and re-run `python3 goods/shorts/docs.py`: links fill in. On Reels/TikTok the link goes in the bio (the video says \"Link in bio\"); on YouTube Shorts link the product in the description or a pinned comment.",
          "- Order per IP lane: stickers short on the day the animated stickers go live, emoji short 2-3 days later, shop short once 3+ goods are live (it shows all 9 kinds - say \"coming soon\" in the caption for kinds not live yet).",
          "- Sound: the videos carry the IP's own music + SFX (Ranta music box + THE SHARE ting, Plink parade soundtrack, Gloamrun train + bells + the Hush shh). You may swap in a platform sound; keep the volume low under the pops.",
          "- After 7 days: views, avg watch, link clicks per short -> REVENUE.md goods results (which IP/kind sells).", ""]
    for ip in P.IPS:
        md += [f"## {P.IPNAME[ip]}", "", "| # | short | file | length |", "|---|---|---|---|"]
        for i, k in enumerate(P.ORDER, 1):
            r = rows.get((ip, k))
            if r: md.append(f"| {i} | {P.KINDS[k]['pill'].title()} | {r['file']} | {r['dur']} s |")
        md.append("")
        for k in P.ORDER:
            K = P.KINDS[k]; url = L.get(LINKROW[k].format(ip=ip), "<store link>" if k != "shop" else "<link in bio>")
            link = f"{url}?s={P.short_id(ip, k).replace('short-', 'goods-short-')}" if url != "<link in bio>" else "Link in bio."
            fm = dict(ip=P.IPNAME[ip], ipja=P.IPJA[ip], n=P.ANIM_N[ip], link=link, hook=P.HOOK[ip][0], hookja=P.HOOK[ip][1], tag=P.TAG[ip], tagja=P.TAGJA[ip])
            md += [f"**{P.KINDS[k]['pill'].title()}** ({K['store']})", f"- EN: {K['en'].format(**fm)} #shorts #reels", f"- JA: {K['ja'].format(**fm)} #ショート動画", ""]
    open(OUT, "w", encoding="utf-8").write("\n".join(md) + "\n")
    prod = {"id": "goods-shorts-X27", "kind": "Goods promo shorts: 9 vertical videos (3 IPs x animated stickers / animated emoji / goods-shop montage), 9:16 1080x1920 MP4 H.264 + AAC, 11-14 s, EN/JA captions",
            "ip": list(P.IPNAME.values()), "version": log["version"], "preset": "standard", "date": log["date"],
            "source": ["shorts.py (chat scripts, grid picks, captions, end lines - data only)",
                       "build.py (timeline + renderer + audio; background/fonts/colours via goods/social/build.py -> goods/calendar/<ip>/make_calendar.py; characters = goods/line_anim + goods/line_emoji_anim masters/standard APNG; shop = launch_kit/social/goods/<ip>/*_story_1080x1920.jpg (X26))",
                       "sound = ranta/ranta_sound.py, paintparade/marketing/cut.py soundtrack(), TheHush/film_kit/gloamrun_sound.py", "source/build_log_<preset>.json"],
            "build": "python3 build.py --preset standard && python3 qa.py && python3 sheet.py && python3 docs.py",
            "presets": {"draft": "540x960 15 fps (masters/draft, timing check)", "standard": "1080x1920 30 fps CRF 20 -> launch_kit/social/goods_shorts/<ip>/", "max": "2160x3840 30 fps (masters/max, git-ignored; sharper once sticker/emoji masters/max exist)"},
            "depends_on": "rebuild after goods/line_anim, goods/line_emoji_anim or goods/social change (needs pip cairocffi for Plink, TheHush + paintparade cloned next to TremenVR)",
            "outputs": [r["file"] for r in log["shorts"]] + ["launch_kit/social/GOODS_SHORTS.md", "goods/shorts/contact_sheet_all.jpg"],
            "qa": {"standard": f"{len(qa['shorts'])} shorts, {qa['fails']} FAILS, {qa['warns']} WARNS"},
            "changelog": "CHANGELOG.md", "stores": {"socials": "not posted (owner)"}}
    json.dump(prod, open(os.path.join(HERE, "product.json"), "w"), indent=1, ensure_ascii=False)
    print(OUT)

if __name__ == "__main__":
    main()
