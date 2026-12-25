"""X23 - Streamer / community emote packs (Discord + Twitch) for Ranta, Plink and Gloamrun.

One source: the LINE emoji masters (goods/line_emoji/<ip>/masters/max, native die-cut art from the
vector/film engines) and the LINE animated-emoji masters (goods/line_emoji_anim/<ip>/masters/standard,
360 px APNG loops). Nothing is redrawn here: the same art, refit for each platform.

Usage:
  python3 build.py --preset draft      # discord static emoji only (quick look)
  python3 build.py --preset standard   # every store file + masters/standard (512) + zips   (default)
  python3 build.py --preset max        # standard + masters/max 1024 static masters (not committed)
  python3 build.py --ip ranta          # one IP only
Then: python3 qa.py && python3 sheet.py

Platform specs (verify on launch day; sources in product.json):
  Discord emoji      128x128 PNG / GIF, <= 256 KB, name 2-32 chars [A-Za-z0-9_]
  Discord sticker    320x320 PNG / APNG, <= 512 KB
  Twitch emote       112 / 56 / 28 PNG (or GIF animated, <= 60 frames), <= 1 MB each
  Twitch sub badge   72 / 36 / 18 PNG
"""
import os, sys, json, glob, argparse, shutil, zipfile
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
GOODS = os.path.dirname(HERE)
IPS = ["ranta", "plink", "gloamrun"]
PREFIX = {"ranta": "ranta", "plink": "plink", "gloamrun": "gloam"}
NAMES = {"ranta": "Ranta the Little Lantern", "plink": "Plink! Paint Parade", "gloamrun": "Gloamrun: Rook and the Hush"}
# sub badges: months -> static emoji id (symbols only: legible at 18 px, a small "story" per IP)
BADGES = {
    "ranta":    [(1, "032"), (2, "034"), (3, "033"), (6, "029"), (9, "039"), (12, "031")],   # spark, mug, paper lantern, Hoshi, moon, heart
    "plink":    [(1, "033"), (2, "032"), (3, "034"), (6, "030"), (9, "029"), (12, "031")],   # splat, pixels, drum, baton, hat, rainbow heart
    "gloamrun": [(1, "037"), (2, "034"), (3, "035"), (6, "038"), (9, "036"), (12, "039")],   # ticket, honest key, signal lamp, moon, train, sunrise (survived the night)
}
MARGIN = 0.04          # of the square side, each edge (Discord / Twitch crop nothing, but art must not touch the edge)
STICKER_MARGIN = 10 / 320
VERSION = "1.1.0"
# v1.1.0 (X31): Ranta static emoji use the "chat cut" (ranta_chat.py: bust below the face) for the sizes people
# actually see in chat - Discord 128 (shown 22-48 px) and Twitch 56 / 28. Twitch 112 + masters stay full body.
CHAT_CUT = {"ranta"}


def load_json(p):
    return json.load(open(p, encoding="utf-8"))


def camel(name):
    return "".join(w.capitalize() for w in name.split("_"))


def bbox_alpha(arrs, thr=8):
    """union bbox of alpha > thr over a list of RGBA numpy arrays"""
    m = np.zeros(arrs[0].shape[:2], bool)
    for a in arrs:
        m |= a[..., 3] > thr
    ys, xs = np.where(m)
    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def fit_square(img, box, side, margin):
    """crop box from img, place centred in a transparent side x side square with margin, premultiplied resize"""
    x0, y0, x1, y1 = box
    crop = img.crop((x0, y0, x1, y1))
    w, h = crop.size
    inner = side * (1 - 2 * margin)
    s = inner / max(w, h)
    nw, nh = max(1, round(w * s)), max(1, round(h * s))
    crop = crop.convert("RGBa").resize((nw, nh), Image.LANCZOS).convert("RGBA")
    out = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    out.paste(crop, ((side - nw) // 2, (side - nh) // 2))
    return out


def clean_alpha(img, lo=6):
    """drop near-invisible resampling dust (would read as specks / grey fringe on light chat)"""
    a = np.array(img)
    a[a[..., 3] < lo] = 0
    return Image.fromarray(a)


def apng_frames(path):
    im = Image.open(path)
    frames, durs = [], []
    for i in range(im.n_frames):
        im.seek(i)
        frames.append(im.convert("RGBA").copy())
        durs.append(im.info.get("duration", 100))
    return frames, durs


def to_gif_frames(frames):
    """RGBA frames -> P frames with one shared palette and 1-bit transparency (index 255).
    Partial-alpha edge pixels sit on the white die-cut border, so they are matted over white
    before the alpha threshold -> no dark halo on light or dark chat."""
    rgbs, masks = [], []
    for f in frames:
        a = np.array(f).astype(np.float32)
        al = a[..., 3:4] / 255.0
        rgb = a[..., :3] * al + 255.0 * (1 - al)
        rgbs.append(rgb.astype(np.uint8))
        masks.append(a[..., 3] >= 128)
    strip = Image.fromarray(np.concatenate(rgbs, axis=1))
    pal = strip.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    out = []
    for rgb, m in zip(rgbs, masks):
        p = Image.fromarray(rgb).quantize(palette=pal, dither=Image.Dither.NONE)
        arr = np.array(p)
        arr[~m] = 255
        q = Image.fromarray(arr, "P")
        palette = pal.getpalette()[:765] + [0, 0, 0]
        q.putpalette(palette)
        q.info["transparency"] = 255
        out.append(q)
    return out


def save_gif(frames, durs, path):
    g = to_gif_frames(frames)
    g[0].save(path, save_all=True, append_images=g[1:], duration=durs, loop=0,
              transparency=255, disposal=2, optimize=False)


def save_apng(frames, durs, path, limit_kb=500):
    """ONE shared palette for all frames (no flicker), saved as 8-bit indexed APNG with tRNS
    (X20 saver: disposal none + blend source -> exact playback, ~1/3 the size of RGBA).
    Discord stickers show at <= 160 px, so 256 shared colours are visually lossless; fewer only if over the cap."""
    h = frames[0].height
    strip = Image.new("RGBA", (frames[0].width, h * len(frames)))
    for k, f in enumerate(frames):
        strip.paste(f, (0, k * h))
    for ncol in (256, 192, 128, 96):
        qs = strip.quantize(ncol, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
        q = [qs.crop((0, k * h, qs.width, (k + 1) * h)) for k in range(len(frames))]
        q[0].save(path, format="PNG", optimize=True, save_all=True, append_images=q[1:], duration=durs, loop=0,
                  disposal=0, blend=0, default_image=False)
        if os.path.getsize(path) <= limit_kb * 1024:
            return ncol
    return ncol


def build_ip(ip, preset, log):
    out = os.path.join(HERE, ip)
    for d in ("discord", "twitch"):
        shutil.rmtree(os.path.join(out, d), ignore_errors=True)
    os.makedirs(out, exist_ok=True)
    st = load_json(os.path.join(GOODS, "line_emoji", ip, "product.json"))["emoji"]
    an = load_json(os.path.join(GOODS, "line_emoji_anim", ip, "product.json"))["emoji"]
    pre = PREFIX[ip]
    rec = {"static": {}, "animated": {}, "badges": {}}

    # ---------- static (40) ----------
    dpath = os.path.join(out, "discord", "emoji"); os.makedirs(dpath, exist_ok=True)
    chat = {}
    if ip in CHAT_CUT:
        import ranta_chat
        cdir = os.path.join(HERE, "masters", "standard", ip + "_chat")
        if os.path.isdir(cdir):
            shutil.rmtree(cdir)
        cut = ranta_chat.chat_masters(cdir, 512, 12)
        chat = {eid: Image.open(os.path.join(cdir, f"{eid}.png")).convert("RGBA") for eid in cut}
        rec["chat_cut"] = sorted(cut)
        log(f"{ip}: chat cut masters -> {os.path.relpath(cdir, HERE)}")
    for eid, name in st.items():
        src = Image.open(os.path.join(GOODS, "line_emoji", ip, "masters", "max", f"{eid}.png")).convert("RGBA")
        box = bbox_alpha([np.array(src)])
        csrc = chat.get(eid, src)
        cbox = bbox_alpha([np.array(csrc)])
        dname = f"{pre}_{name}"[:32]
        clean_alpha(fit_square(csrc, cbox, 128, MARGIN)).save(os.path.join(dpath, dname + ".png"), optimize=True)
        rec["static"][eid] = {"name": name, "discord": dname, "twitch": camel(name)}
        if preset == "draft":
            continue
        tdir = os.path.join(out, "twitch", "emotes", camel(name)); os.makedirs(tdir, exist_ok=True)
        for s in (112, 56, 28):
            im, b = (src, box) if s == 112 else (csrc, cbox)
            clean_alpha(fit_square(im, b, s, max(MARGIN, 1.0 / s))).save(os.path.join(tdir, f"{camel(name)}_{s}.png"), optimize=True)
        m512 = os.path.join(HERE, "masters", "standard", ip); os.makedirs(m512, exist_ok=True)
        clean_alpha(fit_square(src, box, 512, MARGIN)).save(os.path.join(m512, f"{eid}_{name}.png"), optimize=True)
        if preset == "max":
            m1k = os.path.join(HERE, "masters", "max", ip); os.makedirs(m1k, exist_ok=True)
            clean_alpha(fit_square(src, box, 1024, MARGIN)).save(os.path.join(m1k, f"{eid}_{name}.png"))
    log(f"{ip}: {len(st)} static")
    if preset == "draft":
        return rec

    # ---------- badges ----------
    bdir = os.path.join(out, "twitch", "badges"); os.makedirs(bdir, exist_ok=True)
    for months, eid in BADGES[ip]:
        src = Image.open(os.path.join(GOODS, "line_emoji", ip, "masters", "max", f"{eid}.png")).convert("RGBA")
        box = bbox_alpha([np.array(src)])
        for s in (72, 36, 18):
            clean_alpha(fit_square(src, box, s, max(0.03, 1.0 / s))).save(
                os.path.join(bdir, f"{months:02d}m_{st[eid]}_{s}.png"), optimize=True)
        rec["badges"][f"{months}m"] = st[eid]

    # ---------- animated ----------
    gdir = os.path.join(out, "discord", "emoji_anim"); os.makedirs(gdir, exist_ok=True)
    sdir = os.path.join(out, "discord", "stickers"); os.makedirs(sdir, exist_ok=True)
    for eid, meta in an.items():
        name = meta["name"]
        frames, durs = apng_frames(os.path.join(GOODS, "line_emoji_anim", ip, "masters", "standard", f"{eid}.png"))
        # Discord / Twitch loop forever; LINE played the loop N times - keep the same per-frame timing
        arrs = [np.array(f) for f in frames]
        box = bbox_alpha(arrs)          # ONE fixed box for the whole loop -> no jitter
        dname = f"{pre}_{name}"[:32]
        save_gif([clean_alpha(fit_square(f, box, 128, MARGIN)) for f in frames], durs, os.path.join(gdir, dname + ".gif"))
        tdir = os.path.join(out, "twitch", "emotes_anim", camel(name)); os.makedirs(tdir, exist_ok=True)
        for s in (112, 56, 28):
            save_gif([clean_alpha(fit_square(f, box, s, max(MARGIN, 1.0 / s))) for f in frames], durs,
                     os.path.join(tdir, f"{camel(name)}_{s}.gif"))
        sk = save_apng([clean_alpha(fit_square(f, box, 320, STICKER_MARGIN)) for f in frames], durs,
                       os.path.join(sdir, f"{eid}_{name}.png"))
        rec["animated"][eid] = {"name": name, "discord": dname, "twitch": camel(name), "frames": len(frames),
                                "ms": int(sum(durs)), "sticker_colors": sk}
    log(f"{ip}: {len(an)} animated, 6 badges")
    open(os.path.join(out, "manifest.json"), "w").write(json.dumps(rec, indent=1))
    return rec


HOWTO = """{name} - Emote Pack for Discord + Twitch (v{ver})
Lanternfold Studio - original characters

WHAT IS INSIDE
- discord/emoji/        {ns} static emoji 128x128 PNG (file name = emoji name, e.g. {ex})
- discord/emoji_anim/   {na} animated emoji 128x128 GIF (Nitro is needed to USE animated emoji; any server can host them)
- discord/stickers/     {na} animated server stickers 320x320 APNG (under 512 KB each)
- twitch/emotes/        {ns} emotes, each folder has 112 / 56 / 28 px PNG
{note_en}- twitch/emotes_anim/   {na} animated emotes, 112 / 56 / 28 px GIF
- twitch/badges/        6 subscriber badges (1, 2, 3, 6, 9, 12 months), 72 / 36 / 18 px PNG

HOW TO ADD THEM
- Discord: Server Settings > Emoji > Upload Emoji (select many files at once; the file name becomes the name).
  Stickers: Server Settings > Stickers > Upload Sticker (needs free sticker slots / server boost level).
- Twitch: Creator Dashboard > Viewer Rewards > Emotes > upload the 112 / 56 / 28 files of one emote
  (or only the 112 file with automatic resizing). Badges: Viewer Rewards > Subscriptions > Badges.
- Also works for Slack custom emoji, Guilded, YouTube channel emoji (use the 112 or 128 files).

UPDATES
This pack is an updatable product: when a new edition comes out, download it again from the store page (free for buyers).

LICENCE (personal + your own community)
You may use these images as emoji / stickers / emotes / badges on YOUR OWN Discord servers, Twitch / YouTube channels and
chat workspaces, and as your profile picture. You may not resell, re-upload as a pack, or use them in other products
or for NFTs / AI training. (c) Lanternfold Studio.

-----
{name} Discord・Twitch 用エモートパック（v{ver}）
Lanternfold Studio オリジナルキャラクター

中身
- discord/emoji/        静止絵文字 {ns}種 128x128 PNG（ファイル名がそのまま絵文字名になります）
- discord/emoji_anim/   アニメ絵文字 {na}種 128x128 GIF（使うには Nitro が必要。サーバーへの登録はどなたでも可）
- discord/stickers/     サーバー用アニメスタンプ {na}種 320x320 APNG（各 512KB 以下）
- twitch/emotes/        エモート {ns}種（112 / 56 / 28 px PNG）
{note_ja}- twitch/emotes_anim/   アニメエモート {na}種（112 / 56 / 28 px GIF）
- twitch/badges/        サブスクバッジ6種（1・2・3・6・9・12か月）72 / 36 / 18 px

登録のしかた
- Discord：サーバー設定 > 絵文字 > 絵文字をアップロード（複数まとめて選べます）。スタンプは サーバー設定 > スタンプ。
- Twitch：クリエイターダッシュボード > 視聴者向けリワード > エモート で 112 / 56 / 28 の3枚を登録
  （112 だけで自動リサイズも可）。バッジは サブスクリプション > バッジ。
- Slack のカスタム絵文字、YouTube のチャンネル絵文字にも使えます（112 か 128 の画像を使用）。

アップデート
アップデート対応商品です。新しい版が出たら購入ページから無料で再ダウンロードできます。

ご利用について（個人＋ご自身のコミュニティ）
ご自身の Discord サーバー、Twitch／YouTube チャンネル、チャットのワークスペースでの絵文字・スタンプ・エモート・バッジ、
プロフィール画像としてお使いいただけます。再配布・再販売・パックとしての再アップロード、他の商品・NFT・AI学習への利用はご遠慮ください。
(c) Lanternfold Studio
"""


def package(recs):
    dist = os.path.join(HERE, "dist"); os.makedirs(dist, exist_ok=True)
    for f in glob.glob(os.path.join(dist, "*.zip")):
        os.remove(f)

    def add(z, ip, prefix=""):
        base = os.path.join(HERE, ip)
        for f in sorted(glob.glob(os.path.join(base, "discord", "**", "*.*"), recursive=True) +
                        glob.glob(os.path.join(base, "twitch", "**", "*.*"), recursive=True)):
            z.write(f, prefix + os.path.relpath(f, base))
        r = recs[ip]
        ex = next(iter(r["static"].values()))["discord"] + ".png"
        z.writestr(prefix + "README_how_to_use.txt",
                   HOWTO.format(name=NAMES[ip], ver=VERSION,
                   note_en=("                        (small sizes = close-up 'chat cut': the 56 / 28 emotes and the Discord emoji show Ranta\n                         from the face up, so his face reads in chat; the 112 file is the full body)\n" if ip in CHAT_CUT else ""),
                   note_ja=("                        （小さいサイズは顔アップの「チャット用カット」：56 / 28 と Discord 絵文字は顔から上、112 は全身）\n" if ip in CHAT_CUT else ""), ns=len(r["static"]), na=len(r["animated"]), ex=ex))
    for ip in recs:
        with zipfile.ZipFile(os.path.join(dist, f"{ip}_emote_pack_v{VERSION}.zip"), "w", zipfile.ZIP_DEFLATED) as z:
            add(z, ip)
    if len(recs) == 3:
        with zipfile.ZipFile(os.path.join(dist, f"lanternfold_emote_bundle_v{VERSION}.zip"), "w", zipfile.ZIP_DEFLATED) as z:
            for ip in IPS:
                add(z, ip, ip + "/")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preset", default="standard", choices=["draft", "standard", "max"])
    ap.add_argument("--ip", choices=IPS)
    a = ap.parse_args()
    ips = [a.ip] if a.ip else IPS
    recs = {ip: build_ip(ip, a.preset, print) for ip in ips}
    if a.preset != "draft":
        package(recs)
        print("zips ->", os.path.join(HERE, "dist"))
