# goods/shorts - goods promo shorts (X27)
One command rebuilds every short from the products' own files + the IPs' canonical code and sound kits:
    python3 build.py --preset standard && python3 qa.py && python3 sheet.py && python3 docs.py
Outputs: launch_kit/social/goods_shorts/<ip>/short-{stickers,emoji,shop}-<ip>_1080x1920.mp4, launch_kit/social/GOODS_SHORTS.md (EN/JA captions, order, how to post), contact_sheet_all.jpg (frames read back from the MP4s).
Scripts/captions: shorts.py (data only). New short kind: add to shorts.KINDS/ORDER and a branch in build.plan().
Needs: pip cairocffi (Plink), TheHush + paintparade cloned next to TremenVR, X26 story posts built (goods/social). ~1.5 min for all 9.
Presets: draft 540x960 15 fps | standard 1080x1920 30 fps | max 2160x3840 (masters/max, git-ignored). Nothing is posted by Claude.
