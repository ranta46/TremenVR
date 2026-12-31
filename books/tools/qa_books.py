#!/usr/bin/env python3
"""Cross-book pre-launch QA for every finished book (PLAN 12, CONTENT_VERSIONING upkeep).

One command checks all books/<id>/ with a STORE.md and writes books/QA.md:
  version   product.json "version" == newest CHANGELOG entry
  files     dist/ has the PDF(s)/EPUB the product says; PDFs open (pdfinfo); covers 1600x2560 + 630x500; 3 samples
  epub      epubcheck VALID (if installed); <dc:title> == STORE title; language en; nothing non-ASCII in English text
  store     title / subtitle / short (<= 100) / tags (<= 10) / itch price line / ?s=book-<id> link / JA section
  sync      launch_kit/itch/<id>_STORE.md == books/<id>/STORE.md (byte for byte)
  canon     phrase lint across book text + store text (CANON_LINT below: lines that contradict an IP's CANON)
  reading   words per sentence of the book text (simple English: <= 9 for A-C/G, <= 12 for D-F/H) + every sentence over LONG (15 A-C/G, 20 E, 22 D/F/H)
Exit code 1 when any FAIL. Re-run after any book / STORE change:  python3 books/tools/qa_books.py [--no-epubcheck]
"""
import os, re, sys, json, shutil, subprocess, zipfile, html
from PIL import Image

BOOKS = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
KIT = os.path.join(BOOKS, '..', 'launch_kit', 'itch')

# Phrases that contradict an IP's CANON (checked case-insensitively in book text and STORE.md).
# Gloamrun CANON: nights are very long, but the sun has risen (first film ending, Film 51 "First Light"); the Hush sinks in sunlight.
CANON_LINT = {
    'gloam': [(r'night never ends|nights? (that )?never ends?|never-ending night|endless night', 'canon has mornings (Film 1 ending, Film 51): say "the nights last for years"'),
              (r'there is no sun', 'canon has a sun (first morning, Film 51)'),
              (r'(kill|defeat|destroy)(s|ed)? the hush', 'the Hush cannot be beaten (CANON)'),
              (r'the hush (says|said|speaks|spoke|whispers)', 'the Hush never speaks (CANON)'),
              (r'the hush (flies|flew)', 'the Hush cannot fly (CANON)'),
              (r'夜が終わら(ない|ず)|夜が終わりません|終わらない(種類の)?夜|夜が明けない国|太陽がない', 'JA: canon has mornings - say 夜がとても長い / 何年も明けない')],
    'ranta': [(r'ranta (says|said|speaks|spoke)\b', 'check: Ranta does not talk in words (CANON) - narration only')],
    'plink': [],
}
LIMIT = {'A': 9, 'B': 9, 'C': 9, 'G': 9, 'D': 12, 'E': 12, 'F': 12, 'H': 12}


def epub_text(path):
    out, meta = [], {}
    with zipfile.ZipFile(path) as z:
        for n in z.namelist():
            if n.endswith('.opf'):
                o = z.read(n).decode('utf-8')
                m = re.search(r'<dc:title[^>]*>(.*?)</dc:title>', o, re.S); meta['title'] = html.unescape(m.group(1).strip()) if m else ''
                m = re.search(r'<dc:language>(.*?)</dc:language>', o); meta['lang'] = m.group(1) if m else ''
            if n.endswith(('.xhtml', '.html')) and 'nav' not in os.path.basename(n):
                t = z.read(n).decode('utf-8')
                alts = re.findall(r'alt="([^"]*)"', t)
                body = re.sub(r'<[^>]+>', ' ', re.sub(r'<(style|head)[^>]*>.*?</\1>', ' ', t, flags=re.S))
                out.append(html.unescape(body + ' ' + ' '.join(alts)))
    return ' '.join(out), meta


LONG = {'A': 15, 'B': 15, 'C': 15, 'G': 15, 'D': 22, 'E': 20, 'F': 22, 'H': 22}  # max words in one sentence


def reading(text, max_words=25):
    # split after . ! ? (also when a closing quote follows) and at paragraph gaps; skip back-matter link lines
    sents = [s.strip() for s in re.split(r'(?:(?<=[.!?])|(?<=[.!?]["\u201d]))\s+|\n|\s{2,}', text)
             if re.search(r'[A-Za-z]', s) and 'http' not in s]
    words = re.findall(r"[A-Za-z']+", text)
    long_s = [s for s in sents if len(re.findall(r"[A-Za-z']+", s)) > max_words]
    return len(words) / max(1, len(sents)), long_s


def newest_changelog(p):
    if not os.path.exists(p): return None
    v = re.findall(r'^- (\d+\.\d+\.\d+)', open(p, encoding='utf-8').read(), re.M)
    return max(v, key=lambda s: tuple(map(int, s.split('.')))) if v else None


def qa(bid, use_ec=True):
    R = []  # (level, area, msg)
    add = lambda lv, area, msg: R.append((lv, area, msg))
    root = os.path.join(BOOKS, bid); dist = os.path.join(root, 'dist'); ip = bid.split('-')[0]
    fmt = bid.split('-')[1][0] if '-' in bid else '?'
    store = open(os.path.join(root, 'STORE.md'), encoding='utf-8').read()
    prod = json.load(open(os.path.join(root, 'product.json'))) if os.path.exists(os.path.join(root, 'product.json')) else {}
    bundle = 'bundle' in bid
    # version
    cv = newest_changelog(os.path.join(root, 'CHANGELOG.md'))
    if not prod: add('FAIL', 'version', 'no product.json')
    elif cv and prod.get('version') != cv: add('FAIL', 'version', f"product.json {prod.get('version')} != CHANGELOG {cv}")
    # files
    files = os.listdir(dist) if os.path.isdir(dist) else []
    pdfs = [f for f in files if f.endswith('.pdf')]; epubs = [f for f in files if f.endswith('.epub')]
    if not pdfs: add('FAIL', 'files', 'no PDF in dist/')
    if not epubs and fmt != 'G' and not bundle: add('FAIL', 'files', 'no EPUB in dist/')
    for f in pdfs:
        r = subprocess.run(['pdfinfo', os.path.join(dist, f)], capture_output=True, text=True)
        m = re.search(r'Pages:\s+(\d+)', r.stdout)
        if r.returncode or not m: add('FAIL', 'files', f'{f} does not open')
        else: add('ok', 'files', f'{f}: {m.group(1)} pages, {os.path.getsize(os.path.join(dist, f))/1e6:.1f} MB')
    for f, size in (('cover_1600x2560.png', (1600, 2560)), ('itch_630x500.png', (630, 500))):
        p = os.path.join(dist, f)
        if not os.path.exists(p): add('FAIL', 'files', f'missing {f}')
        elif Image.open(p).size != size: add('FAIL', 'files', f'{f} is {Image.open(p).size}')
    smp = [f for f in os.listdir(os.path.join(dist, 'samples'))] if os.path.isdir(os.path.join(dist, 'samples')) else []
    if len(smp) != 3: add('FAIL', 'files', f'{len(smp)} sample images (want 3)')
    # epub
    text = ''
    title = (re.search(r'^- Title: (.+)$', store, re.M) or [None, ''])[1].strip()
    for f in epubs:
        t, meta = epub_text(os.path.join(dist, f)); text += t
        if meta.get('title') != title: add('FAIL', 'epub', f'{f} dc:title "{meta.get("title")}" != STORE title "{title}"')
        if not meta.get('lang', '').startswith('en'): add('FAIL', 'epub', f'{f} language {meta.get("lang")}')
        bad = sorted({c for c in t if ord(c) > 127 and c not in '\u00a0'})
        if bad: add('FAIL', 'epub', f'{f} non-ASCII: {"".join(bad)[:20]}')
        # accessibility (CUSTOMER_VALUE "Ease"): discovery metadata + no empty/generic alt text
        with zipfile.ZipFile(os.path.join(dist, f)) as z_:
            opf_ = z_.read('OEBPS/content.opf').decode('utf-8')
            alts_ = [a for n in z_.namelist() if n.endswith('.xhtml') for a in re.findall(r'alt="([^"]*)"', z_.read(n).decode('utf-8'))]
        miss = [p for p in ('accessMode', 'accessModeSufficient', 'accessibilityFeature', 'accessibilityHazard', 'accessibilitySummary') if f'schema:{p}"' not in opf_]
        if miss: add('FAIL', 'a11y', f'{f} missing schema:{", ".join(miss)}')
        weak = [a for a in alts_ if a.strip() in ('', 'Picture')]
        add('FAIL' if weak else 'ok', 'a11y', f'{f} {len(alts_)} images, ' + (f'{len(weak)} empty/generic alt' if weak else 'all alt text real'))
        if use_ec and shutil.which('epubcheck'):
            r = subprocess.run(['epubcheck', os.path.join(dist, f)], capture_output=True, text=True)
            errs = [l for l in (r.stdout + r.stderr).splitlines() if l.startswith(('ERROR', 'FATAL'))]
            add('FAIL' if (r.returncode or errs) else 'ok', 'epub', f'{f} epubcheck ' + ('VALID' if not (r.returncode or errs) else '; '.join(errs[:3])))
    if not text:   # activity / bundle: fall back to book.json text
        bj = os.path.join(root, 'book.json')
        if os.path.exists(bj): text = '\n'.join(re.findall(r'"(?:text|alt|caption|say|speech|title)": "([^"]*)"', open(bj, encoding='utf-8').read()))
    # store
    for key in ('Title', 'Subtitle'):
        if not re.search(rf'^- {key}: .+$', store, re.M): add('FAIL', 'store', f'no "- {key}:" line')
    m = re.search(r'^## Short description[^\n]*\n(.+)\n', store, re.M)
    if not m: add('FAIL', 'store', 'no short description')
    elif len(m.group(1).strip()) > 100: add('FAIL', 'store', f'short description {len(m.group(1).strip())} chars > 100')
    m = re.search(r'^## Tags[^\n]*\n(.+)\n', store, re.M)
    if not m: add('FAIL', 'store', 'no tags')
    elif len([x for x in m.group(1).split(',') if x.strip()]) > 10: add('FAIL', 'store', 'more than 10 tags')
    if not re.search(r'^- itch[^\n]*\$\d+\.\d\d', store, re.M): add('FAIL', 'store', 'no itch price line')
    if f'?s=book-{bid}' not in store: add('FAIL', 'store', f'no ?s=book-{bid} link')
    if not re.search(r'[\u3040-\u30ff]', store): add('WARN', 'store', 'no Japanese section')
    # sync
    kp = os.path.join(KIT, f'{bid}_STORE.md')
    if not os.path.exists(kp): add('FAIL', 'sync', f'launch_kit/itch/{bid}_STORE.md missing')
    elif open(kp, encoding='utf-8').read() != store: add('FAIL', 'sync', f'launch_kit/itch/{bid}_STORE.md differs from STORE.md')
    # canon
    for rx, why in CANON_LINT.get(ip, []):
        for where, src in (('book', text), ('STORE', store)):
            hits = {h.group(0) for h in re.finditer(rx, src, re.I)}
            if hits: add('FAIL', 'canon', f'{where}: "{", ".join(sorted(hits))}" - {why}')
    # reading
    if text and not bundle:
        lim, mx = LIMIT.get(fmt, 12), LONG.get(fmt, 22)
        wps, long_s = reading(text, mx)
        add('WARN' if wps > lim else 'ok', 'reading', f'{wps:.1f} words/sentence (limit {lim}), {len(long_s)} sentences over {mx} words')
        for s in long_s: add('WARN', 'reading', f'long sentence ({len(re.findall(r"[A-Za-z\']+", s))} w): {s[:90]}...')
    return R


def main():
    use_ec = '--no-epubcheck' not in sys.argv
    ids = sorted(d for d in os.listdir(BOOKS) if os.path.exists(os.path.join(BOOKS, d, 'STORE.md')))
    out = ['# Books QA (books/tools/qa_books.py)', '', 'Re-run after any book or STORE change. FAIL = fix before the owner uploads.', '',
           '| book | FAIL | WARN | ok |', '|---|---|---|---|']
    detail, fails = [], 0
    for bid in ids:
        R = qa(bid, use_ec)
        n = {k: sum(1 for r in R if r[0] == k) for k in ('FAIL', 'WARN', 'ok')}; fails += n['FAIL']
        out.append(f"| {bid} | {n['FAIL']} | {n['WARN']} | {n['ok']} |")
        detail += ['', f'## {bid}'] + [f'- {lv} [{area}] {msg}' for lv, area, msg in R]
        print(f"{bid}: {n['FAIL']} FAIL, {n['WARN']} WARN")
        for lv, area, msg in R:
            if lv != 'ok': print(f'   {lv} [{area}] {msg}')
    out.append(''); out.append(f'Total FAIL: {fails}')
    open(os.path.join(BOOKS, 'QA.md'), 'w', encoding='utf-8').write('\n'.join(out + detail) + '\n')
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
