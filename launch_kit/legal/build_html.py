"""Build hostable pages: python3 launch_kit/legal/build_html.py -> html/privacy.html, html/terms.html (EN + JA, one page each)"""
import os, re, markdown
H = os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(H, "html"), exist_ok=True)
CSS = ("body{font-family:system-ui,'Hiragino Sans','Noto Sans JP',sans-serif;max-width:760px;margin:2rem auto;padding:0 1rem;"
       "line-height:1.65;color:#2b2333;background:#faf6ec}h1{color:#3c3046}h2{color:#cd782d;margin-top:2rem}"
       "table{border-collapse:collapse;width:100%}td,th{border:1px solid #d9cfc0;padding:.4rem;text-align:left;vertical-align:top}"
       "nav a{margin-right:1rem}hr{border:0;border-top:1px solid #d9cfc0;margin:3rem 0}")
for kind, title in (("privacy_policy", "Privacy Policy / プライバシーポリシー"), ("terms", "Terms of Use / 利用規約")):
    parts = []
    for lang in ("en", "ja"):
        t = open(os.path.join(H, f"{kind}_{lang}.md"), encoding="utf-8").read()
        t = re.sub(r"\n---\n.*\Z", "\n", t, flags=re.S)          # drop owner-only footer
        parts.append(f'<section id="{lang}" lang="{lang}">' + markdown.markdown(t, extensions=["tables"]) + "</section>")
    html = (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>{title} - Lanternfold Studio</title><style>{CSS}</style></head><body>"
            '<nav><a href="#en">English</a><a href="#ja">日本語</a></nav>' + "<hr>".join(parts) + "</body></html>")
    out = os.path.join(H, "html", ("privacy" if kind.startswith("privacy") else "terms") + ".html")
    open(out, "w", encoding="utf-8").write(html); print(out)
