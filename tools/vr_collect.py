# VR play data reader. Run INSIDE Blender on the owner's PC (execute_blender_code), because the cloud
# cannot reach the counter service. Reads public counters (abacus.jasoncameron.dev, namespace
# tremenvr-play, key = <work>.<ver>.<event>) for every possible event of w01-w05 and writes
# C:\Users\81803\TremenFilm\vr_play\YYYY-MM-DD.json  (only keys with a value > 0).
# The works send events with trk() -> both GoatCounter (thehush) and this counter (since 2026-10-30).
# Counts are cumulative totals since 2026-10-30 (diff two days for daily numbers).
import urllib.request, urllib.error, json, os, time, datetime
NS="tremenvr-play"; OUT=r"C:\Users\81803\TremenFilm\vr_play"
SRC=["direct","link","profile","yt","youtube","tt","tiktok","ig","instagram","fb","facebook","th","threads",
     "bs","bluesky","pin","pinterest","all","hub","x","twitter","li","link","bio","ad","ads"]
R=lambda a,b: [str(i) for i in range(a,b+1)]
COMMON=["finish"]+["start-"+d for d in ("pc","phone","vr")]+["open-"+s for s in SRC]+["from-"+s for s in SRC]
W={
 "w01": ["all-lit","stare","stare-passed"]+["lamp-"+i for i in R(0,20)]
        +["quit-at-lamps-"+i+x for i in R(0,20) for x in ("","-stare")],
 "w02": ["catch-1","catch-6","catch-12","catch-20","catch-26","comet","comet-hit","comet-woken","ember-hit","embers-start"]
        +["quit-at-"+p+"-"+i for p in ("intro","stars","red","comet","sky") for i in R(0,40)],
 "w03": ["dark","eye","eye-held","rise","whoa"]+["found-"+i for i in R(0,12)]
        +["quit-at-"+p for p in ("menu","","dark","eye","lights","rise","sink","surface")]+["quit-at-find-"+i for i in R(0,12)],
 "w04": ["game","gran","half","held","quake","whoa"]+["tag-"+i for i in R(0,5)]
        +["quit-at-"+p for p in ("menu","","dawn","gran","quake","wake")]+["quit-at-game-"+i for i in R(0,20)],
 "w06": ["moved","d1","d2","d3","tall","look-up","eyes-open","reach","yt-click","again","zap-1","zap-10"]+["rank-"+r for r in "SABC"]
        +["hit-"+i for i in R(1,5)]+["spotted-"+i for i in R(1,3)]+["quit-at-"+p+"-"+i for p in ("go","tall","hand") for i in R(0,2)],
 # Gloamrun: The Last Train (ranta46.github.io/TheHush/), counter since 2026-11-01
 "ride": ["page/open","ride/again"]+["ride/01-board-"+d for d in ("pc","phone","vr")]
        +["ride/"+c for c in ("02-town-edge","03-fast-run","04-needle","05-bridge-warning","06-the-gap","07-tunnel-in","08-tunnel-out","09-rail-end","10-whale-landing","11-first-morning")]
        +["quit/"+k+"-at-"+c for k in ("closed","exit") for c in ['00-menu', '01-board-pc', '01-board-phone', '01-board-vr', '02-town-edge', '03-fast-run', '04-needle', '05-bridge-warning', '06-the-gap', '07-tunnel-in', '08-tunnel-out', '09-rail-end', '10-whale-landing', '11-first-morning']],
 # Paint Parade game (ranta46.github.io/paintparade/), counter since 2026-12-13 (not a VR work; read by the Paint Parade daily run)
 "pp": ["auto-more","auto-more2","more-tap","paint-btn-lo","tap-any2","dead-tap","talk-blob-1","talk-blob-2","talk-blob-3","b1-ff","home-tile-talk","talk-open","talk-ans","talk-day2","talk-day5","talk-story","talk-col-1","talk-col-2","talk-col-3","talk-col-4","talk-grey-1","talk-grey-2","talk-grey-3","auto-demo5","demo-tap5","ny-card","ny-hat","ny-wish-1","ny-wish-2","ny-wish-3","paint-btn","paint-btn-tap","song-hear","song-poke","open-hid","ua-bot","iab-tt","iab-ig","iab-fb","iab-line","seen-new","input-new","left-notap-v0","left-notap-v3","left-notap-v10","left-notap-v30","no-rrect","js-err","js-err-new","tap-any","auto-demo","demo-tap1","new","day","instant","ret-d1","ret-d7","ret-d30","ret-w1","run-normal","run-daily","run-challenge","end","share","share-card","chal-open",
        "tap1","tap-near","guide-plink","notap-7s","left-notap","revive-shown","revive-short","revive-use","reroll-short","reroll-use","install-tip","install-click",
        "story-start","cold-start","run-story","ch1-done","ch1-board-1","ch1-board-2","ch1-board-3","ch1-board-4","ch1-board-5","ch1-board-6","ch1-fail-1","ch1-fail-2","ch1-fail-3","ch1-fail-4","ch1-fail-5","ch1-fail-6","ch2-want","home-open","member-view","member-want","shop-open","away-collect","visitor-see","member-lvl","member-unlock","double-want","ch2-start","ch2-done","ch3-want","ch3-start","ch3-done","ch4-want","ch4-board-1","ch4-board-2","ch4-board-3","ch4-board-4","ch4-board-5","ch4-board-6","ch4-fail-1","ch4-fail-2","ch4-fail-3","ch4-fail-4","ch4-fail-5","ch4-fail-6","ch4-done","ch5-want","notes-open","note-1","note-2","note-3","note-4","note-5","note-6","note-7","note-8","note-9","note-10","note-11","note-12","note-13","note-14","ad-offer-revive","ad-want-revive","ad-offer-stars","ad-want-stars","ad-want","win-next","win-map","map-play","visit-photo","visit-tap","photo-new","photos-open","ev-open","ev-play","snow-board-1","snow-board-2","snow-board-3","snow-fail-1","snow-fail-2","snow-fail-3","snow-done","snow-hat","clip-hello","fr-hello","src-fr","invite-open","invite-send","invite-shared","invite-copy","fr-reward","fr-cape","home-story","pic-share","pic-shared","pic-save","pic-hello","stk-open","stk-send","stk-shared","stk-save","stk-hello","src-stk","home-tile-stk","stk-face-hi","stk-face-yay","stk-face-thx","stk-face-love","stk-face-wow","stk-face-night","src-pic","plink-poke","plink-tickle"]+["home-tile-"+t for t in ("event","notes","members","fit","deco","invite","practice","daily","shop")]+["photo-%d"%i for i in range(1,13)]
        +["ch2-board-"+i for i in R(1,6)]+["ch2-fail-"+i for i in R(1,6)]
        +["ch3-board-"+i for i in R(1,6)]+["ch3-fail-"+i for i in R(1,6)]
        +["ch1-board-"+i for i in R(1,6)]+["ch1-fail-"+i for i in R(1,6)]
        +["keep-open","keep-nudge","keep-copy","keep-shared","keep-load-open","keep-load","keep-bad"]+["help-offer","help-on","help-win"]+["recap-show","recap-go","recap-skip"]+["vote-open","vote-hello","vote-cast","vote6-follow","vote6-friends","vote6-hat","vote-res","vote-later","vote-ch5end","vote-invite","home-tile-vote","src-vote"]+["parade-tap"]+[p+str(n) for p in ("parade-","parade-tap-","pnext-") for n in (2,3,4,5)]+["name-ask","name-edit","name-set","name-change","name-skip"]+["idle-b1","b1-tap3","b1-half","b1-almost","left-b1"]+["ch5-start","ch5-done","ch6-want"]+["ch5-board-"+i for i in R(1,6)]+["ch5-fail-"+i for i in R(1,6)]
        +[p+"-"+o for p in ("offer-view","offer-tap","buy-intent") for o in ("starter","pass","support")]+["price-"+t+"-tap" for t in ("1","3","5")]
        +["board-"+i for i in R(1,10)]+["board-15","board-20","board-25","board-30"]+["src-"+s for s in ("tt","yt","ig","th","bs","pin","sv","itch","crazy","reddit","mcard")]+["deco-open","deco-buy-roof","deco-buy-flag","deco-buy-lamp","member-share","fit-open","fit-buy-hat","fit-buy-cape","fit-buy-baton","fit-pack-want"],
 # Gloamrun character game (ranta46.github.io/TheHush/, 2D nights), counter since 2026-12-22; old ride = "ride" (classic.html)
 "gl": ["open","first-tap","ret-d1","ret-w1","home-open","retry-want","clue-want","pass-want","shop-open"]
        +["night-"+i+"-"+x for i in R(1,20) for x in ("start","done")]
        +["fail-"+b for b in ("count","hide","hide-air","lights","hush","signal","find","hum","call")]
        +["day","core-done","ch1-done","ret-m1","away-seen","lock-seen","ad-want-unlock","share"]+["share-n"+i for i in R(1,20)]
        +[p+"-"+o for p in ("offer-view","offer-tap") for o in ("starter","pass","support")]
        +["buy-intent-starter-"+c for c in ("99","199")]+["buy-intent-pass-"+c for c in ("299","399","499")]+["buy-intent-support-499"]
        +["src-"+s for s in ("yt","tt","ig","th","bs","fb","pin","x","share","pwa")]
        +["title-tap","count-help","retry","n1-b2","n1-b3","ch2-done","n1-ask","n1-auto-ans","n1-watch-win","auto-title","auto-title-wall","notap-5s-f0","notap-5s-flo","notap-5s-fok"]
        +["offer-view-plush","offer-tap-plush","buy-intent-plush-2499","buy-intent-plush-2999","src-card"]
        +["card-open","card-save","card-share","card-m0","card-m1","card-m2"]
        +["fail-return","fail-lure"]
        +["fail-shuffle","fail-dawn","fail-dawn-still","season1-done","s2-want","fail-door","s2-n1-done","fail-hang","s2-n2-done","fail-ticket","s2-n3-done","fail-snow","s2-n4-done","fail-bells","s2-n5-done","fail-beam","s2-n6-done","offer-view-s1pack","offer-tap-s1pack","buy-intent-s1pack-499","buy-intent-s1pack-699"]
        +["style-open","stars-short","ad-want-stars"]+["style-"+a+"-"+i for a in ("buy","use") for i in ("f-gold","f-blue","f-rose","f-moon","w-wood","w-blue","w-moss","w-brass","s-red","s-plum","s-teal")]
        +["wall-open","draw-open","draw-save","draw-share","draw-card-save","src-fan"]+["draw-n"+str(i) for i in R(1,4)]
        +["clue-"+p for p in ("pip","tam","wren","gus","ivy","bo","finn","kit","sola","hobb","moss","juno","dot","mira","bram","nell","lumi","puff","hazel","fern")]+["watch-story","deep-lock"]+["deep-n"+str(i) for i in R(1,20)]
        +["notap-5s","auto-intro","auto-start"]+["left-notap-"+x for x in ("3","10","30","long")]+["soft-"+b for b in ("count","hide","hide-air","lights")]+["soft2-"+b for b in ("count","hide","hide-air","lights")]+["n1-assist-"+b for b in ("count","hide","hide-air","lights")]+["title-v2"]
        +["maker-open","my-play","my-start","my-done","my-share","my-open","my-bad","my-to-n1","src-my"]+["mk-"+b for b in ("count","hide","lights","hush","signal","find","hum","call","return","lure","shuffle","dawn","door","hang","ticket","snow","bells","beam")]
        +["pv-open","pv-vote","pv-change","pv-rook","pv-hush"]+["pv-"+p for p in ("pip","tam","wren","gus","ivy","bo","finn","kit","sola","hobb","moss","juno","dot","mira","bram","nell","lumi","puff","hazel","fern")]
        +["keep-"+x for x in ("open","copy","copy-prompt","share","nudge","open-link","load","load-no","bad")]+["src-keep"]
        +["night-21-start","night-21-done","fail-sway","fail-sway-seen","s2-n7-done","deep-n21","share-n21","clue-lark","pv-lark","mk-sway"]
        +["name-ask","name-set","name-skip","name-greet"]
        +["lost-seen","lost-return","lost-pip","lost-wren","lost-finn","lost-ivy","lost-hobb"]
        +["v22-open","v22-vote","v22-change","v22-follow","v22-lamp","v22-share","v22-link","v22-to-n1","src-vote"]
        +["src-ytp"]
        +["night-22-start","night-22-done","fail-follow","fail-follow-seen","s2-n8-done","deep-n22","share-n22","clue-wick","pv-wick"]
        +["night-23-start","night-23-done","fail-lamp","fail-lamp-seen","s2-n9-done","deep-n23","share-n23","clue-otto","pv-otto","mk-lamp"]
        +["night-24-start","night-24-done","fail-small","fail-small-seen","s2-n10-done","deep-n24","share-n24","clue-dew","pv-dew","mk-small","auto-title"]
        +["night-25-start","night-25-done","fail-wish","fail-wish-seen","s2-n11-done","deep-n25","share-n25","clue-tilly","pv-tilly","mk-wish"]
        +["night-26-start","night-26-done","fail-wind","fail-wind-heard","fail-wind-seen","s2-n12-done","deep-n26","share-n26","clue-pim","pv-pim","mk-wind"]
        +["st-open","st-named","st-win","st-fail","src-cr","press-open","press-copy"]
        +["n1-ask","demo-hand"]
        +["night-27-start","night-27-done","fail-march","fail-march-heard","fail-march-seen","s2-n13-done","deep-n27","share-n27","clue-tock","pv-tock","mk-march"]
        +["night-28-start","night-28-done","fail-fire","fail-fire-seen","s2-n14-done","deep-n28","share-n28","clue-pom","pv-pom","mk-fire"]
        +["night-29-start","night-29-done","fail-knock","fail-knock-open","s2-n15-done","deep-n29","share-n29","clue-bea","pv-bea","mk-knock","c-knock"]
        +["night-30-start","night-30-done","fail-hook","fail-hook-seen","s2-n16-done","deep-n30","share-n30","clue-olive","pv-olive","mk-hook","c-hook"]
        +["c-open","c-start","c-done","c-bad","c-to-n1","src-typed","c-auto","c-soft","c-tap","saw-see","saw-thank","saw-thank-first","saw-skip"]+["saw-thank-n"+str(i) for i in range(1,31)]+["c-"+b for b in ("count","hide","lights","hush","signal","find","hum","call","return","lure","shuffle","dawn","door","hang","ticket","snow","bells","beam","sway","follow","lamp","small","wish","wind","march","fire")],
 # Ranta's Lantern House (ranta46.github.io/paintparade/ranta/), counter since 2026-12-23 (open = first visit per device, day = daily active)
 "rl": ["open","day","first-tap","core-done","chapter-1-done","ch1-done","ret-d1","ret-w1","ret-m1","hint-want","ad-want-hint","extra-want","shop-open","clip-tap","clip-made","clip-share","clip-save","clip-fail","clip-nosupport","src-clip","friend-tap","friend-tap-5","friend-tap-15"]
        +["puzzle-"+i+"-"+x for i in R(1,10) for x in ("start","done")]
        +[p+"-"+o for p in ("offer-view","offer-tap","buy-intent") for o in ("starter","pass","support")]+["price-"+t+"-tap" for t in ("1","3","5")]
        +["src-"+s for s in ("yt","tt","ig","th","bs","fb","pin","x","share")]
        +["door-open","door-start","door-done","gift-open","gift-give","bond-3","bond-5","gift-pick-warm","gift-pick-song","gift-pick-snow","gift-love","gift-ok","gift-like-known","gift-love-known","share-tap","share-done"]
        +["puzzle-"+i+"-"+x for i in R(11,15) for x in ("start","done")]+["ch2-start","chapter-2-done","ice-melt","paid-shop-open","offer-pop"]+["deco-buy-"+d for d in ("rug","lights","tree")]
        +["puzzle-"+i+"-"+x for i in R(16,20) for x in ("start","done")]+["ch3-start","dusk-meet","chapter-3-done","dark-reveal"]
        +["light-send-tap","light-send-done","light-send-copy","gift-recv","src-gift","send-menu"]+[p+"-giftpass" for p in ("offer-view","offer-tap","buy-intent")]+["price-2-tap"]
        +["walk-offer","walk-start","walk-back","walk-back-later","walk-cut","diary-open"]+["walk-page-"+i for i in R(1,12)]
        +["puzzle-"+i+"-"+x for i in R(21,25) for x in ("start","done")]+["ch4-start","chapter-4-done","star-pair","ch5-offer-view","ch5-pass-tap"]
        +["puzzle-"+i+"-"+x for i in R(26,30) for x in ("start","done")]+["ch5-start","chapter-5-done","paper-lit","ch6-offer-view","ch6-pass-tap","clip-from-end"]
        +["puzzle-"+i+"-"+x for i in R(31,35) for x in ("start","done")]+["ch6-start","chapter-6-done","boat-lit","ch7-offer-view","ch7-pass-tap"]
        +["puzzle-"+i+"-"+x for i in R(36,40) for x in ("start","done")]+["ch7-start","chapter-7-done","wind-catch","ch8-offer-view","ch8-pass-tap","ranta-tap","ranta-tap-pz","ranta-share"]
        +["puzzle-"+i+"-"+x for i in R(41,45) for x in ("start","done")]+["ch8-start","chapter-8-done","swap-tap","ch9-offer-view","ch9-pass-tap"]
        +["puzzle-"+i+"-"+x for i in R(46,50) for x in ("start","done")]+["ch9-start","chapter-9-done","bell-ring","frost-tap","ch10-offer-view","ch10-pass-tap"]
        +["puzzle-"+i+"-"+x for i in R(51,55) for x in ("start","done")]+["ch10-start","chapter-10-done","shut-tap","lamp-lit","ch11-offer-view","ch11-pass-tap"]
        +["puzzle-"+i+"-"+x for i in R(56,60) for x in ("start","done")]+["ch11-start","chapter-11-done","fur-breath","fur-keep","ch12-offer-view","ch12-pass-tap"]
        +["puzzle-"+i+"-"+x for i in R(61,65) for x in ("start","done")]+["ch12-start","chapter-12-done","fog-tap","fog-clear","ch13-offer-view","ch13-pass-tap","keep-11-look","keep-12-look"]
        +["puzzle-"+i+"-"+x for i in R(66,70) for x in ("start","done")]+["ch13-start","chapter-13-done","button-press","sew-tap","ch14-offer-view","ch14-pass-tap","keep-13-look"]+["vote-"+v for v in ("pancake","muffin","boot","soup")]
        +["puzzle-"+i+"-"+x for i in R(71,75) for x in ("start","done")]+["ch14-start","chapter-14-done","wheel-turn","ch15-offer-view","ch15-pass-tap","keep-14-look"]+["vote-"+v for v in ("waffle","marsh","lolly","pretzel")]
        +["puzzle-"+i+"-"+x for i in R(76,80) for x in ("start","done")]+["ch15-start","chapter-15-done","ice-lamp-lit","ch16-offer-view","ch16-pass-tap","keep-15-look","offer-view-daypass","offer-tap-daypass","buy-intent-daypass","price-0-tap"]+["vote-"+v for v in ("croissant","ginger","dumpling","honey")]
        +["puzzle-"+i+"-"+x for i in R(81,85) for x in ("start","done")]+["ch16-start","chapter-16-done","door-jump","ch17-offer-view","ch17-pass-tap","keep-16-look"]+["vote-"+v for v in ("potato","orange","chestnut","teabag")]+["land-f-"+f for f in ("croissant","gman","dumpling","honey","biglamp")]
        +["vote-open","vote-from-end"]+["vote-"+v for v in ("donut","icecream","candle","kettle","pie","toast","duck","pudding","popsicle","lunchbox","egg","bowl","cupcake","thermos","jelly","riceball")]
        +["box-open"]+["keep-"+str(i)+"-look" for i in range(1,11)]
        +["home-open","home-install","src-home","title-v2","title-share"]+["title-nudge","title-auto","title-auto-tap","left-notap","left-notap-auto"]+["open-hid","title-seen"]+["title-auto-story","p1-zero","p1-direct","left-notap-in-story","left-notap-in-puzzle"]+["tap1-in-"+x for x in ("story","puzzle","house")]+["left-notap-"+x for x in ("s0","s3","s10","s30")]+["ua-bot"]+["iab-"+x for x in ("tt","ig","th","fb","line","x","none")]+["tap1-"+x for x in ("s1","s3","s5","s10","s30")]+["title-play-view","title-play-tap","title-play-early-view","title-play-early-tap"]+["intro-s1","intro-s2","intro-auto"]+["ny-card","ny-card-auto","ny-card-house","ny-later","ny-share","ny-sun","ny-wish-view","ny-wish-friends","ny-wish-chapter","ny-wish-plush"]
        +["land-f","land-f-share","fav-home"]+["land-f-"+f for f in ("mug","mitten","cookie","teacup","globe","scarf","teddy","cake","bell","teapot","sock","bauble","bun","slipper","cane","boot","ltree","snowman","sled","cloud","flake","kettle","candle","donut","duck","cupcake","pancake","icecream","marsh","icehouse")]
        +["m01-view", "m01-view-auto", "m01-view-shop", "m01-flake", "m01-flake-first", "m01-get-scarf", "m01-get-garland", "m01-get-mitts", "m01-all", "m01-new-scarf", "m01-new-garland", "m01-new-mitts", "m01-play", "m01-wear", "m01-off", "m01-buy-view", "m01-buy-want", "buy-intent-m01set", "offer-view-m01set", "offer-tap-m01set"]+["m02-view", "m02-view-auto", "m02-view-shop", "m02-flake", "m02-flake-first", "m02-get-rscarf", "m02-get-hchain", "m02-get-cocoa", "m02-all", "m02-new-rscarf", "m02-new-hchain", "m02-new-cocoa", "m02-play", "m02-wear", "m02-off", "m02-buy-view", "m02-buy-want", "buy-intent-m02set", "offer-view-m02set", "offer-tap-m02set"]+["wish-view","wish-view-auto","wish-view-house","wish-view-link","wish-give","wish-give-first","wish-give-3","wish-light","wish-m1","wish-m2","wish-m3","wish-m4","wish-ask","wish-ask-done","wish-ask-copy","src-wish"]+["ev1-view","ev1-view-house","ev1-view-auto","ev1-start","ev1-home","ev1-sooner-view","ev1-sooner-want","ev1-sooner-no","buy-intent-evsooner","offer-view-evsooner","offer-tap-evsooner"]+["ev1-start-"+str(i) for i in (1,2,3)]+["ev1-done-"+str(i) for i in (1,2,3)]
        +["hug","hug-first","plush-view","plush-view-hug","plush-view-shop","plush-want","plush-no","buy-intent-plush"]+[f"plush-price-{p}-view" for p in (15,24,35)]+[f"plush-want-{p}" for p in (15,24,35)]+[f"plush-next-{i}" for i in ("mug","cookie","mitten","teacup","hoshi","none")]
        +["p1-hand","p1-hand-idle","p2-hand","p2-hand-idle","p3-hand","p3-hand-idle","p1-tile","p1-tile-hand","p1-1tap"]
        +["visit-open","visit-light","visit-play","visit-home","visit-send-tap","visit-send-done","visit-send-copy","visit-back","src-visit"]
        +["save-open","save-nudge","save-copy","save-shared","save-copied","save-load-open","save-load","save-new","save-bad"],
 "w05": ["echo","face","follow","look-down","rise","storm","touch","whoa"]+["bell-"+i for i in R(0,12)]
        +["quit-at-"+p for p in ("menu","","edge","face","glow","rise","spiral","storm")]+["quit-at-echo-"+i for i in R(0,12)],
}
VER={"w06":"v2"}
def key(w,ev,ver=None):
    import re
    ver=ver or VER.get(w,"v1")
    return re.sub(r"[^A-Za-z0-9_.-]",".",f"{w}.{ver}.{ev}")[:64]
def get(k):
    # abacus rate limit is 30 requests / 10 s; 429 must be retried, not counted as 0
    for a in range(6):
        try:
            r=urllib.request.urlopen(urllib.request.Request(f"https://abacus.jasoncameron.dev/get/{NS}/{k}",headers={"User-Agent":"tremenvr"}),timeout=10)
            return json.loads(r.read()).get("value",0)
        except urllib.error.HTTPError as e:
            if e.code==404: return 0   # 404 = never happened
            time.sleep(5)
        except Exception:
            time.sleep(3)
    return None   # unknown (could not read)
def collect():
    os.makedirs(OUT,exist_ok=True); res={}; bad=[]
    for w,evs in W.items():
        for ev in (evs if w in ("ride","pp","gl","rl") else COMMON+evs):
            v=get(key(w,ev))
            if v is None: bad.append(f"{w}.{ev}")
            elif v: res.setdefault(w,{})[ev]=v
            time.sleep(0.4)
    d=datetime.date.today().isoformat()
    data={"date":d,"source":f"abacus {NS} (cumulative since 2026-10-30)","works":res}
    if bad: data["failed_keys"]=bad
    json.dump(data,open(os.path.join(OUT,d+".json"),"w"),indent=1)
    return data
# usage in Blender: exec(open(path).read()); print(json.dumps(collect()))
def collect_bg():
    # runs in a background thread so Blender (and a running render) is not blocked; result file appears in OUT
    import threading; t=threading.Thread(target=collect,daemon=True); t.start(); return "started"
