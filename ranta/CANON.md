# RANTA CANON（正典）— 全エピソード必読

このファイルと ranta_engine.py がキャラクターの正典。人間のプロデューサー（森さん）の指示：
**主人公の見た目・行動・あらゆる面で一貫性を持たせること。**

## 文字と言語（森さんの指示・2026-09-28・全動画の絶対ルール）
- 動画に出る文字は、日本語ではなく**誰でも読める簡単な英語**だけ。タイトルも含む。
- EP_TITLE：短い簡単な英語（例："A Little Light" "The Lost Firefly"）。32文字以内。
- CAPTION：冒頭の情景を1文、簡単な英語で（例："One night, on a rooftop."）。不要なら None。
- END_NOTE（任意）：終わりの画面の1行。簡単な英語、34文字以内。kit/experiments.json が指示したときだけ使う（例："Follow Ranta for Episode 25"）。無ければ "To be continued"。
- SYNOPSIS：簡単な英語で2〜3文。
- 投稿のタイトル・本文・ハッシュタグも簡単な英語。キャラ名は "Ranta"、相棒は "Hoshi"。
- 使う単語は小学生でも分かるレベル（A1〜A2）。難しい単語・慣用句・スラングは使わない。
- エンジンの check_english() と build.py の canon_check が、英語以外の文字を止める。

## 掴み・長さ・縦型（2026-09-29 追加。再生0回が続いた対策。build.py が一部を自動チェック）
- 投稿するのは 9:16 のフル画面動画（1080×1920）。エンジンが縦で直接描く。16:9 はライブラリ用。
- **0秒目からランタが画面にいる**。人のいない屋上の風景や、歩いて入ってくる場面から始めない（チェックで止まる）。
- **最初の1〜2秒で「困りごと」を見せる**（例：震える子猫がもう画面にいる、星が落ちてくる）。説明の前に出来事。
- 本編は **18〜35秒**（2026-12-28 更新：長さテストのため 12〜35秒に。根拠：IG のブレイク回は skip 25〜39% だが平均視聴 7〜11秒で18秒の本編を見切れていない。ep61 から13秒版を試し、skip・平均視聴率で判定。キャラは変えない）。＋終わりのタイトル画面 3.5秒。だらだらした「間」を作らない。
- CAPTION は40文字以内、0.2〜3秒だけ出る。無くてもよい（出来事が掴みになるなら None が良い）。
- 縦型の画面は狭い（キャンバス幅で約800px）。ランタと相手役は横に 500px 以内に置き、動きは上下（空から落ちる・上に昇る）を中心に。必要なら `camera_v(t)` で縦型専用の構図を書く。
- テンポの見本：`episodes/ref_hook_ep01.py`（第1話を新ルールで詰めた版。星が0〜2秒で落ちてくる）。

## 2026-12-06 再始動（森さんの指示「ランタで始めろ」）と、キャラは Claude がデータで育てる
- 森さんの指示：キャラの設定は Claude が蓄積データから決めて改良する（許可は求めない）。一本一本をバズらせるつもりで作り、結果（数・月額収益・好かれ度の3本柱）にこだわる。優れた他作品の分析と組み込みに一番力をかける（アイデア・構成・技法は使ってよい。キャラ・デザイン・名前・音楽・セリフ・場面のそっくりな再現は使わない）。
- 一貫性の絶対ルールは守る：見た目（エンジン）・しゃべらない・灯りを分ける・少し臆病・テーマは変えない。改良は「足す・はっきりさせる」形で、決めたらこの節に日付と根拠を書き、以後の全話で同じにする。改良は週に1つまで。
- データから分かっていること（2026-12-06 時点、ranta/LEARNINGS.md とメトリクールより）：
  - 一番伸びたのは TikTok で第15話かぼちゃ（882再生・シェア11）、第16話おばけ（969再生・いいね47）、第14話くらげ（907）。YouTube ショートは第14〜15話・第30話で1,200〜1,700回。
  - 10/18〜10/23 は YouTube が1〜6回に落ちた。同じ型のタイトル（"A little X falls and loses its glow"）と同じ筋を毎日くり返したのが原因とみる → 毎話「筋の形」と最初の絵とタイトルの型を変える（下の「毎話の変化」）。
  - 9/28 以降、約4,700再生でフォロー0。最大の課題は「好かれてフォローされること」。
- 毎話の変化（2026-12-06 決定）：物語の型（出会い→じっと見る→…→笑う）は守るが、次の4つは前の3話と同じにしない：①最初の1秒の絵（落ちてくる／すでに倒れている／追いかけてくる／隠れている…）②相手役の種類（動物・物・自然・食べ物・季節）③タイトルの文型 ④山場の見せ方（跳ぶ3回・光の輪・空いっぱいの星…）。
- 季節：12月は冬・雪・クリスマス・年末の相手役を半分くらいまで入れてよい（H1 は10月のハロウィンで不利だったので、季節だけに頼らない）。

## 実証済みのパターン（週次分析で3回以上の検証を通った仮説だけを書く）
- （まだなし。検証中の仮説は kit/hypotheses.json、いま走っている実験は kit/experiments.json）
- これまでの学び（確定・否定・運用の事実）の累積は kit/LEARNINGS.md。記録は消さずに永久に蓄積する（森さんの指示 2026-10-02）。

## 見た目（ranta_engine.py の draw_ranta が唯一の正解）
- 造形・寸法・配色はエンジンのコードで固定。エピソード側で描き直したり、パーツ（腕・帽子・服・アクセサリ）を足したりしない。
- 表情は mouth ∈ {smile, grin, sad, o, line} × 目の向き(lookx/looky) × まばたき × 炎 で作る。
- スケール sc=1.25 固定。build.py の canon_check が違反を止める。

## 炎の文法
- flame 0.32〜1.8。0.32 は灯りを分けた直後の最小値。1.0 が通常、1.35 が「灯りが返ってきた後」。
- 青白い炎（sad>0）は「かなしい」ときだけ。その間の口は sad / o / line。
- おどろき＝一瞬 1.6 に伸びて1回跳ねる。よろこび＝その場で1〜2回跳ねる。

## 性格・行動
- しゃべらない。セリフ・吹き出し・字幕で気持ちを説明しない（冒頭の短い英語の情景キャプションのみ可）。
- 困っている相手に会ったら、まず近づいて「じっと見る」(mouth=line, 相手に視線)。いきなり解決しない。
- 解決は必ず「自分の灯りを分ける」形。奪う・壊す・力でねじ伏せる・炎で燃やす・攻撃は禁止。
- 少し臆病：突然のことには跳ねて驚き、一歩引く。それでも最後は相手に近づく。
- 腕はない。触れる・示すときは体ごと傾ける(lean)。歩きはちょこちょこ、少し前傾。
- まばたきは3〜4秒に1回（auto_blinks を使う）。

## 物語の型（各話必須）
出会い → じっと見る → かなしみ/困りごと → ひらめき → 灯りを分ける（炎が小さくなる）→ 相手が輝く → 灯りが大きくなって返ってくる → 正面を向いて笑う → タイトルカード
- テーマ：「分けた灯りは、大きくなって返ってくる」
- 舞台：夜の街の屋上（build_background）。物語は基本的に夜。
- 相手役：毎話ちがう「光や温もりを失ったもの」（例：迷子のホタル、冷えた子猫、消えかけのネオン文字、しおれた鉢植え、雨に濡れた紙飛行機）。ホシ（draw_hoshi）は空から見守るレギュラーで、ときどき登場してよい。
- 新しい相手役はエピソードファイル内に自作の描画関数で描く。ランタと同じ画風：丸みのある形、濃い線(58,36,40)、点の目＋白いハイライト、淡いほほ。
- 長さ：本編 18〜35秒＋タイトル画面 3.5秒。
- 同じ相手役・同じ筋を繰り返さない（story_log.json を必ず確認）。

## 音
- 音色は ranta_sound.py の楽器のみ（オルゴール・パッド・ベース・トッ・ぽよん・ノイズ）。
- 冒頭〜中盤で THEME か THEME_B を1回鳴らす。最後は snd.title_music()（引数なし）で固定。
- 0秒目から音を鳴らす（無音で始めない）。
- 足音は歩いている間だけ steps() で。跳ねたら boing。

- 2026-12-07: Ranta is a LANTERNFOLD STUDIO original. A tiny folded-paper lantern is hidden in every episode (studio easter egg).
  In-world it is a little paper lantern Ranta never notices.
- 2026-12-10: SIGNATURE fixed (spread engine; reason: Ranta is silent, so its "word" must be a gesture + sound people can
  name and repeat): "THE SHARE" - flame touches flame, a spark jumps, the same 2-note ting; end card line "Glow on." Every
  episode, never changed. (This is the week's one character improvement.)
- 2026-12-14: PARTNER RULE (reason: Instagram, 82-89% of our views, broke out 3/3 times with cozy winter objects/food - mug 1,225,
  mitten 1,153, cookie 1,115 - and 0/4 with living things/weather - bird 40, cloud 112, owl 143, plus snowman 112; skip rate 30-34% vs 41-82%):
  Ranta's partners are by default small cozy THINGS that come alive (with a face: food, toys, decorations, winter clothes).
  Animals, weather or nature at most 1 episode in 4. Ranta himself does not change. (This is the week's one improvement.)
- 2026-12-21: FRAME-0 RULE (reason: Instagram, ~80% of our views - frame 0 with the partner already physically stuck/trapped or crashing hard beside Ranta broke out 4/4 (scarf on a pole 1,196, teddy in ice 1,091, rice cake crashing in 1,146 at 24 h, light string 668), while slide-in / hidden under a lid / still falling / lying on its side stayed at 8-143 (ep47, 48, 49, 52); skip 25-36% vs 36-75%):
  frame 0 always shows the partner ALREADY in physical trouble right next to Ranta (stuck, trapped, tangled, crashing) with a sound in the first 0.6 s. Never open on a partner that is only falling, sliding in, hiding or lying still. Ranta himself does not change. (This is the week's one improvement.)
