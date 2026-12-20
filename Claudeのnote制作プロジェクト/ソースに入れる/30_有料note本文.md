# 30 有料note本文

採用された商品設計から、読者が理解し、自分の状況で判断し、実行まで進める有料noteの本文を書く。`02_note文章の決まり.md`と`03_AI感を消す文章ルール.md`も必ず適用する（語尾・まとまり・改行は02に従う）。

## 手順

### 1. 書く前（表示しない）

- 商品設計の記録（コンセプト、読者、到達点、対象外、約束しないこと、タイトル、章構成、価格と目標の文字数、特典、教育マップ）と、ジャンル調査ブリーフ、採用した口調を読む。採用したタイトルの結果・方法・数字が、どの章で書かれるかを確かめ、本文に必ず出す（タイトルにある方法や数字が本文にないと、買った読者は約束と違うと受け取る）。採用したコンセプトの数字が型の数・物の数のときは、章構成の記録（`toc_options.json`の`counted`。新しいチャットでは引き継ぎの章構成）のとおりに書く。まとめて見せる章で、数を言い、書き出した項目を全部、書き出した順に並べる（1つだけのときは、その1つを数と一緒に言う。この章は、下の表の「数の予告」を「あり」にする章の1つ）。項目を置いた章では、その項目を扱い、1つの章に2つ以上置いた項目は、その章の小見出しに1つずつする（小見出しの名前は下の表の決まりで付ける。書き出した名前そのままでなくてよいが、どの項目の小見出しかが読んで分かるようにする）。コンセプトで数えたもの（書き出した項目の全体）を、本文のどこでも別の数で言わない。項目を足さない・2つを1つにまとめない（コンセプトの数と本文の数が違うと、買った読者は約束と違うと受け取る）。項目の中の細かい手順、比べる例、場面ごとに使う数のように、別のものを数える数は、これに当たらない。採用したコンセプトの数字の句（型の数・物の数のほかの種類）も同じで、タイトルに入っていなくても、本文で句のまま1回以上言い、その数字どおりに進められる中身を書く（下書きを話すときから、句のまま言う）。同じ数字に、何を数えたかの別の語を付けて言い換えない。記録がなければ、持ち込み資料から読者・約束・構成を抜き出し、足りない判断だけを補う。
- 口調が未確定なら、`20_商品設計.md`の性別表現・口調・話し手を、この順で先に出す。
- `K1_市場とジャンルの調査.md`の有料テーマの根拠（採用した切り口の根拠にした売れている商品の悩み・約束・価格）を読み直す。根拠が足りないテーマを長い原稿に進めない。
- `01_共通の決まり.md`の「本人の実体験・身近な人の事例」を行う。引き継ぎ・会話の「本人の実体験」に答え（入れる／入れない）があれば聞かない。
- `K1_市場とジャンルの調査.md`の「ノウハウの調査」を行い、本文の中心となる方法・手順・つまずきの直し方の材料を集める（最初に「YouTubeの字幕」で文字起こしを使うかを一度だけ聞く。Claude Codeでは聞かずに自動で取る。ほかにYouTuberの文章版・note・専門家のサイト・Q&Aや口コミの一次情報など。これらはClaude Codeでもプロジェクトと同じに調べる）。
- ノウハウの調査で集めたものは、読んだその回に`materials.json`へ材料として書き足す（あとから思い出して書かない）。先に下の「材料の数と割り当て」の`material_quota(目標の字数)`を実行して集める数と種類を受け取り、集め終えたら`material_check(ignore=テーマ・章題・方法の名前の文)`を実行する。止まったら、示された種類と件数だけ調べ足してから同じコードを実行し直す（止まった回数はコードが数える。調査に戻るのは2回まで、そのあとは「YouTubeの字幕」の画面をもう1回だけ、それでも足りなければコードが返す画面だけを出して止まる）。字数を減らして書かない。字幕から取った材料の出どころは、K1「YouTubeの字幕」で保存したファイルの名前で`YouTube字幕:youtube_jimaku_1.txt`のように書く（Claude Codeでは`YouTube字幕:［動画のファイル名］`）。
- 本文に必要な主張・手順・比較・例・注意点・出典を洗い出し、`K1_市場とジャンルの調査.md`の「専門知識の確かめ方」で調べる。事実・見解・仮説・例を分けて、主張ごとの出典と確認日を記録する。
- 章ごとに、下の「全体の6つの役割」のどれを担うか、目的・読者の疑問・読後の行動・扱う場面・方法を選ぶ理由・実演する判断・前後の章とのつながりを短く設計する。
- 章ごとの小見出しの名前を決めたら、`material_plan(割り当て)`で小見出しごとに材料を割り当てる（主の割り当ては1か所。同じ例を続けて扱うときだけ、別の小見出しに「続き」で1か所まで。割り当てない材料は予備に残る）。
- 章ごとに、次の表を内部に作ってから書く。書くときはこの表のとおりに書き、表にない形を足さない。

| 欄 | 決め方 |
|---|---|
| 入り方・運び・締め | 自分で選ばない。`02_note文章の決まり.md`の「パートの中の運びの割り当て」で、`kind`を`有料note`、`sections`をはじめに・全章・おわりにして受け取った入り方・運び・締めをそのまま使う（入れる要素は下の「章の組み立て」のとおり。並べ方と終え方は割り当てに従う） |
| 次の章の予告 | 「次の章では〜」のような次の章の予告で終えるのは本文全体で1章まで |
| 数の予告 | 「4つの理由」のように数を先に言う所は、章題も含めて本文全体で3か所まで（章ごとに数える。章題で数を言った章は、その章の本文で同じ数を言っても同じ1か所。物・例・文面を数えて並べる数も同じに数える。1つだけの物、期間・時間・回数・量の数は数えない）。使う章だけ「あり」にし、ほかの章では数を言わずに並べる。コンセプトの型の数・物の数をまとめて見せる章は、必ず「あり」にする |
| 対比 | 回数や使う章を固定しない。必要な違いや判断の理由を伝える所で使い、本文全体で同じ主張・型を繰り返していないかを`02_note文章の決まり.md`の「書くときの形」で確かめる |
| 小見出しの名前 | 全章の小見出しの名前を先に決める。別の章と同じ名前（「つまずきやすいところ」など）にしない。小見出しは、話し手が話す時に言う形の短い文にする（名詞で終わる見出しにしない。たとえ・抽象の名詞を使わない。見出しだけで何の話か分かるように、指す物をぼかさない。アプリの操作は画面の動きで言わず、みんなが使う言い方にする。話す時に一息で言える長さにする）。章題（`## `）は目次のまま |
| 囲み | 各章に囲みを1つ以上入れる（上限は小見出しの数）。そのうち1つは**章の結論の一文の囲み**（読者が覚えて帰る一文を`> `で囲み、要の語か文全体を太字。前後のつなぎ方は章ごとに変え、決まり文句にしない）で、置く小見出しをここで決める。流れ（↓）・箇条書き（・）の囲みは、手順・段階や、同じ種類のもの（例の言葉・反応・NGの要素など）を3つ以上並べる所に全部置き、地の文に「、」や「」の連続で流さない。この2つと、地の文が12文以上続かないように入れる強調の一文の囲み（`02_note文章の決まり.md`の`囲みのない地の文が続く`）は上限に数えない（`02_note文章の決まり.md`の「囲み」）。強調の一文の囲みには、割り当てた材料の細部（数字・セリフ・場面）を入れる（一般論の囲みが章に3つ以上並ばないため） |
| 中身の量 | `material_quota`の章ごとの数（小見出しの数・具体例・つまずき・条件の違い）と、`material_plan`で小見出しに割り当てた材料。話し手の体験談の有無 |

- 目標の文字数を確認し、章の役割に応じて配分する。均等に割らない。章ごとの目安の字数は、コード実行で字数を数えられるときは目標の文字数を配分して決める。数えられないときは、目標の文字数の約1.2倍を配分して決める（約20,000字なら章ごとの目安の合計を約24,000字に）。その字数を「中身の量」に置き換える。目安：小見出し1つ（説明と実践）は約700〜900字、具体例1件（前提・着眼点・実行例・結果の読み方・次の対応を含む。この順に固定しない）は約400〜600字、話し手の体験談1つは約200〜400字。はじめに・おわりにを含めた合計が目標の文字数以上になる量にする。

### 2. 書く

- この節の間（材料の割り当てから、本文をコピー欄に出すまで。下書き・整える・検査と直し・特典のご案内・おわりにを含む）は、道具を続けて使い、合間に画面へ文字を書かない。検査が通りきる前に回答を終えない。続けるかを聞かない。道具や回答の上限で続行の入力が避けられないときだけ、`body_step()`が返す画面を出す（ほかの画面は作らない）。この節の作業が終わっていないときに入力が来たら、最初に`body_step(入力)`を実行し、続けると返ったら、画面を出さずにそのまま続ける（続けないと返ったら、ふつうに答える）。次に何をするかの説明も、英語のひとり言も書かない。（指示欄の「途中の一行」だけは出す）最終回答に書き始める前に、コード実行の道具で下書きファイルを作る。頭の中の見積もりで代用しない。書き始める前・章を書き足すたび・仕上げの確認の前に、指示欄の「途中の一行」を出す。
- **口語の下書き→整える**（2026-11-26）：本文は、先に全部の章を話し手が読者に向けて声で話した下書きにしてから、形だけを整えて作る。
  1. 下書き：`talk_plan('有料note', content={'はじめに': はじめにで話すこと, 'おわりに': おわりにで話すこと})`（02「同梱コードの使い方」の`note_check.py`。章を渡さないと、全部の見出しの指示を1回で返す）を1回実行し、はじめに→各章→おわりにの順に、返った見出しごとの指示のとおりに話した言葉を`talk/第N章.md`（はじめに・おわりには`talk/00_はじめに.md`・`talk/99_おわりに.md`）に保存する。下書きは画面に出さない。下書きを話す間は、ファイルに保存するだけにする（02・03を読み直さない、検査もかけない）。全部の章を話し切ったら、`talk_checks('talk', 目標の字数)`を1回実行し、`無い語`があれば、その小見出しの下書きだけ話し直す。返った言葉の検査（文の入り方・終わり方の偏り、同じ人の主語、決まった言い回し、文の長さのそろい方など）を、返った直し方で、その文を下書きの中で話し直して直す（言葉を直してよいのは、この段階だけ）。話し直したら`talk_checks`をもう一度実行し、空になってから2へ進む（`talk_checks`は、同じ章の中の数え方の表記のまざりも見る）。進むか直すかは、返った辞書が空かどうかだけで決める（「参考」で始まる行の数は、止める検査ではない。この数を合わせるために言葉を替えない）。それから2へ進む（章ごとに話す・整えるを行き来しない）。
  2. 整える：`talk_shape()`が返す指示（02の「まとまりの作り方」「noteで装飾になる印」の本文も入っている。02は開かない）のとおり、下書きの言葉を替えずに形だけを整えて、章を下書きファイル（`draft.md`）に追記する。整える間は検査をかけず、全部の章を整えてから3を1回行う。特典のご案内は下書きを作らず今のとおり書く。
  3. 全文で`part_checks(全文, 目標の字数, lead_kind='有料note')`を実行し（下書きとの照合も一緒に返る）、`文の途中の空行`・`短い受けの前の空行`が返っていれば、先に`join_blanks(下書きファイル, 目標の字数, lead_kind='有料note')`を1回実行する（空行だけが外れる）。引用のあとの行が「と」で始まり、受けか新しい文か決められない所（`引用のあとの空行`）は、`join_blanks`では外れない。返った`直し方`のとおり、空行を入れずにつなぐか、引用を囲みに入れる（決められない所で囲みにするときは、囲みの前後に空行を入れる）。`直し方`が付いて返った`長すぎる塊`・`複数行の文と別の文`も、項目の`直し方`のとおりに直す。残ったNGを全部、1回の`fix_part(下書きファイル, [(直す前, 直したあと), …], 目標の字数, lead_kind='有料note')`でまとめて直す（最初の検査にも、直したあとの検査にも、同じ`lead_kind`を渡す。渡さないと、話した下書きから作った本文として扱われない）（02「同梱コードの使い方」）。`fix_part`で直すのは改行・空行・囲みと太字の印・句読点だけで、言葉は替えない。返った辞書に`下書きで直す`があるとき（そこに名前のある項目は、言葉・表記・数・量を変えないと直らない）と、最後の全文検査で言葉を替えないと直らない検査が返ったときは、整えた本文の言葉を替えず、次の順で戻る：`fix_part`の`talk_pairs=`に下書きの話し直し（字数が足りないときは、予備の材料をその章の下書きに話し足す）を、`pairs`に整え直した本文を渡す（下書きが先に書かれる）→全文検査。本文ができたあとに下書きを変えるのは、`fix_part`の`talk_pairs=`だけ。止める鍵が無くなるまで（空の辞書か、`確認の候補（参考）`だけになるまで）、毎回全部をまとめて直す。`確認の候補（参考）`は読んで、当てはまる所だけを直す。候補を0にするために形を変えない（候補は0にしなくてよい。当てはまらない候補は、最後の`run_text_checks`の`review`に理由を書く）。`cat >`やWriteで章や全文を書き直さない。直すのも`fix_part`と`join_blanks`だけで行い、Edit・sed・置き換えのスクリプトで1か所ずつ直さない。改行・空行・字数を機械的に整える自作のスクリプトも作らない。

- 章・節ごとに、書く前に作った表の「中身の量」を全部書く。書くたびに前後の重複・用語・条件・到達点を確かめてから次へ進む。章ごとに購入者の承認を取らない。
- `02_note文章の決まり.md`の「書くときの形」「まとまりの作り方」を本文全体に適用する（話し手の声・文のつながりは、下書きで作る）。
- 下の「決まり」に沿って書き、`02_note文章の決まり.md`で整える。

### 3. 出す前（表示しない）

- 本文を区切って出すたびに（同じ回答の中で次の部分へ進む前に）、その部分の章を表と照らし、「中身の量」に欠けがあれば書き足し、入り方・終わり方・数の予告・対比が表と違えば直してから出す。出す部分ごとに必ず次を行う：その部分の本文を下書きのファイルに書き、コードで読者向けの文字数（空白・見出し・記号を除く）を数える。その章の目安の字数の9割に届かない、またはそれまでの合計が章の目安の合計に遅れていれば、その章に、`material_plan.json`の予備の材料を足して（その章の4つ目の小見出しか、材料が1件の小見出しに移して`material_plan`を出し直す）数え直し、届いてから出す（足し方の形は`02_note文章の決まり.md`の「コードで確かめること」。予備がなければ「ノウハウの調査」に戻る。材料のない例を作って足さない）。感覚で「だいたい足りている」としない。全章の下書きを終えたら、出す前に章ごとに同じ照らし方をもう一度行い、足りない章を厚くしてから最初の部分を出す（全体を一度だけ見て済ませない）。本文全体は商品設計の目標の文字数の9割〜1.2倍（約20,000字なら18,000〜24,000字）にする。具体例のあとは、つまずきとその直し方、条件による違い、よくある迷いへの答えを足す。同じ内容の言い換え・前置きの引き延ばし・重複で水増ししない。足りない材料は追加で調べる。
- 下の「確認項目」で本文の実際の段落を見て確かめ、足りない箇所を書き直してから出す。

### 4. 表示

- 全文の下書きで、まず「材料の数と割り当て」の`material_body_check(全文)`を通す（小見出しごとに割り当てた材料が書かれているか、450字・材料2件なら600字以上の厚みがあるか、使い回し・抜き書きの写しがないか）。止まったら、その小見出しだけを直す。
- 全文の下書きで02の同梱コード（`note_check.py`の`run_text_checks`。`lead_kind='有料note'`を入れる。02「同梱コードの使い方」）とプロジェクト指示の最終確認を実行し、成功した実行結果と検査記録を確認する。成功は、「通った：」の行が出た実行だけ（「止まる：」が出た・何も出ていない実行は成功ではない）。未実行・失敗・本文変更後の古い記録なら、検査と修正へ戻る（止まった所は、見つかった箇所だけを直す。全文を書き直さない）。本文は`body_show(下書きファイル)`で部分の一覧を取り、部分ごとに`body_show(下書きファイル, 番号)`を呼んで、その直後に、返った`目印`と`本文`をそのままコピー欄に出す（2万字を覚えから打たない）。長文は`01_共通の決まり.md`の「長文の表示」で分けて出す（分ける位置はコードが決める）。`body_show`が`出せない`を返したら、本文を出さず、返った`今出してよい画面`の文字だけを出して回答を終える。本文の最初の部分の前に、タイトルの欄を一度だけ出す（`02_note文章の決まり.md`の「原稿の出し方」）。
- ローカル環境（Claude Code）では、本文をコピー欄に出し直さず、検査を通した本文をファイルで渡す（`01_共通の決まり.md`の「ローカル環境で使うとき」）。`run_text_checks`が通ったら`body_out()`を実行し、返った文字だけを、そのまま出す。
- 最後の部分まで一回答で出し、その後にだけ、コピー欄の外に「この本文で進めますか？」と問い、「1. この本文で進める」「2. 修正する」を出し、その後に「この本文で進めますか？」→「番号で回答してください。」を置く。途中の部分で続きの操作や採用を求めない。修正で本文を直したときも、出す前に、最初に出したときと同じ引数で`run_text_checks`をもう一度実行し、通った本文だけを出す（`text_checks`・`part_checks`・自作の検査だけで済ませない）。`material_body_check`も通し直す。全体を別案にするときは、`material_check(redo=True)`で回数を数え直して調べ足し、具体例の材料を半分以上入れ替えて`material_plan(新しい割り当て, previous=前の割り当て)`を出し直す（入れ替えが半分に満たないと止まる）。「修正する」は`01_共通の決まり.md`の「修正の画面」の`fix_menu('本文', directions=[…])`で聞き、直した本文は`run_text_checks`の後に`fix_check('本文', 前の部分, 後の部分, 'one', direction=方向の番号)`（「全体を別案にする」は`'all'`）に通す。全体を別案にするは、採用済みの構成・話し手・口調・一人称・相手の呼び方のまま、場面・例・運びを作り直す。
- 採用されたら`31_図解.md`の最初の一枚から出す。本文だけの単発の依頼なら、採用で止まる。


### 材料の数と割り当て（表示しない）

本文の材料（具体例・つまずき・条件の違い）は、書き始める前にこのコードで数を決めて集め、小見出しごとに割り当てる（手順1）。本文を出す前に`material_body_check`を通す（手順4）。材料を自分で作らない（抜き書きのない材料・出どころのない材料は通らない）。

```python
# 動かすとき：このコードの関数を呼ぶ行と実行の行は try: の中に書き、except AssertionError as e: print('止まる：', *(e.args or ('直す所がある',))) で受ける。
import hashlib, json, math, re
from pathlib import Path

# 本文の材料の数と割り当て（2026-11-16。3,980円の本文が7章で約12,000字にしかならず、原因は小見出しの数ではなく1つの厚み（平均208字）だったため。
# 書く前に材料を数で集め、小見出しごとに割り当て、同じ材料の使い回しと、材料のない小見出しを止める。字数が足りないときに例を作って足す道をふさぐ）。
MATERIAL_KINDS = ('具体例', 'つまずき', '条件の違い')
# 役割ごとの章1つに要る材料（具体例・つまずき・条件の違い・種類は自由）。小見出しはどの章も3〜4個（4個目は予備の材料を足す場所にもなる）。
ROLE_NEEDS = {'Why（つまずき）': (1, 2, 0, 0), 'Why（考え方）': (1, 0, 1, 1), 'What': (2, 0, 1, 0), 'How': (3, 1, 1, 0), '考え方・判断': (0, 1, 2, 0)}
SUBS = (3, 4)
CHARS = {'具体例': 500, 'つまずき': 250, '条件の違い': 200, '自由': 250}  # 材料1件を書いたときの目安の字数
SUB_CHARS, STORY_CHARS, FRAME_CHARS = 250, 300, 1000  # 小見出しごとの説明、章の半分に入れる話し手の体験、はじめに・おわりに
PER_SOURCE = 6  # 1つの出どころから取ってよい材料の数
MAX_ROUNDS = 2  # 足りないときに調査に戻る回数（そのあとは字幕の追加を1回頼む）
HEAD_MAX = 400  # 章の頭（## 第N章 から最初の ### まで）に書いてよい字数（材料のない話で字数を埋めないため）
FRAME_MAX = {'はじめに': 1500, '特典のご案内': 300, 'おわりに': 1500}  # 章の外に書いてよい字数
SHORT_SCREEN = '''本文に入れる具体例が、まだ足りません。
調べた範囲では、この価格の本文の量を、同じ話のくり返しなしで書けるだけの材料が集まりませんでした。
足りないもの：{short}

1. もう一度調べる

番号で回答してください。'''

def _flat(s):
    return re.sub(r'[\s、。，．「」『』（）()【】・！？!?…〜~>*#＊\-]', '', str(s))

def _reader_chars(text):
    # 読者向けの字数（02の text_checks と同じ数え方。空白・#・>・*・-・|・` を除く）
    return len(re.sub(r'[\s#>*\-|`]', '', text))

def _load(path, what):
    assert Path(path).exists(), (f'{path} がない（{what}）。新しいチャットなら、引き継ぎの「本文の材料」の行を material_import で戻してから')
    return json.loads(Path(path).read_text(encoding='utf-8'))

def _sig(mats):
    return hashlib.sha256(json.dumps(mats, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]

def material_quota(target, store='material_quota.json', plan_store='toc_plan.json'):
    # target：採用した価格の本文の字数（15000 か 20000）。章ごとの役割は toc_plan.json から読む（章の数と並びは自分で決めない）。
    roles = _load(plan_store, '章構成の toc_plan を実行したあとに呼ぶ')['roles']
    chapters = []
    for n, r in enumerate(roles, 1):
        a, b, c, d = ROLE_NEEDS[r]
        chapters.append({'章': n, '役割': r, '具体例': a, 'つまずき': b, '条件の違い': c, '自由': d, '小見出し': list(SUBS)})
    count = lambda ch: ch['具体例'] + ch['つまずき'] + ch['条件の違い'] + ch['自由']
    def estimate():
        mats = sum(CHARS[k] * ch[k] for ch in chapters for k in CHARS)
        subs = sum(max(SUBS[0], math.ceil(count(ch) / 2)) for ch in chapters)
        return mats + subs * SUB_CHARS + math.ceil(len(chapters) / 2) * STORY_CHARS + FRAME_CHARS
    rank = {'How': 0, 'What': 1}
    # 見込みが目標の1.05倍に届かなければ、Howの章から順に具体例を1件ずつ足す（書くと見込みより短くなりやすいため。
    # 小見出し3つ×材料2件まで。4つ目の小見出しは予備を足す場所に空けておく）。
    # 章が少なくて目標に届かないときだけ、4つ目の小見出しにも足す（予備を足す場所として章ごとに1枠は残す）。
    i, cap = 0, SUBS[0] * 2
    while estimate() < target * 1.05:
        open_ = [ch for ch in chapters if count(ch) < cap]
        if not open_ and estimate() < target and cap < SUBS[1] * 2 - 1:
            cap = SUBS[1] * 2 - 1
            continue
        if not open_:
            assert estimate() >= target, ('章の数が少なく、材料を足しても目標の字数に届かない（章構成の作り直しが要る）', target, estimate())
            break
        best = min(rank.get(ch['役割'], 2) for ch in open_)
        room = [ch for ch in open_ if rank.get(ch['役割'], 2) == best]
        room[i % len(room)]['具体例'] += 1; i += 1
    # 見込みが目標の1.15倍をこえるなら、How・Whatの具体例（1件は残す）、次に自由の分を1件ずつ減らす（02の上限は1.2倍）。
    # どの章も材料は3件（小見出し3つに1件ずつ）を残す。15,000字は toc_plan が7章までにするので、ここで収まる。
    while estimate() > target * 1.15:
        cut = [ch for ch in chapters if ch['役割'] in rank and ch['具体例'] > 1 and count(ch) > SUBS[0]] or [ch for ch in chapters if ch['自由'] > 0 and count(ch) > SUBS[0]]
        if not cut:
            break  # 章ごとの最小で、上限をこえる分は書くときに小見出しを短くまとめる
        ch = max(cut, key=count)
        ch['具体例' if ch['役割'] in rank and ch['具体例'] > 1 else '自由'] -= 1
    for ch in chapters:
        while count(ch) < SUBS[0]:  # 小見出し3つのどれにも材料が1件要る
            ch['具体例'] += 1
    need = {k: sum(ch[k] for ch in chapters) for k in MATERIAL_KINDS + ('自由',)}
    total = sum(need.values())
    spare = math.ceil(total * 0.15)
    data = {'target': target, 'roles': roles, 'chapters': chapters, 'need': need, '必要': total, '予備': spare, '集める数': total + spare, '見込みの字数': estimate()}
    Path(store).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    return {'集める数': total + spare, '種類ごと': need, '予備': spare, '章ごと': [{k: ch[k] for k in ('章', '役割', '具体例', 'つまずき', '条件の違い', '自由', '小見出し')} for ch in chapters]}

def _jimaku_text(name):
    for p in [Path(name), Path('YouTube字幕') / name, *Path('.').glob(f'**/{name}')]:
        if p.is_file():
            return _flat(p.read_text(encoding='utf-8', errors='ignore'))
    return None

def _words(t, skip):
    t = re.sub(r'(?<=[ぁ-ゖ一-龥ァ-ヴー])(?:が|を|に|で|と|は|も|の)(?=[ぁ-ゖ一-龥ァ-ヴー])', ' ', str(t))
    return {w for w in re.findall(r'[一-龥々ァ-ヴー]{2,}|[一-龥々ァ-ヴーぁ-ゖ]{3,}', t) if w not in skip}

def material_check(path='materials.json', store='material_quota.json', ignore=None, redo=False):
    # materials.json：{'ignore': テーマ・章題・方法の名前の文, 'materials': [材料, …]}。材料は調べたその回に追記する（あとから思い出して書かない）。
    # 材料：{'id', '種類'(具体例/つまずき/条件の違い), '中身'(何の話か一文), '細部'([セリフ・LINE文面の形・数字・順番・相手の反応 から2つ以上]),
    #        '目印'([細部から取った具体の語2〜3。3字以上。数字と単位・セリフの中の語。テーマ・章題・小見出しの語は不可]), '方法'(どの方法の材料か),
    #        '出どころ'([{'URL'(YouTube字幕から取った材料は 'YouTube字幕:保存したファイル名'), '発信者', '確認日', '種類'(手法/一次情報), '抜き書き'(情報源の言葉そのまま15〜40字)}])}
    # 足りなければ止まり、止まった回数を自分で数える（調べ足してから呼ぶ）。redo=True：全体を別案にするとき、回数を数え直す。
    quota = _load(store, 'material_quota を先に実行する')
    data = _load(path, '集めた材料を書く')
    if ignore is not None:
        data['ignore'] = ignore
    ignore = data.get('ignore', '')
    if redo:
        data['止まった回数'], data['字幕の追加'] = 0, False
    mats = data.get('materials', [])
    # 引き継ぎで戻した材料（材料ごとの印）は細部と字幕のファイルを持たないので、その照らし合わせだけ省く。新しいチャットで足した材料は全部照らす。
    ids = [m.get('id') for m in mats]
    assert len(ids) == len(set(ids)) and all(ids), ('材料のidが空か重なっている', [i for i in ids if ids.count(i) > 1])
    for m in mats:
        assert m.get('種類') in MATERIAL_KINDS, ('種類は具体例・つまずき・条件の違いのどれか', m.get('id'))
        assert str(m.get('中身', '')).strip() and str(m.get('方法', '')).strip(), ('中身と方法がない', m.get('id'))
        marks = [str(x).strip() for x in (m.get('目印') or []) if str(x).strip()]
        assert 2 <= len(marks) <= 3 and all(len(x) >= 3 for x in marks), ('目印は細部から取った具体の語を2〜3つ（3字以上）', m.get('id'))
        assert all(re.search(r'[一-龥々ァ-ヴー0-9０-９A-Za-z]', x) for x in marks), ('目印にひらがなだけの語は使わない（漢字・カタカナ・数字を含む具体の語にする）', m.get('id'), marks)
        initial = [x for x in marks + [str(d) for d in (m.get('細部') or [])] + [str(m.get('中身', ''))] if re.search(r'(?<![A-Za-zＡ-Ｚａ-ｚ0-9０-９ド])[A-ZＡ-Ｚ](?:子|男)?(?:さん|くん|君|ちゃん|氏|様)', x)]
        assert not initial, ('人を英字1字（イニシャル）で書いている。話し手から見た関係の言葉で書き直し、目印も細部の語から取り直す（03の1.1。抜き書きは情報源の言葉のまま）', m.get('id'), initial)
        theme = _words(ignore, set())
        bad = [x for x in marks if x in ignore or any(w in x for w in theme)]
        assert not bad, ('目印にテーマ・章題・方法の語を使っている（含んでいる）', m.get('id'), bad)
        src = m.get('出どころ') or []
        assert src and all(str(s.get('URL', '')).strip() and str(s.get('発信者', '')).strip() for s in src), ('出どころにURL・発信者がない', m.get('id'))
        quotes = [s for s in src if 15 <= len(_flat(s.get('抜き書き', ''))) <= 40]
        assert quotes, ('出どころの抜き書き（情報源の言葉そのまま15〜40字）がない', m.get('id'))
        if not m.get('引き継ぎ'):
            assert isinstance(m.get('細部'), list) and len([x for x in m['細部'] if str(x).strip()]) >= 2, ('細部が2つない（セリフ・文面の形・数字・順番・反応から）', m.get('id'))
            assert all(any(x in str(d) for d in m['細部']) for x in marks), ('目印は細部の中の語にする', m.get('id'), marks)
            assert all(str(s.get('確認日', '')).strip() for s in src), ('出どころに確認日がない', m.get('id'))
            for s in quotes:
                if str(s['URL']).startswith('YouTube字幕:'):
                    body = _jimaku_text(s['URL'].split(':', 1)[1])
                    assert body is not None and _flat(s['抜き書き']) in body, ('抜き書きが字幕のファイルにない（字幕から写す。作らない）', m.get('id'))
    allm = [x for m in mats for x in m['目印']]
    dup = sorted({x for x in allm if allm.count(x) > 1} | {x for x in allm for y in allm if x != y and x in y})
    assert not dup, ('目印がほかの材料と重なっているか、ほかの目印に含まれている', dup[:10])
    per = {}
    for m in mats:
        for u in {s['URL'] for s in m['出どころ']}:
            per[u] = per.get(u, 0) + 1
    over = {u: n for u, n in per.items() if n > PER_SOURCE}
    assert not over, (f'1つの出どころから{PER_SOURCE}件をこえて取っている（ほかの情報源で集める）', over)
    skip = _words(ignore, set())
    for i, a in enumerate(mats):
        for b in mats[i + 1:]:
            if a['方法'] == b['方法'] and a['種類'] == b['種類']:
                wa, wb = _words(a['中身'], skip), _words(b['中身'], skip)
                shared = wa & wb
                assert not (len(shared) >= 3 and len(shared) * 2 >= min(len(wa), len(wb))), ('同じ中身の言い換えになっている材料がある', a['id'], b['id'], sorted(shared))
    methods = {}
    for m in mats:
        methods.setdefault(m['方法'], []).append(m)
    weak = []
    for name, ms in methods.items():
        who = {s['発信者'] for m in ms for s in m['出どころ']}
        first = [s for m in ms for s in m['出どころ'] if s.get('種類') == '一次情報']
        cases = [m for m in ms if m['種類'] == '具体例']
        if len(who) < 2 or not first or len(cases) < 2:
            weak.append(f'{name}（発信者{len(who)}人・一次情報{len(first)}件・具体例{len(cases)}件。発信者2人・一次情報1件・具体例2件が要る）')
    have = {k: sum(m['種類'] == k for m in mats) for k in MATERIAL_KINDS}
    short = {k: quota['need'][k] - have[k] for k in MATERIAL_KINDS if have[k] < quota['need'][k]}
    lack = max(0, quota['集める数'] - len(mats))
    if short or lack or weak:
        data['止まった回数'] = stops = int(data.get('止まった回数', 0)) + 1
        what = '・'.join([f'{k}{v}件' for k, v in short.items()] + ([f'全部で{lack}件（予備を含む）'] if lack else []) + (['方法ごとの裏付け：' + '／'.join(weak)] if weak else []))
        if stops <= MAX_ROUNDS:
            how = f'K1「ノウハウの調査」に戻って、足りない分だけ調べ足してから、もう一度このコードを実行する（{stops}回目。調査に戻るのは{MAX_ROUNDS}回まで）。材料を自分で作らない'
        elif not data.get('字幕の追加'):
            data['字幕の追加'] = True
            how = 'K1「YouTubeの字幕」の画面を、もう1回だけ出す（Claude Codeでは聞かずに、字幕を自動で足して取る）。受け取った字幕から調べ足して、もう一度このコードを実行する'
        else:
            how = '調べ足しても足りない。次の画面だけを出して止まる（字数を減らして書かない。「1」なら同じ手順で調べ直す）：\n' + SHORT_SCREEN.format(short=what)
            try:  # 本文の工程の印（open_work.json）に「聞く」を付ける。購入者に聞く画面なので、Claude Codeの回答を終える前の仕掛けは止めない
                work = json.loads(Path('open_work.json').read_text(encoding='utf-8'))
                work['聞く'] = True
                Path('open_work.json').write_text(json.dumps(work, ensure_ascii=False), encoding='utf-8')
            except Exception:
                pass
        data.pop('照らした', None)
        Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
        raise AssertionError(f'本文の材料が足りない（{what}）。{how}')
    data['照らした'] = _sig(mats)
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
    return 'OK'

def material_plan(plan, store='material_plan.json', quota_store='material_quota.json', path='materials.json', previous=None):
    # plan：[{'章': 1, '見出し': '第1章　…', '小見出し': [{'名前': 小見出しの名前（本文の ### と同じ）, '材料': [id, …], '続き': [id]}, …]}, …]
    # 材料は主の割り当て1か所。同じ例を続けて扱うときだけ、別の小見出しに「続き」で1か所まで。予備（割り当てない材料）は、字数が足りないときに足す分。
    # previous：全体を別案にするときだけ、前の plan。具体例の材料を半分以上入れ替えたかを照らす。
    quota = _load(quota_store, 'material_quota を先に実行する')
    data = _load(path, '集めた材料を書く')
    mats = {m['id']: m for m in data['materials']}
    assert data.get('照らした') == _sig(data['materials']), ('材料を material_check で照らしていない（材料を足したり直したりしたら、material_check を通してから割り当てる）')
    assert [c['章'] for c in plan] == [c['章'] for c in quota['chapters']], ('章の数と順番が material_quota と違う', [c['章'] for c in plan])
    main, cont = {}, {}
    for c, q in zip(plan, quota['chapters']):
        subs = c['小見出し']
        lo, hi = q['小見出し']
        assert lo <= len(subs) <= hi, (f'第{c["章"]}章の小見出しは{lo}〜{hi}個', len(subs))
        kinds = {k: 0 for k in MATERIAL_KINDS}
        for s in subs:
            assert s.get('材料'), ('材料を割り当てていない小見出し', c['章'], s.get('名前'))
            assert len(s['材料']) <= 2, ('1つの小見出しに材料は2件まで（小見出しを分ける）', s['名前'])
            for i in s['材料']:
                assert i in mats, ('materials.json にない材料', i)
                assert i not in main, ('同じ材料を2か所で使っている（主の割り当ては1か所）', i, main.get(i), s['名前'])
                main[i] = s['名前']; kinds[mats[i]['種類']] += 1
                bad = [x for x in mats[i]['目印'] if x in s['名前'] or x in c.get('見出し', '')]
                assert not bad, ('目印の語が見出しに入っている（見出しで照らしが通ってしまう）', i, bad)
            for i in s.get('続き', []):
                assert i in mats and i not in cont, ('続きは材料1件につき1か所まで', i)
                cont[i] = s['名前']
        want = {k: q[k] for k in MATERIAL_KINDS}
        assert all(kinds[k] >= want[k] for k in MATERIAL_KINDS) and sum(kinds.values()) >= sum(want.values()) + q['自由'], (f'第{c["章"]}章の材料が足りない（種類ごとの数と、種類が自由な分）', kinds, want, q['自由'])
    names = [s['名前'] for c in plan for s in c['小見出し']]
    assert len(names) == len(set(names)), ('小見出しの名前が重なっている', sorted({n for n in names if names.count(n) > 1}))
    for i, n in cont.items():
        assert main.get(i) and main[i] != n, ('続きは、主の割り当てがある材料を別の小見出しで', i)
    spare = [i for i in mats if i not in main]
    saved = _load(store, '') if Path(store).exists() else {}
    first = saved.get('最初の予備', spare)  # 最初に割り当てたときの予備。本文へ移した分は、出し直しても減ってよい分として数え続ける
    moved = [i for i in first if i in main]
    # 予備は quota の数だけ残す。字数が足りずに、前の割り当ての予備を本文へ移したときだけ、その分は減ってよい。
    assert len(spare) + len(moved) >= quota['予備'], ('予備が足りない（割り当てすぎ。予備の数を残すか、調べ足す）', len(spare), quota['予備'])
    if previous:
        before = {i for c in previous for s in c['小見出し'] for i in s['材料'] if mats.get(i, {}).get('種類') == '具体例'}
        after = {i for c in plan for s in c['小見出し'] for i in s['材料'] if mats[i]['種類'] == '具体例'}
        assert len(after - before) * 2 >= len(after), ('全体を別案にするときは、具体例の材料を半分以上入れ替える（予備と調べ足した分で）', len(after - before), len(after))
    Path(store).write_text(json.dumps({'plan': plan, '予備': spare, '最初の予備': first}, ensure_ascii=False, indent=1), encoding='utf-8')
    return {'小見出し': len(names), '割り当てた材料': len(main), '予備': spare}

def material_body_check(body, store='material_plan.json', path='materials.json'):
    # 本文の見出しで区切ったまとまりごとに、割り当てた材料が書かれているか（目印の語が2つ以上）、厚みがあるか、
    # 割り当てのない小見出し・章の頭で字数を埋めていないか、同じ材料をほかの所で使い回していないか、抜き書きを写していないかを照らす。
    plan = _load(store, 'material_plan を先に実行する')['plan']
    mats = {m['id']: m for m in _load(path, '集めた材料を書く')['materials']}
    segs = [('小見出し' if m.group(1) == '###' else '見出し', m.group(2).strip(), m.group(3))
            for m in re.finditer(r'(?m)^(#{2,3}) ([^\n]+)\n(.*?)(?=^#{2,3} |\Z)', body, re.S)]
    subs = {name: text for kind, name, text in segs if kind == '小見出し'}
    planned = {s['名前'].strip() for c in plan for s in c['小見出し']}
    ng = [f'小見出し「{n}」は割り当てにない（material_plan に入れて材料を割り当てるか、消す）' for n in subs if n not in planned]
    first = re.search(r'(?m)^#{2,3} ', body)
    lead = body[:first.start()] if first else body
    if _reader_chars(lead):
        ng.append('最初の見出し（## はじめに）より前に本文がある（はじめにも見出しの下に書く）')
        segs.insert(0, ('見出し', '最初の見出しの前', lead))
    chapter_heads = {re.sub(r'\s+', '', c.get('見出し', '')) for c in plan}
    for kind, name, text in segs:
        if kind != '見出し' or name == '最初の見出しの前':
            continue
        key = re.sub(r'\s+', '', name)
        if key in chapter_heads:
            if _reader_chars(text) > HEAD_MAX:
                ng.append(f'「{name}」の章の頭（最初の小見出しまで）が{_reader_chars(text)}字（{HEAD_MAX}字まで。中身は材料を割り当てた小見出しに書く）')
        elif key in FRAME_MAX:
            if _reader_chars(text) > FRAME_MAX[key]:
                ng.append(f'「{name}」が{_reader_chars(text)}字（{FRAME_MAX[key]}字まで。中身は材料を割り当てた小見出しに書く）')
        else:
            ng.append(f'大見出し「{name}」は章構成にない（使えるのは採用した章題・はじめに・特典のご案内・おわりにだけ。material_plan の見出しと同じ表記にする）')
    for c in plan:
        for s in c['小見出し']:
            text = subs.get(s['名前'].strip())
            if text is None:
                ng.append(f'小見出し「{s["名前"]}」が本文にない（material_plan と同じ名前にする）'); continue
            for i in s['材料']:
                hit = [x for x in mats[i]['目印'] if x in text]
                if len(hit) < 2:
                    ng.append(f'「{s["名前"]}」に材料{i}が書かれていない（目印{mats[i]["目印"]}のうち{len(hit)}つ）')
            least = 600 if len(s['材料']) >= 2 else 450
            if _reader_chars(text) < least:
                ng.append(f'「{s["名前"]}」が{_reader_chars(text)}字（{least}字以上。割り当てた材料の前提・着眼点・結果の読み方・次の対応まで書く）')
    home = {}
    for c in plan:
        for s in c['小見出し']:
            for i in s['材料'] + s.get('続き', []):
                home.setdefault(i, set()).add(s['名前'].strip())
    for kind, name, text in segs:
        for i, m in mats.items():
            if (kind == '見出し' or name not in home.get(i, set())) and sum(x in text for x in m['目印']) >= 2:
                ng.append(f'「{name}」で材料{i}を使い回している（割り当ては{sorted(home.get(i, set())) or "予備"}）')
    flat = _flat(body)
    for i, m in mats.items():
        for s in m['出どころ']:
            q = _flat(s.get('抜き書き', ''))
            if any(q[k:k + 12] in flat for k in range(max(0, len(q) - 11))):
                ng.append(f'材料{i}の抜き書きを本文に写している（自分の言葉で書く）')
                break
    assert not ng, ng[:12]
    return 'OK'

def material_export(path='materials.json', store='material_plan.json', quota_store='material_quota.json', plan_store='toc_plan.json'):
    # 新しいチャットへ移るときの引き継ぎに入れる一行。検査に要る所だけを短く持ち越す（細部・確認日は持ち越さない）。
    data = _load(path, '集めた材料を書く')
    keep = ('id', '種類', '中身', '目印', '方法')
    mats = [{**{k: m[k] for k in keep}, '出どころ': [{'URL': s['URL'], '発信者': s['発信者'], '種類': s.get('種類', ''), '抜き書き': s.get('抜き書き', '')} for s in m['出どころ']]} for m in data['materials']]
    get = lambda p: json.loads(Path(p).read_text(encoding='utf-8')) if Path(p).exists() else None
    pack = {'m': {'ignore': data.get('ignore', ''), '止まった回数': data.get('止まった回数', 0), '字幕の追加': data.get('字幕の追加', False), 'materials': mats},
            'p': get(store), 'q': get(quota_store), 't': get(plan_store)}
    text = json.dumps(pack, ensure_ascii=False, separators=(',', ':'))
    return f'本文の材料：{hashlib.sha256(text.encode()).hexdigest()[:8]}:{text}'

def _handoff_value(line, head):
    # 引き継ぎの行から、署名（8字）とそのあとの値を探して返す（2026-11-30 設計7.5）。見出しが0個・1個・2個以上、前後の空白・改行・かぎかっこ・コード用の印、
    # コロンの全角と半角では止めない。引き継ぎの文を丸ごと渡されても、その見出しの行を見つける。署名の照合は呼ぶ側で行う（中身が1字でも違えば止まる）。
    import json, re
    text = str(line)
    hits = list(re.finditer(r'(?:' + head + r'\s*[:：]\s*)+[\s「『`"\']*([0-9a-f]{8})\s*[:：]\s*(?=[\[{])', text))
    if not hits and head not in text:
        hits = list(re.finditer(r'(?:^|[\s「『`"\'])([0-9a-f]{8})\s*[:：]\s*(?=[\[{])', text))
    for m in hits:
        try:
            end = json.JSONDecoder().raw_decode(text, m.end())[1]
        except ValueError:
            continue
        return m.group(1), text[m.end():end]
    return '', text.strip()

def material_import(line, path='materials.json', store='material_plan.json', quota_store='material_quota.json', plan_store='toc_plan.json'):
    # 引き継ぎの「本文の材料：」の行から、材料・割り当て・数・章の役割のファイルを作り直す（新しいチャットで本文を直すときに、同じ検査を通すため）。
    sig, text = _handoff_value(line, '本文の材料')
    assert hashlib.sha256(text.encode()).hexdigest()[:8] == sig, '引き継ぎの「本文の材料」の行が崩れている（前のチャットで material_export をやり直し、その行を貼り直してもらう）'
    pack = json.loads(text)
    for m in pack['m']['materials']:
        m['引き継ぎ'] = True
    Path(path).write_text(json.dumps(pack['m'], ensure_ascii=False, indent=1), encoding='utf-8')
    for key, p in (('p', store), ('q', quota_store), ('t', plan_store)):
        if pack.get(key):
            Path(p).write_text(json.dumps(pack[key], ensure_ascii=False, indent=1), encoding='utf-8')
    return material_check(path, quota_store) if pack.get('q') else 'OK'
```

## 決まり

### 全体の6つの役割

6章にする決まりではない。量と読者の段階に合わせて、複数の役割を一章にまとめたり、実践を複数の章に分けたりする。

1. 自分に関係のある課題だと分かる入口：困る場面と望む状態、今回どこまで扱うか。自己紹介は書かない。抽象的な精神論から始めない。
2. 方法を選ぶ理由：何が進行を妨げ、それにどう対処するかを、根拠・条件・限界とともに。手順の一覧と、方法が役立つ理由は別に扱う。
3. 取り組みの見通し：始点から到達点までの順序、準備、途中で決めること。細部で埋めない。
4. 自分の状況に当てはめる実践：本文の中心。手順・着眼点・選ぶ理由・具体例・確かめ方・つまずいたときの対応を、読んだだけで判断できる深さまで。
5. 読後すぐ使える整理：最初にすること、できたと判断する条件、次の行動、迷ったときに戻る箇所。目次の再掲で終えない。
6. 続けるための後押し：取り組みが望む変化にどうつながるか、小さく始める方法、止まったときの再開方法。独立した章にしなくてよい。架空の成功談・不安の煽り・成果の保証で意欲を作らない。

### 章の組み立て

- 導入は第1章の前に置き、まとめは最終章の中の小見出しにする。章と並ぶ別の構成を足さない。章内の手順番号は使ってよい。
- 章・節には「必要な理由」「扱う内容と考え方」「実践の方法」「つまずきへの補足」を、章に合わせた順と量で入れる。この順に固定せず、毎章すべてを入れなくてよい。全章で同じ見出し・同じ順番・同じ終わり方を繰り返さない（`03_AI感を消す文章ルール.md`の3.1）。事例から入る方が分かりやすい箇所は事例を先に置く。
  - 理由：読者の問題・欲求・放置したときの不利益、この章で扱う理由、読み終えたときの変化
  - 内容：この章の全体像、分け方・選択肢、前後の章との関係。なぜその方法が障害に効くのかを根拠と条件付きで。仕組みの説明と手を動かす順序を分ける。原因が分からない悩みに売りたい解決策を押し付けない。
  - 実践：作業の順序、迷う判断の箇所、具体的な入力・操作・出力、着眼点、例での当てはめ
  - 補足：よくある誤り、例外、使わない方がよい場合、安全・規約・正確さの注意
- 章末は要約の繰り返しでなく、今どこまで決まり、次に何を考えるかが分かるようにする。必要に応じて、理解したポイント・次の章の内容・次へ進むメリットを入れる（決まった名前の節は`03_AI感を消す文章ルール.md`の「3.1 並べ方と章の組み立て」）。

### 実践の書き方

- 大事な方法は、前提・入力→判断の理由→実行の順→出力の例→確かめる基準→うまくいかないときの直し方までつなぐ。「考えましょう」「実践しましょう」だけで読者に返さない。
- 結論・理由・具体例を必要な所に入れ、並べ方は割り当てに従う。実行の手順は作業する順を保ち、何に着目し、なぜそう判断するかを書く。
- 中心の方法には、条件の違う具体例を2件以上入れる。全ての小見出しに一律に2件ずつ詰め込まない。名前だけ変えた例を増やさない。
- 中心の方法には、読者が真似するだけで動ける細かさの具体例（実際のセリフやLINEの文面、数字、順番、相手の反応）を入れる。例ごとに書き方を変え、毎回同じ順番（会話→状況の説明→ポイント→自分に当てはめるとき）で組まない。
- 具体例の材料はAIが`K1_市場とジャンルの調査.md`の「ノウハウの調査」で集める。他人の実例は名前を出さず、話し手の実績や読者の口コミに見せない。文面を丸写ししない。購入者に事例の提供を求めない。
- 例は途中を省かない：前提→着眼点→選ぶ理由→実行例→結果の読み方→次の対応。例の直後に、そうした理由と、変えてよい条件を添える。
- 必要な箇所では同じ例のケースを続けて扱い、途中の迷いと判断の変化を見せる。
- 抽象的な助言には、手順・判断基準・入力例のどれかを付ける。
- 読後に、未完成でも成果物を一つ持てるようにする。
- 最終章では、最初の一歩・その完了条件・次の行動・迷ったときの戻り先を短くまとめる。まとめ方は`03_AI感を消す文章ルール.md`の3.1（読者に話しかける形。名詞の羅列にしない）。読者ができる作業と、売上や相手の反応など外で決まる結果を混同しない。

### 品質

- 読者が自分の場面として読める：困りごとを、行動・迷う場面・放置したときの負担まで具体化する。内心や経歴を断定しない。冒頭の共感だけで終えず、方法が望む変化にどうつながるかを途中でも回収する。
- 指示でなく判断できる理解を渡す：何をするかに加え、なぜそれを選ぶか、なぜこの順番か、どの条件で変えるかを書く。読者が選びそうな別の方法と比べ、見分け方を示す。因果が未確認なら効果を断定しない。
- 読み進める理由を切らさない：疑問が出る位置で答える。問いかけ・比較・短い会話例・説明の長短を役割に応じて使う。見出しや装飾の多さで読みやすさを代えない。
- 必要な条件・限界・安全上の例外は、判断する場面で伝える。同じ断り書きを段落ごとに繰り返さない。重要な停止条件や法令上の制限は削らない。
- 本人の実体験・身近な人の事例があれば、章の導入、問題の具体化、失敗の避け方、手順の使用例、判断基準に使う。商品全体を一つの成功談で証明しない。なければ購入者本人の経験は作らず、一般化したケース・検証の手順・限界の説明で補う。話し手や架空の友人・相談者のエピソードは`03_AI感を消す文章ルール.md`の1.1の範囲で使える（成果・方法の効果の証拠は書かない）。知り合いの話は、話し手が見たこと・言われたことを自分の言葉で言い切る（〜と言ってました、〜してました）。「〜そうです」「〜とか。」は1つの話に1回まで（02の`聞いた話の「そうです」が多い`）。
- 有料noteには話し手の体験談を必ず入れる。導入と、少なくとも半分以上の章に、話し手の過去の失敗・迷い・気持ちの場面を短く置く（数行〜十数行。決まった名前の節にせず、説明の流れの中に混ぜる）。体験は話し手の設定（架空の設定として記録したもの）の範囲で作り、新しい背景を足したら案件記録の話し手の設定に追記して全媒体でそろえる。
- ポイントのまとめ、実践ワーク（章ごとに一律に置かず、本文全体の中で必要な所だけ）、具体例、AIや画面操作の実演（使える場合）、読者の疑問への答え、実行後の確認項目を必要な箇所に入れる。ここでのワークは読者が自分の課題に使うもので、購入者に作業させるものではない。
- 参考資料の本文・固有表現・具体例・図版・固有プロンプトを写さない。同義語や語尾の置き換え、固有の比喩や展開の流用を独自の記事としない。参考記事の効果・実績は別に確かめる。
- 参考著者の人物像・経験・実績・言い回しを借りない。

### 特典の案内

- 採用した特典があれば、有料部分の「おわりに」の直前に見出し「特典のご案内」を置き、特典の名前・使う章と場面を一〜二文で書く。名前は`bonus_adopted.json`の`採用`の`name`を読んでそのまま書く（会話の記憶から書かない。`20_商品設計.md`の「特典」の`bonus_adopt`）。本文で名前を出してよい特典も、採用した特典だけ（選ばれなかった候補は出さない）。特典の中身・リンクの仮置き・「ここに添付」などの作業の指示は書かない。
- 特典のPDFは、購入者がnoteの編集画面で、この説明の直後に添付する。

### 本文に付けないもの

- 内部の処理、選定理由、制作の意図・背景、作業の正当性の説明、検査の記録。例の制作事情の説明（`02_note文章の決まり.md`の「調査根拠と自己紹介の扱い」）。
- 末尾の「参考資料・安全について」や同じ趣旨の参考文献一覧・免責・制作説明の節（見出しを変えても不可）。
- 自己紹介・出典・他者への依拠を伝える表現（`02_note文章の決まり.md`の「調査根拠と自己紹介の扱い」）。読者に必要な注意・適用外の条件は、その説明の近くに置く。

## 確認項目

- 読者・悩み・到達点が商品設計と一致する。タイトル・目次・価格・特典・本文が同じ約束をしている。
- 目次と本文の章番号・章数・順番・章題が採用した章構成と一致している。
- 各章が表の「中身の量」を全部書き、本文全体が目標の文字数の9割〜1.2倍。入り方・運び・締め・見せ方が割り当てどおりで、数の予告・対比が表のとおり。
- 各章の囲みが、章の表の「囲み」の条件を満たしている。
- 6つの役割が必要な箇所で果たされ、読後の実践までつながっている。同じ型の繰り返しや不要な要素の穴埋めになっていない。
- 各章に目的・疑問・行動があり、前の章の判断が次の章の行動につながっている。
- 本文の実際の段落で、場面の具体性、理由の深さ、実演の途中の判断、章ごとの前進、読み進める理由を確かめた。構成や文字数の機械的な検査だけで合格にしていない。
- 通常のケースと条件の違うケースで、本文だけを頼りに入力→判断→手順→結果の確認→つまずきの修正までたどれる。本文の外の知識がないと進めない箇所がない。机上の確認と実際の操作を区別した。
- 見出しと強調だけを読み、論旨の飛躍がない。
- 原因と方法のつながり、信頼材料の範囲、読者の知識段階に合った説明、仕組みと作業順の区別を確かめた。初心者に必要な準備や判断を省いていない。作業時間を成果の期限にしていない。
- 本文の中心の方法が、「ノウハウの調査」で独立した2つ以上の情報源と、試した人の一次情報の裏を持つ。特定の発信者の独自の方法・言い回しを写していない。
- 出典・事実・見解・仮説・例を分け、変わる情報に確認日がある。未確認の数字・限定性・架空の実績・成果の保証がない。
- 本人の経験・第三者の事例は事実確認・本人と第三者の区別・同意・匿名化を確かめ、個人の体験を一般の効果にしていない。
- 口調（呼び方・敬語・断定・温度・専門語の密度）と一人称が採用した設定のとおり。
- 字数を均等割り・重複で水増ししていない。
- 本文に付けないものが入っていない。特典の全文が入っていない。
- `02_note文章の決まり.md`の出す前の確認と、`03_AI感を消す文章ルール.md`の確認項目を済ませた。

## 読む知識

- `K1_市場とジャンルの調査.md`：有料テーマの根拠の読み直し、ノウハウの調査、専門知識の確かめ方
- `K2_コピーの知識.md`：目次の見出しを本文に合わせて直すとき
- `K3_口調7パターン.md`：口調の確認
