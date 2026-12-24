#!/usr/bin/env python3
"""Book free-sample social kit (FORMATS test plan: "2-4 free sample pages posted on the IP's socials").

Reads books/<id>/STORE.md (title, itch price mode) + books/<id>/dist/samples/ and writes
  launch_kit/social/books/<id>/<n>_feed_1080x1350.jpg   (Instagram / X / Bluesky / Threads feed, 4:5)
  launch_kit/social/books/<id>/<n>_story_1080x1920.jpg  (Stories / TikTok photo / Shorts still, 9:16, UI-safe)
  launch_kit/social/BOOK_POSTS.md   (posting calendar per IP lane + every caption EN + JA, links with ?s=book-<id>)
  launch_kit/social/books/contact_sheet.jpg (all feed images, for review)
Links: the itch URL comes from launch_kit/LINKS.md when the owner has filled it; else a <itch link> placeholder.
Nothing is posted: the owner (or a later run, once the owner says so) posts. Idempotent:
    python3 books/tools/social_kit.py [--preset draft|standard]
"""
import os, re, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BOOKS = os.path.join(ROOT, 'books')
OUT = os.path.join(ROOT, 'launch_kit', 'social')
F = os.path.join(BOOKS, 'tools', 'fonts')
BF = os.path.join(ROOT, 'launch_kit', 'brand')
VERSION = '1.0.0'

LANES = {
    'Ranta': ['ranta-A1', 'ranta-B1', 'ranta-E1'],
    'Plink': ['plink-A1', 'plink-B1', 'plink-G1'],
    'Gloamrun': ['gloam-C1', 'gloam-H1', 'gloam-D1', 'gloam-F1'],
}
STYLE = {  # bg top, bg bottom, title colour, sub colour, accent
    'Ranta': ((14, 16, 44), (70, 52, 96), (255, 190, 90), (240, 228, 200), (255, 190, 90)),
    'Plink': ((255, 248, 236), (255, 236, 214), (60, 48, 70), (110, 96, 120), (240, 90, 120)),
    'Gloamrun': ((8, 11, 24), (26, 33, 64), (232, 194, 122), (214, 220, 236), (232, 194, 122)),
}
TAGS = {
    'ranta-A1': '#ranta #picturebook #cozy #winter', 'ranta-B1': '#ranta #comics #cozy', 'ranta-E1': '#ranta #bedtimestory #cozy',
    'plink-A1': '#plink #picturebook #bedtimestory', 'plink-B1': '#plink #comics #4koma', 'plink-G1': '#plink #colouringpage #printable',
    'gloam-C1': '#gloamrun #webtoon', 'gloam-H1': '#gloamrun #gamebook', 'gloam-D1': '#gloamrun #booktok', 'gloam-F1': '#gloamrun #lore',
}
TAGS_JA = {
    'ranta-A1': '#ランタ #絵本 #英語絵本 #冬の絵本', 'ranta-B1': '#ランタ #4コマ #ほっこり', 'ranta-E1': '#ランタ #英語の本 #読み聞かせ',
    'plink-A1': '#プリンク #絵本 #英語絵本', 'plink-B1': '#プリンク #4コマ #英語まんが', 'plink-G1': '#プリンク #ぬりえ #知育',
    'gloam-C1': '#ゴーラムラン #ウェブトゥーン #ちょっとこわい', 'gloam-H1': '#ゴーラムラン #ゲームブック',
    'gloam-D1': '#ゴーラムラン #英語の本', 'gloam-F1': '#ゴーラムラン #設定資料集',
}
# (sample file prefix, EN caption, JA caption, question EN, question JA) - hand-written, canon-checked, simple English.
CAP = {
    'ranta-A1': [
        ('sample1', 'FWUMP! Something fell into the snow, right next to Ranta. Ranta\'s first picture book.',
         'ドサッ！ランタのすぐ横の雪に、なにかが落ちてきた。ランタのはじめての絵本。', 'What do you think fell?', 'なにが落ちてきたと思う？'),
        ('sample2', 'A small icy tear. Ranta knows how it feels to be cold and alone.',
         'ちいさな、こおりの なみだ。さむくて ひとりぼっちの気もちを、ランタは知っている。', '', ''),
        ('sample3', 'Toasty and gold. The mug laughed and laughed. Ranta laughed too, with no sound at all.',
         'ぽかぽか、きんいろ。マグカップは わらって わらって。ランタも わらった。音のない わらいごえで。', '', ''),
    ],
    'ranta-B1': [
        ('sample1', 'Snow on a little flame: fsss... then POP! 16 comics with no words at all.',
         '炎に雪がのると……しゅう。そして、ポン！セリフのない4コマ16本。', 'Could you read it with no words?', 'セリフなしでも読めた？'),
        ('sample2', 'Ranta has no hands. A little mitten is cold. Watch what he does.',
         'ランタには手がない。てぶくろが さむそう。ランタが したことは……？', '', ''),
        ('sample3', 'BRRR! A cold little tree. Ranta goes to help... SPLAT. fsss...',
         'ぶるぶる！さむそうな木。たすけに行ったら……どさっ。しゅう……。', 'Has this ever happened to you?', 'こんなこと、あった？'),
    ],
    'ranta-E1': [
        ('sample1', 'Meet Ranta. He cannot talk. He has no arms. But when someone is cold, lost or alone, he shares his light. 6 bedtime stories.',
         'ランタは話せない。腕もない。でも、さむい子、まいごの子、ひとりの子をみつけたら、あかりを わけてあげる。おやすみ前の6つのおはなし。', '', ''),
        ('sample2', 'FWOOSH! A gingerbread cookie wakes up on Ranta\'s roof, and its sprinkles go off like tiny fireworks.',
         'ヒュー、パーン！屋根の上でクッキーが目をさまして、スプリンクルが ちいさな花火に。', '', ''),
        ('sample3', 'The wind was strong. Ranta\'s flame was tiny. Then the scarf did something kind.',
         '風は強くて、ランタの炎は ちいさい。そのとき、マフラーが やさしいことをした。', '', ''),
    ],
    'plink-A1': [
        ('sample1', '"Every colour gets its turn!" says Plink. "But I go first." Meet the loudest leader in Hue Town.',
         '「どの色にも番があるよ！」とプリンク。「でも、ぼくが いちばん。」ヒュータウンで いちばん にぎやかな隊長です。', '', ''),
        ('sample2', 'Someone was sitting on the old drum stage, all alone. Someone grey.',
         '古い たいこのステージに、だれかが ひとりで すわっていた。灰色の だれか。', 'Who IS the Grey?', 'グレイって、だれ？'),
        ('sample3', 'Tum... tum... Plink tapped his drum too. Slow and soft.',
         'とん……とん……。プリンクも たいこを たたいた。ゆっくり、やさしく。', '', ''),
    ],
    'plink-B1': [
        ('sample1', '"One pixel left. Easy." (It was not easy.) Every Paint Parade player knows this one.',
         '「のこり1マス。よゆう。」（よゆうじゃなかった。）ペイントパレードあるある。', 'Is the last pixel your enemy too?', '最後の1マス、にがて？'),
        ('sample2', '"I always save a seat for you!" Bun is a good friend.',
         '「いつも きみの せき、とってあるよ！」バンは いい友だち。', '', ''),
        ('sample3', '"Pop pop pop! I am ON FIRE!" ...Not like that, Plink.',
         '「ポンポンポン！ぼく、もえてる！」……そういう意味じゃないよ、プリンク。', '', ''),
    ],
    'plink-G1': [
        ('sample1', 'Print it and colour it! Plink says he is ALL the colours.',
         '印刷して ぬってね！プリンクは「ぜんぶの色」なんだって。', 'Which colours will you use?', 'あなたは何色にする？'),
        ('sample2', 'Can you find all 6 differences? The answers are at the back of the book.',
         '6つのちがい、ぜんぶ みつけられる？こたえは本のさいごに。', 'How many did you find?', 'いくつ みつけた？'),
        ('sample3', 'Every colour gets its turn. Even grey. Colour it... or leave it grey. You choose.',
         'どの色にも番がある。灰色にも。ぬっても、灰色のままでも。きめるのは あなた。', '', ''),
    ],
    'gloam-C1': [
        ('sample1', 'Then the window shakes. It is not the wind. Gloamrun: Night One, a 3-episode webtoon. Don\'t blink.',
         '窓がゆれる。風じゃない。ゴーラムランのウェブトゥーン、全3話。まばたき厳禁。', '', ''),
        ('sample2', 'Rook looks at you. Only at you. "So YOU watch it. Don\'t look away."',
         'ルークが あなたを見る。あなただけを。「だから、きみが見はって。目をそらさないで。」', '', ''),
        ('sample3', 'It steps. Its face hits the stone. It cannot follow. THUMP!',
         '一歩。顔が石にぶつかる。もう ついてこられない。ドン！', '', ''),
    ],
    'gloam-H1': [
        ('sample1', 'You open your eyes. You are on a train. Something is walking toward you. "Ticket?" You choose, Rook drives. 5 endings.',
         '目をあけると、列車の中。なにかが近づいてくる。「切符は？」選ぶのはあなた、運転はルーク。エンディングは5つ。', '', ''),
        ('sample2', '"Hey. Passenger. Quick question. How many steps did it take?"',
         '「ねえ、乗客さん。すぐ答えて。あれは何歩うごいた？」', '2, 3 or 4? Tell us below.', '2歩？3歩？4歩？コメントで。'),
        ('sample3', '"Were you scared back there?" "Hmph. Too slow." ...But his key tells the truth.',
         '「さっき、こわかった？」「ふん。おそすぎるよ。」……でも、背中のゼンマイは正直。', '', ''),
    ],
    'gloam-D1': [
        ('sample1', 'In Gloamrun, the night is very long. There is one last train, and its conductor is a crow. A short novel in simple English.',
         'ゴーラムランの夜は、とても長い。最終列車の車掌は、カラス。やさしい英語の中編小説。', '', ''),
        ('sample2', 'The wheels made no sound. The train made no sound. "...Don\'t move," he whispered.',
         '車輪の音も、列車の音も、消えた。「……動かないで」と、彼はささやいた。', '', ''),
        ('sample3', '"Why does it eat the lights?" "I don\'t know. I won\'t make it up." Rook never lies.',
         '「どうして明かりを食べるの？」「わからない。でたらめは言わない。」ルークは うそをつかない。', '', ''),
    ],
    'gloam-F1': [
        ('sample1', 'Gloamrun is a land of very long nights. Morning comes, but not often. A field guide, written by the conductor.',
         'ゴーラムランは、夜がとても長い土地。朝は来るけれど、めったに来ない。車掌が書いた手引き書。', '', ''),
        ('sample2', 'The One Rule: the Hush moves only when the lamp blinks. One blink, one step.',
         'たったひとつのルール：ハッシュは明かりがまたたいた時だけ動く。1回のまたたきで、1歩。', '', ''),
        ('sample3', 'Where did the Hush come from? Who made Rook? Nobody knows yet.',
         'ハッシュは どこから来た？ルークを作ったのは だれ？まだ、だれも知らない。', 'What is your guess?', 'あなたの予想は？'),
    ],
}
PRESETS = {'draft': 0.5, 'standard': 1.0}
# Prose pages are unreadable as a whole page on a phone: show them as a "quote card" instead =
# the page's illustration (auto-found, or a fixed crop box in sample pixels) + an exact quote from the book, big.
CARD = {
    'ranta-E1': {1: ('auto', 'Ranta cannot talk. He has no arms. ... But Ranta has a light. And when he finds someone who is cold, or lost, or alone, he does the one thing he always does. He shares it.'),
                 2: ('auto', 'The cookie jumped. FWOOSH! Sprinkles shot out of its candy buttons and burst in the sky like tiny fireworks.'),
                 3: ('auto', 'Then it did something kind. It curled itself around Ranta, just for a moment, to keep the wind away from his little light.')},
    'gloam-H1': {1: ('auto', 'Down the long, dark aisle, something is walking toward you. Tick, tick, tick. ... "Ticket?" says the bird.'),
                 2: ((162, 204, 738, 708), 'Behind you, a small voice: "Hey. Passenger. Quick question." It is Rook. "How many steps did it take?"'),
                 3: (None, '"Were you scared back there?" Rook lifts his beak. He looks away. "Hmph. Too slow." Then, behind him, his key turns. Click-click-click. Very fast.')},
    'gloam-D1': {1: ('auto', 'It is the last train. And its conductor is a crow.'),
                 2: ('auto', 'The wheels made no sound. The train made no sound. "...Don\'t move," he whispered. Nobody moved.'),
                 3: (None, '"Why does it eat the lights?" he said. "I don\'t know. Nobody does." ... "I won\'t make it up," said Rook.')},
}


def find_art(path, box):
    """The illustration on a prose page: the longest run of mostly-dark rows (or a fixed box)."""
    im = Image.open(path).convert('RGB')
    if box is None:
        return None
    if box != 'auto':
        return im.crop(box)
    g = im.convert('L')
    w, h = g.size
    px = g.load()
    best, start = (0, 0, 0), None
    rows = []
    for y in range(h):
        dark = sum(1 for x in range(0, w, 3) if px[x, y] < 200) / (w / 3)
        rows.append(dark)
    for y, v in enumerate(rows + [0]):
        if v > 0.25 and start is None:
            start = y
        if v <= 0.25 and start is not None:
            if y - start > best[0]:
                best = (y - start, start, y)
            start = None
    if best[0] < 50:
        sys.exit('no illustration found in %s' % path)
    y0, y1 = best[1], best[2]
    cols = [x for x in range(w) if sum(1 for y in range(y0, y1, 3) if px[x, y] < 200) / ((y1 - y0) / 3) > 0.3]
    return im.crop((cols[0], y0, cols[-1] + 1, y1))


def wrap(d, text, f, maxw):
    lines, cur = [], ''
    for wd in text.split():
        t = (cur + ' ' + wd).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = wd
    lines.append(cur)
    return lines


def curly(t):
    out, open_ = [], True
    for i, c in enumerate(t):
        if c == '"':
            out.append('\u201c' if open_ else '\u201d'); open_ = not open_
        elif c == "'":
            out.append('\u2019')
        else:
            out.append(c)
    return ''.join(out)


def card(art, quote, ip, bw, bh, s):
    """Paper panel bw x bh: illustration on top (if any), the quote below in the book's serif."""
    paper = Image.new('RGB', (bw, bh), (251, 246, 234))
    d = ImageDraw.Draw(paper)
    m = int(44 * s)
    y = m
    if art is not None:
        k = min((bw - 2 * m) / art.width, (bh * 0.56) / art.height)
        a = art.resize((int(art.width * k), int(art.height * k)), Image.LANCZOS)
        paper.paste(a, ((bw - a.width) // 2, y))
        y += a.height + int(36 * s)
    room = bh - y - m
    quote = curly(quote)
    size = int((56 if art is not None else 74) * s)
    while True:
        f = font('CrimsonText-Italic.ttf', size)
        lines = wrap(d, quote, f, bw - 2 * m)
        lh = int(size * 1.28)
        if lh * len(lines) <= room or size < 26 * s:
            break
        size -= 2
    if lh * len(lines) > room:
        sys.exit('quote does not fit: %r' % quote)
    if art is None:  # centre the quote, with a big opening mark
        qf = font('CrimsonText-Bold.ttf', int(160 * s))
        d.text((m, y - int(40 * s)), '\u201c', font=qf, fill=(200, 170, 110))
        y += (room - lh * len(lines)) // 2
    else:
        y += max(0, (room - lh * len(lines)) // 2)
    for ln in lines:
        d.text(((bw - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=(46, 38, 56))
        y += lh
    return paper


def font(name, size):
    p = os.path.join(F, name)
    if not os.path.exists(p):
        p = os.path.join(BF, 'fonts', name)
    return ImageFont.truetype(p, size)


def store(bid):
    s = open(os.path.join(BOOKS, bid, 'STORE.md'), encoding='utf-8').read()
    title = re.search(r'^- Title: (.+)$', s, re.M).group(1).strip()
    tja = re.search(r'^- タイトル: (.+)$', s, re.M)
    line = re.search(r'^- itch\.io: (.+)$', s, re.M).group(1)
    price = re.search(r'\$(\d+\.\d\d)', line).group(1)
    mode = 'min' if re.search(r'minimum', line, re.I) and not re.search(r'free', line[:30], re.I) else 'free'
    return {'title': title, 'title_ja': tja.group(1).strip() if tja else title, 'price': price, 'mode': mode}


def itch_url(bid):
    p = os.path.join(ROOT, 'launch_kit', 'LINKS.md')
    for ln in open(p, encoding='utf-8'):
        if ln.startswith('| %s ' % bid):
            cells = [c.strip() for c in ln.split('|')]
            if len(cells) > 3 and cells[3].startswith('http'):
                return cells[3]
    return None


def gradient(w, h, a, b):
    im = Image.new('RGB', (w, h), a)
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / max(1, h - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)))
    return im


def fit_text(d, text, fname, size, maxw, minsize=20):
    while size > minsize:
        f = font(fname, size)
        if d.textlength(text, font=f) <= maxw:
            return f
        size -= 2
    sys.exit('text does not fit: %r' % text)


def compose(sample, ip, info, W, H, top, bottom, s, cardspec=None):
    bg1, bg2, tc, sc, ac = STYLE[ip]
    im = gradient(W, H, bg1, bg2)
    d = ImageDraw.Draw(im)
    if ip == 'Plink':  # thin rainbow ribbon, the parade's colours
        cols = [(240, 90, 120), (255, 160, 70), (255, 214, 80), (110, 200, 120), (80, 160, 240), (150, 110, 220)]
        bw = W / len(cols)
        for i, c in enumerate(cols):
            d.rectangle([int(i * bw), 0, int((i + 1) * bw), int(10 * s)], fill=c)
    elif ip == 'Gloamrun':  # a few dim stars
        import random
        r = random.Random(7)
        for _ in range(60):
            x, y = r.randrange(W), r.randrange(H)
            v = r.randrange(60, 140)
            d.point((x, y), fill=(v, v, v + 20))
    # header: FROM THE BOOK
    hf = font('Poppins-Bold.ttf', int(30 * s))
    lab = 'FROM THE BOOK'
    d.text(((W - d.textlength(lab, font=hf)) / 2, top + int(26 * s)), lab, font=hf, fill=ac)
    # footer: title + price line
    pad = int(40 * s)
    tf = fit_text(d, info['title'], 'Fredoka-700.ttf', int(58 * s), W - 2 * pad)
    pl = ('FREE on itch.io  -  pay what you want' if info['mode'] == 'free' else 'On itch.io  -  $%s' % info['price'])
    pf = font('Poppins-Medium.ttf', int(32 * s))
    ty = H - bottom - int(150 * s)
    d.text(((W - d.textlength(info['title'], font=tf)) / 2, ty), info['title'], font=tf, fill=tc)
    d.text(((W - d.textlength(pl, font=pf)) / 2, ty + int(82 * s)), pl, font=pf, fill=sc)
    # sample in the middle box
    bx0, by0 = pad, top + int(90 * s)
    bw, bh = W - 2 * pad, ty - int(30 * s) - by0
    if cardspec:
        sm = card(find_art(sample, cardspec[0]), cardspec[1], ip, bw, bh, s)
    else:
        sm = Image.open(sample).convert('RGB')
    k = min(bw / sm.width, bh / sm.height)
    sm = sm.resize((int(sm.width * k), int(sm.height * k)), Image.LANCZOS)
    x, y = bx0 + (bw - sm.width) // 2, by0 + (bh - sm.height) // 2
    sh = Image.new('L', (sm.width + 60, sm.height + 60), 0)
    ImageDraw.Draw(sh).rectangle([30, 30, sm.width + 30, sm.height + 30], fill=120)
    sh = sh.filter(ImageFilter.GaussianBlur(14 * s))
    im.paste((0, 0, 0), (x - 30 + int(6 * s), y - 30 + int(10 * s)), sh)
    im.paste(sm, (x, y))
    edge = (230, 220, 200) if ip != 'Plink' else (60, 48, 70)
    d.rectangle([x - 1, y - 1, x + sm.width, y + sm.height], outline=edge, width=max(1, int(2 * s)))
    # studio mark, small, bottom-right inside the safe area
    mk = Image.open(os.path.join(BF, 'lanternfold_mark_transparent_1024.png')).convert('RGBA')
    ms = int(54 * s)
    mk = mk.resize((ms, ms), Image.LANCZOS)
    im.paste(mk, (W - pad - ms, H - bottom - ms - int(14 * s)), mk)
    return im, (sm.width, sm.height)


def main():
    preset = sys.argv[sys.argv.index('--preset') + 1] if '--preset' in sys.argv else 'standard'
    s = PRESETS[preset]
    os.makedirs(OUT, exist_ok=True)
    rows, sheet = {}, []
    for ip, ids in LANES.items():
        for bid in ids:
            info = store(bid)
            sd = os.path.join(BOOKS, bid, 'dist', 'samples')
            files = sorted(os.listdir(sd))
            od = os.path.join(OUT, 'books', bid)
            os.makedirs(od, exist_ok=True)
            rows[bid] = (ip, info, [])
            for n, (pre, en, ja, qen, qja) in enumerate(CAP[bid], 1):
                src = [f for f in files if f.startswith(pre)]
                if len(src) != 1:
                    sys.exit('%s: sample %s not found' % (bid, pre))
                for kind, (W, H, top, bottom) in {'feed': (1080, 1350, 0, 0), 'story': (1080, 1920, 230, 330)}.items():
                    W2, H2 = int(W * s), int(H * s)
                    im, size = compose(os.path.join(sd, src[0]), ip, info, W2, H2, int(top * s), int(bottom * s), s, CARD.get(bid, {}).get(n))
                    name = '%d_%s_%dx%d.jpg' % (n, kind, W, H)
                    im.save(os.path.join(od, name), quality=90)
                    if kind == 'feed':
                        sheet.append(im)
                        if size[0] < 560 * s and size[1] < 700 * s:
                            print('WARN %s %s: sample shown small (%dx%d)' % (bid, name, size[0], size[1]))
                rows[bid][2].append((n, src[0], en, ja, qen, qja))
    # contact sheet
    cw, ch = 270, 338
    cols = 6
    cs = Image.new('RGB', (cols * cw, ((len(sheet) + cols - 1) // cols) * ch), 'white')
    for i, im in enumerate(sheet):
        t = im.copy(); t.thumbnail((cw - 6, ch - 6))
        cs.paste(t, ((i % cols) * cw + 3, (i // cols) * ch + 3))
    cs.save(os.path.join(OUT, 'books', 'contact_sheet.jpg'), quality=85)
    write_md(rows)
    print('social kit %s (%s): %d posts x 2 sizes -> %s' % (VERSION, preset, len(sheet), OUT))


def write_md(rows):
    L = ['# Book sample posts - calendar + captions (generated by books/tools/social_kit.py %s; do not edit by hand)' % VERSION,
         'Nothing here is posted. OWNER posts (or tells Claude which accounts to schedule). Links carry ?s=book-<id> so book readers are counted.',
         '', '## How to use',
         '- Start an IP\'s lane the day after its FIRST book is live on itch (put the itch URLs in launch_kit/LINKS.md, then re-run this script: the links fill in).',
         '- One post per IP per day, in the lane order below. Each IP\'s free "door" book posts first (it has the lowest barrier), paid books after.',
         '- Images: books/<id>/N_feed_1080x1350.jpg for feeds (Instagram, X, Bluesky, Threads, Pinterest), N_story_1080x1920.jpg for Stories / TikTok photo posts.',
         '- English accounts use the EN caption, Japanese accounts the JA caption. A question line, when there is one, goes last (it invites comments = likeability data).',
         '- Ranta\'s books are winter stories: run the Ranta lane before the end of February.',
         '- After 14 days: count, per post, likes + comments + link clicks (itch referrer report shows ?s=book-*), and put them in books/RESULTS.md.',
         '']
    L.append('## Calendar (day = days after the IP\'s first book went live)')
    L.append('| day | Ranta | Plink | Gloamrun |')
    L.append('|---|---|---|---|')
    lanes = {}
    for ip, ids in LANES.items():
        seq = []
        for r in range(3):
            for bid in ids:
                seq.append('%s #%d' % (bid, r + 1))
        lanes[ip] = seq
    for day in range(max(len(v) for v in lanes.values())):
        L.append('| %d | %s |' % (day + 1, ' | '.join(lanes[ip][day] if day < len(lanes[ip]) else '-' for ip in LANES)))
    L.append('')
    for ip, ids in LANES.items():
        L.append('## %s' % ip)
        for bid in ids:
            _, info, posts = rows[bid]
            url = itch_url(bid)
            link = '%s?s=book-%s' % (url, bid) if url else '<itch link>?s=book-%s' % bid
            cta = ('Read it free (pay what you want): ' if info['mode'] == 'free' else 'On itch.io ($%s): ' % info['price']) + link
            cja = ('itch.ioで無料で読めます（おすきな金額で応援も）: ' if info['mode'] == 'free' else 'itch.ioで販売中（$%s）: ' % info['price']) + link
            L.append('### %s - %s (%s)' % (bid, info['title'], 'free + suggested $%s' % info['price'] if info['mode'] == 'free' else 'minimum $%s' % info['price']))
            for n, src, en, ja, qen, qja in posts:
                L.append('**#%d** images `books/%s/%d_feed_1080x1350.jpg` / `%d_story_1080x1920.jpg` (from dist/samples/%s%s)' % (n, bid, n, n, src, '; quote card' if CARD.get(bid, {}).get(n) else ''))
                L.append('- EN: %s %s %s%s' % (en, cta, TAGS[bid], (' ' + qen) if qen else ''))
                L.append('- JA: %s %s %s%s' % (ja, cja, TAGS_JA[bid], (' ' + qja) if qja else ''))
            L.append('')
    open(os.path.join(OUT, 'BOOK_POSTS.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    for bid, (_, _, posts) in rows.items():
        for p in posts:
            if not all(ord(c) < 128 for c in p[2] + p[4]):
                sys.exit('non-ASCII EN caption in %s' % bid)
            if len(p[2]) > 200:
                sys.exit('EN caption too long in %s #%d' % (bid, p[0]))


if __name__ == '__main__':
    main()
