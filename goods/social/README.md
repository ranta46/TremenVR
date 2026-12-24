# goods/social - goods promo posts (X26)
One command rebuilds every promo image from the products' own files + canonical character code:
    python3 build.py --preset standard && python3 qa.py && python3 sheet.py --fmt feed && python3 sheet.py --fmt story && python3 docs.py
Outputs: launch_kit/social/goods/<ip>/ (feed 1080x1350 + story 1080x1920), launch_kit/social/GOODS_POSTS.md (calendar + EN/JA captions).
Add a new product: add a kind to posts.KINDS + LANE, a showcase function to build.SHOW, rebuild. Builds one process per IP (IP pipelines share module names).
Needs: goods/calendar wallpapers built (`python3 goods/calendar/build.py`), pip cairocffi (Plink), TheHush cloned next to TremenVR (Gloamrun).
New Year posts: post on 2027-01-01. Nothing is posted by Claude.
