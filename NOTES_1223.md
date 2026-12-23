# 12/23 朝の依頼の作業メモ（途中経過）
- アプリ：commit 9aeaaab（main に push 済み）。第27弾＝羊500匹「まどろみの声」（vc_sheepE、部品式、snd/sheepE/c00–c49.m4a＋br0–4.m4a、間1〜10秒・息遣いON/OFF）、オノマトペ14語を snd/o2_*.m4a に差し替え＋NEW（NEWB=t1223）、5秒カード削除、睡眠プログラムに「オノマトペと音」（ONOMIX 10組）「ノイズコレクション」「瞑想」「朗読」（お試し＝既存の vc_medi1 / vc_story1）。一本線イラスト img/pg/{ono,noise,medi,story}_line.svg
- 道具：work/app27/assets27.py（音の用意）、patch27.py・patch27b.py（アプリへの反映。1回きり、適用済み）
- Codemagic：ビルド #53（iOS → TestFlight、main）を 12/23 に開始。URL: https://codemagic.io/app/6b17b80109e7be3f210c0528/build/6b2b0a14c27e67b17a6a241c
- 音読さん：声ちがいの試聴（男性13・女性6＝Luna 2種＋Sophie/Iris/Misa/Anna、各3匹）と、朗読2・瞑想2（Ellis・声色値1118064403）を生成中。ページ内の __J2（q/done/err/seed）と __O3（blob）。台本は __TX
- 古い羊の声3つ（vc_sheepA/D/Y）は残してある。消すかはユーザーに確認
- Noizの既存の声（柔らかい声・癒し手）の商用条件は未確認（12/23 0:57 に contact@noiz.ai へ問い合わせ済み、返信待ち）。TestFlightには入れたが、公開前に要確認
- にゃんにゃん・よし＝癒し手、ふか＝夜凪 栞 クリア（自分の声）、むにゃ・こと・てくてく・とろ〜ん＝柔らかい声
- Codemagic ビルド #53 は成功（publishing まで完了、Apple側の処理待ち）
- 試聴ページ（slug 652eb24c…、版 1797983165-3834、保存キー onocheck28）：男性8（Kai/Yann/Chris/Hugo/Reid/Hope/Gray/Noah）、女性6（LunaS/LunaY/Sophie/Anna/Misa/Iris）、朗読2・瞑想2（Ellis）。作り方は voice27/build_v27.py・page_v27.py、声色値は voice27/raw/seed.json。男性の残り5（Ash/Eden/Leo/Roy/Sam）は raw にあるがページには未掲載
- まだ入れていないもの：サウンド一覧の名前変更（12/22のメモ分）、朗読・瞑想の音読さん版のアプリ反映（声が決まってから）、1〜500を1本にしたmp3は app27/out/sheep_1_500.mp3（67分・間4秒）

## 12/23 昼の追加（ユーザーの回答：◎の声ぜんぶで500匹／朗読・瞑想は10分・30分・40分／古い羊の声は消す／（ふわ息）は外す）
- 女性はAnnaをやめて Chloe（可愛い系・ピッチ+0.5・声色値 -426600702・指示TK）に決定。羊の声は Ellis・Luna（低めでミステリアス、ピッチ-1、1159331455）・Chloe・Kai（-922703256）・Hugo（931622172）・Hope（363510757）の6つ
- 同じ声色値＋同じ文だと、音読さんは同じ音を返す（作り直しても同じ）。おかしい回は文を分けて作り直す。hope_087 は最後の羊が切れていたので hopeA_087（436〜438）と hopeB_087（439〜440）に分けて作成中 → sheep4.py で特別扱いが必要（未対応）
- app27/sheep4.py：4声（kai/luna/hugo/hope）を部品化（snd/sheepK・L・G・P、out/sheep_*.json）。luna 0・86 は中身を見て問題なしと判断。chloe は未処理（生成中。ondoku_chloe500.bin として保存→ raw_chloe → sheep4 に ('chloe','C') を足す）
- app27/patch27c.py 適用済み（古い羊3つ削除、（ふわ息）外し）。patch27d.py は未適用（`sheep`＝6声、`long`＝朗読・瞑想の同梱）
- long27/：texts27.py（台本）→ jobs27.py（168回ぶん、meta27.json に文ごとの間）→ 音読さんで生成中（__O3 に story*/medi*）→ build_long.py <pack…> で snd/vc/*.m4a と out/dur.json
- 聞きくらべページ（版 1797995940-0d3c、onocheck29）は女性の比較用。作業が終わったら必要に応じて入れ替え
- アプリは未コミットの変更あり（patch27c）。全部そろったら commit → push。TestFlightはユーザーが頼んだら
- 13:25 羊6声をアプリに反映して push 済み（patch27d.py sheep 適用済み）。Chloeは chloe_020/071/076/082 を1匹ずつ作り直し（chloeS_NNN）、Hopeは 087 を3匹＋2匹に分けて作り直し。残り：朗読・瞑想（音読さんで生成中）→ 全部できたら __pack（keys: story*/medi*、1本100MB前後なので2〜3個に分ける）→ stage → `cd long27 && python3 build_long.py <bin…>` → `cd app27 && python3 patch27d.py long` → 文法チェック → commit/push → 報告
- ユーザーに質問中：ダウンロード中に鳴らないのは①タップした音自体がDL中 ②前に聞けた音が別のDL中に鳴らない、のどちらか
- 13:45 朗読3・瞑想3を組み立て（long27/build_long.py、要確認の回なし）、patch27d.py long を適用、アプリ push 済み。TestFlightは未ビルド（頼まれたら）。聞きくらべページは女性比較のまま。音読さんの残り文字数は未確認
- 16:45 ユーザー報告：DLが必要な音をタップしてDL中、ほかの音が鳴らなかった気がする。コード上は止める作りではなく、PCの再現テストでもほかの音は開始処理まで進む（音そのものはPCで確認不可）。切り分け用のログ（tap／鳴った／DL開始・完了・失敗）を追加して push（patch27e.py）。次のTestFlightに入る
- 18:20 TestFlight ビルド #54 成功（commit 38c97df＝羊6声・朗読3・瞑想3・ログ追加）。Apple処理待ち
- ホームのデザイン案：Designキャンバス slug 093dc882-61ed-4cc2-8dc2-328d53eaf935（気分A〜D、つづきA〜C、新着A〜C）。元ファイルは work/design27/project。ユーザーの選択待ち → 決まったらアプリに実装
- 質問への回答：古事記・走れメロスの読み聞かせ。日本では1967年以前没の作者は保護期間終了。米国は別ルール（走れメロスは1940年発表＝95年で2035年末までの可能性）→ 配信国を日本だけにするか、宮沢賢治・新美南吉・芥川・漱石を優先
