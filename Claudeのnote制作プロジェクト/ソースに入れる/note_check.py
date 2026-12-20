# ---- 部品 1/13 ----
# 02_note文章の決まり.md のpythonブロック2つを、コメントを抜いて短くしたもの（動きは同じ）。build.pyが書き出す。直すときは02を直す。
# import note_check; from note_check import * のあと、text_checks・part_checks・heading_checks・title_checks・lead_checks・lead_plan はそのまま呼べる。
# run_lead_plan(kind, key, sections, omit, price, redo, letter_prev) と run_text_checks(body=..., target=..., lead_kind=..., ...) は02のブロックの実行部を動かす。止まっても途中までの checks は note_check.checks に残る。
# 動かすとき：このコードの関数を呼ぶ行は try: の中に書き、except AssertionError as e: print('止まる：', *(e.args or ('直す所がある',))) で受ける。
import hashlib
import json
from pathlib import Path
LEAD_STYLES = {
 '言い切り': ('話し手の意見か結論を、短く言い切る一文で始める', 4),
 '打ち明け': ('話し手が自分の失敗か本音を打ち明ける一文で始める（いつ・どこでの場面にしない）', 2),
 '問いかけ': ('読者への問いの一文で始める（「」でくくらない。答えか考える材料をすぐ後に置く）', 2),
 '数字': ('回数・金額・日数などの数字を入れた地の文の一文で始める', 2),
 'セリフ': ('「」の一言で始める（読者の本音か、誰かに言われた言葉）。何の話かは次の行から地の文で言う', 1),
 '場面': ('話し手か読者がしている動作を、地の文の一文で書いて始める（時刻と場所だけの一言にしない）', 1),
}
LEAD_FOLLOW = {'振り返り': ('前のパートで読者が知ったこと・やったことを受けて始める', 2),
    '案内': ('このパートで何を話すか・前のパートからどう続くかを、話し手の口調で一言で言って始める', 3)}
LEAD_RARE = ('セリフ', '場面')
LETTER_FOLLOW = {'振り返り': ('前のパートで読者が知ったこと・やったことを受けて始める', 1)}
FLOWS = {
 '例を先に積む': '具体例・場面を先に2つほど重ね、パートの要点は後半で言う',
 '要点を先に言い切る': '早めに要点を言い切り、そのあと理由と例で支える',
 '思い込みを外す': '読者が思っていそうな答えを先に出し、それを崩して本当の答えへ運ぶ',
 '比べて見せる': '2つ（うまくいく人といかない人、前と後、よくあるやり方とこのやり方）を並べ、差から要点を言う',
 '並べて束ねる': '短い項目・あるあるを並べてから、一言で束ねる',
 '一つの話を語りきる': '話し手か知り合いの小さな話を一つ最後まで語り、そこから要点を引き出す',
 '反論に答える': '読者の「でも〜でしょ？」を出し、一つずつ答えながら進める',
 '問いを重ねる': '読者が次に思う疑問を一つずつ出して、そのたびに答えながら掘り下げる',
}
ENDINGS = {
 '問いを残す': '読者が自分に当てはめる問いを一つ残して終える',
 '次へ引く': '答えや続きを次のパートに回す一文で終える',
 '一歩を渡す': '読者が今日やることを一つ渡して終える',
}
PUSHES = {
 '2つの未来': ('このnoteを読んで進む先と、ページを閉じて今のまま続く先の2つを並べ、どちらを選ぶかは読者に委ねる', ('締め',), ('比べて見せる',), True),
 '自分で動いた経験': ('読者がこれまで自分で動いて手にしたものを挙げ、今回も動いた人だけが変わると言う', (), ('要点を先に言い切る', '問いを重ねる'), False),
 '遅れる損': ('始めるのが遅れた分だけ失うものを、本文の範囲の事実で見せる（最悪の未来で挙げた損はくり返さない。本文に無い数は作らない）', (), ('要点を先に言い切る', '問いを重ねる'), False),
 '近道つぶし': ('読者が考えそうな近道を先に出し、それではうまくいかない理由を言い切る', ('近道つぶし',), ('反論に答える', '問いを重ねる'), False),
 '知らない人との比べ': ('この方法を知っている人と知らない人の今を比べる', ('知らない人との比べ',), ('比べて見せる',), True),
 '迷いの正体': ('読者が買うのを迷っている理由を言い当て、それに答える', (), ('反論に答える', '問いを重ねる'), False),
}
ANCHORS = {
 '1日あたり': ('価格を使う日数で割って「1日あたり約〇円」と言う', '1日'),
 'ランチ': ('ランチ1回分と比べる', 'ランチ'),
 '飲み会': ('飲み会1回分（の何分の1）と比べる', '飲み会'),
 'カフェ': ('カフェのドリンク何杯分かと比べる', 'カフェ'),
 'コンビニ': ('コンビニのおやつや飲み物何回分かと比べる', 'コンビニ'),
 '映画': ('映画1本分と比べる', '映画'),
 'ジャンルの出費': ('そのジャンルで読者がすでに払っている物（美容液1本、参考書1冊、デート1回など）と比べる', None),
}
STRENGTH = {
 '常識をくずす一言': ['これを読んだら、今まで信じてきたやり方が根こそぎひっくり返ります', '今までの常識、いったん全部捨ててください',
     'あなたが正しいと思ってきたその方法、実は真逆です', 'その常識を信じている限り、ずっと同じ場所から動けません'],
 '打ち消し': ['はっきり言います。そんなことは一切ありません！', '断言します。それ、ただの思い込みです', 'いいえ、まったく関係ありません',
    'それ、100%勘違いです', '違います。原因はそこじゃないんです'],
 '希望の一言': ['もう心配いりません。その悩みはやり方を変えるだけで終わります', 'ここからは上がるだけです。正しい順番さえ知れば、もう迷いません',
    'ほっとしてください。必要なのは才能じゃなく、正しい順番だけです', '朗報です。あなたがつまずいていた所は今日で終わりにできます'],
 '理想の一行': ['\u00d7「貯金が増える」\u2192\u25cb「残高を見てもあわてない。値段を見ずに旅館を予約できる。お金の心配から離れた毎日にここから変わります」',
    '\u00d7「やせる」\u2192\u25cb「去年のワンピースが入る。友だちに『どうしたの？』と聞かれる。鏡を見るのが楽しみな毎日がまた戻ってきます」',
    '\u00d7「仕事が早くなる」\u2192\u25cb「定時に帰れる。平日の夜が自分のものになる。仕事に人生を取られない毎日がここから始まります」'],
 '約束の一行': ['最短〇週間で朝の支度が〇分で終わるようになる方法', 'たった〇ヶ月で『最近どうしたの？』と聞かれる側に回る',
    '〇日目から通知が鳴り始めるプロフィールの直し方', '〇ヶ月で残高を見てもあわてない毎日を手に入れる'],
 '原因の一語': ['原因はたった一つ。〇〇を知らないだけです', '答えは一つ。〇〇のまま進めているからです',
    '差がつくのは才能でも努力でもなく、〇〇を知っているかどうかです', 'あなたが悪いんじゃありません。悪いのは〇〇のほうです'],
 '最悪の言い切り': ['このままだと、失うのは時間だけじゃありません。取り戻せるはずだった毎日まで、少しずつ遠ざかっていきます', '戻れる場所が残っているうちに動くか、なくなってから後悔するか。差はそこだけです',
    '1年後も同じ画面を見ている自分を想像してください。それがいちばん高くつく道です', 'いちばん怖いのはあとになって『あのとき動いていれば』と思うことです'],
 '売り手の一言': ['正直に言います。ここから先がいちばん大事な話です', 'はっきり言います。ここを知らないまま動くのがいちばん危ない',
    '遠回りしてほしくないので、先に全部言います', '正直、もっと早く知りたかった。だからあなたには今、伝えます'],
 '近道つぶし': ['人気の人のやり方をそのまま真似すれば？\u2014\u2014それ、いちばんの遠回りです', '無料の情報を集めれば十分？\u2014\u2014集めるほど迷子になります',
    'とりあえず高い物を買えば？\u2014\u2014それがいちばんお金を溶かす道です', '気合いで続ければ？\u2014\u2014根性で続く人は最初から悩んでいません'],
 '知らない人との比べ': ['このやり方を知らない人は今日も同じ所で足踏みしています', '知らない人は来年も同じ悩みを検索しています',
     '知っている人だけがとっくに先へ進んでいます'],
 '締め': ['千円を惜しんで同じ毎日をもう一年続けるか、今夜から変えるか。決めるのはあなたです',
   'ページを閉じれば、明日もいつもの朝です。開けば、今夜から変わります。選ぶのはあなたです',
   'ここで迷って一年後も同じ場所にいるか、今日で終わらせるか。選ぶのはあなたです',
   '後悔しないほうを選んでください。変わったあなたに会えるのを楽しみにしています'],
 '商品内容の一行': ['やればやるほど逆効果になる、9割がやっている〇〇の落とし穴', 'たった3日で通知が鳴り始める、プロフィール1行目の書き方',
     '上司に「最近どうしたの？」と聞かれる、朝10分の段取り', 'これをやると一生貯まらない、給料日のNG行動3つ'],
 '見出しにする一文': ['たった3週間で朝の支度が10分で終わるようになりました', '実は、続かないのは根性のせいじゃないんです',
     '差がついたのは才能じゃなく、最初の3日でした', '答えは拍子抜けするほどシンプルでした'],
}
STRENGTH_LOW = {
 '常識をくずす一言': ['その「当たり前」、実はいちばんの遠回りかもしれません', 'がんばり方を少し変えるだけで、結果は変わります',
     '今やっているその方法、実は逆の順番です'],
 '打ち消し': ['いいえ、そんなことはありません', 'それは思い込みです', '違います。原因は別の所にあります'],
 '希望の一言': ['大丈夫。やり方を変えれば、ちゃんと変わります', '安心してください。必要なのは才能ではなく順番です',
    'ここから立て直せます。手順さえ分かれば迷いません'],
 '理想の一行': ['\u00d7「貯金が増える」\u2192\u25cb「給料日の前の週も残高を見てあわてなくなる」',
    '\u00d7「やせる」\u2192\u25cb「去年のスカートのファスナーがすっと上がる」',
    '\u00d7「仕事が早くなる」\u2192\u25cb「定時に帰って、平日の夜に好きなドラマを観られる」'],
 '約束の一行': ['〇週間で朝の支度が〇分早く終わるようになる手順', 'すぐに使える〇〇の〇つの順番', '1日〇分で続けられる〇〇の見直し方'],
 '原因の一語': ['原因は一つ。〇〇の順番です', 'つまずくのは〇〇を知らないままやっているからです', '足りないのは努力ではなく、〇〇だけです'],
 '最悪の言い切り': ['何も変えなければ、来月も同じ所で同じため息をつくかもしれません', '何も変えなければ、かけた時間のぶんだけ遠回りです',
    '放っておくと、小さなモヤモヤが毎週たまっていきます'],
 '売り手の一言': ['よければ、この先も読んでみてください', '先に結論だけ言いますね', '遠回りしてほしくないので、順番どおりに書きます'],
 '近道つぶし': ['人の真似をすれば？\u2014\u2014合わないやり方を足すほど、遠回りになります', '無料の情報を集めれば？\u2014\u2014集めるほど、何からやるか迷います',
    '高い物を買えば？\u2014\u2014順番が違えば、値段では埋まりません'],
 '知らない人との比べ': ['このやり方を知らないと、来月も同じ所でつまずきます', '知っている人はもう次の一歩に進んでいます'],
 '締め': ['同じ毎日を続けるか、今夜から一つ変えるか。選ぶのはあなたです', '閉じればいつもの明日、開けば今夜から少し変わる毎日です',
   '今のまま続けるか、一つだけ変えてみるか。決めるのはあなたです'],
 '見出しにする一文': ['変えたのは洗い方の順番だけでした', '続かなかったのは気合いのせいじゃありませんでした', '答えは思ったより身近にありました'],
 '商品内容の一行': ['よかれと思ってやっていた〇〇が逆効果になるワケ', '朝の5分で終わる、〇〇の順番', '同僚に「何か変えた？」と聞かれる、毎日の小さな手順',
     'ついやりがちな、〇〇のNG3つ'],
}
STRENGTH_PARTS = {'キャッチコピー': ('約束の一行', '常識をくずす一言', '見出しにする一文'), '問題提起': ('打ち消し', '売り手の一言'),
     '最悪の未来': ('最悪の言い切り',), '原因と解決策': ('原因の一語', '希望の一言'),
     '理想の未来': ('理想の一行',), '商品内容': ('商品内容の一行',)}
def _up_dirs():
 import unicodedata
 from pathlib import Path
 n = lambda s: unicodedata.normalize('NFC', s)
 box = ('作業中', '案件')
 out = [Path.cwd()]
 for p in list(Path.cwd().parents)[:3]:
  d = out[-1]
  if n(d.parent.name) in box or n(d.name) in box or any((d / b).is_dir() for b in box):
   break
  out.append(p)
 return out
def find_store(store):
 path = Path(store)
 if path.exists() or path.is_absolute():
  return path
 for parent in _up_dirs()[1:]:
  if (parent / store).exists():
   return parent / store
 return path
PRODUCT_FORMS = ('章題の一覧と説明', '学べることの2段', '章ごとの要点', '興味を引く箇条')
SHOWS = {
 '囲みの箇条': '太字の囲み（`> ・`）の箇条書きで並べて見せる',
 '「」の声を重ねる': '読者の心の声や言われた言葉を「」で2〜5個重ねて見せる（一つずつ改行）',
 '短い一文の畳みかけ': '10〜20字の短い文を改行で3〜6行続けて見せる（箇条の印は付けない）',
 '地の文で語る': '地の文の一続きの話の中に入れて見せ、要の語だけ太字にする',
 '番号の流れ': '囲みの外の行頭に 1. 2. 3. の番号を付けて、順番・段階・つながりとして見せる（囲みに入れるなら、番号を丸数字\u2460\u2461\u2462にする）',
}
LETTER_LEADS = {
 '言い切り': ('売り手の主張か結論を、太字の短い一文で言い切って始める', 3),
 '問いかけ': ('読者への問いを、太字の一文で始める（「」でくくらない）', 3),
 '呼びかけ': ('読者に直接話しかける一言（断り・念押し・誘い）を1行で置いて始め、続けて主張か並びに入る', 2),
 '数字': ('回数・金額・日数などの数字を入れた太字の一文で始める', 2),
 'セリフ': ('読者の本音か、読者がよく言われる言葉を「」の一言で始める。その場面は描かず、次の行から売り手が受けて話す', 2),
 '打ち明け': ('売り手が自分の失敗か本音を、読者に向けて一文で打ち明けて始める（出来事は1〜2行の要約まで）', 1),
}
LETTER_FLOWS = {
 '要点を先に言い切る': '太字で要点を言い切り、根拠・例を見せ方の形で並べ、最後にもう一段強い言い切りか問い返しで締める',
 '思い込みを外す': '読者が信じていそうな答えを先に並べ、太字の一言で崩してから、本当の答えを言い切る',
 '比べて見せる': '2つ（うまくいく人といかない人、前と今）を短く並べ、差を太字の一言で言い切る',
 '並べて束ねる': '短い項目・あるあるを並べてから、太字の一言で束ねる',
 '反論に答える': '読者の「でも〜でしょ？」を出し、太字の一言で答えてから根拠を足す',
 '問いを重ねる': '読者が次に思う疑問を太字の問いで出し、そのたびに短く言い切って答える（問いは3個まで）',
 '感想を見せる': '掲載できる実在の感想を、ある数だけ本人の言葉のまま囲みに入れて見せ、太字の一言で受ける（数を合わせて足さない・言い換えない）',
 'どん底から今へ': '前はどうだったか\u2192何を試してもだめだったか\u2192気づいたこと（太字の一言）\u2192今、の順に、出来事を要約の短い文と箇条で運ぶ（会話や情景を順に描かない）',
}
LETTER_ENDINGS = {
 '言い切る': '根拠から言えることを、太字の短い一文で言い切って終える（最初の主張を同じ言葉で言い直さない）',
 '問いを残す': '読者に問い返して終える（自分に当てはめさせる一言。答えは書かない）',
 '次へ引く': '答えや続きを次のパートに回す一文で終える',
 '本音の一言': '売り手の本音を、読者に向けた一言で言って終える',
}
LETTER_SHOWS = {
 '囲みの箇条': '太字の囲み（`> ・`）の箇条書きで並べて見せる',
 '「」の声を重ねる': '読者の心の声や言われた言葉を「」で2〜5個重ねて見せる（パートの表に数があればその数。一つずつ改行。場面の説明は付けない）',
 '短い一文の畳みかけ': '短い文を1行ずつ、空行で区切って3行ずつ続けて見せる（パートの表に数があればその数、なければ3〜5行。余りの行は最後に置く。箇条の印は付けない。4行以上つなげない）',
 '番号の流れ': '段階・順番のあるものを、囲みの外の行頭の 1. 2. 3. の番号で見せる（囲みに入れるなら、番号を丸数字\u2460\u2461\u2462にする。「> 1. 」とは書かない。すぐ前の文に「順番」「流れ」「ステップ」のどれかを入れる。順番のない並びには使わない）',
 '比べる囲み': '2つ（うまくいく人／いかない人、前／今 など）を、一つの囲みに「・」で1つずつ並べて見せる（1つは1〜2行で言い切る。名前の行と中身の行に分けない）',
 '一問一答': '読者の疑問を太字の「Q.」の1行で出し、すぐ下の囲みで答える（結論を先に言い、理由か本編への案内を足す）。これを3個前後',
}
# ---- 部品 2/13 ----
LETTER_UNIT = '太字の主張か問い\u2192根拠・例を2〜5個（パートの表に数があればその数。見せ方の形）\u2192太字の言い切りか読者への問い返し、のまとまりを1〜3個つなぐ。売り手が読者に話しかける文で書く。場面を描くのは1〜2行の例まで'
OLD_VERSIONS = ('6e32a320c8fa', '2eaab4605271', '319ad6c7e22e', 'f9ce2917e563', '9c7a12f30458', 'f8241e47eb99',
    'a8d13c702163', 'b91eb925d398', '321ad0f35977', 'f54bb5d08e73', 'edd90fdf3130', '981add25c913',
    '55e9ca9190d8', 'a1f68de665c2', '014a57d1fb9f', 'e71c61b69a8b', '32b02a4d04e0', '12f5cae88fd3',
    'b9664e065339', '901d875fba7a', '806ea641823f', '8576bb8d4c11', '9c5eedf64d81', '50eb9870d249',
    'af91ec42f55e', '071c8a5a0982', '47759c4d9829', 'e6f8c92f1b82', '5ca0b471f096',
    '5010b7bc3030', '1e0615fdc1b1', 'cebfb0dc90dd', '8fc2fe4c44c0', 'b5d23c9809d6',
    '047b43821c64', '4b4766ddec3a', '71f6e42be55d', '8f52b7e76946', '5b48e2e66239',
    '13d1ec75c548', '9c80a8cc2056', 'f10f2c9f7e25', '6107079a6bd8', 'bf67c01a3a44',
    '768abec8dcb7', 'b18cdd910f69', 'b2d61c97af60', '01c3ab44f8ee', 'aa0fe533010a',
    'ce3c1092d046', '1769f39e1f17', 'faf8e2c30234', 'f04f6f64c90d', '84a2de85cf50',
    '3dfcf69ef85b', '0ae86dd90578', '7f43045c29bd', '723635de6aef', 'a8b8d88b95c9',
    'bd459f8c5c18', 'efb979d6bf75', 'a6a3aedfe49a', 'c1b4bd68dd8a', '3e6db805477c',
    '2edcccf8a0f1', 'b04b157d3076', '09d76bc4ff12', '642c30596611', 'a56bdcadd8ef',
    '429dfcf88d30', '1771497a3368', '294f67acc765', 'c9fafc7d8341', '0d01ab8add3c',
    'cc5f0b3cce95', 'cc24367cfc47', 'edc843626ddb', '1ed45ae92a9d', '7ef71fd84a25',
    '208d39293c2d',
    '1e76ca7e9040', 'fac6683f5681', '14cfd73342d5', '3b4884503634', '3ae53491cef5')
LETTER_TYPES = {
 '悩み共感型': ['キャッチコピー', '口コミ', '問題提起', '最悪の未来', '自己紹介', '原因と解決策', '理想の未来', '商品内容', '特典', '購入の後押し'],
 '常識くずし型': ['キャッチコピー', '問題提起', '自己紹介', '最悪の未来', '原因と解決策', '理想の未来', '商品内容', '特典', '口コミ', '購入の後押し'],
 '逆転劇型': ['キャッチコピー', '口コミ', '自己紹介', '原因と解決策', '問題提起', '最悪の未来', '理想の未来', '商品内容', '特典', '購入の後押し'],
 '願望先出し型': ['キャッチコピー', '口コミ', '理想の未来', '自己紹介', '原因と解決策', '問題提起', '最悪の未来', '商品内容', '特典', '購入の後押し'],
}
LETTER_PARTS = {
 'キャッチコピー': (('言い切り', '数字', '問いかけ', 'セリフ'), ('要点を先に言い切る', '思い込みを外す', '問いを重ねる', '並べて束ねる'), ('次へ引く', '言い切る', '問いを残す'), ('囲みの箇条', '「」の声を重ねる', '短い一文の畳みかけ')),
 '問題提起': (None, ('並べて束ねる', '問いを重ねる', '思い込みを外す'), None, ('囲みの箇条', '「」の声を重ねる')),
 '最悪の未来': (None, ('並べて束ねる', '比べて見せる', '要点を先に言い切る', '問いを重ねる'), None, ('囲みの箇条', '短い一文の畳みかけ')),
 '自己紹介': (None, ('どん底から今へ', '比べて見せる', '並べて束ねる'), None, ('囲みの箇条', '短い一文の畳みかけ', '「」の声を重ねる')),
 '原因と解決策': (None, ('思い込みを外す', '要点を先に言い切る', '問いを重ねる', '比べて見せる', '反論に答える'), None, ('囲みの箇条', '比べる囲み', '番号の流れ', '「」の声を重ねる')),
 '口コミ': (None, ('感想を見せる',), None, ('囲みの箇条',)),
 '理想の未来': (None, ('並べて束ねる', '比べて見せる', '要点を先に言い切る'), None, ('囲みの箇条', '短い一文の畳みかけ')),
 '商品内容': (None, ('並べて束ねる', '要点を先に言い切る'), None, None),
 '特典': (None, ('並べて束ねる', '要点を先に言い切る'), None, ('囲みの箇条', '「」の声を重ねる', '短い一文の畳みかけ')),
 '購入の後押し': (None, None, ('言い切る', '本音の一言'), ('一問一答', '比べる囲み', '囲みの箇条', '短い一文の畳みかけ')),
}
def lead_plan(kind, key, sections=None, store='lead_plan.json', redo=False, omit=(), price=None, letter_prev=None):
 store = find_store(store)
 assert kind != 'セールスレター' or price in (980, 1980, 2980, 3980, 4980), ('セールスレターはpriceに採用した価格（980・1980・2980・3980・4980）を渡す', price)
 pool = STRENGTH_LOW if kind == 'セールスレター' and price <= 1980 else STRENGTH
 assert kind in ('有料note', '無料note', 'セールスレター'), ('kindは有料note・無料note・セールスレターのどれか', kind)
 saved = json.loads(Path(store).read_text(encoding='utf-8')) if Path(store).exists() else {}
 letter_type = None
 if kind == 'セールスレター':
  import secrets
  entry = saved.get(kind)
  if entry and entry.get('key') == key and entry.get('型') and not redo:
   letter_type = entry['型']
  else:
   assert letter_prev is not None, ('セールスレターはletter_prevに、案件カードの「同じアカウントの前のnote」のセールスレターの型を古い順に全部入れる。前のnoteがなければ letter_prev=[] と書く',)
   assert isinstance(letter_prev, (list, tuple)), ('letter_prevは型の名前を並べたリストで書く（文字列1つのままにしない）', letter_prev)
   prev = [str(x).strip() for x in letter_prev]
   bad = [x for x in prev if x not in LETTER_TYPES]
   assert not bad, ('letter_prevの型は' + '・'.join(LETTER_TYPES) + 'のどれか', bad)
   used = list(prev)
   if redo and entry and entry.get('型'):
    used.append(entry['型'])
   last = {name: max([k for k, u in enumerate(used) if u == name] or [-1]) for name in LETTER_TYPES}
   letter_type = sorted(LETTER_TYPES, key=lambda name: (used.count(name), last[name], secrets.randbelow(1000)))[0]
  assert all(part in ('口コミ', '特典') for part in omit), 'omitに入れられるのは口コミと特典だけ'
  sections = [part for part in LETTER_TYPES[letter_type] if part not in omit]
 assert isinstance(sections, list) and sections and all(isinstance(s, str) and s for s in sections), 'sectionsは書く順に並べたパートの名前のリスト'
 letter_tables = (LETTER_PARTS, LETTER_LEADS, LETTER_FOLLOW, LETTER_FLOWS, LETTER_ENDINGS, LETTER_SHOWS, LETTER_UNIT, ANCHORS, PUSHES, LETTER_TYPES, STRENGTH, STRENGTH_LOW, PRODUCT_FORMS) if kind == 'セールスレター' else ()
 version = hashlib.sha256(repr(letter_tables + (price,) if letter_tables else (LEAD_STYLES, LEAD_FOLLOW, FLOWS, ENDINGS, SHOWS)).encode()).hexdigest()[:12]
 entry = saved.get(kind)
 written = kind != 'セールスレター' or any(item['kind'] == kind and item['key'] == key for item in saved.get('_bodies', []) + saved.get('_history', []))
 kept = entry and entry['version'] in OLD_VERSIONS and written and entry.get('価格') == price
 same = entry and entry['key'] == key and (entry['sections'] == sections or (kept and letter_type and sorted(entry['sections']) == sorted(sections))) and (entry['version'] == version or kept)
 if same and not redo:
  return entry['plan']
 round_ = entry['round'] + 1 if same else 0
 digest = lambda text: int(hashlib.sha256(text.encode()).hexdigest(), 16)
 import secrets
 seed = f'{kind}-{key}-{round_}-{secrets.token_hex(8)}'
 limit = max(1, int(len(sections) * (0.3 if kind == 'セールスレター' else 0.2) + 0.5))
 others = [step for other, item in saved.items() if other != kind and not other.startswith('_') for step in item['plan'].values()]
 least = lambda names, used, salt: sorted(names, key=lambda name: (used.count(name), digest(f'{seed}-{salt}-{name}')))[0]
 plan, prev, lines = {}, {}, 0
 for i, section in enumerate(sections):
  letter = kind == 'セールスレター'
  leads, flows, endings, forms = LETTER_PARTS.get(section, (None, None, None, None)) if letter else (None, None, None, None)
  flow_table, end_table, show_table = (LETTER_FLOWS, LETTER_ENDINGS, LETTER_SHOWS) if letter else (FLOWS, ENDINGS, SHOWS)
  table = {**(LETTER_LEADS if letter else LEAD_STYLES), **((LETTER_FOLLOW if letter else LEAD_FOLLOW) if i else {})}
  table = {name: row for name, row in table.items() if (leads is None or name in leads)
     and name != prev.get('入り方') and not (name in (('セリフ',) if letter else LEAD_RARE) and lines >= limit)} or {name: row for name, row in table.items() if leads is None or name in leads}
  total = sum(weight for _, weight in table.values())
  pick = digest(f'{seed}-{i}') % total
  for name, (how, weight) in table.items():
   if pick < weight:
    break
   pick -= weight
  steps = list(plan.values())
  if letter and section == '購入の後押し':
   push = least(list(PUSHES), [item.get('後押しの軸') for item in saved.get('_pushes', [])[-5:]], f'{i}-push')
   flows, forms = PUSHES[push][2], tuple(f for f in forms if f != '比べる囲み' or PUSHES[push][3])
  flow = least([f for f in (flows or flow_table) if f != prev.get('運び')] or list(flows or flow_table), [] if letter else [s['運び'] for s in steps], f'{i}-flow')
  if kind == 'セールスレター':
   endings = tuple(endings or LETTER_ENDINGS)
  ending = least([e for e in (endings or end_table) if e != prev.get('締め') and not (kind == '有料note' and e == '次へ引く' and any(s['締め'] == '次へ引く' for s in steps))]
      or list(endings or end_table), [s['締め'] for s in steps], f'{i}-end')
  boxes = sum(s['見せ方'] == '囲みの箇条' for s in steps)
  shows = [s for s in (forms or show_table) if s != prev.get('見せ方') and not (s == '囲みの箇条' and boxes >= max(1, int(len(sections) * 0.4 + 0.5)))] or list(forms or show_table)
  if letter and flow == '問いを重ねる' and len(shows) > 1:
   shows = [s for s in shows if s != '一問一答']
  show = least(shows, [] if letter else [s['見せ方'] for s in steps] + [s.get('見せ方') for s in others], f'{i}-show')
  plan[section] = {'入り方': name, '入り方の書き方': how, '運び': flow, '運び方': flow_table[flow], '締め': ending, '締め方': end_table[ending],
       '見せ方': show, '見せ方の中身': show_table[show]}
  if letter:
   plan[section]['書き方'] = LETTER_UNIT if section != '口コミ' else '掲載できる実在の感想を、ある数だけ本人の言葉のまま囲みに入れ、売り手の太字の一言で受ける（数を合わせて足さない・言い換えない・太字にしない）'
  if kind == 'セールスレター' and section == '商品内容':
   form = least(list(PRODUCT_FORMS), [item.get('商品内容の形') for item in saved.get('_product_forms', [])], f'{i}-product')
   plan[section].update({'見せ方': '商品内容の形', '見せ方の中身': '33の「商品内容の4つの形」の、受け取った形で書く（目次の全部の章を第1章から順に当てる）', '商品内容の形': form})
   saved['_product_forms'] = (saved.get('_product_forms', []) + [{'商品内容の形': form}])[-4:]
  if kind == 'セールスレター' and section == '購入の後押し':
   anchor = least(list(ANCHORS), [s.get('価格の比べ方') for s in others] + [item.get('価格の比べ方') for item in saved.get('_anchors', [])], f'{i}-anchor')
   plan[section].update({'価格の比べ方': anchor, '比べ方の中身': ANCHORS[anchor][0]})
   saved['_anchors'] = (saved.get('_anchors', []) + [{'価格の比べ方': anchor}])[-6:]
   plan[section].update({'後押しの軸': push, '軸の中身': PUSHES[push][0]})
   saved['_pushes'] = (saved.get('_pushes', []) + [{'後押しの軸': push}])[-5:]
  rows = (PUSHES[push][1] if section == '購入の後押し' else STRENGTH_PARTS.get(section, ())) if letter else ()
  if rows:
   used = list(saved.get('_strength', []))
   plan[section]['強さの見本'] = {row: least(pool[row], used, f'{i}-{row}') for row in rows}
   saved['_strength'] = (saved.get('_strength', []) + list(plan[section]['強さの見本'].values()))[-80:]
  prev, lines = plan[section], lines + (name in (('セリフ',) if letter else LEAD_RARE))
 saved[kind] = {'key': key, 'sections': sections, 'version': version, 'round': round_, 'plan': plan, '型': letter_type, '価格': price}
 if letter_type:
  saved[kind]['書き方'] = '演説'
  saved[kind]['Q&A'] = '割り当てだけ'
 if letter_type:
  saved['_types'] = (saved.get('_types', []) + [{'型': letter_type}])[-4:]
 Path(store).write_text(json.dumps(saved, ensure_ascii=False, indent=1), encoding='utf-8')
 return plan
# ---- 部品 3/13 ----
import re
import hashlib
def title_checks(title, expected_title):
 import re
 if (not isinstance(expected_title, (list, tuple)) or not expected_title
   or any(not isinstance(part, str) or not part.strip() for part in expected_title)):
  raise ValueError('expected_titleは採用済みのサブタイトル・メインタイトルをこの順に渡す（タイトル欄は1行で、間に半角スペース）')
 parts = [part.strip() for part in expected_title]
 joined = parts[0]
 for before, part in zip(parts, parts[1:]):
  joined += ('' if re.fullmatch(r'【[^】]*】', before) or re.search(r'[！!？?]$', before) else ' ') + part
 return [] if isinstance(title, str) and '\n' not in joined and title.rstrip('\n') == joined else [
  {'採用済み': list(expected_title), '実際': title, '正しい形': joined}]
def heading_checks(body, expected_headings):
 if (not isinstance(expected_headings, (list, tuple)) or not expected_headings
   or any(not isinstance(item, str) or not item.strip() for item in expected_headings)):
  raise ValueError('expected_headingsは採用済みの大見出しを順に渡す')
 actual = re.findall(r'^##[ \t]+([^\r\n]+)', body, re.M)
 normalize = lambda item: re.sub(r'\s', '', item)
 return [] if list(map(normalize, actual)) == list(map(normalize, expected_headings)) else [
  {'採用済み': list(expected_headings), '実際': actual}]
BOX_MARKS = (
 ('区切り線', r'(?:(?:-[ \t]*){3,}|(?:\*[ \t]*){3,}|(?:_[ \t]*){3,}|={3,}[ \t]*)$'),
 ('番号', r'[0-9]{1,9}[.)](?:[ \t]|$)'),
 ('箇条書きの印', r'[-*+](?:[ \t]|$)'),
 ('見出しの印', r'#{1,6}(?:[ \t]|$)'),
 ('囲みの重ね', r'>'),
 ('コードの柵', r'(?:`{3}|~{3})'),
)
BOX_TABLE_LINE = r'(?=.*\|)\|?[ \t]*:?-+:?[ \t]*(?:\|[ \t]*:?-+:?[ \t]*)*\|?[ \t]*$'
def _box_inner(line):
 import re
 m = re.match(r' {0,3}>[ \t　]*', line)
 return line[m.end():] if m else None
def _box_rows(body, table):
 import re
 found = []
 for number, line in enumerate(body.split('\n'), 1):
  rest = _box_inner(line)
  if rest is None:
   continue
  for name, pattern in table:
   if re.match(pattern, rest):
    found.append({'行': number, '本文': line, '印': name})
    break
 return found
def box_marks(body):
 import re
 found = _box_rows(body, BOX_MARKS)
 lines = body.split('\n')
 inner = [_box_inner(s) for s in lines]
 table = set()
 for i, rest in enumerate(inner):
  if rest is None or not re.match(BOX_TABLE_LINE, rest):
   continue
  a = b = i
  if a > 0 and inner[a - 1] is not None and '|' in inner[a - 1] and not re.match(BOX_TABLE_LINE, inner[a - 1]):
   a -= 1
  while b + 1 < len(inner) and inner[b + 1] is not None and '|' in inner[b + 1]:
   b += 1
  table |= set(range(a, b + 1))
 have = {x['行'] for x in found}
 found += [{'行': j + 1, '本文': lines[j], '印': '表の印'} for j in sorted(table) if j + 1 not in have]
 return sorted(found, key=lambda x: x['行'])
BOX_NUMBERS = (
 ('太字の中の丸数字', r'\*[*\s\u3000]*[\u2460-\u2473]'),
 ('丸数字のあとの記号や空白', r'[\u2460-\u2473][.．、,，)）:：\s]'),
 ('かっこの番号', r'[*\s\u3000]*[(（][0-9０-９]{1,2}[)）]'),
 ('数字と点の番号', r'[*\s\u3000]*[0-9０-９]{1,2}[.．)）、](?![0-9０-９])'),
 ('丸数字でない番号の字', r'[*\s\u3000]*[\u2776-\u277f\u2474-\u2487\u2488-\u249b]'),
)
def box_numbers(body):
 unsafe = {x['行'] for x in box_marks(body)}
 return [x for x in _box_rows(body, BOX_NUMBERS) if x['行'] not in unsafe]
LN_END = r'(?:[。！？!?\u2026：:]|、{2,})(?:（笑）|\(笑\)|笑)?\**[」』）)]?\**$'
LN_SKIP = r'^(?:#{1,6}[ \t　]|>|`{3}|\u25bc|\u25b2|[-*\u2705] |・|[0-9０-９]+[.．、）])'
LN_HEAD = r'#{1,6}[ \t　]'
LN_FENCE = '`' * 3
LN_CONJ = (r'(?:でも|ただ|そして|だから|なので|それに|しかも|それでも|けれど|けど|つまり|すると|実は|反対に|逆に|ところが|さらに|では|じゃあ|たとえば|例えば'
   r'|それから|しかし|ただし|ちなみに|とはいえ|だけど|それで|そこで|なのに|ところで|だって|そのうえで|そのうえ|それと|一方で|なお|また|まず|次に|最後に'
   r'|ですから|ですが|けれども)ね?、?')
LN_BOX_CONJ = r'(?:なので|だから|そこで|それで|ですから)(?:、|$)'
LN_NOT_RECV = r'(?:とても|ところ|とりあえず|とにかく|ともかく|とはいえ|となり|とくに|とっくに|とたん|とびきり|ともに|とうとう|と同時|と一緒|と比べ|と違|とある|との|とか|とも(?!い)|とき(?![きけかこい]))'
LN_RECV = (r'(?:という|といった|とのこと|なんて|って|と、|と(?:[^、。「」]{0,4})(?:言|話|思|笑|聞|書|返|伝|考|感|決|答|呼|続|来|送|打|気づ|叫|頼|尋|訊|告|断|誘|謝|泣|怒|驚|漏'
   r'|い[いうえっわ]|おも|きい|きき|きか|はな|わら|だけ|つぶや|うなず|ささや|こぼ|もら))')
LN_INDEP = (r'(?:とても|ところが|ところで|ところどころ|とりあえず|とりわけ|とにかく|ともかく|ともあれ|となり(?:の|に|で|は|が|へ|から)|とくに|とっくに|とたんに|とっさに|とびきり|とうとう|とうてい|とつぜん'
   r'|ときどき|ときおり|ときには|とき(?:は|も|が|の|に|、)|とことん|とんでも|とまど|とかく)')
LN_RECV_AMB = r'と(?:は)?(?:言|い)(?:え、|っても(?!ら)|うものの)|というのも|というわけ|ということで|というか|となると|となれば|とすると|とすれば'
LN_RECV_DEF = (r'(?:っていう|という|といった|とのこと|との|とか|なんて|って|みたい|くらい|ぐらい|など|と、|とだけ'
    r'|とな(?:る|ります|りました|って|った|り、)'
    r'|と(?:だけ|も|は|さえ|しか|まで|すら|ばかり|でも)?(?:言|云|おっしゃ|仰|申|い(?:[うえわ]|い(?:ま|な|、|つ|か|出|放|返|直|残|切)|っ[てた])|答|こたえ|話|はな[さしすせそ]|聞|き[かきけこ]|きい[てた]|訊|尋'
    r'|思|おも[いうえわっ]|考|叫|さけ[びぶん]|つぶや|呟|ささや|囁|うなず|頷|書|返|伝|頼|断|誘|謝|告|呼|送|打|お?願|祈|誓|嘆|促|笑|泣|怒|驚|返事|返信|連絡))')
LN_PART = r'(?:には|にも|(?:が|を|は|に|の|も|や)(?:[一-龥々ァ-ヶ「『]|あ[るりっ]|い[るまたっ]|な[いくるりっ]|で[きす]|よく|つづ|きこ|かえ|とど)|とか|など|みたい|くらい|ぐらい|だけ(?!ど)|まで(?=[一-龥々ァ-ヶ]|が|を|は|に|の))'
LN_NARABI = r'(?:か|や|たり|だり|とか|し|ずに|まま|ながら|つつ)、$'
LN_BOX_AFTER = (r'(?:っていう|という|といった|とのこと|なんて|って|みたい|くらい|ぐらい|など|とか|を'
    r'|の(?:順|どっち|どれ|どちら|ように|ような|ほう|こと|もの|とき|まま|あと|なか|うち|[0-9０-９一二三四五六七八九十]|[一-龥々ァ-ヶ「『])'
    r'|に(?:な[っりるら]|し[てた]|[一-龥々])|が(?:[一-龥々ァ-ヶ]|あ[るりっ])|で(?:す|した|しょう|は[あな]|止|とめ|足[りる]|たり[まる]|終[わえ]|おわ|十分|じゅうぶん|済|いい|大丈夫|構いま|かまいま|OK|ＯＫ|オッケー)|だ(?:った|と[思言い]|け(?!ど))'
    r'|と(?:[^、。「」]{0,4})(?:言|話|思|笑|聞|書|返|伝|考|感|決|答|呼|続|来|送|打|気づ|い[いうえっわ]|おも|きい|きき|きか|はな|わら|だけ))')
LN_BOX_NEW = (r'(?:ですが|ですから|ですので|ですけど|でも|では|だが|だけど|だから|だって|なので|なのに|とはいえ|とはいっても|ところが|ところで|というのも|といっても'
    r'|とくに|とりあえず|ちなみに)ね?、')
LN_BOX_NEW_NC = r'(?:ですが|ですので|ですから|ですけど|だったら|でしたら|とはいえ|とはいっても)'
LN_HITO = (r'(?:(?:(?<=^正直)|(?<![ぁ-んァ-ヶ一-龥]))うちら|(?:(?<=^正直)|(?<![ぁ-んァ-ヶ一-龥]))うち|私たち|私|わたし|あたし|僕|ぼく|俺|おれ|自分|あなた|彼女|彼氏|元彼|元カレ|元カノ|彼|お母さん|お父さん|母親|父親|両親|(?<!分)母|父|親|旦那|(?<![工丈])夫|妻|嫁'
   r'|姉|兄|妹|弟|息子|娘|子ども|子供|(?<![ぁ-んァ-ヶ一-龥])(?:ある|その|あの|この)子|の子|女の子|男の子'
   r'|友達|友だち|友人|知り合い|知人|先輩|後輩|上司|同僚|同期|先生|恋人|相手|本人|(?<![ぁ-んァ-ヶ一-龥])(?:ある|その|あの|この|別の)人)')
LN_SHUGO = LN_HITO + r'(?:ら|たち)?(?:(?:は|が|も|って|なんて|だって)(?:ね|さ)?、?|、)$'
LN_SHUGO_MAX = 10
LN_JUTSU_N = 5
LN_JUTSU_BARE = r'(?:いい|よい|良い)?(?:んです|のです|です|でした|でしょう|ます|ました|ません|だ|だった|である)(?:ね|よ|よね|か|から)?'
LN_TOKA = r'とか(?:[、，,]|さ[、，,]|って[、，,]|[にがをもでの]|しか|は[、，,])'
LN_MANY_LEN = 26
LN_MANY_RATE = 0.10
LN_MANY_MIN = 100
LN_MANY_SIDE = 8
LN_MANY_REDO_FIX = ('折れる所のある行はもう無いが、26字以上の行がまだ10行に1行より多い。返った行のうち「あと」の数だけ、fix_part の talk_pairs で下書きの文を2つの文に分けてから本文を直す'
     '（言葉は削らない・足さない。「」の中の見本の言葉は変えない。下書きが無ければ、本文で2つの文に分ける）。言葉を変えずに文節の切れ目で自然に折れる行は、折ってもよい')
LN_MANY_NARABI = r'(?:て|で|し|ば|ら|り|が|は|を|に|と|も|ど|く|ず|ので|から|たら|なら|れ|い|う|た|だ|ん|ね|よ|そして|でも)$'
def _ln_cut_at(t):
 def ok(pre, post):
  return (len(pre.rstrip('、')) <= 30 and len(post.rstrip('、')) <= 30 and len(pre.rstrip('、')) >= LN_MANY_SIDE and len(post.rstrip('、。')) >= LN_MANY_SIDE and pre.count('「') == pre.count('」') and pre.count('『') == pre.count('』')
    and not _ln_shugo(pre) and not _ln_shugo(post) and not _ln_particle(post) and not _ln_recv(post))
 out = []
 for m in re.finditer('、', t.rstrip('、')):
  pre, post = t[:m.end()], t[m.end():]
  if not ok(pre, post) or post.startswith('とか') or post.startswith('、') or re.search(r'、{2,}$', pre) or re.search(r'(?:とか|や|やら|なり)、$', pre):
   continue
  a, b = pre[:-1], post.rstrip('。')
  if b.endswith('、') and not re.search(LN_MANY_NARABI, a) and not re.search(LN_MANY_NARABI, b[:-1]):
   continue
  out.append(m.end())
 if out:
  return out
 for m in re.finditer(r'(?<=[一-龥ァ-ヶー0-9０-９A-Za-z」のにでと])は|を', t):
  pre, post = t[:m.end()], t[m.end():]
  if not ok(pre, post) or re.match(r'[っゃゅょんー、。ずじ]|な[いくかけ]|いえ|ある|あり', post):
   continue
  if re.search(r'(?<![一-龥])[一-龥]を$', pre) and re.match(r'[ぁ-ん]', post):
   continue
  if re.match(r'[^、。]{0,6}って', post):
   continue
  out.append(m.end())
 return out
LN_KEY_N = 10
LN_HEAD_N = 4
LN_ITEM_TAIL = r'(?:とか|も|たり|だり|やら|だの)$'
LN_TSUZUKI = r'(?:て|で|ので|けど|けれど|し|たら|なら|って|[^こ]と|は|が|も|を|に)。$'
LN_AMB_FIX = {
 'つなぐ': '引用のあとの行が「と」で始まり、受けか新しい文かをコードで決められない。引用の行と次の行を、空行なしでつなぐ',
 '囲み': '引用のあとの行が「と」で始まり、受けか新しい文かをコードで決められない。引用を囲みに入れる（引用の各行の頭に「> 」。囲みの前後は空行。言葉は変えない）。'
   '28字以下の引用が2行に折れているときは、先に1行にする。この境に、囲みにしないまま空行を入れない',
 '話し直す': '行の終わりの引用のあとの行が「と」で始まり、受けか新しい文かをコードで決められない。引用の行と次の行がどちらも1行ならつなぐ。'
   'そうでなければ、fix_part の talk_pairs で下書きを話し直す（引用を囲みにしない）',
}
LN_AMB_KEEP = '。この引用と次の行のあいだには空行を入れない（入れると 引用のあとの空行 で止まる）'
LN_FIX = {
 '引用のあとの空行': LN_AMB_FIX['つなぐ'] + '。項目に「直し方」があれば、そちらを先にする（つなぐ・引用を囲みに入れる・話し直す）。join_blanks では外れない',
 '文の途中の空行': '文の途中に空行がある。空行を入れてよいのは、文の終わりと、つなぎの言葉だけの行（でも、／だから、）のあとだけ。join_blanks で外す（fix_part の置き換えを書かない）。'
     '読点を足して通さない・読点を句点に替えて通さない。文の途中でセリフを立てて見せたいときは、空行でなく囲みにする（囲みの前は読点で終わる行でよい。つなぎの言葉だけの行のあとには置かない。'
     '囲みのあとが受けの「と返す」「くらいの」で続くなら、囲みにせず、空行を外してつなぐ）。つなげて5行以上になったら長すぎる塊の直し方で直す',
 '短い受けの前の空行': '空行を外し、受けを前の行に続ける。join_blanks で外す（fix_part の置き換えを書かない）',
 '複数行の文と別の文': '文の終わりに空行を入れて、文ごとのまとまりにする（1行で終わる文どうしだけ、同じまとまりにしてよい）',
 '「」の途中の改行': 'セリフを1行に置く。受けの「と〜」は次の行の頭へ（囲みの中では、受けを次の行の頭に置かない。セリフと同じ行に続け、28字を超えるなら囲みの印を外す）',
 '囲みの頭の接続詞': 'つなぎの言葉で始まる文は、そのままでは囲みにしない。囲みの印を外して地の文に戻す（言葉はそのまま。つなぎの言葉だけを囲みの前の行に出すと 囲みをまたぐ文 で止まる）。'
     '囲みのまま見せたい文なら、fix_part の talk_pairs で下書きを話し直し、つなぎの言葉のあとを言い切る文にしてから囲みを置く。つなぎの言葉を消すだけで通さない',
 '囲みの中の前置き': '前置きの文を、言葉を変えずに囲みの前の地の文へ移す',
 '文の続きの箇条': '囲みの印と「・」を外し、地の文の2行に戻す（言葉はそのまま）',
 '文の続きの箇条（話し直す）': '項目を名詞にそろえるには言葉が変わる。fix_part の talk_pairs で、先に下書きの文を話し直し（並べる物を言い切ってから、どれでもよい、と言う形）、そのあと本文を箇条にする',
 '囲みをまたぐ文': '1つの文が、囲みの外と中にまたがっている。項目ごとの直し方のとおりに、囲みの印を外す・囲みの前の文を言い切る・囲みのあとを新しい文で始める（言葉はそのまま）。'
    'つなぎの言葉だけの行のあとに囲みを置かない。セリフの囲みのあとも受けで続けない。囲みの中の行を受け（と・という・って・くらい）で始めない。箇条・流れの3項目以上と、40字以上のセリフは話し直す',
 '囲みをまたぐ文（話し直す）': '1つの文が囲みにまたがっていて、言葉を変えないと直らない。fix_part の talk_pairs で下書きを話し直してから本文を直す。'
      '箇条・流れは「何を並べるかを言い切る\u2192並べる\u2192新しい文で続ける」、40字以上のセリフ・文面は、項目ごとの直し方のとおり（囲みのあとを新しい文で始める）',
 '囲みをまたぐ文（囲みの中の受け）': '囲みの中で、セリフ・文面や人の言葉のあとの受け（と聞き返します・という・って・くらいで・のように・で止めます）が、行の頭に来ている（受けの「と」「って」だけが前の行の終わりに残る折り方も同じ）。'
       '見せる言葉と地の文の受けが、1つの囲みの中で2行に分かれている。どれで直すかは、囲みの中身で決める。'
       '人の声・強調の一文（読者がそのまま使う見本ではない文）は\u2460から。\u2460受けの行を前の行につなぎ、受けを行の頭に置かない（言葉はそのまま。つないだ行は28字まで。行末の読点は数えない。超えるなら、同じ文のほかの読点の所で折り直す。'
       'セリフ・文面の途中、受けのすぐ前の読点、受けの「と」のすぐあとでは折らない）。\u2461\u2460で収まらなければ、囲みの印を外して地の文に戻す（言葉も行の折り方もそのまま。地の文なら、読点のあとの行が受けで始まってよい。並べる「とか、」で始まる行だけは、「とか」を前の行の終わりへ送る。'
       '囲みの前の行が読点で終わるなら、そのあいだの空行も外す。印を外した行が人の主語だけの行（「彼は、」）になるなら、主語と次の行を同じ行に置く）。'
       '読者がそのまま使うセリフ・文面の見本は、\u2460で1行に詰めず、\u2462fix_part の talk_pairs で下書きを話し直す（囲みの前を言い切った文か読点で終わる行にし、囲みには「」を付けた見本だけを入れ、囲みのあとは新しい文で始める。'
       '「間に一つ、こう聞き返します。」\u2192囲み\u2192「これで、確かめる時間をもらえます。」。言い方は所ごとに変える）。話し直さないなら\u2461。\u2461にすると章の結論の囲みが無くなる所も\u2462（結論の一文を、受けで終わらない言い切りにする）。'
       '行末の読点を取る・読点を「？」「！」に替える・「」を足すだけ・受けの行だけを囲みの外へ出す、では通さない（どれも 囲みをまたぐ文 か 行末の読点を外した で止まる）',
 '囲みをまたぐ文（囲みの中の受け・話し直す）': '囲みの中で、40字以上のセリフ・文面のあとの受け（と返す・くらいの）が、次の行の頭に来ている。言葉を変えないと直らない（囲みの印を外すと 長い「」 で止まる）。'
        'fix_part の talk_pairs で、下書きを話し直してから本文を直す（囲みの前は、言い切った文か読点で終わる行にし、囲みには「」の見本だけを入れ、囲みのあとは新しい文で始める。「」の中の見本の言葉は変えない）',
 '囲みをまたぐ文（箇条）': '囲みの印と「・」を外し、地の文の行に戻す（言葉はそのまま）',
 '囲みをまたぐ文（後ろ）': '囲みの中身が文の途中になっている。囲みの印を外して地の文に戻す（言葉はそのまま）',
 '囲みをまたぐ文（前）': '囲みの前の行が文の途中で切れている。強調の一文かセリフの囲みなら、前の行を読点で終える。そうでなければ囲みの印を外す',
 '囲みをまたぐ文（つなぎの言葉）': 'つなぎの言葉だけの行のすぐあとに囲みがあり、文が囲みの外から中へ続いている。囲みの印を外して地の文に戻す（言葉はそのまま。太字は残してよい）。'
       '章の結論の囲みなど、囲みのまま見せたい文なら、fix_part の talk_pairs で下書きを話し直し、つなぎの言葉のあとを言い切る文にしてから囲みを置く（「だから、見る所を変えます。」\u2192囲み）。'
       'つなぎの言葉を囲みの中の頭へ移さない・消すだけで通さない',
 '囲みをまたぐ文（セリフの前）': 'つなぎの言葉だけの行のすぐあとにセリフ・文面の囲みがあり、文が囲みの外から中へ続いている。囲みの印を外し、つなぎの言葉の行とセリフを空行なしでつなぐ（言葉はそのまま）。'
      'セリフのあとの行が新しい文なら、そのあいだの空行は残す（あとの行まではつながない）。読者がそのまま使う文面の見本で、囲みのまま見せるなら、fix_part の talk_pairs で下書きを話し直す'
      '（囲みの前を、言い切った文か読点で終わる行にする。「たとえば、こんな一通です。」\u2192囲み。言い方は所ごとに変える）',
 '囲みをまたぐ文（セリフのあと）': 'セリフ・文面の囲みのあとが受け（と返す・くらいの・みたいな）で始まり、文が囲みの中から外へ続いている。囲みの印を外し、セリフとあとの行を空行なしでつなぐ（言葉はそのまま）。'
       '受けの行を囲みの中へ移して、行の頭に置かない（「」を外して移しても、囲みの中の行が受けで始まると止まる）。囲みの前の行は、読点で終わる行・つなぎの言葉だけの行のときだけ一緒につなぎ、言い切った文なら、そのあとの空行を残す。前の行が人の主語だけの行（「彼は、」）なら、主語とセリフを同じ行に置いて、「」の閉じのあとで折る。'
       '読者がそのまま使う文面の見本で、囲みのまま見せるなら、fix_part の talk_pairs で下書きを話し直す（囲みのあとを新しい文で始める。囲み\u2192「こう返す、と決めておきます。」。言い方は所ごとに変える）',
 '囲みをまたぐ文（セリフ・話し直す）': '40字以上のセリフ・文面の囲みに、1つの文がまたがっている。言葉を変えないと直らない（囲みの印を外すと 長い「」 で止まる）。'
       'fix_part の talk_pairs で、下書きを話し直してから本文を直す（囲みの前は、言い切った文か読点で終わる行にし、囲みのあとは新しい文で始める。「」の中の見本の言葉は変えない）',
 '囲みをまたぐ文（囲みの終わり）': '囲みの最後の行が読点で終わり、文が囲みの外へ続いている。囲みの印を外して地の文に戻し、あとの行と空行なしでつなぐ（言葉はそのまま。太字は残してよい）。'
       '囲みのまま見せるなら、文の終わりまでを囲みに入れる（3行まで。受けの「と〜」「という〜」が行の頭に来るなら、囲みに入れず、印を外す）',
 '長い「」': '独立して見せる40字以上のセリフ・文面は、囲みに入れる（各行の頭に「> 」を付けるだけ。「」は付けたまま、言葉は変えない）。'
    '前の行がつなぎの言葉だけの行か、あとの行が受け（と返す・くらいの）なら、囲みにするだけでは 囲みをまたぐ文 で止まる（受けの行を一緒に囲みへ入れても止まる）。fix_part の talk_pairs で、囲みのあとが新しい文で始まるように下書きを話し直してから囲みに入れる',
 '下書きに無い句点': '下書きでは続いている文を、本文で句点で切っている。句点を読点に戻し、文の途中の空行は join_blanks で外す。文を分けたいなら、fix_part の talk_pairs で下書きを話し直す',
 '閉じていない「」': '閉じのかっこを足す。セリフの途中に空行があるなら外す',
 '長すぎる塊': '\u2460まとまりに文が2つ以上あれば、文の終わりに空行を入れる \u24611文なら、読点の所か主語・目的語のあとで折り直して4行以内にする（1行30字まで。節の途中で折らない。人の主語だけの行は作らない）'
    '\u2462それで収まらなければ、fix_part の talk_pairs で下書きの文を2つの文に話し直してから本文を直す',
 '長すぎる一文（話し直す）': '30字\u00d74行に収まらない長さの1文。整える工程で勝手に短くしない。fix_part の talk_pairs で、下書きの文を2つの文に話し直してから本文を直す（「」の中の見本の言葉は変えない。かっこの外の話を2つの文に分ける）',
 '長すぎる一文（下書き）': 'この文を、下書きのファイルで2つの文に話し直す（「」の中の見本の言葉は変えない。かっこの外の話を2つの文に分ける）',
 '長い行': '読点の所で折る。読点が無ければ、主語・主題・目的語のあと（〜は・〜が・〜を・〜に）で折る（地の文30字・囲みの文28字まで。人の主語だけの行は作らない）。5字以下の述語だけを次の行に落とす折り方はしない（もっと前の、読点の所か主語・目的語のあとで折り、述語は前の語と同じ行に置く）。並べた語のあいだの読点（〜、とか、〜　〜、や、〜）では折らず、並びの前か後ろで折る。囲みの中にセリフ・文面や人の言葉と、その受け（と聞き返します・という・くらいで）がある行は、受けのすぐ前の読点・セリフや文面の途中・受けの「と」のすぐあとでは折らない（同じ文のほかの読点の所か、セリフ・文面より前にある主語・目的語のあとで折る。そういう所が無ければ、折らずに囲みの印を外して地の文に戻す）',
 '行末の読点を外した': '下書きでは読点のある所で行を折っているのに、行末の読点が無い。行末に読点を戻す（言葉は変えない。太字の行は、読点を印の外に付ける）。読点を取りたいときは、行の途中の読点（主語・目的語のあと、1行で終わる短い文の中）を取る',
 '人の主語だけの行': '人の主語だけで行が終わっている。次の行の頭とつなぐ（言葉は変えない）。つないで30字を超えるときは、主語のあとではなく、読点の所か、目的語のあと（〜を・〜に）、「」の閉じのあとで折り直す。'
     '次の行が独立したセリフのとき：セリフのあとが受け（と笑いました・と言いました）で続くなら、囲みにせず、主語とセリフを同じ行に置いて、「」の閉じのあとで折る'
     '（30字に収まらなければ、fix_part の talk_pairs で下書きを話し直す）。セリフのあとが新しい文で、つなぐと30字を超えるときは、セリフを囲みに入れる（囲みの前後は空行）',
 '述語だけの行': '文の最後の行が、5字以下の述語だけになっている（〜時間で／いいです。　〜セリフは／変わります。）。前の行につなげて1行にする（言葉は変えない）。'
    'つなぐと30字（囲みの文は28字）を超えるときは、前の行を、もっと前の読点の所か主語・目的語のあと（〜は・〜が・〜を・〜に）で折り直し、そこから後ろを述語と同じ行に置く（行の数は増えない。人の主語だけの行は作らない）。'
    'つないだ所に下書きに無い読点があれば取る。'
    '述語の前に読点を足す・述語に語を足して伸ばす・述語の行の前に空行を入れる・句点で文を切る、では通さない',
 '行の頭の「とか」': '文の途中の行が、並べる「とか」で始まっている。「とか」は前の語に付く言葉なので、付いている語と同じ行に置く（〜まで、／とか、〜　\u2192　〜まで、とか、／〜）。言葉は変えない。行末の読点は付けたままにする。'
     '「とか言われて」「とか思って」のように受けの動詞が続く「とか」は、行の頭でよい',
 '長い行が多い': '地の文の26字以上の行が、10行に1行より多い（見本は1割弱）。形が「折る」の行のうち「あと」の数だけ、折って自然な行から、示した「折れる所」で2行に折る（言葉も読点も変えない。全部折ってもよい）。'
    '示した所が言葉のまとまりを割るときは、同じ行のほかの文節の切れ目で折る（前も後ろも8字以上）。同じまとまりに別の文があるときは、先に文の境に空行を入れる。太字の行は、読点を印の外に出して折る。'
    '形が「話し直す」の行は、その行に付いた直し方で直す。読点を取る・足す、別の行を詰め直す、空行を外して別の文と同じまとまりにする、言葉を削る、では通さない',
 '囲みのない地の文が続く': 'それまでの地の文に、小見出し（### ）を立てるか、並べている物を囲みの「・」か\u2193に出す。'
       'どちらも無いときだけ、定義や式・その節で覚えて帰ってほしい言い切り・人の声・読者にしてほしい行動の一文を、太字なしの囲みにする（体験談の途中の文や前の文の言い直し、つなぎの言葉で始まる文は囲みにしない）',
 '「」の行の並び': '見本・心の声・言われた言葉の並びなら、囲みに入れる（「」は付けたまま）。やりとりの描写（誰が言って、どう返したか）なら、囲みにせず、セリフごとに空行で分ける',
}
# ---- 部品 4/13 ----
LN_READ = {
 '読点のあとの切れ端': 'true：読点のあとが次の節の頭（主語・副詞・接続の語）。読点の所で折る。false：引用の受け（「、と決めて」）や、並べた語の最後',
 '囲みの中の前置き': 'true：項目を並べる前置き。言葉を変えずに囲みの前の地の文へ移す。false：項目の見出し',
 '長い「」': '文の途中の長い引用（行の途中で開く「」）。true：読者がそのまま使う見本・文面。「」のまま囲みに移す（言葉は変えない）。false：人が言った長いセリフ',
}
LN_CANDS = tuple(LN_READ)
LN_AMB_HEAD = '項目に「直し方」がある所は、そちらを先にする（引用のあとの行が決められない所）。ほかの所は：'
def _amb_how(key, items):
 how = fix_how(key)
 return LN_AMB_HEAD + how if how and any(isinstance(x, dict) and x.get('決められない境') for x in (items or [])) else how
def _ln_plain(s):
 return re.sub(r'^>\s?', '', s).replace('**', '').strip()
def _ln_len(s):
 return len(re.sub(r'、$', '', _ln_plain(s)))
def _ln_recv(row):
 row = _ln_plain(row)
 if row.startswith('とのこと'):
  return True
 if re.match(LN_NOT_RECV, row):
  return False
 return bool(re.match(LN_RECV, row)) or (row.startswith('と') and len(row.rstrip('。！？!?')) <= 9 and bool(re.search(LN_END, row)))
def _ln_recv_class(row):
 row = _ln_plain(row)
 if re.match(LN_INDEP, row):
  return '新しい文'
 if re.match(LN_RECV_AMB, row):
  return 'あいまい'
 if re.match(LN_RECV_DEF, row):
  return '受け'
 return 'あいまい' if row.startswith('と') else None
def _ln_recv_q(row):
 return _ln_recv_class(row) == '受け'
def _ln_shugo(row):
 t = _ln_mask(row)
 head = LN_CONJ.replace('、?', '')
 t = re.sub(r'^' + head + r'、?', '', t) if re.match(head, t) else t
 body = t[:-1] if t.endswith('、') else t
 return '、' not in body and '「' not in body and 0 < len(body) <= LN_SHUGO_MAX and bool(re.search(LN_SHUGO, t))
def _ln_lost_commas(bl, talk):
 if not talk:
  return []
 kflat = lambda t: re.sub(r'[\s「」『』（）()*>・#]', '', t)
 T = kflat(talk)
 plain_t = T.replace('、', '')
 pos = [T[n + 1:n + 2] == '、' for n, ch in enumerate(T) if ch != '、']
 out = []
 for b in bl:
  if b['kind'] == 'p':
   ends = [x['end'] for x in b['info']]
  elif b['kind'] == 'box' and not any(re.match(r'[・\u2460-\u2473\u2705]', _ln_plain(r)) or _ln_plain(r) in ('\u2193', '\u2192') for r in b['rows']):
   ends = [bool(re.search(LN_END, _ln_plain(r))) for r in b['rows']]
  else:
   continue
  rows = b['rows']
  for k in range(len(rows) - 1):
   a, nx = _ln_plain(rows[k]), _ln_plain(rows[k + 1])
   if ends[k] or re.search(r'[、。！？!?\u2026」』：:]$', a):
    continue
   ka, kn = kflat(a).replace('、', '')[-LN_KEY_N:], kflat(nx).replace('、', '')[:LN_HEAD_N]
   if len(ka) < 4 or len(kn) < 2:
    continue
   hits = [m.end() for m in re.finditer(re.escape(ka + kn), plain_t)]
   if hits and all(pos[e - len(kn) - 1] for e in hits):
    out.append((b['at'][k], a, nx))
 return out
def _ln_added_comma(pv, last, talk):
 if not talk:
  return False
 kflat = lambda t: re.sub(r'[\s「」『』（）()*>・#]', '', t)
 T = kflat(talk)
 plain_t = T.replace('、', '')
 pos = [T[n + 1:n + 2] == '、' for n, ch in enumerate(T) if ch != '、']
 ka, kn = kflat(pv).replace('、', '')[-LN_KEY_N:], kflat(last).replace('、', '')[:LN_HEAD_N]
 if len(ka) < 4 or len(kn) < 2:
  return False
 hits = [m.end() for m in re.finditer(re.escape(ka + kn), plain_t)]
 return bool(hits) and not any(pos[e - len(kn) - 1] for e in hits)
def _ln_particle(row):
 row = _ln_plain(row)
 return bool(re.match(LN_PART, row)) and not re.fullmatch(LN_CONJ, row)
def _ln_one_quote(t):
 t = re.sub(r'(?:（笑）|\(笑\))?[。！？!?]?$', '', t)
 if t[:1] not in '「『' or t[-1:] not in '」』':
  return False
 d = 0
 for n, ch in enumerate(t):
  if ch in '「『':
   d += 1
  elif ch in '」』':
   d -= 1
   if d <= 0 and n < len(t) - 1:
    return False
 return d == 0
def _ln_quote_only(row):
 return _ln_one_quote(_ln_plain(row))
def _ln_mask(row):
 return re.sub(r'「[^「」]*」|『[^『』]*』', lambda m: '「' + '〇' * (len(m.group(0)) - 2) + '」', _ln_plain(row))
def _ln_blocks(body, skip=()):
 out, cur, fence = [], [], False
 for i, line in enumerate(body.split('\n') + ['']):
  if line.strip().startswith(LN_FENCE):
   fence = not fence
   if cur:
    out.append(cur)
   cur = []
   out.append([(i, LN_FENCE)])
   continue
  if fence:
   out.append([(i, LN_FENCE)])
   continue
  head = bool(re.match(LN_HEAD, line.strip()))
  if i in skip or head or re.fullmatch(r'[ \t]*', line):
   if cur:
    out.append(cur)
   cur = []
   if i in skip or head:
    out.append([(i, '#' if i in skip else line.strip())])
   continue
  if line.strip():
   cur.append((i, line.strip()))
 blocks = []
 for cur in out:
  r = cur[0][1]
  kind = 'h' if re.match(LN_HEAD, r) or r == '#' else 'fence' if r == LN_FENCE and len(cur) == 1 else 'box' if r.startswith('>') else 'other' if re.match(LN_SKIP, r) else 'p'
  blocks.append({'kind': kind, 'rows': [x for _, x in cur], 'at': [i for i, _ in cur]})
 return blocks
def _ln_annotate(bl):
 def close(seg):
  rows = [x for b in seg for x in b['info']]
  for i, x in enumerate(rows):
   if not x['qclose']:
    continue
   j = i + 1
   while j < len(rows) and rows[j]['in_unit']:
    j += 1
   nxt = rows[j]['t'] if j < len(rows) else None
   c = _ln_recv_class(nxt) if nxt is not None else None
   if c == '受け' or (c is None and nxt is not None and _ln_particle(nxt)):
    x['end'] = False
   elif x['unit_end']:
    x['end'] = True
   if nxt is not None and j == i + 1 and x['end'] and c == 'あいまい':
    x['amb'] = True
 seg = []
 for b in bl:
  if b['kind'] != 'p':
   close(seg)
   seg = []
   continue
  depth, ustart, b['info'] = 0, None, []
  for k, r in enumerate(b['rows']):
   t = _ln_plain(r)
   if depth == 0 and t[:1] in '「『':
    ustart = k
   for ch in t:
    if ch in '「『':
     depth += 1
    elif ch in '」』':
     depth = max(0, depth - 1)
   unit = ''.join(_ln_plain(z) for z in b['rows'][ustart:k + 1]) if ustart is not None else ''
   unit_end = depth == 0 and ustart is not None and _ln_one_quote(unit)
   x = {'t': r, 'qstart': ustart == k, 'in_unit': ustart is not None and (depth > 0 or unit_end), 'unit_end': unit_end}
   x['inq'] = depth > 0
   x['qclose'] = depth == 0 and bool(re.search(r'[」』](?:（笑）|\(笑\))?$', t))
   x['amb'] = False
   x['end'] = depth == 0 and bool(re.search(LN_END, t)) and not (unit_end and not re.search(r'[。！？!?]$', t))
   if len(b['rows']) == 1 and re.fullmatch(r'\*\*[^*]+\*\*', r) and not re.search(r'[ぁ-ん、]$', t):
    x['end'] = True
   if depth == 0:
    ustart = None
   b['info'].append(x)
  b['unclosed'] = depth > 0
  if b['unclosed']:
   b['info'][-1]['end'] = True
  seg.append(b)
 close(seg)
 prev = None
 for b in bl:
  if b['kind'] != 'p':
   prev = None
   continue
  b['conj_only'] = len(b['rows']) == 1 and bool(re.fullmatch(LN_CONJ, _ln_plain(b['rows'][0])))
  b['cont'] = bool(prev and not prev['info'][-1]['end'] and not prev['conj_only'])
  prev = b
def _ln_sentences(b):
 out, cur = [], []
 for k, x in enumerate(b['info']):
  cur.append(k)
  if x['end']:
   out.append(cur)
   cur = []
 if cur:
  out.append(cur)
 return out
def _ln_long_one(text, talk=None):
 flat = re.sub(r'\s', '', talk) if talk is not None else None
 def size(s):
  n = len(s.strip())
  for m in re.finditer(r'「[^「」]*」|『[^『』]*』', s):
   q = m.group(0)
   if len(q) >= 40 and (flat is None or re.sub(r'\s', '', q) in flat):
    n -= len(q)
  return n
 out, cur, depth = [], '', 0
 for ch in text:
  cur += ch
  if ch in '「『':
   depth += 1
  elif ch in '」』':
   depth = max(0, depth - 1)
  elif ch in '。！？!?' and depth == 0:
   out.append(cur)
   cur = ''
 out.append(cur)
 return [s for s in out if size(s) > 120]
def _ln_checks(body, skip=(), letter=False, talk=None):
 lines = body.split('\n')
 starts, pos = [], 0
 for line in lines:
  starts.append(pos)
  pos += len(line) + 1
 bl = _ln_blocks(body, skip)
 _ln_annotate(bl)
 S = {k: [] for k in ('句点後の未改行', '閉じていない「」', '長い行', '長すぎる塊', '長すぎる一文（話し直す）', '複数行の文と別の文', '囲みにしていない並び',
       '「」の途中の改行', '文の途中の空行', '短い受けの前の空行', '囲みのない地の文が続く', '囲みの頭の接続詞', '囲みの中の前置き', '文の続きの箇条',
       '囲みをまたぐ文', '長い「」', '下書きに無い句点', '引用のあとの空行', '人の主語だけの行', '行末の読点を外した', '述語だけの行', '行の頭の「とか」', '長い行が多い')}
 acc = []
 def flush():
  if acc:
   for one in _ln_long_one(''.join(_ln_plain(x) for _, x in acc), talk):
    S['長すぎる一文（話し直す）'].append({'行': acc[0][0] + 1, '文': ' / '.join(_ln_plain(x) for _, x in acc), '理由': '30字\u00d74行に収まらない', '直し方': LN_FIX['長すぎる一文（話し直す）']})
  acc.clear()
 C = []
 near = lambda i: '\n'.join(lines[max(0, i - 2):i + 3])
 def cand(kind, at, text):
  C.append({'ID': f'{kind}:{starts[at]}', '種類': kind, '行': at + 1, '本文': text, '前後': near(at), '読み方': LN_READ[kind]})
 def quote_split(rows, at):
  cur = None
  for r, a in zip(rows, at):
   for ch in _ln_plain(r):
    if cur is None and ch in '「『':
     cur = [ch, False, a]
    elif cur is not None:
     cur[0] += ch
     if ch in '」』':
      if cur[1] and len(cur[0]) <= 28:
       S['「」の途中の改行'].append({'行': cur[2] + 1, '本文': cur[0], '直し方': LN_FIX['「」の途中の改行']})
      cur = None
   if cur is not None:
    cur[1] = True
 def tail_only(rows, ends, inq, at, box):
  start = 0
  for k in range(len(rows)):
   if not ends[k]:
    continue
   if k - start >= 1 and not inq[k - 1]:
    last, pv = rows[k], rows[k - 1]
    t = re.sub(r'(?:（笑）|\(笑\)|笑)?[。！？!?\u2026]*$', '', last)
    bare = bool(re.fullmatch(LN_JUTSU_BARE, t))
    if not t or '「' in last or '『' in last or re.search(r'[」』]$', pv) or _ln_recv(last):
     hit = False
    elif pv.endswith('、'):
     hit = bare or (len(t) <= LN_JUTSU_N and _ln_added_comma(pv, last, None if letter else talk))
    else:
     hit = bare or len(t) <= LN_JUTSU_N
    if hit:
     S['述語だけの行'].append({'行': at[k] + 1, '本文': ('> ' if box else '') + pv + (' ／ > ' if box else ' ／ ') + last, '直し方': LN_FIX['述語だけの行']})
   start = k + 1
 def frag(rows, info, at):
  for k in range(len(rows) - 1):
   m = _ln_mask(rows[k])
   if '、' in m and not m.endswith('、') and not info[k]['end']:
    tail = m.rsplit('、', 1)[1]
    if len(tail) <= 4 and not re.match(r'と|って|という', tail):
     cand('読点のあとの切れ端', at[k], _ln_plain(rows[k]) + ' ／ ' + _ln_plain(rows[k + 1]))
   elif m.endswith('、') and m.count('、') >= 2 and not info[k]['end']:
    tail = m[:-1].rsplit('、', 1)[1]
    if len(tail) <= 4 and not re.match(r'と|って|という', tail) and len(m) - len(tail) - 2 >= 10:
     cand('読点のあとの切れ端', at[k], _ln_plain(rows[k]) + ' ／ ' + _ln_plain(rows[k + 1]))
 if talk and not letter:
  key = lambda t: re.sub(r'[\s、「」『』（）()*>・]', '', t)
  flat = key(re.sub(r'(?:、{2,}|\u2026+|[！？!?])。?', '。', talk))
  for b in bl:
   if b['kind'] != 'p':
    continue
   for r, a in zip(b['rows'], b['at']):
    t = _ln_plain(r)
    if not re.search(LN_TSUZUKI, t):
     continue
    k = key(t)[:-1][-12:]
    hit = [m.end() for m in re.finditer(re.escape(k), flat)]
    if hit and not any(flat[e:e + 1] == '。' for e in hit):
     S['下書きに無い句点'].append({'行': a + 1, '本文': lines[a], '直し方': LN_FIX['下書きに無い句点']})
 if talk and not letter:
  for a, t, nx in _ln_lost_commas(bl, talk):
   S['行末の読点を外した'].append({'行': a + 1, '本文': t + ' ／ ' + nx, '直し方': LN_FIX['行末の読点を外した']})
 for b in bl:
  if b['kind'] in ('h', 'fence'):
   continue
  depth = 0
  for r, at in zip(b['rows'], b['at']):
   raw = lines[at]
   for n, ch in enumerate(raw):
    if ch in '「『':
     depth += 1
    elif ch in '」』':
     depth = max(0, depth - 1)
    elif ch == '。' and depth == 0 and re.sub(r'^(?:（笑）|\(笑\)|笑|[」』）)】\u201d\u2019"\']|\*\*)*', '', raw[n + 1:]).strip():
     S['句点後の未改行'].append({'行': at + 1, '位置': starts[at] + n, '本文': raw})
 run, boxes, bold_seen, letter_ref = 0, 0, False, 0
 for i, b in enumerate(bl):
  rows, at = b['rows'], b['at']
  nxt = bl[i + 1] if i + 1 < len(bl) else None
  if b['kind'] != 'p':
   flush()
  if b['kind'] == 'fence':
   run = 0
   continue
  if b['kind'] == 'h':
   run = 0
   if re.match(r'^## ', rows[0]):
    bold_seen = False
   continue
  if b['kind'] == 'p':
   info = b['info']
   sents = _ln_sentences(b)
   if b['unclosed']:
    S['閉じていない「」'].append({'行': at[0] + 1, 'まとまり': rows, '直し方': LN_FIX['閉じていない「」']})
   ends = [x['end'] for x in info]
   if not ends[-1] and not b['unclosed'] and (nxt is None or nxt['kind'] in ('h', 'fence')):
    ends[-1] = True
   for r, a in zip(rows, at):
    if _ln_len(r) > 30 and not _ln_quote_only(r):
     S['長い行'].append({'行': a + 1, '本文': lines[a], '直し方': LN_FIX['長い行']})
   nq = [r for r in re.sub(r'「[^「」]*」|『[^『』]*』', '', '\n'.join(_ln_plain(r) for r in rows)).split('\n')
     if r.strip() and not re.fullmatch(r'(?:彼|彼女|私|あなた|うち)[：:]?', r.strip())]
   amb = None
   for si, srows in enumerate(sents):
    last = info[srows[-1]]
    if not last.get('amb') or si + 1 >= len(sents):
     continue
    first_row = si == 0 and all(x['in_unit'] for x in info[:len(srows)]) and not b['cont']
    bad = len(srows) >= 2 or len(sents[si + 1]) >= 2 or not first_row
    k_ = ('囲み' if last['unit_end'] else '話し直す') if bad else '空行を入れない'
    amb = k_ if amb is None or k_ != '空行を入れない' else amb
   def amb_how(key):
    if letter or amb is None:
     return LN_FIX[key]
    return LN_FIX[key] + LN_AMB_KEEP if amb == '空行を入れない' else LN_AMB_FIX[amb]
   if len(nq) >= 5 or (len(nq) == 4 and len(sents) >= 2):
    S['長すぎる塊'].append({'行': at[0] + 1, 'まとまり': rows, '直し方': amb_how('長すぎる塊'), **({'決められない境': amb} if amb else {})})
   for x, a_ in zip(info, at):
    if re.match(r'(?:[-*\u2705] |・|[0-9０-９]+[.．、）]|[\u2460-\u2473])', _ln_plain(x['t'])):
     flush()
     acc.append((a_, x['t']))
     flush()
     continue
    acc.append((a_, x['t']))
    if x['end']:
     flush()
   units, u = set(), ''
   for x in info:
    u = u + _ln_plain(x['t']) if x['in_unit'] else ''
    if x['unit_end']:
     units.add(re.sub(r'[。！？!?]$', '', u))
     u = ''
   for j, q in enumerate(re.findall(r'「[^「」]*」|『[^『』]*』', ''.join(_ln_plain(r) for r in rows))):
    if len(q) >= 40 and not letter:
     if q in units:
      S['長い「」'].append({'行': at[0] + 1, '本文': q, '直し方': LN_FIX['長い「」']})
     else:
      C.append({'ID': f'長い「」:{starts[at[0]]}:{j}', '種類': '長い「」', '行': at[0] + 1, '本文': q, '前後': near(at[0]), '読み方': LN_READ['長い「」']})
   allq = all(x['in_unit'] for x in info)
   if len(sents) >= 2 and not allq and (any(len(s) >= 2 for s in sents) or b['cont']):
    S['複数行の文と別の文'].append({'行': at[0] + 1, 'まとまり': rows, '直し方': amb_how('複数行の文と別の文'), **({'決められない境': amb} if amb else {})})
   if sum(1 for x in info if x['unit_end']) >= 3:
    S['囲みにしていない並び'].append({'行': at[0] + 1, '段落': rows, '直し方': LN_FIX['「」の行の並び'], '形': '「」の行の並び'})
   quote_split(rows, at)
   for k in range(len(rows) - 1):
    if not info[k]['end'] and not info[k]['inq'] and _ln_shugo(rows[k]):
     S['人の主語だけの行'].append({'行': at[k] + 1, '本文': _ln_plain(rows[k]) + ' ／ ' + _ln_plain(rows[k + 1]), '直し方': LN_FIX['人の主語だけの行']})
   tail_only([_ln_plain(r) for r in rows], ends, [x['inq'] for x in info], at, False)
   for k in range(1, len(rows)):
    if (re.match(LN_TOKA, _ln_plain(rows[k])) and not info[k - 1]['end'] and not info[k - 1]['inq']
      and not re.search(r'[」』]$', _ln_plain(rows[k - 1]))):
     S['行の頭の「とか」'].append({'行': at[k] + 1, '本文': _ln_plain(rows[k - 1]) + ' ／ ' + _ln_plain(rows[k]), '直し方': LN_FIX['行の頭の「とか」']})
   if nxt and nxt['kind'] == 'p' and not nxt['cont'] and info[-1].get('amb'):
    one = len(rows) == 1 and not b['cont'] and len(_ln_sentences(nxt)[0]) == 1 and nxt['info'][0]['end']
    k_ = 'つなぐ' if one else '囲み' if info[-1]['unit_end'] else '話し直す'
    S['引用のあとの空行'].append({'行': at[-1] + 1, '本文': _ln_plain(rows[-1]) + ' ／／ ' + _ln_plain(nxt['rows'][0]), '決められない境': k_, '直し方': LN_AMB_FIX[k_]})
   if nxt and nxt['kind'] == 'p' and nxt['cont'] and not b['unclosed']:
    a, f = _ln_plain(rows[-1]), _ln_plain(nxt['rows'][0])
    fi = nxt['info'][0]
    qlead = fi['qstart'] and fi['in_unit']
    after_q = bool(re.search(r'[」』]$', a))
    recv = _ln_recv(f) or (after_q and _ln_recv_q(f))
    text = a + ' ／／ ' + f
    if len(nxt['rows']) == 1 and fi['end'] and len(f.rstrip('。！？!?')) <= 9 and (recv or after_q):
     S['短い受けの前の空行'].append({'行': nxt['at'][0] + 1, '本文': text, '直し方': LN_FIX['短い受けの前の空行']})
    else:
     S['文の途中の空行'].append({'行': at[-1] + 1, '本文': text + ('（セリフの前）' if qlead else '（読点のあと）' if a.endswith('、') else ''),
           '直し方': LN_FIX['文の途中の空行']})
   frag(rows, info, at)
   ends = sum(1 for x in info if x['end'])
   run += ends
   if run >= 12 and run - ends < 12:
    S['囲みのない地の文が続く'].append({'まとまり': rows, '直し方': LN_FIX['囲みのない地の文が続く']})
  elif b['kind'] == 'other':
   if re.match(r'^(?:[0-9０-９]+[.．] |\u25bc|\u25b2|`{3})', rows[0]):
    run = 0
  else:
   run = 0
   inner = [_ln_plain(r) for r in rows]
   raw = [re.sub(r'^>\s?', '', r).strip() for r in rows]
   item = lambda x: bool(re.match(r'[・\u2460-\u2473\u2705]', x))
   islist = any(item(x) or x in ('\u2193', '\u2192') for x in inner)
   if re.match(LN_BOX_CONJ, inner[0]):
    S['囲みの頭の接続詞'].append({'行': at[0] + 1, '本文': inner[0], '直し方': LN_FIX['囲みの頭の接続詞']})
   j = ''.join(inner)
   kind = 'list' if islist else 'serif' if _ln_one_quote(j) or all(_ln_quote_only(x) for x in inner) else 'plain'
   n_items = sum(1 for x in inner if item(x)) or sum(1 for x in inner if x not in ('\u2193', '\u2192'))
   redo = kind == 'list' and n_items >= 3
   how = LN_FIX['囲みをまたぐ文（話し直す）'] if redo else LN_FIX['囲みをまたぐ文（箇条）'] if kind == 'list' else None
   long_q = kind == 'serif' and max(len(x) for x in ([j] if _ln_one_quote(j) else inner)) >= 40
   fix_qa = LN_FIX['囲みをまたぐ文（セリフ・話し直す）'] if long_q else LN_FIX['囲みをまたぐ文（セリフの前）']
   fix_qb = LN_FIX['囲みをまたぐ文（セリフ・話し直す）'] if long_q else LN_FIX['囲みをまたぐ文（セリフのあと）']
   def cross(row, text, shape, redo_, fix):
    S['囲みをまたぐ文'].append({'行': row + 1, '本文': text, '形': shape, '項目数': n_items, '話し直す': redo_, '直し方': fix})
   pb = bl[i - 1] if i > 0 and bl[i - 1]['kind'] == 'p' else None
   if pb and not pb['info'][-1]['end']:
    a = _ln_plain(pb['rows'][-1])
    text = a + ' ／／ > ' + inner[0]
    if pb.get('conj_only'):
     cross(pb['at'][-1], text, 'つなぎの言葉だけの行のあとの囲み', redo or long_q,
       how if kind == 'list' else fix_qa if kind == 'serif' else LN_FIX['囲みをまたぐ文（つなぎの言葉）'])
    elif kind == 'list':
     cross(pb['at'][-1], text, '箇条・流れの前で文が終わっていない', redo, how)
    elif not a.endswith('、'):
     cross(pb['at'][-1], text, '囲みの前の行が読点でも文の終わりでもない', False, LN_FIX['囲みをまたぐ文（前）'])
   f = _ln_plain(nxt['rows'][0]) if nxt and nxt['kind'] == 'p' else None
   if kind == 'plain' and re.search(r'(?<!、)、$', inner[-1]):
    cross(at[-1], '> ' + inner[-1] + (' ／／ ' + f if f is not None else ''), '囲みの最後の行が読点で終わる', False, LN_FIX['囲みをまたぐ文（囲みの終わり）'])
   elif f is not None and not re.match(LN_BOX_NEW, f) and not re.match(LN_BOX_NEW_NC, f):
    if kind == 'serif':
     if (_ln_recv_class(f) == '受け') if f.startswith('と') else bool(re.match(LN_BOX_AFTER, f)):
      cross(nxt['at'][0], '> ' + inner[-1] + ' ／／ ' + f, 'セリフの囲みのあとが受けで始まる', long_q, fix_qb)
    elif re.match(LN_BOX_AFTER, f) and not re.match(LN_NOT_RECV, f):
     cross(nxt['at'][0], '> ' + inner[-1] + ' ／／ ' + f, '囲みのあとが続きで始まる', redo, how or LN_FIX['囲みをまたぐ文（後ろ）'])
   if kind == 'plain':
    for k in range(len(inner) - 1):
     a_, g = inner[k], inner[k + 1]
     if not re.search(r'、(?:と|って)$', a_):
      if not re.search(r'(?<!、)、$|[」』？！?!\u2026]$', a_) or re.match(LN_BOX_NEW, g) or re.match(LN_BOX_NEW_NC, g):
       continue
      c = _ln_recv_class(g)
      wide = (c == 'あいまい' and not re.search(r'[」』]$', a_) and not re.match(LN_NOT_RECV, g)
        and bool(re.match(r'という|と[一-龥々ァ-ヶA-Za-zＡ-Ｚａ-ｚ]', g)))
      if not ((c == '受け' or wide) if g.startswith('と') else bool(re.match(LN_BOX_AFTER, g))):
       continue
     q = re.search(r'(?:「[^「」]*」|『[^『』]*』)$', ''.join(inner[:k + 1]))
     long_in = bool(q) and len(q.group(0)) >= 40
     cross(at[k + 1], '> ' + a_ + ' ／ > ' + g, '囲みの中の行が受けで始まる', long_in,
       LN_FIX['囲みをまたぐ文（囲みの中の受け・話し直す）' if long_in else '囲みをまたぐ文（囲みの中の受け）'])
   depth = 0
   for x in inner:
    depth = max(0, depth + sum(ch in '「『' for ch in x) - sum(ch in '」』' for ch in x))
   if depth > 0:
    S['閉じていない「」'].append({'行': at[0] + 1, 'まとまり': rows, '直し方': LN_FIX['閉じていない「」']})
   quote_split(inner, at)
   if islist:
    first = next((k for k, x in enumerate(inner) if item(x)), 0)
    for k, x in enumerate(inner[:first]):
     if x.startswith('【') and not re.search(LN_END, x):
      continue
     if re.search(LN_END, x):
      S['囲みの中の前置き'].append({'行': at[k] + 1, '本文': x, '直し方': LN_FIX['囲みの中の前置き']})
     else:
      cand('囲みの中の前置き', at[k], x)
    items = []
    for k, x in enumerate(inner[first:], first):
     if item(x):
      items.append([at[k], x])
     elif items:
      items[-1][1] += x
    norm = [re.sub(r'[。、！？!?\s*]+$', '', x) for _, x in items]
    if len(items) >= 2 and any(re.search(r'(?:いいし|よいし|ないし|ですし|ますし|でも[^・、。]{1,8}し|けど|けれど|ので)$', x) for x in norm[:-1]):
     key = '文の続きの箇条（話し直す）' if len(items) >= 3 else '文の続きの箇条'
     S['文の続きの箇条'].append({'行': items[0][0] + 1, '項目': [x for _, x in items], '項目数': len(items), '直し方': LN_FIX[key]})
    elif len(items) >= 2 and all(re.search(LN_ITEM_TAIL, x) for x in norm):
     key = '文の続きの箇条（話し直す）' if len(items) >= 3 else '文の続きの箇条'
     S['文の続きの箇条'].append({'行': items[0][0] + 1, '項目': [x for _, x in items], '項目数': len(items), '直し方': LN_FIX[key]})
    for k, x in enumerate(inner):
     if not item(x) and not x.startswith('【') and _ln_len(x) > 40:
      S['長い行'].append({'行': at[k] + 1, '本文': lines[at[k]], '直し方': LN_FIX['長い行']})
   else:
    j = ''.join(inner)
    serif = _ln_one_quote(j) or all(_ln_quote_only(x) for x in inner)
    if not serif:
     boxes += 1
    for x, a in zip(inner, at):
     if _ln_len(x) > 28 and not _ln_quote_only(x):
      S['長い行'].append({'行': a + 1, '本文': lines[a], '直し方': LN_FIX['長い行']})
    allbold = all(re.fullmatch(r'\*\*.+\*\*[。！？]?', x) for x in raw) and len(raw) <= 3
    info = [{'t': r} for r in inner]
    d = 0
    for x in info:
     for ch in x['t']:
      d += ch in '「『'
      d -= ch in '」』'
     x['end'] = d <= 0 and bool(re.search(LN_END, x['t']))
     d = max(d, 0)
    tail_only(inner, [x['end'] for x in info], [False] * len(inner), at, True)
    for k in range(1, len(inner)):
     if re.match(LN_TOKA, inner[k]) and not info[k - 1]['end'] and not re.search(r'[、」』？！?!\u2026]$', inner[k - 1]):
      S['行の頭の「とか」'].append({'行': at[k] + 1, '本文': '> ' + inner[k - 1] + ' ／ > ' + inner[k], '直し方': LN_FIX['行の頭の「とか」']})
    if allbold and not bold_seen:
     bold_seen = True
    else:
     frag(inner, info, at)
 flush()
 if not letter:
  total, cand, rest = 0, [], []
  for b in bl:
   if b['kind'] != 'p':
    continue
   ends, st = [x['end'] for x in b['info']], 0
   for k in range(len(ends)):
    if not (ends[k] or k == len(ends) - 1):
     continue
    rows_s = b['rows'][st:k + 1]
    used = sum(1 for r in rows_s if _ln_len(r) > 30)
    for r, a in zip(rows_s, b['at'][st:k + 1]):
     if _ln_quote_only(r):
      continue
     total += 1
     if _ln_len(r) < LN_MANY_LEN:
      continue
     cuts, over = _ln_cut_at(_ln_plain(r)), _ln_len(r) > 30
     if cuts and len(rows_s) + used < (5 if over else 4):
      used += 0 if over else 1
      cand.append((a, r, cuts))
     else:
      rest.append((a, r))
    st = k + 1
  n = len(cand) + len(rest)
  if total >= LN_MANY_MIN and n > total * LN_MANY_RATE:
   need = int(-(-(n * 10 - total) // 10))
   for a, r, cuts in cand:
    t = _ln_plain(r)
    S['長い行が多い'].append({'行': a + 1, '本文': lines[a], '形': '折る', '折れる所': [t[:i] + ' ／ ' + t[i:] for i in cuts], 'あと': need, '割合': f'{n}/{total}行', '直し方': LN_FIX['長い行が多い']})
   if not cand:
    for a, r in rest:
     S['長い行が多い'].append({'行': a + 1, '本文': lines[a], '形': '話し直す', 'あと': need, '割合': f'{n}/{total}行', '直し方': LN_MANY_REDO_FIX})
 return S, C, boxes
# ---- 部品 5/13 ----
def text_checks(body, target, review=None, expected_chapters=None, skip_lines=(), closer_limit=1.5, letter=False, talk=None):
 import re
 if isinstance(target, bool) or not isinstance(target, (int, float)) or target <= 0:
  raise ValueError('targetは採用済みの正の目標字数にする')
 text = re.sub(r'^ {0,3}#{1,6}(?:[ \t]+.*)?$', '', body, flags=re.M)
 chars = len(re.sub(r'[\s#>*\-|`]', '', text))
 own = lambda at, part, fill='': part if not skip_lines else '\n'.join(fill if body[:at].count('\n') + k in skip_lines else line for k, line in enumerate(part.split('\n')))
 result = {'文字数': chars, '字数が9割未満': chars * 10 < target * 9,
    '句点後の未改行': [], '仮定の前置き': [], '物が主語の言い回し': [], 'たとえの使い回し': [], '対比': [], '並び': [], 'くり返し語': [], '並べ直し': [], '囲みの言い直し': [],
    '囲みにしていない並び': [], '長すぎる塊': [], '長い行': [], '接続詞の置き方': [], '因果の行の分け方': [],
    '複数行の文と別の文': [], '囲みのない地の文が続く': [], '長すぎる一文（話し直す）': [],
    '文の途中の空行': [], '短い受けの前の空行': [], '「」の途中の改行': [], '閉じていない「」': [],
    '囲みの頭の接続詞': [], '囲みの中の前置き': [], '文の続きの箇条': [], '読点のあとの切れ端': [], '長い「」': [],
    '囲みをまたぐ文': [], '下書きに無い句点': [], '引用のあとの空行': [], '人の主語だけの行': [], '行末の読点を外した': [], '述語だけの行': [], '行の頭の「とか」': [], '長い行が多い': [],
    '4行以上の塊': [], '長い文に続く文': [], '前置きが独立していない文': [], '同じ行数の連続': [], '読点の混在': [],
    '要確認': [], '確認データのエラー': [],
    'イニシャルで呼ぶ人': [] if letter else [{'行': n, '本文': row.strip()[:80], '呼び方': m.group(0)} for n, row in enumerate(text.split('\n'), 1) for m in re.finditer(r'(?<![A-Za-zＡ-Ｚａ-ｚ0-9０-９ド])[A-ZＡ-Ｚ](?:子|男)?(?:さん|くん|君|ちゃん|氏|様)', row)],
    '絵文字': re.findall(r'(?![\u2705\u2713\u270b\U0001f64b\U0001f447\u2640\u2642])[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2B55]', text if not skip_lines else '\n'.join('' if i in skip_lines else line for i, line in enumerate(text.splitlines())))}
 result['囲みの中の印'] = box_marks(body)
 result['囲みの中の番号の書き方'] = box_numbers(body)
 candidates = []
 context_lines = body.splitlines()
 offset = 0
 for number, line in enumerate(body.splitlines(keepends=True), 1):
  visible = line.rstrip('\r\n')
  for kind, pattern in ([] if letter or number - 1 in skip_lines else [('物が主語の言い回し', r'(?<!フットワークの)(?:重さ|重たさ|軽さ)|(?:夜|朝|時間|元気|気力|余裕|一日|毎日)(?:が|は)[^。\n]{0,12}(?:戻|自分のものにな)')]) + [('仮定の前置き', r'と(?:仮定)?します'),
        ('対比', r'ではなく|じゃなく|よりも|より|ではありません|じゃありません|ではない|じゃない')]:
   for match in re.finditer(pattern, visible):
    candidates.append({'ID': f'{kind}:{offset + match.start()}',
         '種類': kind, '行': number, '本文': visible,
         '前後': '\n'.join(context_lines[max(0, number - 2):number + 3])})
  STOP = r'(?:て|で|し|ば|ら|り|が|は|を|に|と|も|ど|く|ず|ので|から|たら|なら|れ|い|う|た|だ|ん|ね|よ|そして|でも)$'
  if number - 1 not in skip_lines and not re.match(r'^\s*(?:#|>|[-*・\u2705] |[0-9０-９]+[.．、）])', visible):
   plain = re.sub(r'「[^「」]*」', '「」', visible).replace('**', '')
   if re.search(r'(?:「」(?:[、と]|や)?){3,}', plain):
    result['囲みにしていない並び'].append({'行': number, '本文': visible, '直し方': '並べた「」を囲みの「・」に1つずつ出す'})
   elif (re.fullmatch(r'\s*(?:[^、。！？\n]{1,20}、){2,}[^、。！？\n]{1,20}[。]?\s*', plain)
     and all(not re.search(STOP, x) for x in plain.strip().rstrip('。').split('、')[:-1])
     and not re.search(r'(?:ます|ました|ません|でした|ない|たい|る|た)。?\s*$', plain)):
    result['囲みにしていない並び'].append({'行': number, '本文': visible, '直し方': '並べた語を囲みの「・」に1つずつ出す'})
   else:
    for start in [0] + [m.end() for m in re.finditer('[、。]', plain)]:
     match = re.match(r'((?:[^、。！？\n]{2,14}、){2,}[^、。！？\n]{2,14}?)(?:など|の|を|が|は|も|と|や|まで|、この|です)', plain[start:])
     if match and all(not re.search(STOP, x) for x in match.group(1).split('、')[:-1]):
      candidates.append({'ID': f'並び:{offset + start}', '種類': '並び', '行': number, '本文': visible,
           '前後': '\n'.join(context_lines[max(0, number - 2):number + 3])})
      break
  offset += len(line)
 rows_all = body.splitlines()
 caps = set()
 for i in sorted(skip_lines):
  for step in (-1, 1):
   j = i + step
   while 0 <= j < len(rows_all) and j not in skip_lines and rows_all[j].startswith('>'):
    caps.add(j)
    j += step
 shape = body if not skip_lines else '\n'.join('\n# 商品内容の行\n' if i in skip_lines or i in caps else line for i, line in enumerate(rows_all))
 run = []
 for para in re.split(r'\n[ \t]*\n', shape) + ['']:
  rows = [s.strip() for s in para.splitlines() if s.strip()]
  if (len(rows) == 1 and len(rows[0]) <= 40 and not re.match(r'^(?:#|>|`{3}|\u25bc|\u25b2|[-*・\u2705] |[0-9０-９]+[.．、）])', rows[0])
    and not re.search(r'(?:[。！？!?」』）)、]|\*\*)$', rows[0])):
   run.append(rows[0])
   continue
  if len(run) >= 3:
   result['囲みにしていない並び'].append({'段落': run[:], '直し方': '1行ずつの段落を一つの囲みにまとめる（順番があれば\u2193でつなぐ）'})
  run = []
 STOP = r'(?:て|で|し|ば|ら|り|が|は|を|に|と|も|ど|く|ず|ので|から|たら|なら|れ|い|う|た|だ|ん|ね|よ|そして|でも)$'
 for para in re.split(r'\n[ \t]*\n', shape):
  rows = [s.strip() for s in para.splitlines() if s.strip()]
  streak = 0
  for row in rows:
   if re.match(r'^(?:#|>|[-*・\u2705] |[0-9０-９]+[.．、）])', row):
    streak = 0
    continue
   if streak >= 2:
    result['囲みにしていない並び'].append({'段落': rows, '直し方': '行をまたいで並べた語を囲みの「・」に1つずつ出す'})
    break
   item = re.sub(r'「[^「」]*」', '「」', row).replace('**', '')
   streak = streak + 1 if (item.endswith('、') and len(item) <= 15 and '、' not in item[:-1]
         and not re.search(STOP, item[:-1])) else 0
 CONJ = r'(?:でも|ただ|そして|だから|なので|それに|しかも|それでも|けれど|けど|つまり|すると|実は|反対に|逆に|ところが|さらに|では|じゃあ)、$'
 CONJ_LINE = CONJ.replace('、$', '、?$')
 paras = re.split(r'\n[ \t]*\n', shape)
 for i, para in enumerate(paras):
  rows = [s.strip() for s in para.splitlines() if s.strip()]
  if not rows or re.match(r'^(?:#|>|`{3}|\u25bc|\u25b2|[-*・\u2705] |[0-9０-９]+[.．、）])', rows[0]):
   continue
  if len(rows) == 1 and re.fullmatch(CONJ_LINE, rows[0]) and i + 1 < len(paras):
   after = [s.strip() for s in paras[i + 1].splitlines() if s.strip()]
   if (len(after) >= 3 and not re.match(r'^(?:#|>|`{3}|[-*・\u2705] |[0-9０-９]+[.．、）])', after[0])
     and '、' not in re.sub(r'「[^「」]*」', '', after[0])):
    result['接続詞の置き方'].append({'接続詞': rows[0], '続くまとまり': after, '直し方': '続くまとまりが3行なので、接続詞を最初の行の頭に付ける'})
  if not letter:
   continue
  sentence = []
  for row in rows:
   sentence.append(row)
   if re.search(r'[。！？!?]\**[」』）)]?$', row):
    if sentence and rows.index(row) + 1 < len(rows) and len(sentence) >= 2 and not re.match(r'^[「『]', rows[rows.index(row) + 1]):
     result['複数行の文と別の文'].append({'まとまり': rows, '直し方': '前の文のあとに空行を入れ、続く文を次のまとまりにする'})
    sentence = []
 for i in range(len(paras) - 1):
  rows = [s.strip() for s in paras[i].splitlines() if s.strip()]
  after = [s.strip() for s in paras[i + 1].splitlines() if s.strip()]
  if (len(rows) == 1 and re.search(r'(?:と|ば|たら|なら)、?$', rows[0]) and not re.match(CONJ[:-1], rows[0])
    and after and not re.match(r'^(?:>|[-*・\u2705] )', after[0]) and re.search(r'(?:ので|から)、?$', after[0])):
   result['因果の行の分け方'].append({'行': [rows[0], after[0]], '直し方': '条件と理由の行の間の空行を外してくっつける'})
 prose_run = 0
 for para in paras if letter else []:
  rows = [s.strip() for s in para.splitlines() if s.strip()]
  if not rows or re.match(r'^(?:#|\u25bc|\u25b2|`{3})', rows[0]):
   prose_run = 0
   continue
  if re.match(r'^>', rows[0]):
   prose_run = 0
  else:
   prose_run += 1
   if prose_run == 7:
    result['囲みのない地の文が続く'].append({'まとまり': rows, '直し方': 'それまでの地の文に、小見出し（### ）を立てるか、並べている物を囲みの「・」か\u2193に出す。'
              'どちらも無いときだけ、定義や式・その節で覚えて帰ってほしい言い切り・人の声・読者にしてほしい行動の一文を、太字なしの囲みにする（体験談の途中の文や前の文の言い直し、つなぎの言葉で始まる文は囲みにしない）'})
 ln, ln_cands, ln_boxes = _ln_checks(body, set(skip_lines) | caps, letter, talk)
 for key in ('句点後の未改行', '長い行', '長すぎる塊'):
  result[key] += ln[key]
 ln_new = ('長すぎる一文（話し直す）', '文の途中の空行', '短い受けの前の空行', '「」の途中の改行', '閉じていない「」', '囲みの頭の接続詞', '囲みの中の前置き', '文の続きの箇条',
    '囲みをまたぐ文', '長い「」', '下書きに無い句点', '引用のあとの空行', '人の主語だけの行', '行末の読点を外した', '述語だけの行', '行の頭の「とか」', '長い行が多い')
 if letter:
  result['改行の参考'] = {key: len(ln[key]) for key in ln_new + ('複数行の文と別の文',) if ln[key]}
 else:
  for key in ln_new + ('複数行の文と別の文', '囲みのない地の文が続く', '囲みにしていない並び'):
   result[key] += ln[key]
  candidates += ln_cands
 basic = set('言思見送書分読返来行入出決使考聞話待届打開知持作続合付変始終次一何今前後時日人私彼自気')
 starts = [m.start() for m in re.finditer(r'^## ', body, re.M)] or [0]
 for at, end in zip(starts, starts[1:] + [len(body)]):
  part = body[at:end]
  heads = ''.join(re.findall(r'^## .*$', part, re.M))
  plain = re.sub(r'「[^「」]*」|『[^『』]*』', '', re.sub(r'^#.*$', '', part, flags=re.M))
  found = {}
  for m in re.finditer(r'([一-龥々]{1,2})([ぁ-ん]{1,2})', plain):
   if m.group(2)[0] in 'のはがをにでともへやかなねよ':
    continue
   key = m.group(1)[-1]
   if key in basic or key in heads:
    continue
   found.setdefault(key, []).append(m.group(0))
  for key, forms in found.items():
   if len(forms) >= 5:
    candidates.append({'ID': f'くり返し語:{at}:{key}', '種類': 'くり返し語', '行': body[:at].count('\n') + 1,
         '本文': f'「{key}」で始まる語が章の中で{len(forms)}回：' + '、'.join(sorted(set(forms))),
         '前後': heads})
  mine = own(at, part)
  sizes = [len(re.findall(r'^>\s*・', b, re.M)) for b in re.findall(r'(?:^>.*\n?)+', mine, re.M)]
  sizes += [len(re.findall(r'^[0-9０-９]+[.．] ', b, re.M)) for b in re.findall(r'(?:^[0-9０-９]+[.．] .*\n?)+', mine, re.M)]
  sizes = [n for n in sizes if n]
  same = max(sizes.count(n) for n in sizes) if sizes else 0
  if same >= 3:
   candidates.append({'ID': f'並べ直し:{at}', '種類': '並べ直し', '行': body[:at].count('\n') + 1,
        '本文': f'項目数が同じ「・」の囲みが{same}つ', '前後': heads})
 if not letter:
  flat_body = re.sub(r'^#.*$', '', body, flags=re.M)
  heads_all = ''.join(re.findall(r'^#.*$', body, re.M))
  for word in ('扉', 'ドア', '鍵', '荷物', '宿題', '地図', '種', '窓', '物差し', '席', 'フタ', '線', '壁', '橋', '土台', '波', 'スイッチ', 'ブレーキ', '器', '店', '道', '景色', '合図', '答え合わせ'):
   n = len(re.findall(r'(?<![一-龥々ァ-ヴー])' + word + r'(?![一-龥々ァ-ヴー])', flat_body))
   if n >= 5 and word not in heads_all:
    candidates.append({'ID': f'たとえの使い回し:{word}', '種類': 'たとえの使い回し', '行': 0, '本文': f'「{word}」が本の中で{n}回', '前後': heads_all[:200]})
  n = flat_body.count('の側')
  if n >= 5:
   candidates.append({'ID': 'たとえの使い回し:の側', '種類': 'たとえの使い回し', '行': 0, '本文': f'「〜の側」が本の中で{n}回', '前後': heads_all[:200]})
 lines_all = body.split('\n')
 pos = 0
 for i, line in enumerate(lines_all):
  if line.startswith('>') and i not in skip_lines and (i == 0 or not lines_all[i - 1].startswith('>')):
   block = []
   j = i
   while j < len(lines_all) and lines_all[j].startswith('>'):
    block.append(lines_all[j]); j += 1
   inner = ''.join(re.sub(r'^>\s?', '', b) for b in block)
   if len(block) <= 2 and not re.search(r'^>\s*(?:・|\u2705|\u2193|[\u2460-\u2473]|[0-9０-９]+[.．])', '\n'.join(block), re.M):
    before = [l for l in lines_all[max(0, i - 6):i] if l.strip() and not l.startswith(('#', '>'))][-3:]
    if before:
     candidates.append({'ID': f'囲みの言い直し:{pos}', '種類': '囲みの言い直し', '行': i + 1, '本文': inner.replace('**', ''),
          '前後': '\n'.join(before)})
  pos += len(line) + 1
 digest = hashlib.sha256(body.encode()).hexdigest()
 decisions = {}
 if review is not None:
  if not isinstance(review, dict):
   result['確認データのエラー'].append('確認データは辞書にする')
  elif review.get('本文SHA256') != digest:
   result['確認データのエラー'].append('本文が変わっているため確認をやり直す')
  else:
   decisions = review.get('判定', {})
   if not isinstance(decisions, dict):
    decisions = {}
    result['確認データのエラー'].append('判定はIDごとの辞書にする')
   if set(decisions) - {c['ID'] for c in candidates}:
    result['確認データのエラー'].append('現在の本文にない候補ID')
   flat = lambda value: re.sub(r'\s', '', value)
   for fix in review.get('読み返し', []) or []:
    if not isinstance(fix, dict) or not isinstance(fix.get('前'), str) or not isinstance(fix.get('後'), str):
     result['確認データのエラー'].append('読み返しの記録は{前, 後}の形にする'); break
    if flat(fix['前']) and flat(fix['前']) in flat(body):
     result['確認データのエラー'].append({'読み返しで直したはずの文が残っている': fix['前'][:40]})
    if flat(fix['後']) and flat(fix['後']) not in flat(body):
     result['確認データのエラー'].append({'読み返しで直したあとの文が本文にない': fix['後'][:40]})
   reasons = [d.get('理由', '').strip() for d in decisions.values() if isinstance(d, dict)]
   shared = sorted({r for r in reasons if r and reasons.count(r) >= 2})
   if shared:
    result['確認データのエラー'].append({'同じ理由を複数の候補に使っている': shared[:5]})
 for candidate in candidates:
  decision = decisions.get(candidate['ID'], {})
  if (not isinstance(decision, dict) or type(decision.get('該当')) is not bool
    or not isinstance(decision.get('理由'), str) or not decision['理由'].strip()):
   result['要確認'].append(candidate)
  elif decision['該当']:
   if candidate['種類'] == '対比':
    pair = [decision.get(key) for key in ('退ける案', '立てる案')]
    normalize = lambda value: re.sub(r'\s', '', value)
    context = normalize(candidate['前後'])
    if (any(not isinstance(item, str) or not item.strip() for item in pair)
      or normalize(pair[0]) == normalize(pair[1])
      or any(normalize(item) not in context for item in pair)):
     result['要確認'].append(candidate)
     continue
   result[candidate['種類']].append(candidate)
  elif candidate['種類'] == '囲みの言い直し':
   extra = decision.get('前の文にないこと')
   if not isinstance(extra, str) or len(extra.strip()) < 4 or re.sub(r'\s', '', extra) in re.sub(r'\s', '', candidate['前後']):
    result['要確認'].append(candidate)
 result['本文SHA256'] = digest
 endings = {}
 for number, para in enumerate(re.split(r'\n[ \t]*\n', text)):
  prose = '\n'.join(s for s in para.splitlines() if not re.match(r'^\s*(?:>|[-*・\u2705] |[0-9０-９]+[.．、）])', s))
  prose = re.sub(r'「[^「」]*」|『[^『』]*』', '「」', prose).replace('**', '')
  for sentence in re.findall(r'[^。！？\n]+(?=[。！？])', prose):
   sentence = sentence.strip()
   for size in range(3, 6):
    if len(sentence) > size:
     endings.setdefault(sentence[-size:], []).append(number)
 ranked = sorted(endings.items(), key=lambda item: (-len(item[1]), -len(item[0])))
 kept = []
 for suffix, paras in ranked:
  if len(set(paras)) < 2 or any(other.endswith(suffix) and len(found) == len(paras) for other, found in kept):
   continue
  kept.append((suffix, paras))
  if len(kept) == 10:
   break
 result['文末の重なり'] = [{'終わり方': suffix, '数': len(paras), '段落': sorted(set(paras))} for suffix, paras in kept]
 import statistics
 lengths, asks = [], []
 def join_open(src):
  out, keep = [], False
  for para in re.split(r'\n[ \t]*\n', src):
   rows_ = [l.strip() for l in para.split('\n') if l.strip()]
   boxy = bool(rows_) and bool(re.match(r'^(?:>|[-*・\u2705] |[0-9０-９]+[.．、）])', rows_[0]))
   if keep and rows_ and not boxy:
    out[-1] += '\n' + para
   else:
    out.append(para)
   keep = bool(rows_) and not boxy and not re.match(r'^(?:>|[-*・\u2705] |[0-9０-９]+[.．、）])', rows_[-1]) and not re.search(r'[。！？!?\u2026」』）)]$', rows_[-1].replace('**', ''))
  return out
 for para in join_open(text):
  lines = [l.strip() for l in para.splitlines() if l.strip() and not re.match(r'^\s*(?:>|[-*・\u2705] |[0-9０-９]+[.．、）])', l)]
  joined = ''
  for line in lines:
   joined += line if not joined or re.search(r'[。！？」』]$', joined) is None else '\n' + line
  joined = re.sub(r'「[^「」]*」|『[^『』]*』', '「」', joined).replace('**', '')
  found = [x.strip() for x in re.findall(r'[^。！？\n]+[。！？]', joined) if len(x.strip()) >= 2]
  lengths += [len(x) for x in found]
  asks += [x for x in found if re.search(r'ください[。！？]$', x) and not re.search(r'(?:ご|お)[一-龥ぁ-んァ-ヴー]{1,6}ください[。！？]$', x)]
 rhythm = {'文の数': len(lengths)}
 if len(lengths) >= 30:
  rhythm['長さの標準偏差'] = round(statistics.pstdev(lengths), 1)
  rhythm['60字超の割合'] = round(sum(n > 60 for n in lengths) / len(lengths), 3)
 if len(lengths) >= 30:
  rhythm['20字以下の割合'] = round(sum(n <= 20 for n in lengths) / len(lengths), 3)
  rhythm['ください終わりの割合'] = round(len(asks) / len(lengths), 3)
 result['文のリズム'] = rhythm
 result['文の長さが揃いすぎ'] = not letter and len(lengths) >= 30 and rhythm['長さの標準偏差'] < 11
 result['短い一言が少ない'] = not letter and len(lengths) >= 30 and rhythm['20字以下の割合'] < 0.04
 result['「ください」終わりが多い'] = not letter and len(lengths) >= 30 and rhythm['ください終わりの割合'] > 0.08
 prose = re.sub(r'「[^「」]*」|『[^『』]*』', '「」', re.sub(r'^>\s?', '', text, flags=re.M)).replace('**', '')
 size = len(re.sub(r'\s', '', prose))
 per = 1000 / size if size else 0
 who = {w: len(re.findall(w + r'(?:は|が|の|に|も|から|を)', prose)) for w in
   ['彼', '彼女', '私', 'わたし', 'あなた', '夫', '旦那', '子ども', '子供', '息子', '娘', '上司', '彼氏', '元カレ', '元彼']}
 who['彼'] += sum(len(re.findall(w + r'(?:は|が|の|に|も|から|を)', prose)) for w in ['相手', '元恋人', '向こう', '元カレ', '元彼', '彼氏'])
 style = {'同じ人の主語（千字あたり）': round(max(who.values()) * per, 1),
    '「のは、」（千字あたり）': round(len(re.findall(r'のは[、\n]' if letter else r'のは[、\n]|(?<=[たる])のは', prose)) * per, 2),
    'AIの癖語（千字あたり）': round(len(re.findall(r'んです|てしま|でしま|十分|大丈夫|ちょうどいい|ておき|ておく|少し', prose)) * per, 1),
    '口語のつなぎ（千字あたり）': round(len(re.findall(r'けど|し、|とか|じゃない|じゃん|なんか|って思' + ('' if letter else r'|だから|なので|なぜなら|というのも|つまり|だって|そうすると|そしたら'), prose)) * per, 1)}
 result['人の文章との違い'] = style
 long_enough = size >= 3000
 result['同じ人の主語が多い'] = long_enough and style['同じ人の主語（千字あたり）'] > 6
 result['のは、が多い'] = long_enough and style['「のは、」（千字あたり）'] > (1.0 if letter else 1.6)
 result['AIの癖語が多い'] = long_enough and style['AIの癖語（千字あたり）'] > 5
 result['口語のつなぎが少ない'] = long_enough and style['口語のつなぎ（千字あたり）'] < 0.5
 style['「の」（千字あたり）'] = round(len(re.findall(r'(?<=[一-龥々ァ-ヴー」）0-9０-９a-zA-Z])の', prose)) * per, 1)
 style['カタカナの割合'] = round(len(re.findall(r'[ァ-ヴー]', prose)) / size, 3) if size else 0
 result['「の」が多い'] = long_enough and style['「の」（千字あたり）'] > 22
 result['カタカナが少ない'] = long_enough and style['カタカナの割合'] < 0.04
 closer = re.compile(r'^[^「」『』私僕わたし0-9０-９？?！!]{2,14}(?:は|が|ほど|より|なら)、?[^「」0-9０-９？?！!]{3,20}(?:です|ます|ません|しない|ない|ある|なる|します|になります|にはしない)。$')
 closers = []
 for para in re.split(r'\n[ \t]*\n', text):
  rows = [re.sub(r'^>\s?', '', l).replace('**', '').strip() for l in para.split('\n') if l.strip()]
  joined = ''.join(rows)
  last = re.findall(r'[^。！？]+[。！？]', joined)
  if last and len(last[-1].strip()) <= 26 and closer.match(last[-1].strip()):
   closers.append(last[-1].strip())
 style['段落を言い切りで締める（千字あたり）'] = round(len(closers) * per, 2)
 result['段落を言い切りで締める型が多い'] = letter and long_enough and style['段落を言い切りで締める（千字あたり）'] > closer_limit
 result['言い切りの締めの例'] = closers[:12] if letter else []
 note_sents, tops, reveals = [], [], []
 for para in join_open(text):
  if re.match(r'^\s*(?:>|[-*・\u2705] |[0-9０-９]+[.．、）])', para.strip()):
   note_sents.append(None)
   continue
  lines = [l.strip() for l in para.splitlines() if l.strip() and not re.match(r'^\s*(?:>|[-*・\u2705] |[0-9０-９]+[.．、）])', l)]
  joined = re.sub(r'「[^「」]*」|『[^『』]*』', '「」', ''.join(lines)).replace('**', '')
  note_sents += [x.strip() for x in re.findall(r'[^。！？]+[。！？]', joined) if len(x.strip()) >= 2]
 topic = re.compile(r'^[^、。「」]{1,14}は、[^。！？]{3,30}。$')
 for s in note_sents:
  if s and re.match(r'^[^、。「」]{1,14}は、', s):
   tops.append(s)
  if s and len(s) <= 40 and re.search(r'(?:た|る)のは、?[^。]{0,24}(?:だけ|[0-9０-９一二三四五六七八九十]+[^。、]{0,5}|ひとつ)(?:でした|です|だった)?。$', s):
   reveals.append(s)
  elif s and len(s) <= 40 and re.match(r'^[^、。「」]{1,20}(?:のが|物が|ことが|理由が|道具が|方が|所が)、[^。]{1,30}(?:です|でした)。$', s):
   reveals.append(s)
 twins = [[a, b] for a, b in zip(note_sents, note_sents[1:]) if a and b and topic.match(a) and topic.match(b) and abs(len(a) - len(b)) <= 12]
 style['文頭の「は、」（千字あたり）'] = round(len(tops) * per, 2)
 style['同じ形の文の対（千字あたり）'] = round(len(twins) * per, 2)
 style['聞いた話の「そうです」（千字あたり）'] = round(len(re.findall(r'(?:た|だ|い|る)そう(?:です。|で、)', prose)) * per, 2)
 style['一文の囲み（千字あたり）'] = round(ln_boxes * 1000 / chars, 2) if chars else 0
 note = not letter and long_enough
 result['文頭の「は、」が多い'] = note and style['文頭の「は、」（千字あたり）'] > 4.5
 result['同じ形の文の対'] = twins if note and style['同じ形の文の対（千字あたり）'] > 0.5 else []
 result['種明かしの文が多い'] = reveals if not letter and len(reveals) >= 3 else []
 result['聞いた話の「そうです」が多い'] = note and style['聞いた話の「そうです」（千字あたり）'] > 0.5
 result['一文の囲みが多い'] = note and style['一文の囲み（千字あたり）'] > 3.0
 result['文頭の「は、」の例'] = tops[:12] if result['文頭の「は、」が多い'] else []
 marks = [s for s in note_sents if s and not s.startswith('「') and re.search(r'[ぁ-ん]', s)]
 commas = [s.count('、') for s in marks]
 shorts = [c for s, c in zip(marks, commas) if len(s) <= 25]
 streak, longest, at = 0, [], []
 for s, c in zip(marks + [''], commas + [9]):
  at = at + [s] if c == 1 else []
  if len(at) > len(longest):
   longest = at
 comma = {'文の数': len(marks)}
 if len(marks) >= 30:
  comma['読点1つの文の割合'] = round(sum(c == 1 for c in commas) / len(marks), 3)
  comma['25字以下で読点ありの割合'] = round(sum(c >= 1 for c in shorts) / len(shorts), 3) if shorts else 0
  comma['読点1つの文の連続の最大'] = len(longest)
 result['読点の打ち方'] = comma
 result['読点1つの文が多い'] = len(marks) >= 30 and comma['読点1つの文の割合'] > 0.6
 result['短い文の読点が多い'] = len(marks) >= 30 and comma['25字以下で読点ありの割合'] > 0.65
 result['読点1つの文が続く'] = longest[:12] if len(marks) >= 30 and len(longest) > 10 else []
 for m in re.finditer(r'(?:^[0-9０-９]+[.．] .*\n?){2,}', shape, re.M):
  lead = shape[max(0, m.start() - 80):m.start()]
  if not re.search(r'手順|順番|流れ|ステップ|順に|やり方|進め方|の順', lead):
   result['囲みにしていない並び'].append({'段落': m.group(0).strip().split('\n'), '直し方': '手順でない並びは番号を付けず、囲みの「・」で並べる'})
 result['一般論の囲みが多い章'] = []
 concrete = re.compile(r'[0-9０-９]|「|私|わたし|僕|うち|息子|娘|夫|友だち|同僚|先輩|後輩|昨日|今日|今夜|朝|夜|でした|ました|た$|だった|かった|ていた|ている|てる|？|\?')
 starts = [m.start() for m in re.finditer(r'^## ', body, re.M)] or [0]
 for at, end in zip(starts, starts[1:] + [len(body)]):
  part = body[at:end]
  found = []
  for blk in re.findall(r'(?:^>.*\n?)+', own(at, part, '> ・'), re.M):
   rows = [re.sub(r'^>\s?', '', l).replace('**', '').strip() for l in blk.strip().split('\n')]
   if len(rows) > 2 or any(re.match(r'^(?:・|\u2705|\u2193|[\u2460-\u2473]|[0-9０-９]+[.．])', r) for r in rows):
    continue
   one = ''.join(rows).rstrip('。')
   if one and not concrete.search(one):
    found.append(one)
  if len(found) >= 3 and letter:
   result['一般論の囲みが多い章'].append({'章': part.split('\n')[0][:30], '囲み': found})
 result['数え方の表記ゆれ'] = []
 for at, end in zip(starts, starts[1:] + [len(body)]):
  part = re.sub(r'「[^「」]*」', '', body[at:end])
  kinds = [k for k, pat in (('かな', r'(?:ひと|ふた|みっ|よっ|いつ)つ目'), ('数字', r'[0-9０-９]つ目'), ('漢数字', r'[一二三四五]つ目')) if re.search(pat, part)]
  if len(kinds) > 1:
   result['数え方の表記ゆれ'].append({'章': body[at:end].split('\n')[0][:30], '混ざっている書き方': kinds})
 result['数と呼び方の一覧'] = []
 unit = r'(?:ヶ月|か月|カ月|週間|週|日|時半|時|分|秒|回|つ|通|個|枚|本|セット|割|%|％|円|万円|歳|年)'
 lines_all = body.split('\n')
 for at, end in zip(starts, starts[1:] + [len(body)]):
  first = body[:at].count('\n')
  table = {}
  for k, line in enumerate(body[at:end].split('\n')):
   for m in re.finditer(r'(?:[0-9０-９]+(?:[.,][0-9]+)?(?:[〜~～-][0-9０-９]+)?|[一二三四五六七八九十]+)' + unit, line):
    u = re.search(unit + '$', m.group(0)).group(0)
    table.setdefault(u, []).append({'行': first + k + 1, '言い方': m.group(0), '文': line.strip()[:40]})
   for w in re.findall(r'私|わたし|うち(?=は|の|が|も)|ママ(?=が|は|の|も)', line):
    table.setdefault('自分の呼び方', []).append({'行': first + k + 1, '言い方': w, '文': line.strip()[:40]})
  result['数と呼び方の一覧'].append({'章': body[at:end].split('\n')[0][:30], '一覧': {u: v for u, v in table.items() if len(v) >= 2}})
 result['数の予告と項目数のずれ'] = []
 kan = dict(zip('一二三四五六七八九', range(1, 10)))
 blocks_all = re.split(r'\n[ \t]*\n', body)
 for bi, blk in enumerate(blocks_all[:-1]):
  if blk.lstrip().startswith('>'):
   continue
  m = re.search(r'([0-9０-９一二三四五六七八九])つ(?:です|あります|に分かれます|に絞ります)[。：:]?$', blk.strip())
  nxt = blocks_all[bi + 1]
  if not m or not re.match(r'^>\s*・', nxt.strip()):
   continue
  said = kan.get(m.group(1)) or int(m.group(1).translate(str.maketrans('０１２３４５６７８９', '0123456789')))
  items = len(re.findall(r'^>\s*・', nxt, re.M))
  if said != items:
   result['数の予告と項目数のずれ'].append({'予告': m.group(0), '項目数': items, '囲み': nxt.strip()[:60]})
 result['時刻と場所だけの一言'] = [] if letter else re.findall(r'^(?:朝|夜|夕方|昼|深夜|午前|午後)?[0-9０-９]{1,2}時(?:半)?、[^。、\n]{1,14}。$', text, re.M)
 actual = re.findall(r'^##[ \t]+(第[0-9０-９]+章[^\r\n]*)', body, re.M)
 result['章題の不一致'] = []
 result['章構成が未指定'] = bool(actual) and expected_chapters is None
 if expected_chapters is not None:
  if (not isinstance(expected_chapters, (list, tuple)) or not expected_chapters
    or any(not isinstance(title, str) or not re.match(r'^第[0-9０-９]+章', title)
      for title in expected_chapters)):
   raise ValueError('expected_chaptersは採用済みの章番号と章題を順に並べた文字列のリストにする')
  normalize = lambda title: re.sub(r'\s', '', title)
  if list(map(normalize, actual)) != list(map(normalize, expected_chapters)):
   result['章題の不一致'] = [{'採用済み': list(expected_chapters), '実際': actual}]
 return result
# ---- 部品 6/13 ----
ITEM_METHODS = {
 '常識破壊': r'逆効果|嘘|ウソ|間違い|勘違い|思い込み|落とし穴|真逆|逆に|実は|意外|驚き|てはいけない|てはダメ|ちゃダメ|やめるべき|やめていい|遠回り|罠|ワナ|損する|本当の|正体|常識|いらない|しなくていい|なくていい',
 '数字': r'[0-9０-９]|[一二三四五六七八九十]つ|[一二三四五六七八九十]個',
 'ベネフィット': r'と言われる|と聞かれる|になれる|ようになる|なくなる|が消える|が減る|が増える|ずに済む|で済む|できる|られる|[けげせてねべめれ]る|で終わる|が戻る|が楽に|ラクに|が変わる|に変わる|が手に入る|が決まる|[ぁ-ん]ない',
 'すぐ叶う欲求': r'だけで|すぐ|今夜|今日から|その日|その場で|翌朝|明日から|たった|一瞬|[0-9０-９]+(?:分|秒|日|週間|通|回)で|コピペ|そのまま',
 '伏せる': r'〇〇|\u25cb\u25cb|\u25ef\u25ef',
 'やりがちなNG': r'NG|やりがち|ついやって|つい[^、。]{1,10}(?:てしまう|ちゃう)|失敗|てはいけない|しがち|がちな|ミス',
}
ITEM_EXAMPLES = ('数字＝「3日で」「5分」「3つ」／伏せる＝「〇〇」／常識破壊＝「逆効果」「実は」「落とし穴」「〜てはいけない」／ベネフィット＝「〜できる」「〜ようになる」「〜なくなる」「〜が消える」「〜と言われる」'
     '／すぐ叶う欲求＝「〜だけで」「たった」「今日から」「すぐ」／やりがちなNG＝「NG」「やりがち」「つい〜てしまう」「失敗」')
def product_checks(body, form, chapters, items, marks, low, lines_out=None, cost=''):
 import re, unicodedata
 E = lambda fix, **kw: {'部分': '商品内容', **kw, '直し方': fix}
 LET = '0-9A-Za-zぁ-ゖァ-ヺ一-龥々〇\u25cb\u25ef'
 semi = lambda t: re.sub(r'[\s*_`]', '', unicodedata.normalize('NFKC', t))
 core = lambda t: re.sub(f'^[^{LET}]+|[^{LET}]+$', '', semi(t))
 letters = lambda t: len(re.findall(f'[{LET}]', t))
 KAN = '一二三四五六七八九十'
 def number(text):
  if text.isdigit():
   return int(text)
  tens, _, ones = text.rpartition('十') if '十' in text else ('', '', text)
  return (KAN.index(tens) + 1 if tens else 1) * 10 * ('十' in text) + (KAN.index(ones) + 1 if ones else 0)
 CH = r'第([0-9]+|[一二三四五六七八九]?十[一二三四五六七八九]?|[一二三四五六七八九])章'
 COUNT = r'第?[0-9一二三四五六七八九十]+(?:章|つ目|つめ|番目|個目|日目)|その[0-9一二三四五六七八九十]+'
 def shown_number(p):
  m = re.search(r'第?([0-9]+|[一二三四五六七八九]?十[一二三四五六七八九]?|[一二三四五六七八九])章', p)
  return number(m.group(1)) if m else None
 chapters_fix = 'lead_chaptersに、採用した目次の「第N章　章題」を第1章から順に全部入れる（例：["第1章　〇〇", "第2章　〇〇"]）'
 if not (isinstance(chapters, (list, tuple)) and chapters and all(isinstance(c, str) and core(c) for c in chapters)):
  return [E(chapters_fix)]
 titles = [core(re.sub('^' + CH, '', core(c))) for c in chapters]
 if not all(titles):
  return [E(chapters_fix)]
 N = len(titles)
 names = [f'第{n + 1}章　' + re.sub(r'^\s*第[0-9０-９一二三四五六七八九十]+章[\s　:：]*', '', c).strip() for n, c in enumerate(chapters)]
 errors = []
 if form == '章題の一覧と説明':
  keys, show = titles, names
  expected = [('項目', n + 1, t, names[n]) for n, t in enumerate(titles)]
 else:
  per = 2 if form == '章ごとの要点' else 1
  sample = '[{"章": 1, "項目": "項目の文", "作り方": "数字"}, \u2026]'
  if not (isinstance(items, (list, tuple)) and items and all(isinstance(i, dict) for i in items)):
   return [E(f'lead_itemsに、商品内容に書いた項目を章の順に入れる：{sample}（項目は記号・番号・太字・囲みを付けない文だけ。1章に{per}項目）')]
  key_of = lambda text: core(re.sub(r'^(?:[\u2460-\u2473\u2776-\u277f]|[0-9０-９]+[.．)）、:：])', '', re.sub(f'^[^{LET}\u2460-\u2473\u2776-\u277f]+', '', text.strip())))
  flat_body = semi(body)
  any_mark = lambda text: any(re.search(pattern, text) for pattern in marks.values())
  for item in items:
   text, how, n = item.get('項目'), item.get('作り方'), item.get('章')
   if not (isinstance(text, str) and key_of(text)):
    errors.append(E('「項目」に、本文に書いた項目の文を文字で入れる（記号・番号・太字・囲みは付けない）', 項目=text))
   elif key_of(text) not in flat_body:
    errors.append(E('「項目」を本文の一行と同じ文にする（本文かlead_itemsのどちらかを直して、一字もずらさない）', 項目=text))
   elif not (isinstance(how, str) and how in marks):
    errors.append(E('「作り方」には6つ（' + '・'.join(marks) + '）のうち1つだけを文字で入れる（例："数字"。2つ当てはまるときは、形がはっきり出ている方を1つ選ぶ）', 項目=text, 作り方=how))
   elif not any_mark(text):
    errors.append(E('項目がただの中身の名前になっている。次のどれかの形を項目に入れて、本文とlead_itemsの両方を書き直す：' + ITEM_EXAMPLES, 項目=text, 作り方=how))
   elif low and re.search(r'[0-9]+(?:%|万)|[0-9][0-9,]+人', semi(text).replace(semi(cost), '') if cost else unicodedata.normalize('NFKC', text)):
    errors.append(E('1,980円以下のレターでは、％・大きな人数（10人以上）・万の付く数字で引かない（本文で届く期間・回数・手間の数字にする。「1人でも」「2人の時間」はよい）' + ('。コンセプトで選んだ金額の句は、句のまま書けば数えない' if cost else ''), 項目=text))
   elif re.match(CH, key_of(text)):
    errors.append(E('項目に「第N章」を付けない（章題は' + ('項目の上の行に「第N章　章題」で書く' if per == 2 else 'この形では出さない') + '）', 項目=text))
   elif form == '興味を引く箇条' and any(t == key_of(text) or (len(t) >= 8 and t in key_of(text)) for t in titles):
    errors.append(E('章題をそのまま箇条にしない（章題に言葉を足しただけの箇条も同じ）。その章の中身を、6つの作り方のどれかで別の一行にする', 項目=text))
  got = [item.get('章') for item in items]
  want = [n for n in range(1, N + 1) for _ in range(per)]
  if got != want or any(not isinstance(n, int) or isinstance(n, bool) for n in got):
   errors.append(E(f'項目を第1章から順に、1章に{per}項目ずつ入れる（全部で{len(want)}項目。「章」は1から始まる整数。章を飛ばさない・まとめない・章にない項目を足さない）。本文の一覧も同じ数と順にする', 当てた章=got, 正しい章の並び=want))
  used = {item.get('作り方') for item in items if isinstance(item.get('作り方'), str)}
  if len(items) >= 3 and len(used) < 3 and all(isinstance(item.get('作り方'), str) and item.get('作り方') in marks for item in items):
   errors.append(E('作り方を項目ごとに変え、3種類以上使う', 使った作り方=sorted(used)))
  if errors:
   return errors
  keys, show = [key_of(item['項目']) for item in items], [re.sub(r'^[\s>*#・]+|[\s*]+$', '', item['項目']) for item in items]
  if per == 2:
   expected = []
   for n in range(N):
    expected += [('章題', n + 1, titles[n], names[n]), ('項目', n + 1, keys[2 * n], show[2 * n]), ('項目', n + 1, keys[2 * n + 1], show[2 * n + 1])]
  else:
   expected = [('項目', n + 1, k, show[n]) for n, k in enumerate(keys)]
 if form not in ('章題の一覧と説明', '学べることの2段', '章ごとの要点', '興味を引く箇条'):
  return errors
 lines = body.splitlines()
 S = [semi(l) for l in lines]
 blank = [letters(s) == 0 for s in S]
 rows = [i for i in range(len(lines)) if not blank[i]]
 def head_of(s, key, tail_text=False):
  at = s.find(key)
  while at >= 0:
   p, tail = s[:at], s[at + len(key):]
   q = re.sub(r'[>#]', '', p)
   if (len(q) <= 12 and not re.search('[ぁ-ゖ一-龥々]', re.sub(f'[{KAN}]', '', re.sub(COUNT, '', q)))
     and (not letters(tail) or (tail_text and not re.match(f'[{LET}]', tail)))):
    return p
   at = s.find(key, at + 1)
  return None
 def walk(r0):
  got = []
  for j, (_, _, key, _) in enumerate(expected):
   if r0 + j >= len(rows) or head_of(S[rows[r0 + j]], key) is None:
    return got
   got.append((rows[r0 + j], head_of(S[rows[r0 + j]], key)))
  return got
 tries = [walk(r) for r in range(len(rows)) if head_of(S[rows[r]], expected[0][2]) is not None]
 two = form in ('章題の一覧と説明', '学べることの2段')
 def after_list(found):
  errs, used_lines = [], {i for i, _ in found}
  first, last = found[0][0], found[-1][0]
  for (i, p), (role, n, key, _) in zip(found, expected):
   k = shown_number(p)
   if k is not None and form in ('学べることの2段', '興味を引く箇条'):
    errs.append(E('この形の一覧の行には「第N章」を付けない', 行=lines[i].strip()))
   elif k is not None and k != n:
    errs.append(E(f'この行は第{n}章の行。番号を「第{n}章」に直す（章題は目次のとおり）', 行=lines[i].strip()))
  num = lambda p: re.sub(r'[0-9]+', 'N', p)
  sigs = {num(p) for (i, p), (role, _, _, _) in zip(found, expected) if role == '項目' and re.search(r'[^>#0-9]', re.sub(COUNT, '', p))}
  sib = lambda i: any(num(S[i]).startswith(sig) for sig in sigs)
  extra = []
  i = first - 1
  while i >= 0 and not blank[i] and sib(i):
   extra.insert(0, lines[i].strip()); i -= 1
  i = last + 1
  while i < len(lines) and not blank[i] and sib(i) and not (two and head_of(S[i], keys[0], True) is not None):
   extra.append(lines[i].strip()); i += 1
  if extra:
   errs.append(E('一覧には、章に当てた項目だけを並べる。この行は消すか、当てた章の項目の中に書き直す（特典など別の話なら、空行で分けて一覧の外に書く）', 一覧に足した行=extra[:5]))
  if two:
   is_heading = lambda s: s.lstrip('>').startswith('#')
   k, count, empty = 0, 0, None
   for i in rows[rows.index(last) + 1:]:
    s = S[i]
    p = head_of(s, keys[k], True) if k < len(keys) else None
    if p is not None and (k == 0 or count >= 2):
     shown = shown_number(p)
     if shown is not None and shown != expected[k][1] and form == '章題の一覧と説明':
      errs.append(E(f'この行は第{expected[k][1]}章の行。番号を「第{expected[k][1]}章」に直す（章題は目次のとおり）', 行=lines[i].strip()))
     rest = letters(s[s.find(keys[k], len(p)) + len(keys[k]):])
     if not rest:
      used_lines.add(i)
     k, count, empty = k + 1, rest, None
     continue
    if p is not None and empty is None:
     empty = k
    if is_heading(s):
     if k == len(keys):
      break
     continue
    count += letters(s)
   if k < len(keys):
    if empty == k:
     errs.append(E(f'「{show[k - 1]}」の行の下に、説明の文を1行以上書く', 項目=show[k - 1]))
    else:
     near = [lines[i].strip() for i in rows[rows.index(last) + 1:] if keys[k] in S[i]][:2]
     errs.append(E(f'一覧の後に、一覧と同じ項目を同じ順に一つずつもう一度出し、それぞれの下に説明の文を書く。{k + 1}番目の「{show[k]}」だけの行が' + ('無い（言葉を足したり文の中に入れたりせず、項目だけで1行にする。行の頭の記号・「第N章」・太字・見出しは自由）' if near else '一覧の後に無い'), 項目=show[k], **({'近い行': near} if near else {})))
   elif count < 2:
    errs.append(E(f'「{show[-1]}」（一覧の終わりの項目）の行の下に、説明の文を1行以上書く', 項目=show[-1]))
  return errs, used_lines
 full = [t for t in tries if len(t) == len(expected)]
 if not full:
  best = (0, 0, 0)
  for r in range(len(rows)):
   for j0 in range(len(expected)):
    size = 0
    while r + size < len(rows) and j0 + size < len(expected) and head_of(S[rows[r + size]], expected[j0 + size][2]) is not None:
     size += 1
    if size > best[0]:
     best = (size, r, j0)
  size, r, j0 = best
  shape = {'章題の一覧と説明': '章題だけの行を、第1章から順に全部、一続きで並べる（行の頭の記号・番号・「第N章」・太字・囲みは自由。章題は1行で書き、途中で改行しない。章題の前後に言葉や説明を足さない）',
     '学べることの2段': 'lead_itemsの項目だけの行を、章の順に全部、一続きで並べる（行の頭の記号・番号・太字・囲みは自由。項目は長くても1行で書き、途中で改行しない）',
     '興味を引く箇条': 'lead_itemsの項目だけの行を、章の順に全部、一続きで並べる（行の頭の記号・番号・太字・囲みは自由。項目は長くても1行で書き、途中で改行しない）',
     '章ごとの要点': '章ごとに「第N章　章題」だけの行\u2192その章の要点2行、を第1章から順に一続きで並べる（記号・太字・囲みは自由。章題も要点も1行で書き、途中で改行しない。章題の後ろに説明の行を足さない）'}[form]
  row = lambda k: lines[rows[k]].strip() if 0 <= k < len(rows) else '（本文の端）'
  near = [(j, i) for j, (_, _, key, _) in enumerate(expected) for k, i in enumerate(rows)
    if not (size and j0 <= j < j0 + size) and (not size or r - len(expected) - 2 <= k <= r + size + len(expected) + 2)
    and S[i].rstrip('。!?」』)】').endswith(key) and head_of(S[i], key) is None]
  if near:
   j, i = near[0]
   where = f'「{lines[i].strip()}」は、「{expected[j][3]}」の前に言葉が付いているので、一覧の行と見ていない。行の頭に付けられるのは、記号・番号（1. \u2460 第N章 N章 Nつ目 そのN）と太字・囲み・見出しだけ。前の言葉を外して、項目だけの行にする。'
  elif not size:
   where = f'一覧の1行目に来るはずの「{expected[0][3]}」だけの行が本文に無い。'
  elif j0:
   where = f'一覧の{j0}行目に来るはずの「{expected[j0 - 1][3]}」だけの行が無い（「{row(r)}」のすぐ上の行は「{row(r - 1)}」）。'
  else:
   where = f'一覧の{size + 1}行目に来るはずの「{expected[size][3]}」だけの行が無い（「{row(r)}」から数えて{size + 1}行目は「{row(r + size)}」）。'
  tail = '。一覧は説明の段より前に置く（説明の段の見出しは一覧に数えない）' if two else ''
  return [E(where + '直し方：' + shape + '。間に別の行をはさまない（空行はよい）' + tail + '。part_checksで一覧の行に「長い行」などが出ても改行しない（part_checksとfix_partに lead_kind・lead_chapters・lead_items を渡すと、一覧の行は外れる）')]
 errs, used_lines = min((after_list(t) for t in full), key=lambda r: len(r[0]))
 if lines_out is not None:
  lines_out |= used_lines
 return errs
# ---- 部品 7/13 ----
def range_check(body, chapters):
 import re, unicodedata
 n = len(chapters or [])
 KAN = '一二三四五六七八九十'
 def number(text):
  if text.isdigit():
   return int(text)
  tens, _, ones = text.rpartition('十') if '十' in text else ('', '', text)
  return (KAN.index(tens) + 1 if tens else 1) * 10 * ('十' in text) + (KAN.index(ones) + 1 if ones else 0)
 found = re.findall(r'第([0-9]+|[一二三四五六七八九]?十[一二三四五六七八九]?|[一二三四五六七八九])章', unicodedata.normalize('NFKC', body))
 out = sorted({number(m) for m in found if number(m) > n or number(m) == 0})
 return [{'部分': '商品内容', '目次にない章番号': [f'第{k}章' for k in out], '直し方': f'目次は第{n}章まで。目次にない章番号の行は消すか、当てはまる章の中に書き直す'}] if n and out else []
def product_run(body, chapters=None, items=None, store='lead_plan.json', concept_phrase=None):
 import json
 from pathlib import Path
 path = Path(store)
 if not path.exists() and not path.is_absolute():
  path = next((parent / store for parent in _up_dirs()[1:] if (parent / store).exists()), path)
 saved = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
 entry = saved.get('セールスレター')
 if not entry:
  return [], set()
 found = set()
 form = entry['plan'].get('商品内容', {}).get('商品内容の形')
 errors = product_checks(body, form, chapters, items, ITEM_METHODS, (entry.get('価格') or 0) <= 1980, lines_out=found, cost=_cost(concept_phrase))
 errors += range_check(body, chapters if isinstance(chapters, (list, tuple)) else [])
 return errors, found
def lead_checks(body, kind, store='lead_plan.json', keep=(), chapters=None, items=None, concept_phrase=None):
 import json
 import re
 from pathlib import Path
 path = Path(store)
 if not path.exists() and not path.is_absolute():
  path = next((parent / store for parent in _up_dirs()[1:] if (parent / store).exists()), path)
 store = path
 saved = json.loads(Path(store).read_text(encoding='utf-8')) if Path(store).exists() else {}
 if kind not in saved:
  return [{'エラー': 'パートの割り当てがない。書く前にlead_planを実行する', 'kind': kind}]
 plan = saved[kind]['plan']
 def first_line(text):
  for line in text.splitlines():
   line = re.sub(r'^\*\*', '', line.strip())
   if line and not re.match(r'(?:#|>|\||!\[|\u25bc|\u25b2)', line):
    return line
  return ''
 sections = saved[kind]['sections']
 if kind == 'セールスレター':
  parts = {sections[0]: first_line(body)}
 else:
  norm = lambda text: re.sub(r'\s', '', text).translate(str.maketrans('０１２３４５６７８９', '0123456789'))
  names = {norm(s): s for s in sections}
  parts = {}
  for match in re.finditer(r'^##[ \t]+([^\r\n]*)\n(.*?)(?=^##[ \t]|\Z)', body, re.M | re.S):
   heading = norm(match.group(1))
   chapter = re.match(r'第[0-9]+章', heading)
   name = names.get(chapter.group(0) if chapter else heading) or names.get(heading)
   if name:
    parts[name] = first_line(match.group(2))
 errors = []
 if kind == 'セールスレター':
  form = saved[kind]['plan'].get('商品内容', {}).get('商品内容の形')
  errors += product_checks(body, form, chapters, items, ITEM_METHODS, (saved[kind].get('価格') or 0) <= 1980, cost=_cost(concept_phrase))
  errors += range_check(body, chapters if isinstance(chapters, (list, tuple)) else [])
 if kind == 'セールスレター':
  line = re.sub(r'\*\*', '', first_line(body))
  if len(line) > 25:
   errors.append({'部分': sections[0], '最初の一行': line, '直し方': 'レターの一行目は25字以内に短く切る（説明は2行目以降へ）'})
  head = '\n'.join([row for row in body.splitlines() if row.strip()][:12])
  if re.search(r'^このnoteは|このnoteでは', head, re.M):
   errors.append({'部分': sections[0], '直し方': '冒頭（最初の12行）に「このnoteは〜」「このnoteでは〜」の説明の文を置かない（売れているレターは、約束と常識破壊から入る。売り手が勧める文は後のパートで使ってよい）'})
  anchor = plan.get('購入の後押し', {}).get('価格の比べ方')
  word = {'1日あたり': '1日', 'ランチ': 'ランチ', '飲み会': '飲み会', 'カフェ': 'カフェ', 'コンビニ': 'コンビニ', '映画': '映画'}.get(anchor)
  if word and word not in body:
   errors.append({'部分': '購入の後押し', '価格の比べ方': anchor, '直し方': f'価格を「{word}」と比べる（割り当てた比べ方）'})
 words = lambda text: set(re.findall(r'[一-龥々]+|[ァ-ヴー]{2,}', re.sub(r'「[^」]*」', '', text)))
 key = saved[kind]['key']
 history = [item for item in saved.get('_history', []) if (item['kind'], item['key']) != (kind, key)]
 others = [(item['kind'] + 'の' + item['部分'], item['line']) for item in history]
 for name, line in parts.items():
  others.append((name, line))
  if name not in plan or not line:
   continue
  head5 = lambda text: re.sub(r'[\s*「」『』、。！？!?]', '', text)[:5]
  for other, earlier in others[:-1]:
   if earlier and (len(words(line) & words(earlier)) >= 3 or (kind != 'セールスレター' and len(head5(line)) == 5 and head5(line) == head5(earlier))):
    errors.append({'部分': name, '最初の一行': line, '似ている書き出し': f'{other}：{earlier}',
        '直し方': '前の書き出しと同じ言い回し・同じ場面に戻さず、割り当てた入り方で別の言い方にする'})
    break
  style = plan[name]['入り方']
  quoted = line[0] in '「『'
  if style == 'セリフ' and not quoted:
   errors.append({'部分': name, '入り方': style, '最初の一行': line, '直し方': '「」の一言で始める'})
  elif style != 'セリフ' and quoted:
   errors.append({'部分': name, '入り方': style, '最初の一行': line, '直し方': '「」で始めず、入り方の書き方の地の文で始める'})
  elif style == '数字' and not re.search(r'[0-9０-９]', line):
   errors.append({'部分': name, '入り方': style, '最初の一行': line, '直し方': '数字を入れた一文で始める'})
  elif style == '問いかけ' and not re.search(r'[？?]', line):
   errors.append({'部分': name, '入り方': style, '最初の一行': line, '直し方': '読者への問いの一文で始める'})
 if kind in ('セールスレター', '無料note'):
  flat = lambda text: re.sub(r'[\s*>#・「」『』（）()、。！？!?]', '', text)
  mine = flat(body)
  ok = [flat(word) for word in list(keep) + [key] if word]
  olds = [item['text'] for item in saved.get('_bodies', []) if item['kind'] == kind and item['key'] != key]
  if len(olds) >= 2:
   count = {}
   for text in olds:
    for gram in {text[i:i + 8] for i in range(len(text) - 7)}:
     count[gram] = count.get(gram, 0) + 1
   hits, start = [], None
   for i in range(len(mine) - 7):
    if count.get(mine[i:i + 8], 0) >= 2:
     start = i if start is None else start
     end = i + 8
    elif start is not None:
     hits.append(mine[start:end]); start = None
   if start is not None:
    hits.append(mine[start:end])
   hits = [h for h in hits if re.search(r'[一-龥々ァ-ヴ]', h) and not any(h in word for word in ok)]
   if hits:
    errors.append({'部分': '全体', '前の2本以上でも使った言い回し': hits[:15],
        '直し方': '毎回同じ言い回しにならないよう、同じ強さの別の言い方に替える（弱くしない。同じで当たり前の語はkeepに入れる）'})
 if not errors:
  if kind in ('セールスレター', '無料note'):
   flat = lambda text: re.sub(r'[\s*>#・「」『』（）()、。！？!?]', '', text)
   rest = [item for item in saved.get('_bodies', []) if (item['kind'], item['key']) != (kind, key)]
   saved['_bodies'] = [item for item in rest if item['kind'] != kind] + ([item for item in rest if item['kind'] == kind] + [{'kind': kind, 'key': key, 'text': flat(body)}])[-4:]
  kept = [item for item in saved.get('_history', []) if not (item['kind'] == kind and item['key'] == key and item['部分'] in parts)]
  kept += [{'kind': kind, 'key': key, '部分': name, 'line': line} for name, line in parts.items() if line and name in plan]
  saved['_history'] = kept[-30:]
  Path(store).write_text(json.dumps(saved, ensure_ascii=False, indent=1), encoding='utf-8')
 return errors
COMMA_FIX = ('どの文にも読点を1つずつ打つ形\u2192読点を消すだけにしない。止まった所の文を1つずつ読み、\u2460主語・主題・目的語と述語のあいだの読点は取る、'
    '\u24612つの短い文は「〜けど」「〜して」で1つの文につなぐ（読点が2つになってよい）、のどちらかで書き直す（03の5）。行を折った所の行末の読点は取らない')
def fix_how(key):
 return {
  '文頭の「は、」が多い': '主題を「〜は、」で切り出して短く言い切る文\u2192だれがどうしたかを主語から言う文にする。2つを比べている所は、「〜だけど」「〜のに」「〜し、」で1つの文につなぐ',
  '同じ形の文の対': '「〜は、」で主題を切り出した短い文を2つ続ける形\u2192比べているなら「〜だけど」「〜のに対して」「〜し、」で1つの文につなぐ。比べていないなら、片方をだれがどうしたかを主語から言う文にする',
  '種明かしの文が多い': '動作を「〜のは」「〜のが」で名詞にして答えを最後に置く文\u2192自分か相手を主語にして、したこと・起きたことをそのまま言う（「〜のは、」を「〜のが、」「〜物が、」に替えるだけにしない）',
  '聞いた話の「そうです」が多い': '知り合いの話を「〜そうです」「〜とか」で外から伝える形\u2192話し手が見たこと・言われたことを、自分の言葉で言い切る（〜と言ってました、〜してました）。「そうです」は1つの話に1回まで',
  '一文の囲みが多い': '体験談・場面の途中の文や前の文の言い直しを囲みにした形\u2192囲みをやめて地の文に戻す。囲みに残すのは、定義や式、その節でいちばん覚えて帰ってほしい言い切り、人の声、読者にしてほしい行動だけ',
  'たとえの使い回し': '物をたとえの名詞（扉・荷物・宿題など）や「〜の側」で呼び替えて本全体で使う形\u2192物は事実の言葉で言い（ブロックが解除されたら、長文は相手の負担になる）、人は「〜からすると」「〜にとって」と文で言う。たとえは説明したい1か所だけにして、すぐ事実の言葉に戻す。くり返してよいのは商品・方法に付けた名前だけ。消したたとえを別のたとえの語に替えない',
  '物が主語の言い回し': '時間・気持ち・体の一部・物を主語にして動かす文\u2192その人を主語にして、どうなったかを、だれもが使う言い回しで言う。気持ちは「〜さ」の名詞にせず、形容詞のまま述語にする',
  '文の長さが揃いすぎ': '理由や条件を言う短い文が続く所\u2192話す流れのまま「〜から」「〜したら」「〜のに」で一文につなぐ。言い足しで字数を増やさない',
  '短い一言が少ない': '長い説明が続く所\u2192前の文を受けて気持ちを言う一言、読者に確かめる一言、次の話へ移る一言を、前後の文を分けて作る',
  '「ください」終わりが多い': '「〜してください」の連続\u2192話し手が自分でしていること、理由つきの言い切り、問いかけ、手順の箇条に書き換える（必ず守る操作だけは残す）',
  '時刻と場所だけの一言': '時刻と場所だけを置く一言\u2192何をしていて気づいたかだけを言う（場所は、そこで起きたことが話の中身のときだけ書く）',
  '読点1つの文が多い': COMMA_FIX,
  '短い文の読点が多い': COMMA_FIX,
  '読点1つの文が続く': '返った文から直す。' + COMMA_FIX,
  '金額の言い換え': MONEY_FIX,
  '本文で先に書いた文': LEDGER_FIX,
  '囲みの中の印': '囲みの中の行（> のすぐ後ろ）を、番号・箇条書きの印・見出しの印・表の行・もう1つの > ・区切り線で始めた形（noteに貼ると囲みの枠だけが出て、中の文が消える）\u2192文は変えずに、行の頭だけを直す。番号（「1. 」「1) 」）は丸数字に替え、丸数字のすぐ後ろに本文を書く（「> 1. 手順」を「> \u2460手順」に）。「- 」「* 」「+ 」は「・」に替える。見出しの印（#）ともう1つの > は外す（見出しにしたい行は囲みの外に出す）。表として書いた行（| で区切った行と、|---| の線の行）は、線の行を消し、中身を1項目1行の「・」の行に書き直す。区切り線・コードの柵の行は消す。ここに返っていない行の |（式の |A| = |B| など、意味のある記号）は変えない・消さない・表の項目として書き直さない。表の印で返された行でも、式の意味を持つ |（絶対値など）はその行の文のまま残す：本当の表の行だけを「・」に書き直し、|---| の線の行を消してから、検査し直す（線の行が消えれば、式の行は返らなくなる）。囲みの外の行頭の「1. 」はそのままでよい',
  '囲みの中の番号の書き方': '囲みの中の番号を、丸数字のほかの書き方にした形（「> **\u2460文**」「> **\u2460**文」「> \u2460. 文」「> \u2460 文」「> (1) 文」「> １．文」「> 1.文」「> **1. 文**」「> \u2776文」）\u2192丸数字のすぐ後ろに本文を書く形にそろえる（「> \u2460文」「> \u2460**文**」。丸数字のあとに点・読点・かっこ・空白を置かない。太字にするなら丸数字は太字の印の外）。文は変えない。番号でない数の言い方（3.5時間・3、4日）は、そのままでよい',
  'イニシャルで呼ぶ人': '話し手以外の人を、英字1字（イニシャル）に「さん」などを付けて呼んだ形\u2192下書きで、その人を話し手から見た関係で言い直す。同じ関係の人が何人か出るときは、会った順や、その人がしたことを足して言い分ける。仮の名前や別の英字に替えない。その語が材料の目印・細部にあるときは、materials.json の材料も関係の言葉に直し、material_check を通し直してから話し直す',
 }.get(key, '') or LN_FIX.get(key, '')
# ---- 部品 8/13 ----
def _talk_json(name, need):
 import json
 from pathlib import Path
 for base in _up_dirs():
  if (base / name).exists():
   return json.loads((base / name).read_text(encoding='utf-8'))
 raise AssertionError(f'{name} が無い（{need}）')
def concept_number(name='concept_numbers.json', given=None):
 import json, re
 from pathlib import Path
 for file in (name, CONCEPT_BACK):
  for base in _up_dirs():
   if (base / file).exists():
    saved = json.loads((base / file).read_text(encoding='utf-8'))
    return re.sub(r'で$', '', (saved.get('picked') or '').strip()), saved.get('kind') or ''
 if given is not None:
  return re.sub(r'で$', '', str(given[0]).strip()), str(given[1])
 return None
CONCEPT_BACK = 'concept_back.json'
def concept_export():
 import hashlib, json
 got = concept_number()
 assert got is not None, 'コンセプトの数字の保存値がない（コンセプトを採用する前なら、この行は書かない）'
 text = json.dumps({'picked': got[0], 'kind': got[1]}, ensure_ascii=False, separators=(',', ':'))
 return f'コンセプトの数字：{hashlib.sha256(text.encode()).hexdigest()[:8]}:{text}'
def _handoff_value(line, head):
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
def concept_import(line):
 import hashlib, json
 from pathlib import Path
 sig, text = _handoff_value(line, 'コンセプトの数字')
 assert hashlib.sha256(text.encode()).hexdigest()[:8] == sig, '引き継ぎの「コンセプトの数字」の行が崩れている（前のチャットで concept_export をやり直し、その行を貼り直してもらう）'
 data = json.loads(text)
 Path(CONCEPT_BACK).write_text(json.dumps({'picked': data['picked'], 'kind': data['kind']}, ensure_ascii=False), encoding='utf-8')
 return data['picked'], data['kind']
def _cost(concept_phrase):
 return (lambda c, k: c if k == '金額' else '')(*(concept_number(given=concept_phrase) or ('', '')))
MONEY_AMT = r'(?:数|[0-9][0-9,]*(?:\.[0-9]+)?)(?:万|千)?(?:[0-9][0-9,]*)?円'
MONEY_COST = r'(?:[一-龥ァ-ヴー]{1,6}(?:代|費)|費用|料金)'
MONEY_TOTAL = r'(?:総額|合計|全部で|予算|出費)'
MONEY_HOLD = r'収ま|済[むみまん]|足り|そろ[うえい]|揃[うえい]|抑え|以内|止ま|とどま'
MONEY_FIX = '採用したコンセプトの数字の句のまま言うか、金額を言わずに中身で言う'
def _yen(amount):
 import re
 m = re.match(r'(数|[0-9][0-9,]*(?:\.[0-9]+)?)(万|千)?([0-9][0-9,]*)?円', amount)
 if not m or m.group(1) == '数':
  return None
 return int(float(m.group(1).replace(',', '')) * {'万': 10000, '千': 1000, None: 1}[m.group(2)] + (int(m.group(3).replace(',', '')) if m.group(3) and m.group(2) else 0))
def money_swaps(text, core):
 import re, unicodedata
 m = re.search(MONEY_AMT + '$', unicodedata.normalize('NFKC', core or ''))
 if not m:
  return []
 word, limit = unicodedata.normalize('NFKC', core)[:m.start()], _yen(m.group(0))
 near = re.compile('(' + MONEY_COST + '|' + MONEY_TOTAL + r')(?:は|が|も|を|で)?(' + MONEY_AMT + r'(?:(?:から|〜|~|-)' + MONEY_AMT + r')?)')
 plain = re.sub(r'[*>`#]', '', unicodedata.normalize('NFKC', text))
 plain = re.sub(r'(?<![。！？\n])\n(?!\n)', '', plain)
 out = []
 for s in re.findall(r'[^。！？\n]+', plain):
  if not re.search(MONEY_HOLD, s):
   continue
  for a in near.finditer(s):
   w, vals = a.group(1), [_yen(x) for x in re.findall(MONEY_AMT, a.group(2))]
   if w.endswith(word) or re.fullmatch(MONEY_TOTAL, w):
    if any(v is not None and limit is not None and v > limit for v in vals):
     out.append({'形': '別の数', '語': w, '文': s.strip()[:80]})
   elif limit in vals:
    out.append({'形': '別の語', '語': w, '文': s.strip()[:80]})
 return out
COUNT_WORDS = 'つ|個|選|ステップ|手順|か条|ヶ条|カ条|原則|法則|パターン|種類|ポイント|例|本|枚|着|品|冊|足|色|台|杯|皿|袋|箱|缶|通'
AHEAD_FIX = '数を先に言う章を3章までにする。残すのは、章題で数を言った章と、コンセプトの数をまとめて見せる章。ほかの章は、数を言わずに並べる'
AHEAD_FIX_TITLE = '章題で数を言う章が4章以上ある。本文では直せない。章構成に戻って、章題を直す'
def count_ahead(body, near=4):
 import re, unicodedata
 num = r'(?<![0-9.])(?:[2-9]|1[0-9]|[二三四五六七八九十])\s*(?:' + COUNT_WORDS + r')(?!目|[0-9]|り)'
 item = r'^>?\s*(?:・|[0-9]+[.．、]|[\u2460-\u2473])'
 value = lambda t: int(t) if t.isdigit() else '一二三四五六七八九十'.index(t) + 1
 out = {}
 for chap in re.split(r'^(?=## )', unicodedata.normalize('NFKC', body), flags=re.M):
  head = re.match(r'## 第([0-9]+)章[^\n]*', chap)
  if not head:
   continue
  hits = ['章題'] if re.search(num, head.group(0)) else []
  lines = [line for line in chap.split('\n')[1:] if line.strip()]
  for i, line in enumerate(lines):
   if line.startswith('#') or re.match(item, line.strip()):
    continue
   for x in re.finditer(num, line):
    if re.search(r'(?:この|その|あの|これら|それら|ここまでの|さっきの|上の|全部の)$', line[max(0, x.start() - 6):x.start()]):
     continue
    start = next((j for j in range(i + 1, min(len(lines), i + 1 + near)) if re.match(item, lines[j].strip())), None)
    if start is None:
     continue
    count, j = 0, start
    while j < len(lines) and (re.match(item, lines[j].strip()) or lines[j].strip().startswith('>')):
     count += bool(re.match(item, lines[j].strip()))
     j += 1
    if count >= max(2, value(re.match(r'[0-9]+|[一二三四五六七八九十]', x.group(0)).group(0))):
     hits.append(line.strip()[:40])
  if hits:
   out[int(head.group(1))] = hits
 return out
def ahead_checks(body):
 got = count_ahead(body)
 if len(got) < 4:
  return {}
 titles = sum('章題' in v for v in got.values())
 return {'数を先に言う章が多い': got, '直し方': {'数を先に言う章が多い': AHEAD_FIX_TITLE if titles >= 4 else AHEAD_FIX}}
LEDGER = 'talk_ledger.json'
NO_TALK_SECTION = '特典のご案内'
LEDGER_FIX = 'この文は、本文で先に書いて下書きに写したもの。下書きと本文を同じ文にそろえても消えない。その所を下書きで話し直し、話し直した言葉を整えて、本文のその文と入れ替える'
def _flat(text):
 import re, unicodedata
 return re.sub(r'[\s*_`>#、。，．！？!?\u2026・「」『』（）()\[\]【】:：\u2192\u2193\u2705\u2460-\u2473\-\u2500\u2015]', '', unicodedata.normalize('NFKC', text))
def _body_units(body, skip=(), boxes=False):
 import re
 out, buf, cut = [], [], False
 def flush():
  if buf:
   out.extend((buf[0][0], s) for s in re.findall(r'[^。！？!?]+[。！？!?]', ''.join(t for _, t in buf)))
   buf.clear()
 for n, line in enumerate(body.split('\n'), 1):
  if re.match(r'^#{1,3} ', line):
   flush()
   cut = any(s in line for s in skip)
   continue
  p = line.strip()
  if cut:
   continue
  if not p or p.startswith('>') or re.match(r'^(?:・|[\u2460-\u2473]|[0-9]+[.．、]|\u2705|\u2193|\u2192|-\s)', p):
   flush()
   if boxes and (p.startswith('>') or re.match(r'^(?:・|[\u2460-\u2473]|[0-9]+[.．、])', p)):
    out.append((n, p))
   continue
  buf.append((n, p))
 flush()
 return out
def _talk_dir(talk_path):
 from pathlib import Path
 p = Path(talk_path)
 if not p.exists() and not p.is_absolute():
  p = next((base / talk_path for base in _up_dirs()[1:] if (base / talk_path).exists()), p)
 return p if p.is_dir() else p.parent
def _ledger(talk_path, body=None, skip=()):
 import json
 folder = _talk_dir(talk_path)
 if not folder.is_dir():
  return []
 store = folder.parent / LEDGER
 try:
  book = json.loads(store.read_text(encoding='utf-8'))
 except Exception:
  book = {}
 mine = book.setdefault(folder.name, {})
 seen, ledger = mine.setdefault('控え', {}), mine.setdefault('台帳', {})
 now = {f.name: _flat(f.read_text(encoding='utf-8')) for f in sorted(folder.glob('*.md'))}
 for name, text in now.items():
  if not seen.get(name) or seen[name][-1] != text:
   seen.setdefault(name, []).append(text)
 talk = '|'.join(now.values())
 hits = [{'本文で先に書いた文': s, '直し方': LEDGER_FIX} for f, s in ledger.items() if f in talk]
 if body is not None:
  for _, u in _body_units(body, tuple(skip) + (NO_TALK_SECTION,), boxes=True):
   f = _flat(u)
   if len(f) >= 10 and f not in ledger and f not in talk and f[:-3] not in talk and not any(f in v or f[:-3] in v for vs in seen.values() for v in vs):
    ledger[f] = u.strip()
 try:
  store.write_text(json.dumps(book, ensure_ascii=False), encoding='utf-8')
 except Exception:
  pass
 return hits
WORK_MARK = 'open_work.json'
def _work_step(kind=None, opening=False):
 import json, secrets, time
 from pathlib import Path
 p = Path.cwd() / WORK_MARK
 try:
  work = json.loads(p.read_text(encoding='utf-8'))
 except Exception:
  work = None
 if not isinstance(work, dict) or not work.get('合言葉'):
  work = {'開いた': time.time(), '合言葉': secrets.token_hex(8), '進み': 0, '状態': '開いている'}
 elif opening and work.get('状態') == '閉じた':
  work.update({'状態': '開いている', '開いた': time.time(), '戻した回数': 0})
  work.pop('戻した時の進み', None)
 if work.get('状態') != '閉じた':
  if kind:
   work['種別'] = kind
  work['進んだ'] = time.time()
  work['進み'] = int(work.get('進み') or 0) + 1
  work.pop('聞く', None)
  try:
   p.write_text(json.dumps(work, ensure_ascii=False), encoding='utf-8')
  except Exception:
   return
 print('作業の印：' + work['合言葉'])
# ---- 部品 9/13 ----
def _body_print(text):
 import hashlib
 return hashlib.sha256((text or '').strip().encode('utf-8')).hexdigest()
def _work_close(body=None):
 import json, time
 from pathlib import Path
 p = Path.cwd() / WORK_MARK
 try:
  work = json.loads(p.read_text(encoding='utf-8'))
  work.update({'状態': '閉じた', '閉じた': time.time()})
  if body is not None:
   work['本文の指紋'] = _body_print(body)
  p.write_text(json.dumps(work, ensure_ascii=False), encoding='utf-8')
 except Exception:
  pass
BODY_OUT_FILE = '有料note本文.md'
BODY_OUT_ASK = 'この本文で進めますか？'
BODY_OUT_SCREEN = ('本文を{place} に保存しました。開いて読んでください。\n\n' + BODY_OUT_ASK + '\n\n1. この本文で進める\n2. 修正する\n\n'
     + BODY_OUT_ASK + '\n番号で回答してください。')
BODY_OUT_FIXED = '{names}を直しました。\n'
def body_out(fixed=None, draft='draft.md'):
 import json, re, unicodedata
 from pathlib import Path
 here = Path.cwd()
 try:
  work = json.loads((here / WORK_MARK).read_text(encoding='utf-8'))
 except Exception:
  work = {}
 work = work if isinstance(work, dict) else {}
 try:
  text = (here / draft).read_text(encoding='utf-8')
 except Exception:
  text = None
 if work.get('状態') != '閉じた' or work.get('種別', '有料note') != '有料note' or not work.get('本文の指紋'):
  return {'書いていない': '最後の全文検査（run_text_checks）が通っていない', '直し方': 'run_text_checks を最後まで通してから、body_out() を呼び直す'}
 if text is None or _body_print(text) != work['本文の指紋']:
  return {'書いていない': '最後の全文検査のあとで本文が変わっている', '直し方': draft + ' で run_text_checks をもう一度通してから、body_out() を呼び直す'}
 norm = lambda t: re.sub(r'[\s\u3000]', '', unicodedata.normalize('NFKC', t or ''))
 heads = [norm(l[3:]) for l in text.split('\n') if l.startswith('## ')]
 names = [fixed] if isinstance(fixed, str) else list(fixed or [])
 bad = [x for x in names if not any(norm(x) == h or (re.fullmatch(r'第[0-9]+章', norm(x)) and h.startswith(norm(x))) for h in heads)]
 assert not bad, {'下書きファイルの見出しに無い章の名前': bad, '直し方': draft + ' の「## 」の見出しにある名前（「第2章」か見出しのまま）で渡す'}
 (here / BODY_OUT_FILE).write_text(text, encoding='utf-8')
 place = ('作業中/' + here.name + '/' if here.parent.name == '作業中' else here.name + '/') + BODY_OUT_FILE
 return (BODY_OUT_FIXED.format(names='・'.join(names)) if names else '') + BODY_OUT_SCREEN.format(place=place)
GO_WORDS = r'(?:[0-9]+|進めて|すすめて|続けて|つづけて|お願いします|おねがいします|はい|OK|ください|下さい)'
GO = re.compile(r'(?:' + GO_WORDS + r'|[でをにはもとねよ])+')
BODY_MAX_BACK = 6
BODY_SCREEN = {'有料note': '本文の続きを作ります。準備ができたら1を押してください。\n\n1. 続きを作る',
    '無料note': '本文の続きを作ります。準備ができたら1を押してください。\n\n1. 続きを作る',
    'セールスレター': 'セールスレターの続きを作ります。準備ができたら1を押してください。\n\n1. 続きを作る'}
BODY_NEXT = {'戻す': '作業フォルダが見つからない。引き継ぎの文から戻す（材料は material_import、数字は concept_import）。なかった所から作り直さない',
    '答える': '進める合図ではない。続きを始めず、入力にふつうに答える',
    '材料': '材料を集めて割り当てる所から続ける（30「2. 書く」の最初）',
    '下書き': 'まだ下書きのない見出しを、talk_plan の指示のとおりに話して保存する（保存した下書きは話し直さない）。全部そろったら talk_checks',
    '整える': 'talk_checks が空かを確かめてから、まだ整えていない見出しを talk_shape() のとおりに整えて draft.md に追記する',
    '検査': '全文で part_checks を実行し、返ったものを fix_part で直す（30「2. 書く」の3）。空になったら全文検査',
    '書く': '書きかけの所から続け、出す前の検査（run_text_checks）まで通す',
    '出す': '最後の検査は通っている。出してから、採用の画面を出す'}
def is_go(text):
 import unicodedata
 t = re.sub(r'[\s。、，．,.！？!?「」『』（）()・\u2026〜~\-]', '', unicodedata.normalize('NFKC', text or ''))
 t = re.sub(r'(?i)ok', 'OK', t)
 return 0 < len(t) <= 12 and bool(GO.fullmatch(t)) and bool(re.search(GO_WORDS, t))
def body_step(said=None, kind='有料note'):
 import json
 from pathlib import Path
 here = Path.cwd()
 try:
  work = json.loads((here / WORK_MARK).read_text(encoding='utf-8'))
 except Exception:
  work = {}
 work = work if isinstance(work, dict) else {}
 go = said is None or is_go(said) or bool(work.get('聞く'))
 if not go:
  return {'続ける': False, '最初にすること': BODY_NEXT['答える'], '画面': None}
 talk = here / TALK_DIRS.get(kind, 'talk')
 if not any((here / f).exists() for f in (WORK_MARK, 'lead_plan.json', 'materials.json')) and not talk.is_dir():
  return {'続ける': True, '最初にすること': BODY_NEXT['戻す'], '画面': None}
 norm = lambda t: re.sub(r'\s', '', t).translate(str.maketrans('０１２３４５６７８９', '0123456789'))
 try:
  plan = list(json.loads((here / 'lead_plan.json').read_text(encoding='utf-8')).get(kind, {}).get('plan', {}))
 except Exception:
  plan = []
 if work.get('状態') == '閉じた' and work.get('種別', kind) == kind:
  step = '出す'
 elif kind == 'セールスレター':
  step = '書く'
 elif kind == '有料note' and not (here / 'materials.json').exists():
  step = '材料'
 else:
  said_files = [norm(f.stem).lstrip('0123456789_') for f in talk.glob('*.md')] if talk.is_dir() else []
  draft = (here / 'draft.md').read_text(encoding='utf-8') if kind == '有料note' and (here / 'draft.md').exists() else ''
  heads = [norm(l[3:]) for l in draft.split('\n') if l.startswith('## ')]
  if not plan or any(not any(f == norm(k) or f.startswith(norm(k)) for f in said_files) for k in plan):
   step = '下書き'
  elif kind == '有料note' and any(not any(h.startswith(norm(k)) for h in heads) for k in plan):
   step = '整える'
  else:
   step = '検査'
 screen = None
 if step != '出す' and said is None:
  try:
   hook = any(line.strip() for line in (here / 'stop_guard.log').read_text(encoding='utf-8').splitlines())
  except Exception:
   hook = False
  back = int(work.get('戻した回数') or 0)
  if not hook or back >= BODY_MAX_BACK or work.get('戻した時の進み') == work.get('進み'):
   screen = BODY_SCREEN.get(kind, BODY_SCREEN['有料note'])
 return {'続ける': True, '最初にすること': BODY_NEXT[step], '画面': screen}
def talk_plan(kind, section=None, content=None, store='lead_plan.json'):
 import re
 _work_step(kind, opening=True)
 if section is not None:
  return _talk_plan_one(kind, section, content, store)
 assert content is None or isinstance(content, dict), ('見出しを渡さないときは、content= に {見出しの名前: 話すこと} の辞書を入れる',)
 norm = lambda t: re.sub(r'\s', '', t).translate(str.maketrans('０１２３４５６７８９', '0123456789'))
 plan = _talk_json(store, '書く前に run_lead_plan を実行する').get(kind, {}).get('plan', {})
 given = content or {}
 return {key: _talk_plan_one(kind, key, next((v for k, v in given.items() if norm(k) == norm(key) or norm(k).startswith(norm(key))), None), store) for key in plan}
def _talk_plan_one(kind, section, content, store):
 import re
 sp = _talk_json('speaker_adopted.json', '話し手を採用してから')
 con = _talk_json('concept_adopted.json', 'コンセプトを採用してから')
 reader = (con.get('record') or {}).get('対象読者') or (con.get('concept') or {}).get('target', '')
 plan = _talk_json(store, '書く前に run_lead_plan を実行する').get(kind, {}).get('plan', {})
 norm = lambda t: re.sub(r'\s', '', t).translate(str.maketrans('０１２３４５６７８９', '0123456789'))
 key = next((k for k in plan if norm(k) == norm(section) or norm(section).startswith(norm(k))), None)
 step = plan.get(key, {}) if key else {}
 if content is None:
  mp = _talk_json('material_plan.json', 'material_plan を先に実行する')['plan']
  mats = {m['id']: m for m in _talk_json('materials.json', '集めた材料を書く')['materials']}
  chap = next((c for c in mp if norm(c['見出し']).startswith(norm(section)) or norm(section).startswith('第%d章' % c['章'])), None)
  if chap:
   content = chap['見出し'] + '\n' + '\n'.join(
    '### ' + s['名前'] + '：' + '／'.join(mats[i]['中身'] + '（' + '、'.join(mats[i].get('細部', [])) + '）' for i in s['材料'] if i in mats)
    for s in chap['小見出し'])
  else:
   assert content, ('この見出しには材料の割り当てがない。content= に、採用した構成のこの見出しで話すこと（要点・具体例・数）を入れる', section)
 order = ''.join(f'\n{label}：{step[name]}' for label, name in (('最初に話すこと', '入り方の書き方'), ('話す順', '運び方'), ('最後に話すこと', '締め方')) if step.get(name))
 return (f"あなたは{sp.get('名前', '話し手')}（{sp.get('紹介', '')}。一人称は「{sp.get('一人称', '私')}」）です。これから、自分のnoteを読んでくれる人に向けて、下の内容を声で話して録音します。聞いているのは{reader}で、いま困っています。1人の相手に向かって、ていねいに、でもふだんの話し方で話します。\n\n"
   '話した言葉を、そのまま文字に起こしてください。文章を書くのではありません。あとで記事の形に整えるので、読みやすさ・改行・箇条書き・かっこの強調はいりません。最初の行に「## 」と章の名前、小見出しは「### 」と小見出しの名前だけを行に書いて、その下に話した言葉を続けてください。\n\n'
   '話すときは、次のとおりにします。\n'
   '・挨拶、名乗り、いま何をしているか、録音していること、には触れない。最初の一言から中身を話す。\n'
   '・語尾は、です・ますで話す。相手に聞くとき、自分の気持ちがそのまま出たときだけ、くだけてよい。\n'
   '・頭に浮かんだ順に話す。うまくまとめようとしない。言いかけて言い直してもいい。\n'
   '・物や出来事は、ふだんその名前で呼んでいる言葉で言う。別の物にたとえて呼ばない。たとえ話をしたくなったら、たとえずに、実際に何が起きるかを言う。人のことも、立場や向きを表す名詞にまとめず、だれが・どう思う・どうする、と言う。\n'
   '・自分以外の人は、名前でも、英字1字やイニシャルでも呼ばない（下の「話す内容」にそう書いてあっても同じ）。自分から見た関係で言う。同じ関係の人が何人か出るときは、会った順や、その人がしたことを足して言い分ける。\n'
   '・ふだん口にする言葉は、漢字の言葉でもそのまま使う。止めるのは、その場で作った名前だけ。長い説明を名詞の前にかぶせて1つの名前にしたり、言葉をつなげて新しい呼び名を作ったりしない。\n'
   '・下の「話す内容」に書いてある言葉は、言い換えずにそのまま口に出す。書いてあることは、1つも抜かさず全部話す。\n'
   '・理由を言うときは、「だから」「なので」「だって」と口で言うとおりに言う。1つの話は、短く言い切って並べず、息が続くところまで1文で話す。ただし、いくつかの物や手順を並べて挙げる所だけは、何を並べるかを先に言ってから、1つずつ区切って言う（「・」や番号の印は付けない）。並べ終わったら、新しい文で続ける（並べた物を「〜の3つを」「〜という」「〜みたいな」で受けて、同じ文を続けない）。相手にそのまま使ってもらうセリフや文面の見本を言ったあとは、新しい文で続ける（見本を「〜くらいの」「〜みたいな」「〜と返す」で受けて、同じ文を続けない）。\n'
   '・相手が言い返しそうなことは、自分の口で先に言ってから答える。\n'
   '・言い切れることは言い切る。「と思う」を付けるのは、本当に言い切れない所だけ。\n'
   '・口ぐせを足して話し言葉らしく見せない。同じ言い出しや同じ終わり方を何度も使わない。\n'
   '・かっこいい一言で締めない。話が終わったら、次の話に移る。\n\n'
   f'話す内容（この順に全部話す。書いてある言葉はそのまま使う。足さない・減らさない）：\n{content}{order}\n\n'
   '長さは、この章の目安の字数の1.1倍くらい（整えるときに言い直しを削るので、少し多めに話す）。')
# ---- 部品 10/13 ----
SHAPE_SECTIONS = '## まとまりの作り方（有料note本文・無料note本文・セールスレター・文章形式の特典）\n\n空行と改行は、行数を合わせるためではなく、意味の切れ目を見せるために入れる。\n\n**空行（まとまりの区切り）**\n\n- 文が終わったら空行を入れる。1つのまとまりは1文を基本にする。1行で終わる短い文どうしは、同じ話なら空行なしで2〜3行まで続けてよい。\n- 2行以上にわたる文は、ほかの文と同じまとまりに入れない（前にも後ろにも別の文を付けない。コードの`複数行の文と別の文`）。\n- 1文は1〜3行を基本にし、4行までは1つのまとまりにする。読点の所で折って4行に収まらない文（100字を超える文に多い）は、ここで短く書き換えず、下書きで2つの文に話し直す（コードの`長すぎる塊`・`長すぎる一文（話し直す）`）。\n- **文の途中に空行を入れない。**読点で終わる行のあとも同じ（主語のあと・前置きや主題のあと・条件や理由を言い終えた行のあと・「〜て、」のあと・並べている物の間のどこにも入れない）。「」のセリフの前後も同じで、前の行が読点で終わっているとき、セリフのあとに「と〜」「という〜」「みたいな〜」が続くときは、空行を入れずに同じまとまりに置く（コードの`文の途中の空行`・`短い受けの前の空行`）。引用のあとの行が「と」で始まり、受けか新しい文か決められない所（`引用のあとの空行`）は、`join_blanks`では外れない。返った`直し方`のとおり、空行を入れずにつなぐか、引用を囲みに入れる（決められない所で囲みにするときは、囲みの前後に空行を入れる）。\n- 文の終わりのほかに空行を入れてよいのは、つなぎの言葉だけの行のあとだけ（「でも、」「だから、」「ただ、」「そのうえで、」）。つなぎの言葉に主語を付けた行（「なのでこのnoteは、」）は、ここに入らない。セールスレターの前置きの一言＋空行は、今のとおり使ってよい。つなぎの言葉だけの行のあとに置くのは地の文だけで、囲みは置かない（`囲みをまたぐ文`）。\n- 文の途中でセリフ・文面を立てて見せたいときは、空行ではなく囲みにする（「noteで装飾になる印」の「囲みの前後」）。囲みの前は読点で終わる行でよいが、囲みのあとは新しい文で始める。セリフのあとが受け（「と返す」「くらいの」）で続くなら、囲みにせず、空行を入れずに同じまとまりに置く。\n- 「」は、開いたのと同じまとまりの中で閉じる（セリフの途中に空行を入れない。コードの`閉じていない「」`）。\n- 別の話（自己紹介の一言と経験の話など）は同じまとまりに入れない。\n\n**行の中の改行**\n\n- 1行は25字前後まで（目安は15〜25字）。26字以上の行は、10行に1行まで（コードの`長い行が多い`）。長い文は、まず読点の所で折る。読点をまたいで1行に入れるのは、合わせて25字くらいまでのときだけ。読点が無ければ、主語・主題・目的語のあと（「〜は」「〜が」「〜を」「〜に」）で折る。30字（囲みの文は28字）は止まる上限で、目安ではない。上限まで詰めて書かない（コードの`長い行`。行末の読点は数えない）。文の最後の行に短い述語だけが落ちるときは、もっと前で折り直して、述語を前の語と同じ行に置く。並べた語のあいだの読点（「〜、とか、〜」）では折らない。\n- 人の主語（うち・私・彼・彼女・母・友達・知り合い・先輩など、書き手や登場人物）だけの行を作らない。「うち、」「うちは、」「私も、」「彼が、」「それから彼女は、」「さっきの先輩も、」で行を終えず、次の行の頭とつなぐ。つないで30字を超えるときは、主語のあとではなく、読点の所か、目的語のあと（「〜を」「〜に」）、「」の閉じのあとで折る（コードの`人の主語だけの行`）。「電話だと押し切られそうな人は、」のように、どんな人の話かを立てる行は、そのままでよい。\n- 読点のある行は、読点のすぐあとに次の節の頭を数文字だけ残して折らない。読点の所で折り、その語は次の行の頭へ送る。\n- 読点の所で折ったときの行末の読点は、付けたままにする（下書きで読点のある所で折ったら、行末に読点を残す。コードの`行末の読点を外した`）。読点を減らすときは、行の途中の読点を取る。\n- 1行で終わる文に、折るための読点を足さない（主題のあとの読点は、そこで行を折るときだけ）。\n- 文の最後の行を、5字以下の述語だけにしない（「〜時間で／いいです。」）。前の行につなげる（コードの`述語だけの行`。文の囲みも同じ）。並べる「とか」は付いている語と同じ行に置き、行の頭にしない（コードの`行の頭の「とか」`）。\n- 一語の中、数値と単位、「〜の〜」でつながる名詞のまとまりの途中では折らない。\n- 「」のセリフは、28字までなら中の句点でも折らず、1行にそのまま置く（コードの`「」の途中の改行`）。それより長いセリフは、中の句点か読点で折る。\n- 行の途中に「」が入って長くなるときは、「」の閉じで行を終え、受けの「と〜」「という〜」を次の行の頭に置く。\n- 接続詞（「でも、」「ただ、」「そして、」）を1行に置くかは、続くまとまりの行数で決める（コードの`接続詞の置き方`）。続くのが1〜2行（囲みの一文を含む）なら、接続詞だけを1行に置いて空行を入れるのを基本にする（1行に収まる短い問いや一文の頭の「では、」などは、そのままでよい）。続くのが3行のまとまりなら、接続詞を1行にせず、そのまとまりの最初の行の頭に付ける。ただし、最初の行に読点があるとき（行末の読点も含む）は、接続詞だけを1行に置く。付けて1行が長くなりすぎるなら、最初の行を組み直す。\n\n**囲みと地の文の割合**\n\n- 有料note・無料note：地の文を、囲み・番号付きの手順・小見出しを挟まずに12文以上続けない（コードの`囲みのない地の文が続く`）。セールスレターは、地の文のまとまりを7つ以上続けない（今のまま）。続きそうなら、小見出しを立てるか、並べている物を囲みに出す。囲みにする文が無い所で、体験談の途中の文や人から聞いた話の文を囲みにして数を合わせない（コードの`一文の囲みが多い`）。囲みにするのは本文のその一文そのもので、直前の文を言い換えた一文を足して囲みにしない（コードの候補`囲みの言い直し`）。\n- 同じ見せ方を続けて並べず、行の長さや終わり方を一定にそろえない。\n\n## noteで装飾になる印（有料note本文・無料note本文・セールスレター）\n\nコピー欄の本文に次の印を付けて書く。購入者がnoteの本文の欄に書式なしで貼ると、印が見出し・太字などに変わり、印そのものは消える（普通に貼ると印が残る。貼り方の案内は`01_共通の決まり.md`の「長文の表示」）。文章形式の特典（PDFにするもの）には付けない。\n\n| 印 | noteでの形 | 使う所 |\n|---|---|---|\n| 行頭に`## ` | 大見出し | 章の見出し（`## 第1章\u3000章題`）、はじめに・特典のご案内・おわりに、無料noteとセールスレターの見出し |\n| 行頭に`### ` | 小見出し | 章の中の小見出し |\n| `**`で挟む（記号は印の外。下の「太字の印の内側」） | 太字 | 下の「太字」のとおり |\n| 行頭に`> `（囲みの中の行すべてに付ける） | 囲み（引用の形。背景色の付いた枠） | 下の「囲み」のとおり。流れ・手順・箇条書き・強調したい一文を、本文から浮かせて見せる所。囲みの中の行は文字か太字で始め、ほかの印を重ねない（下の「囲みの中で使わない印」） |\n| 行頭に`- ` | 箇条書き | 使わない。並べて見せるものは囲みの中に「・」で入れる（下の「囲み」）。まとめは、口調に合えば「・」の代わりに\u2705にしてよい |\n| 行頭に`1. ` | 番号付きの手順 | 順番どおりに行う手順・流れ。囲みの外の行頭にだけ書く（囲みの`> `と重ねない。囲みの中で番号を見せるときは丸数字\u2460\u2461\u2462） |\n| `---`だけの行 | 区切り線 | 使わない（区切りは大見出しで作る。文字の行のすぐ下にあると、上の行が大見出しになる） |\n\n売れているnoteの装飾の使い方に合わせる。\n\n- 太字：段落の結論の文を、1〜3行まるごと太くする（印の置き方は下の「太字の印の内側」）。読者が覚えて帰る一文・言い切り・決めた行動・数字の入った結論。文中の語句だけを太くするのは、「」付きの語が要の所に限る。頻度は、小見出し（`### `）1つにつき多くて1か所にし、太字の無い小見出しがあってよい。1本の合計は小見出しの数の半分までを目安にする（15,000字で小見出し35なら、太字は15か所前後まで）。全てのまとまりに付けない。有料note・無料noteでは4行以上の塊を全部太字にしない。見出しの中は太字にしない（囲みの中は、要の語か結論の文を太字にしてよい。囲みの中の太字は太字の数に入れない）。セールスレターは別で、`33_特典とセールスレター.md`の「強い言葉と見せ方」に従う（小見出しごとの上限・合計の上限・4行以上続く太字の制限は当てない。地の文のまとまりの半分以上は太くしない）。\n- 囲み：**視覚的に見せたい所・箇条書き・強調したい所**に使う。使い方は次の4つ。\n  1. 流れ・段階・手順を縦に並べる：各行に`> `を付け、項目と項目の間に`> \u2193`の行を挟む（`> 認知`／`> \u2193`／`> 興味`／`> \u2193`／`> 信頼`／`> \u2193`／`> 購入`）。項目は太字にしてよい。順番の番号を見せたいときは、行の頭に丸数字を付け、すぐ後ろに本文を書く（`> \u2460**材料を量る**`／`> \u2461**混ぜる**`／`> \u2462**焼く**`。丸数字のあとに点・読点・かっこ・空白を置かない。`> 1. `・`> (1) `・`> １．`とは書かない）。\n  2. 箇条書き：`> ・ノウハウを伝える場所`のように、`> `の後ろに「・」を付けて1項目1行で並べる（3〜6項目。7つ以上なら分ける。セールスレターの悩み・理想の未来は5〜7項目を一つの囲みにしてよい）。項目は太字にしてよい。並べるのは、読者の状況・選択肢・手元で見ながら使う項目・節のまとめ（`03_AI感を消す文章ルール.md`の3.1）。\n  **並べて挙げるものは地の文に流さず、必ず囲みに出す**：同じ種類のもの（例の言葉・反応・気持ち・NGの要素・手順・段階）を3つ以上挙げる所は、一文の中に「」を続けたり「、」でつないだりせず、囲みの「・」（順番があれば、上の1の\u2193か丸数字）で1項目1行にする。1行ずつ空行で区切って並べるのもやめ、囲みにまとめる。囲みの前の文で何を並べるかを言い切り、囲みのあとは新しい文で始める。2つまでの並びと、話の流れで一度に言う場面描写の並び（時刻と回数を重ねる所など）は地の文のままでよい。\n  3. 強調したい一文：その節の結論・要点・言い切りを1〜3行で囲みに入れる。章の結論の囲みでは、要の語か文全体を太字にする。話の途中で要の一文を浮かせる囲みは、太字なしでよい（`> **価値観の表明**です`／`> **全員に好かれる必要はない。むしろハッキリ嫌われる相手をつくる**`）。前後の本文から囲みへ自然につなぐ（説明の流れの中で結論の位置に置く）。**つなぎの句を決まり文句にしない**：囲みの直前の行・直後の行の言い方を章ごとに変え、同じ前置き（「ここで〜なのは、」など）を2章以上で使わない。囲みのあとは新しい文で始め、受け（「ということです。」など）で続けない。前置きなしで囲みだけ置く章があってよい。**有料noteでは各章に必ず1つ**、その章の結論の一文をこの形にする（置く小見出しは`30_有料note本文.md`の章の表で決める）。太字だけで済ませない。\n  4. 補足の一言・読者の心の声・ツッコミ（1〜3行）。\n  頻度は、有料noteでは各章に1つ以上（結論の一文の囲みを含む）にし、囲みの無い章を作らない。無料noteでは見出しごとに必ず入れず、流れ・箇条書き・強調・補足で見せたい所にだけ置く。有料noteと無料noteでは、章の結論の囲み（太字）は章に1つ。強調の一文（太字なし）と補足（\u2462\u2463）は、地の文が12文以上続かないように置く（「まとまりの作り方」）。流れ・箇条書き（\u2460\u2461）はこの上限に数えず、並べるものがある所には全部置く。囲みどうしは地の文をはさんで連続させない。セールスレターでは、根拠・例を並べる所を割り当てた見せ方の形（囲みの箇条・比べる囲み・一問一答の答えなど）で囲みにし、こんな人に読んでほしい・おすすめしない人・【注意】の箇条も囲みにする（見出し1つに1か所の上限は当てない。囲みどうしは地の文をはさんで連続させない）。**読者がそのまま使うセリフ・文面の見本は囲みに入れる**（「」は付けたまま。「・」は付けない）。見本を囲みで見せるときは、「」を付けた見本だけを囲みに入れる（そのときは、受けの「と聞き返します」「くらいで足ります」を同じ囲みに入れず、囲みのあとを新しい文で始める）。母が言った・私が返した、というやりとりの描写は、囲みにせず「」の会話として地の文に書く。有料note・無料noteでは、「」だけの行を3つ以上並べる所は囲みに入れる（セールスレターで「」の声を重ねる見せ方を割り当てられた所は、今のとおり囲みにせず1行ずつ並べる）。囲みの中の行は`> `を1行ずつに付け、囲みの中に空行を入れない（空行で囲みが分かれる）。例を3つ以上並べるときは、「・」を付けて1項目1行。読者がそのまま使う1つのセリフ・1つの文面は、「・」を付けずに囲みに入れる。4行を超える文の囲みは、要の1〜3行だけを囲みに残し、残りを言葉を変えずに地の文へ出す（囲みに残すのは文の終わりまで。囲みの最後の行を読点で終えない）。\n  **囲みの前後**：囲みには、それだけで読める中身を入れる。1つの文の途中を囲みに切り出さない（コードの`囲みをまたぐ文`）。\n  - 箇条（「・」）・流れ（\u2193）・丸数字の囲みの前の文は、言い切る（「〜は次の3つです。」）。「〜は、」「〜て、」「〜のに」で止めたまま囲みに入らない。\n  - どの囲みでも、囲みのあとの地の文は、新しい文で始める。囲みの中身を受ける言葉（「の3つを」「という関係は」「っていう順番が」「みたいな時期です」「になっていないか」）で始めない。セリフ・文面の見本の囲みのあとも同じで、「と返す」「くらいの長さです」「みたいな形です」で受けない。\n  - 続けてよいのは、囲みの前だけ。強調の一文の囲みと、読者がそのまま使うセリフ・文面の見本の囲み（「」付き）は、読点で終わる行（「先に言い切ってしまうと、」「たとえば結婚を聞かれたら、」）のあとに置いてよい（文は囲みの中で終える）。つなぎの言葉だけの行（「だから」「たとえば、」「でも、」）のあとには、どの囲みも置かない。囲みのあとは続けない（セリフの囲みのあとも、「こう返す、と決めておきます。」のように新しい文で始める）。囲みの最後の行を読点で終えない。\n  - 箇条の項目を「〜とか」「〜も」「〜たり」でそろえない（文の途中を切り出した形。コードの`文の続きの箇条`）。\n  - 独立して見せる40字以上の「」は、読者が使う文面でも、人が言った長い言葉でも、囲みに入れる（「」は付けたまま。長い「」を地の文に置くと塊に見えるため。表示の決まり。コードの`長い「」`）。\n  **囲みの中の組み方**：\n  - 囲みに入れるのは、見せたい中身だけ。囲みの最初の行を「なので、」「だから、」「そこで、」で始めない。**つなぎの言葉で始まる文は、そのままでは囲みにしない**（つなぎの言葉だけを囲みの前の行に出して、残りを囲みにするのもやめる。地の文に置き、見せたいなら太字にする。コードの`囲みの頭の接続詞`・`囲みをまたぐ文`）。人の声や強調の一文の囲みでも、囲みの中の行を、受け（「と笑っていました」「という」「って」「くらいで」「のように」）で始めない。受けは前の行に続け、収まらなければ囲みにせず地の文に置く（コードの`囲みをまたぐ文`）。\n  - 箇条（「・」）や丸数字の囲みに、前置きの文を入れない。前置きは言葉を変えずに囲みの前の地の文へ移す（【 】の見出しの行は入れてよい。コードの`囲みの中の前置き`）。\n  - 1つの文を途中で切って箇条の項目にしない。2つの物を「AでもいいしBでもいい」と言っている文は、囲みにせず地の文のままにする（コードの`文の続きの箇条`）。\n  - 箇条・丸数字の1項目は1行に書く（長くても折らない。画面が自動で折る）。40字を超える項目だけ、読点か「」の前で折ってよい。\n  - 強調の一文の囲みは1〜3行。行の折り方は地の文と同じ。\n  - 囲みの中身を指して言う一言は、言葉を変えずに囲みのあとの地の文へ移す。\n- 見出しの文言には、読者に向けた目印の【】を付けてよい（例：【最重要】【警告】【購入特典】）。章ごとに一律に付けず、要の章・注意・特典に限る。\n- 太字の印の内側：印の内側の最初と最後に、かぎかっこ・句点・読点・！・？・かっこを置かない。記号は印の外に出す（\u25cb`「**まだ早い**」と言った。`／\u25cb`**ここまで太字**。`／\u00d7`**「まだ早い」**`／\u00d7`**ここまで太字。**`）。内側に記号があると太字にならず、`**`が記事にそのまま出る。\n- 使わない印：表（`|`）、`*`一つで挟む・`_`・`~~`・`####`以上の見出し・HTMLのタグ。noteで装飾にならず、記号が残るか、記号ごと消える。\n- 囲みの中で使わない印：`> `のすぐ後ろを、番号（`1. `・`1) `）、箇条書きの印（`- `・`* `・`+ `）、見出しの印（`# `・`## `・`### `）、表（`|`で区切った行と`|---|`の線の行）、もう1つの`>`、コードの柵（バッククォート3つ）、区切り線（`---`）で始めない。noteの囲みに入るのは文字と太字だけで、囲みにほかの印を重ねると、囲みの枠だけが出て中の文が消える。番号を見せるなら丸数字（`> \u2460`）、並べるなら「・」（`> ・`）にする（コードの`囲みの中の印`）。囲みの中の番号の書き方は、丸数字のすぐ後ろに本文の1つだけにする（`> \u2460文`・`> \u2460**文**`。丸数字は太字の印の外に置く。`> **\u2460文**`・`> \u2460. 文`・`> (1) 文`・`> １．文`・`> **1. 文**`にしない。コードの`囲みの中の番号の書き方`）。\n- 印のつもりでない行を、`#`・`- `・`> `・「数字と点と空白」（`1. `）で始めない（noteが見出しや箇条書きに変える）。\n- 長文を分けて出すとき、各部分のコピー欄は、その部分の最初の見出しの行（`## 第3章\u3000章題`など）から始める。'
# ---- 部品 11/13 ----
def talk_shape():
 return _talk_shape_own() + ('\n\n' + SHAPE_SECTIONS if SHAPE_SECTIONS else '')
def _talk_shape_own():
 return ('下書き（talk/ のファイル）を、noteの本文の形に整える。書き直すのではなく、形だけを整える。\n'
   'そろえること：語尾を、採用した口調（K3）のです・ますにそろえる。読者に聞く文と、気持ちがそのまま出た一言は、口調の範囲でくだけたままでよい。\n'
   '変えてよいこと：改行と空行（02「まとまりの作り方」）、句点と読点、挨拶・名乗り・話している場面の言葉を外す、同じことを2回言っている所を1回にする、言い切っている話の文末の「と思います」を外す、並べて言っている3つ以上の物を囲みの「・」に（下書きが、並べる前に言い切り、並べたあと新しい文で続けている所だけ。文の途中に並びを抱えた文は、囲みに切り出さず、そのまま地の文に置く。検査が返したら下書きで話し直す）、順番にやることを番号（囲みの外の行頭の「1. 」。囲みの中なら丸数字）に出す、その小見出しでいちばん言いたい文を1つだけ、その文のまま太字か囲みにする（02「noteで装飾になる印」）（つなぎの言葉で始まる文は、囲みにせず太字にする）（囲みの中の行を、受けの「と〜」「という〜」「くらい〜」で始めない）、並べる前の前置きの文、囲みの中身を指す一言を、言葉を変えずに囲みの前か後ろの行へ移す（つなぎの言葉だけを囲みの前の行に出さない。つなぎの言葉で始まる文は囲みにしない）。\n'
   '変えないこと：言葉の選び方（話し手が使った名詞・動詞・言い回しを別の言葉に替えない）、文と文のつなぎ（だから・なので・だって・けど）、文の長さ（長い1文を短い文に切り分けず、改行で折るだけにする。4行に収まらない長さの文は、ここで切り分けず、検査が返したら下書きで話し直す）、話の順番と中身。\n'
   'してはいけないこと：下書きに無い言葉で言い換える、まとめの一文を足す、たとえを足す、囲みや太字のために新しい文を作る、短い言い切りの文で段落を締める、検査を通すために、つなぎの言葉を消す・項目の言葉を言い換える・読点だけを足して空行を残す・読点を句点に替えて文を切る。\n'
   'このあとに付ける02の2つの節と食い違う所は、上の「変えないこと」「してはいけないこと」を先にする（囲みの前と後ろに置く言葉も、下書きにある言葉で作る）。\n'
   '整えたら part_checks を実行し、下書きの言葉に戻す が返ったら、その文を下書きの言葉に戻す。下書きで直す に 文の続きの箇条（話し直す）・長すぎる一文（話し直す）・囲みをまたぐ文（話し直す） が返ったら、fix_part の talk_pairs で下書きを話し直してから本文を直す。'
   '文の途中の空行・短い受けの前の空行 が返ったら、置き換えを書かずに join_blanks を1回呼ぶ（空行だけが外れる）。'
   '引用のあとの空行 が返ったら、join_blanks ではなく、返った直し方のとおり、引用の行と次の行をつなぐか、引用を囲みに入れる（囲みの前後は空行）。'
   '囲みをまたぐ文 が返ったら、項目ごとの直し方のとおり、囲みの印を外して地の文に戻すか、前後の行とつなぐ（つなぎの言葉を消して通さない・読点を句点に替えて通さない・受けの行を囲みの中へ移して行の頭に置かない）。')
def _talk_text(talk_path):
 from pathlib import Path
 p = Path(talk_path)
 if not p.exists() and not p.is_absolute():
  p = next((base / talk_path for base in _up_dirs()[1:] if (base / talk_path).exists()), p)
 files = sorted(p.glob('*.md')) if p.is_dir() else ([p] if p.exists() else [])
 return '\n'.join(f.read_text(encoding='utf-8') for f in files)
def talk_marks(talk_path, section=None):
 import re
 text = re.sub(r'\s', '', _talk_text(talk_path))
 mp = _talk_json('material_plan.json', 'material_plan を先に実行する')['plan']
 mats = {m['id']: m for m in _talk_json('materials.json', '集めた材料を書く')['materials']}
 norm = lambda t: re.sub(r'\s', '', t)
 chaps = mp if section is None else [c for c in mp if norm(c['見出し']).startswith(norm(section)) or norm(section).startswith('第%d章' % c['章'])][:1]
 stem = lambda w: (re.match(r'^.*?[一-龥々ァ-ヴー]+[ぁ-ん]?', norm(w)) or re.match(r'.*', norm(w))).group(0)
 if 'talk_free' in str(talk_path):
  chaps = []
 out = [{'章': chap['章'], '小見出し': s['名前'], '材料': i, '無い語': w} for chap in chaps for s in chap['小見出し'] for i in s['材料'] if i in mats for w in mats[i].get('目印', []) if stem(w) not in text]
 _work_step('無料note' if 'talk_free' in str(talk_path) else '有料note')
 return out + _ledger(talk_path)
def talk_checks(talk_path, target, lead_kind='有料note', concept_phrase=None):
 marks = talk_marks(talk_path)
 found = talk_style(talk_path, target, lead_kind, concept_phrase)
 missing = [m for m in marks if '無い語' in m]
 if missing:
  found['無い語'] = missing
 for m in marks:
  if '本文で先に書いた文' in m and m['本文で先に書いた文'] not in found.get('本文で先に書いた文', []):
   found.setdefault('本文で先に書いた文', []).append(m['本文で先に書いた文'])
   found.setdefault('直し方', {})['本文で先に書いた文'] = m['直し方']
 from pathlib import Path
 if not found and not (Path.cwd() / 'draft.md').exists():
  print(TALK_SHAPE_HEAD + _talk_shape_own())
 return found
TALK_SHAPE_HEAD = '下書きの検査は空。次は整える：\n'
def talk_diff(talk_path, shaped, skip=()):
 import re
 from pathlib import Path
 if isinstance(shaped, str) and '\n' not in shaped and Path(shaped).exists():
  shaped = Path(shaped).read_text(encoding='utf-8')
 words = lambda t: set(re.findall(r'[一-龥々]{2,}|[ァ-ヴー]{2,}|[一-龥々](?=[ぁ-ん])', t))
 have = words(_talk_text(talk_path))
 out, cut = [], False
 for n, line in enumerate(shaped.split('\n'), 1):
  if re.match(r'^#{1,3} ', line):
   cut = any(s in line for s in tuple(skip) + (NO_TALK_SECTION,))
   continue
  if cut:
   continue
  plain = re.sub(r'^>\s?|\*\*', '', line)
  for w in sorted(words(plain) - have):
   out.append({'語': w, '行': n, '文': plain.strip()[:60]})
 talk = _flat(_talk_text(talk_path))
 for n, u in _body_units(shaped, tuple(skip) + (NO_TALK_SECTION,)):
  f = _flat(u)
  if len(f) >= 10 and f not in talk and f[:-3] not in talk:
   out.append({'下書きに無い文': u.strip(), '行': n})
 _work_step('無料note' if 'talk_free' in str(talk_path) else '有料note')
 return out + _ledger(talk_path, shaped, skip)
PART_KEYS = ('字数が9割未満', '句点後の未改行', '長すぎる塊', '囲みにしていない並び', '長い行',
    '接続詞の置き方', '因果の行の分け方', '複数行の文と別の文', '囲みのない地の文が続く',
    '文の途中の空行', '短い受けの前の空行', '「」の途中の改行', '閉じていない「」', '囲みの頭の接続詞', '囲みの中の前置き', '文の続きの箇条', '長すぎる一文（話し直す）',
    '囲みをまたぐ文', '長い「」', '下書きに無い句点', '引用のあとの空行', '人の主語だけの行', '行末の読点を外した', '述語だけの行', '行の頭の「とか」', '長い行が多い',
    '数の予告と項目数のずれ', '一般論の囲みが多い章', '数え方の表記ゆれ', '絵文字', '囲みの中の印', '囲みの中の番号の書き方', 'イニシャルで呼ぶ人')
PART_CAND_KEY = '確認の候補（参考）'
PART_STYLE_KEYS = ('同じ人の主語が多い', 'のは、が多い', 'AIの癖語が多い', '口語のつなぎが少ない', '「の」が多い', 'カタカナが少ない',
     '段落を言い切りで締める型が多い', '文頭の「は、」が多い', '聞いた話の「そうです」が多い', '一文の囲みが多い')
PART_SHAPE_KEYS = ('同じ形の文の対', '種明かしの文が多い', '文の長さが揃いすぎ', '短い一言が少ない', '「ください」終わりが多い', '時刻と場所だけの一言')
PART_COMMA_KEYS = ('読点1つの文が多い', '短い文の読点が多い', '読点1つの文が続く')
TALK_WORD_KEYS = ('同じ人の主語が多い', 'のは、が多い', 'AIの癖語が多い', '口語のつなぎが少ない', '文頭の「は、」が多い', '聞いた話の「そうです」が多い', 'イニシャルで呼ぶ人') + PART_SHAPE_KEYS
BACK_TO_TALK_KEYS = TALK_WORD_KEYS + ('数え方の表記ゆれ', '数の予告と項目数のずれ', '字数が9割未満', '金額の言い換え', '数を先に言う章が多い', '本文で先に書いた文',
          '文の続きの箇条（話し直す）', '長すぎる一文（話し直す）', '囲みをまたぐ文（話し直す）')
COMMA_FIX_SHAPED = ('整えた本文では、行の途中の読点（主語・主題・目的語のあと、短い文の中）を取って直す。短い文のほとんどは1行で終わる文。2行に折った短い文で止まったときは、1行にまとめてから行の途中の読点を取る。'
     '行を折った所の行末の読点は取らない（取ると 行末の読点を外した で止まる）。長い行が多い で返った行の読点は取らず、そこで折る。2つの文をつなぐ直しが要る所は、下書きに戻って話し直す')
BODY_COUNT_ONLY = ('「の」が多い', 'カタカナが少ない')
TALK_DIRS = {'有料note': 'talk', '無料note': 'talk_free'}
def _count_only(checks):
 s = checks.get('人の文章との違い') or {}
 print('参考（止めない。直さない）：', {k: s.get(k) for k in ('「の」（千字あたり）', 'カタカナの割合')})
def _talk_chapters(talk_path):
 import re, unicodedata
 folder = _talk_dir(talk_path)
 try:
  heads = {int(m.group(1)): h for h in _talk_json('toc_options.json', '').get('headings', []) for m in [re.match(r'第\s*([0-9]+)\s*章', unicodedata.normalize('NFKC', h))] if m}
 except Exception:
  heads = {}
 parts = []
 for f in sorted(folder.glob('*.md')) if folder.is_dir() else []:
  m = re.match(r'第\s*([0-9]+)\s*章', unicodedata.normalize('NFKC', f.stem))
  if not m:
   continue
  lines = f.read_text(encoding='utf-8').split('\n')
  own = lines.pop(0)[3:] if lines and lines[0].startswith('## ') else f.stem
  parts.append('## ' + (heads.get(int(m.group(1))) or ('第%s章 ' % m.group(1) + re.sub(r'^第\s*[0-9]+\s*章\s*', '', unicodedata.normalize('NFKC', own)))) + '\n' + '\n'.join(lines))
 return '\n'.join(parts)
def talk_style(talk_path, target, lead_kind='有料note', concept_phrase=None):
 checks = text_checks(_talk_text(talk_path), target)
 found = {k: checks[k] for k in TALK_WORD_KEYS + ('数え方の表記ゆれ', '長すぎる一文（話し直す）') if checks.get(k)}
 if lead_kind == '有料note':
  swaps = money_swaps(_talk_text(talk_path), _cost(concept_phrase))
  if swaps:
   found['金額の言い換え'] = swaps
  ahead = ahead_checks(_talk_chapters(talk_path))
  if ahead:
   found['数を先に言う章が多い'] = ahead['数を先に言う章が多い']
   found.setdefault('直し方', {}).update(ahead['直し方'])
 hits = _ledger(talk_path)
 if hits:
  found['本文で先に書いた文'] = [h['本文で先に書いた文'] for h in hits]
 _work_step(lead_kind)
 if found:
  if any(key in found for key in PART_STYLE_KEYS):
   found['人の文章との違い'] = checks['人の文章との違い']
  if '文頭の「は、」が多い' in found:
   found['文頭の「は、」の例'] = checks['文頭の「は、」の例']
  if any(key in found for key in ('文の長さが揃いすぎ', '短い一言が少ない', '「ください」終わりが多い')):
   found['文のリズム'] = checks['文のリズム']
  for key in list(found):
   if fix_how(key):
    found.setdefault('直し方', {})[key] = fix_how(key)
 if '長すぎる一文（話し直す）' in found:
  found.setdefault('直し方', {})['長すぎる一文（話し直す）'] = LN_FIX['長すぎる一文（下書き）']
  found['長すぎる一文（話し直す）'] = [dict(x, 直し方=LN_FIX['長すぎる一文（下書き）']) for x in found['長すぎる一文（話し直す）']]
 _count_only(checks)
 return found
def part_checks(part, part_target, lead_kind=None, lead_chapters=None, lead_items=None, concept_phrase=None, talk_dir=None, talk_skip=()):
 found = _part_checks(part, part_target, lead_kind, lead_chapters, lead_items, concept_phrase, talk_dir, talk_skip)
 if not set(found) - {PART_CAND_KEY}:
  print(PART_OK_TALK if _part_talked(lead_kind, talk_dir) else PART_OK)
 return found
# ---- 部品 12/13 ----
PART_OK = '形のNGなし。出す前に、最初に出したときと同じ引数でrun_text_checksを実行する（text_checks・part_checks・自作の検査だけでは出さない）'
PART_OK_TALK = '形のNGなし（下書きとの照合も0件）。出す前に、最初に出したときと同じ引数でrun_text_checksを実行する（text_checks・part_checks・自作の検査だけでは出さない）'
TALK_FIRST_KEYS = ('本文で先に書いた文', '下書きの言葉に戻す', '下書きで直す')
BACK_WORDS_FIX = '本文のその語・その文を、下書き（talk/）にある言葉に戻す（fix_part の pairs で本文を直す）か、fix_part の talk_pairs= で下書きに話し足す（下書きだけを直すときは pairs を空にする）'
TALK_REDO_FIX = 'ここに名前のある項目は、fix_part の talk_pairs= で下書きを話し直し、同じ呼び出しの pairs に整え直した本文を渡す（下書きが先に書かれる。下書きだけを直すときは pairs を空にする）'
def _part_talked(lead_kind, talk_dir):
 return lead_kind in TALK_DIRS and bool(_talk_text(talk_dir or TALK_DIRS[lead_kind]).strip())
def _part_checks(part, part_target, lead_kind=None, lead_chapters=None, lead_items=None, concept_phrase=None, talk_dir=None, talk_skip=()):
 skip_lines = product_run(part, lead_chapters, lead_items, concept_phrase=concept_phrase)[1] if lead_kind == 'セールスレター' else set()
 _tk = _talk_text(talk_dir or TALK_DIRS[lead_kind]) if _part_talked(lead_kind, talk_dir) else None
 checks = text_checks(part, part_target, skip_lines=skip_lines, closer_limit=3.0 if lead_kind == 'セールスレター' else 1.5, letter=lead_kind == 'セールスレター', talk=_tk)
 found = {key: checks[key] for key in PART_KEYS + PART_STYLE_KEYS + PART_SHAPE_KEYS + PART_COMMA_KEYS if checks.get(key)}
 redo = [x for x in found.get('文の続きの箇条', []) if x.get('項目数', 0) >= 3]
 if redo:
  found['文の続きの箇条（話し直す）'] = redo
  found['文の続きの箇条'] = [x for x in found['文の続きの箇条'] if x not in redo]
  if not found['文の続きの箇条']:
   found.pop('文の続きの箇条')
 redo = [x for x in found.get('囲みをまたぐ文', []) if x.get('話し直す')]
 if redo:
  found['囲みをまたぐ文（話し直す）'] = redo
  found['囲みをまたぐ文'] = [x for x in found['囲みをまたぐ文'] if x not in redo]
  if not found['囲みをまたぐ文']:
   found.pop('囲みをまたぐ文')
 cands = [c for c in checks['要確認'] if c['種類'] in LN_CANDS]
 if cands:
  found[PART_CAND_KEY] = cands
 if checks.get('改行の参考'):
  print('参考（レターの改行。止めない）：', checks['改行の参考'])
 talked = _part_talked(lead_kind, talk_dir)
 diff = talk_diff(talk_dir or TALK_DIRS[lead_kind], part, talk_skip) if talked else []
 if talked:
  for key in BODY_COUNT_ONLY:
   found.pop(key, None)
  _count_only(checks)
 if lead_kind in ('有料note', 'セールスレター'):
  swaps = money_swaps(part, _cost(concept_phrase))
  if swaps:
   found['金額の言い換え'] = swaps
 ahead = ahead_checks(part) if lead_kind == '有料note' else {}
 if ahead:
  found['数を先に言う章が多い'] = ahead['数を先に言う章が多い']
 if talked:
  hits = _ledger(talk_dir or TALK_DIRS[lead_kind], part, talk_skip)
  if hits:
   found['本文で先に書いた文'] = [h['本文で先に書いた文'] for h in hits]
  back_words = [x for x in diff if '本文で先に書いた文' not in x]
  if back_words:
   found['下書きの言葉に戻す'] = back_words
  for x in diff:
   if '本文で先に書いた文' in x and x['本文で先に書いた文'] not in found.get('本文で先に書いた文', []):
    found.setdefault('本文で先に書いた文', []).append(x['本文で先に書いた文'])
 _work_step(lead_kind)
 if any(key in found for key in PART_COMMA_KEYS):
  found['読点の打ち方'] = checks['読点の打ち方']
 spans = re.findall(r'\*\*(.*?)\*\*', part, flags=re.S)
 bad_bold = [s for s in spans if not s.strip() or s.strip()[0] in '「」（）。、！？()' or s.strip()[-1] in '「」（）。、！？()']
 if bad_bold:
  found['太字の端の記号'] = bad_bold
 if '字数が9割未満' in found:
  found['字数が9割未満'] = {'文字数': checks['文字数'], '目安': part_target}
 if any(key in found for key in PART_STYLE_KEYS):
  found['人の文章との違い'] = checks['人の文章との違い']
 if '段落を言い切りで締める型が多い' in found:
  found['言い切りの締めの例'] = checks['言い切りの締めの例']
 if '文頭の「は、」が多い' in found:
  found['文頭の「は、」の例'] = checks['文頭の「は、」の例']
 if any(key in found for key in ('文の長さが揃いすぎ', '短い一言が少ない', '「ください」終わりが多い')):
  found['文のリズム'] = checks['文のリズム']
 for key in list(found):
  if fix_how(key):
   found.setdefault('直し方', {})[key] = _amb_how(key, found[key] if isinstance(found[key], list) else None)
 if ahead:
  found.setdefault('直し方', {}).update(ahead['直し方'])
 if talked:
  back = [key for key in found if key in BACK_TO_TALK_KEYS]
  if back:
   found['下書きで直す'] = back
   found.setdefault('直し方', {})['下書きで直す'] = TALK_REDO_FIX
  if '下書きの言葉に戻す' in found:
   found.setdefault('直し方', {})['下書きの言葉に戻す'] = BACK_WORDS_FIX
  for key in PART_COMMA_KEYS:
   if key in found:
    found['直し方'][key] = COMMA_FIX_SHAPED
 if lead_kind == 'セールスレター':
  shape = letter_checks(part, part_target, skip_lines, check_length=False)
  if shape:
   found['レターの書き方'] = shape
 return {**{k: found[k] for k in TALK_FIRST_KEYS if k in found}, **{k: v for k, v in found.items() if k not in TALK_FIRST_KEYS}}
def fix_part(path, pairs, part_target, lead_kind=None, lead_chapters=None, lead_items=None, concept_phrase=None, talk_dir=None, talk_pairs=None, talk_skip=()):
 import re, json
 from pathlib import Path
 text = Path(path).read_text(encoding='utf-8')
 missing = [{'直す前': old[:40], '見つかった数': text.count(old)} for old, new in pairs if text.count(old) != 1]
 if not talk_pairs:
  if missing:
   return {'置き換えられない': missing}
  for old, new in pairs:
   text = text.replace(old, new, 1)
  Path(path).write_text(text, encoding='utf-8')
  return part_checks(text, part_target, lead_kind, lead_chapters, lead_items, concept_phrase=concept_phrase, talk_dir=talk_dir, talk_skip=talk_skip)
 tdir = talk_dir or TALK_DIRS.get(lead_kind, 'talk')
 folder = _talk_dir(tdir)
 files, outside = {}, []
 for name, old, new in talk_pairs:
  q = Path(name).parts
  if not (len(q) == 1 or (len(q) == 2 and q[0] == folder.name)) or '..' in q:
   outside.append(name)
   continue
  f = folder / Path(name).name
  if f not in files:
   files[f] = f.read_text(encoding='utf-8') if f.exists() else ''
 if outside:
  return {'置き換えられない': [{'下書き': x, '理由': '下書きのフォルダ（' + folder.name + '/）の中のファイルの名前で渡す'} for x in outside]}
 now = dict(files)
 for name, old, new in talk_pairs:
  f = folder / Path(name).name
  n = now[f].count(old)
  if n != 1:
   missing.append({'下書き': Path(name).name, '直す前': old[:40], '見つかった数': n})
  else:
   now[f] = now[f].replace(old, new, 1)
 if missing:
  return {'置き換えられない': missing}
 talk_before = _flat(_talk_text(tdir))
 for f, t in now.items():
  if t != files[f]:
   f.write_text(t, encoding='utf-8')
 try:
  store = folder.parent / LEDGER
  book = json.loads(store.read_text(encoding='utf-8'))
  ledger = book.get(folder.name, {}).get('台帳', {})
  added = _flat('|'.join(t for f, t in now.items() if t != files[f]))
  gone = [k for k in ledger if k in added and k not in talk_before]
  for k in gone:
   ledger.pop(k)
  if gone:
   store.write_text(json.dumps(book, ensure_ascii=False), encoding='utf-8')
 except Exception:
  pass
 for old, new in pairs:
  text = text.replace(old, new, 1)
 Path(path).write_text(text, encoding='utf-8')
 talked = talk_checks(tdir, part_target, lead_kind if lead_kind in TALK_DIRS else '有料note', concept_phrase)
 found = _part_checks(text, part_target, lead_kind, lead_chapters, lead_items, concept_phrase, talk_dir, talk_skip)
 if talked:
  found['下書きの検査'] = talked
 if not set(found) - {PART_CAND_KEY}:
  print('形のNGなし（下書きの検査と、下書きとの照合も0件）。出す前に、最初に出したときと同じ引数でrun_text_checksを実行する（text_checks・part_checks・自作の検査だけでは出さない）')
 return found
def join_blanks(path, part_target, lead_kind=None, lead_chapters=None, lead_items=None, concept_phrase=None, talk_dir=None, talk_skip=()):
 from pathlib import Path
 text = Path(path).read_text(encoding='utf-8')
 skip = product_run(text, lead_chapters, lead_items, concept_phrase=concept_phrase)[1] if lead_kind == 'セールスレター' else set()
 tk = _talk_text(talk_dir or TALK_DIRS[lead_kind]) if _part_talked(lead_kind, talk_dir) else None
 lines, gone = text.split('\n'), 0
 for _ in range(50):
  found = text_checks('\n'.join(lines), part_target, skip_lines=skip, letter=lead_kind == 'セールスレター', talk=tk)
  drop = set()
  for x in found['文の途中の空行']:
   k = x['行']
   while k < len(lines) and not lines[k].strip():
    drop.add(k)
    k += 1
  for x in found['短い受けの前の空行']:
   k = x['行'] - 2
   while k >= 0 and not lines[k].strip():
    drop.add(k)
    k -= 1
  if not drop:
   break
  gone += len(drop)
  lines = [line for k, line in enumerate(lines) if k not in drop]
  if lead_kind == 'セールスレター':
   skip = product_run('\n'.join(lines), lead_chapters, lead_items, concept_phrase=concept_phrase)[1]
 new = '\n'.join(lines)
 if [x for x in new.split('\n') if x.strip()] != [x for x in text.split('\n') if x.strip()]:
  return {'書いていない': '空行のほかの行が変わる（join_blanks の不具合）。fix_part で直す'}
 if new != text:
  Path(path).write_text(new, encoding='utf-8')
 print('外した空行：' + str(gone))
 return part_checks(new, part_target, lead_kind, lead_chapters, lead_items, concept_phrase=concept_phrase, talk_dir=talk_dir, talk_skip=talk_skip)
# ---- 部品 13/13 ----
BODY_PART_MAX = 4000
def _body_parts(text):
 import re
 lines = text.split('\n')
 chapters, cur = [], []
 for line in lines:
  if line.startswith('## ') and any(x.strip() for x in cur):
   chapters.append(cur)
   cur = []
  cur.append(line)
 chapters.append(cur)
 parts = []
 for ch in chapters:
  head = next((x[3:].strip() for x in ch if x.startswith('## ')), '')
  m = re.match(r'第\s*[0-9０-９]+\s*章', head)
  name = m.group(0).replace(' ', '') if m else (head or '本文')
  size = lambda rows: len(re.sub(r'\s', '', '\n'.join(rows)))
  if size(ch) <= BODY_PART_MAX:
   parts.append((name, ch))
   continue
  secs, sec = [], []
  for line in ch:
   if line.startswith('### ') and any(x.strip() for x in sec):
    secs.append(sec)
    sec = []
   sec.append(line)
  secs.append(sec)
  group, first = [], True
  for sec in secs:
   if group and size(group + sec) > BODY_PART_MAX:
    parts.append((name if first else _body_cont(name, group), group))
    group, first = [], False
   group = group + sec
  parts.append((name if first else _body_cont(name, group), group))
 return [(n, '\n'.join(rows).strip('\n')) for n, rows in parts]
def _body_cont(name, rows):
 sub = next((x[4:].strip() for x in rows if x.startswith('### ')), '')
 return name + '（続き・' + sub + '）' if sub else name + '（続き）'
def body_show(path='draft.md', n=None):
 import json
 from pathlib import Path
 p = Path(path)
 try:
  work = json.loads((Path.cwd() / WORK_MARK).read_text(encoding='utf-8'))
 except Exception:
  work = {}
 work = work if isinstance(work, dict) else {}
 try:
  text = p.read_text(encoding='utf-8')
 except Exception:
  text = None
 screen = BODY_SCREEN.get(work.get('種別'), BODY_SCREEN['有料note'])
 why = None
 if work.get('状態') != '閉じた' or not work.get('本文の指紋'):
  why = '最後の全文検査（run_text_checks）が通っていない'
 elif text is None or _body_print(text) != work['本文の指紋']:
  why = '最後の全文検査のあとで本文が変わっている'
 if why:
  return {'出せない': why, '直し方': 'run_text_checks を最後まで通してから呼び直す', '今出してよい画面': screen}
 parts, mark = _body_parts(text), _body_print(text)[:12]
 if n is None:
  return {'通った': mark, '部分': [name for name, _ in parts]}
 if not isinstance(n, int) or not 1 <= n <= len(parts):
  return {'出せない': '部分の番号が無い（1から' + str(len(parts)) + 'まで）', '直し方': 'body_show(path) で部分の一覧を取り直し、1から順に呼ぶ', '今出してよい画面': screen}
 name, part = parts[n - 1]
 return {'通った': mark, '目印': '\u25bcここからコピー（' + name + '）', '本文': part}
LETTER_TARGETS = {980: 3000, 1980: 3000, 2980: 5000, 3980: 5000, 4980: 5000}
def letter_checks(body, target, skip_lines=(), store='lead_plan.json', check_length=True):
 import json, re
 from pathlib import Path
 path = Path(store)
 if not path.exists() and not path.is_absolute():
  path = next((parent / store for parent in _up_dirs()[1:] if (parent / store).exists()), path)
 entry = (json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}).get('セールスレター') or {}
 if entry.get('書き方') != '演説':
  return []
 errors = []
 want = LETTER_TARGETS.get(entry.get('価格'))
 raw = '\n'.join('> ' + line if i in skip_lines else line for i, line in enumerate(body.split('\n')))
 text = re.sub(r'^ {0,3}#{1,6}(?:[ \t]+.*)?$', '', raw, flags=re.M)
 chars = len(re.sub(r'[\s#>*\-|`]', '', text))
 if check_length and want and target != want:
  errors.append({'部分': '全体', '直し方': f'{entry["価格"]}円のレターの長さの目安は約{want}字。target={want} で数え直す'})
 elif check_length and want and chars > want * 1.1:
  errors.append({'部分': '全体', '文字数': chars, '直し方': f'目安の1.1倍（{int(want * 1.1)}字）をこえている。同じ訴求のくり返し・説明の重なりから削る（各パートの外せない仕掛けは残す）'})
 text = re.sub(r'、[ \t]*\n(?:[ \t]*\n)+(?![ \t]*>)', '、\n', text)
 paras = []
 for para in re.split(r'\n[ \t]*\n', text):
  rows = [s.strip() for s in para.splitlines() if s.strip()]
  if not rows:
   continue
  size = len(re.sub(r'[\s#>*\-|`]', '', para))
  if all(re.match(r'>|[0-9０-９]+[.．] ', r) for r in rows):
   kind = '囲み'
  elif any(len(''.join(re.findall(r'\*\*(.+?)\*\*', r))) * 2 >= len(re.sub(r'[\s*>・「」『』。、！？!?]', '', r)) > 0 for r in rows):
   kind = '太字'
  elif any(re.search(r'[？?][」』]?$', re.sub(r'\*', '', r)) for r in rows) or all(re.fullmatch(r'[「『].*[」』][。！？]?', r) for r in rows):
   kind = '問い・声'
  else:
   kind = '語り'
  paras.append((kind, size, rows))
 q_mark = r'(?:#{1,6}\s+)?(?:>\s*)*\**\s*(?:(?:[0-9０-９]+[.．]|[\u2460-\u2473]|[-・])\s*\**\s*)?(?:[【\[]\s*[QＱ]\s*[0-9０-９]{0,2}\s*[】\]]|[QＱ](?:\**[0-9０-９]{1,2})?\**(?:\s*[.．](?![A-Za-z][.．])|\s*[）)]|\s*[:：](?!\s*[AＡ](?![A-Za-zＡ-Ｚａ-ｚ])(?!.*[？?]))|\s*[、，,](?!\s*[A-Za-zＡ-Ｚａ-ｚ]\s*[、，,])(?=.*[？?])|[ \u3000]+(?=[^ \u3000&＆])(?=.*[？?])))'
 q_text = '\n'.join('' if re.match(r' {0,3}#{1,6}[ \t]', line) and not re.match(q_mark, line.strip()) else line for line in raw.split('\n'))
 q_paras = [p for p in re.split(r'\n[ \t]*\n', re.sub(r'、[ \t]*\n(?:[ \t]*\n)+(?![ \t]*>)', '、\n', q_text)) if p.strip()]
 qs = [i for i, p in enumerate(q_paras) if any(re.match(q_mark, r.strip()) for r in p.splitlines())]
 q_parts = [name for name, step in (entry.get('plan') or {}).items() if step.get('見せ方') == '一問一答']
 if entry.get('Q&A') != '割り当てだけ' and '購入の後押し' not in q_parts:
  q_parts.append('購入の後押し')
 q_places = 1 + sum(b - a > 6 for a, b in zip(qs, qs[1:])) if qs else 0
 if q_places > len(q_parts):
  q_fix = ('Q&A（「Q.」の形）は、' + '・'.join(q_parts) + 'にまとめる。ほかの場所のQ&Aは、書いた所のパートに割り当てた見せ方に組み替えるか消す' if q_parts
     else 'このレターにはQ&A（「Q.」の形）を書かない。Q&Aにした中身は、書いた所のパートに割り当てた見せ方に組み替えるか消す')
  errors.append({'部分': '全体', 'Q&Aの数': q_places, '直し方': q_fix})
 if len(paras) < 30:
  return errors
 bold = sum(k == '太字' for k, _, _ in paras) / len(paras)
 plain = sum(n for k, n, _ in paras if k == '語り') / max(1, sum(n for _, n, _ in paras))
 runs, run = [], []
 for kind, _, rows in paras + [('終わり', 0, [])]:
  if kind == '語り':
   run.append(rows)
  else:
   if len(run) >= 3:
    runs.append(run)
   run = []
 limit = max(3, len(paras) * 7 // 100)
 fix = ('数え方：主張の行は字数の半分以上を太くした行、問いは行末の「？」だけを数える。太字を足すだけ・語尾を問いに変えるだけ・行を分けるだけ・地の文を「」でくくるだけで済ませない（中身を変えずに数だけ合わせても、売れる形にはならない）。語りのまとまりを、\u2460太字の主張か問いの1行 \u2461根拠・例を2〜5個（割り当てた見せ方の形。囲みの箇条・「」の声など）'
   ' \u2462太字の言い切りか読者への問い返し、に組み替える。いつ・どこで・何をしていたかの場面の説明は1〜2行に縮めるか消す')
 if bold < 0.25:
  errors.append({'部分': '全体', '太字のあるまとまりの割合': round(bold, 2), '直し方': '太字の主張・言い切りのあるまとまりを全体の4分の1以上にする。' + fix})
 if plain > 0.48:
  errors.append({'部分': '全体', '語りの字数の割合': round(plain, 2), '直し方': '太字・囲み・問いのない語りを、全体の字数の半分より少なくする。' + fix})
 if len(runs) > limit:
  errors.append({'部分': '全体', '語りが3つ以上続く所': [' / '.join(r[0][:20] for r in run[:3]) for run in runs][:8],
      '直し方': f'語りだけのまとまりが3つ以上続く所を{limit}か所までにする。' + fix})
 return errors
from pathlib import Path
import json
_LEAD_RUN = "plan = lead_plan(kind, key, globals().get('sections'), redo=globals().get('redo', False), omit=globals().get('omit', ()), price=globals().get('price'), letter_prev=globals().get('letter_prev'))\nentry = json.loads(find_store('lead_plan.json').read_text(encoding='utf-8'))[kind]\nprint(json.dumps({'型': entry.get('型'), 'パートの順': entry['sections'], '割り当て': plan}, ensure_ascii=False, indent=1))"
_CHECK_RUN = "assert body.strip()\n_work_step(globals().get('lead_kind'), opening=True)\n_early_dir = globals().get('talk_dir') or ('talk_free' if globals().get('lead_kind') == '無料note' else 'talk')\nif globals().get('lead_kind') in ('有料note', '無料note') and _talk_text(_early_dir).strip():\n _ledger(_early_dir, body, globals().get('talk_skip', (NO_TALK_SECTION,)))\nif 'expected_headings' in globals():\n assert not heading_checks(body, expected_headings), heading_checks(body, expected_headings)\nspans = re.findall(r'\\*\\*(.*?)\\*\\*', body, flags=re.S)\nbad_bold = [s for s in spans if not s.strip() or s.strip()[0] in '「」（）。、！？()' or s.strip()[-1] in '「」（）。、！？()']\nassert not bad_bold, bad_bold\n_box = box_marks(body)\nassert not _box, {'囲みの中の印': _box[:20], '直し方': fix_how('囲みの中の印')}\n_box = box_numbers(body)\nassert not _box, {'囲みの中の番号の書き方': _box[:20], '直し方': fix_how('囲みの中の番号の書き方')}\nskip_lines = set()\nif globals().get('lead_kind') == 'セールスレター':\n product_errors, skip_lines = product_run(body, globals().get('lead_chapters'), globals().get('lead_items'), concept_phrase=globals().get('concept_phrase'))\n assert not product_errors, product_errors\n_tdir = globals().get('talk_dir') or ('talk_free' if globals().get('lead_kind') == '無料note' else 'talk')\n_tk = _talk_text(_tdir) if globals().get('lead_kind') in ('有料note', '無料note') and _talk_text(_tdir).strip() else None\nchecks = text_checks(body, target, globals().get('review'), globals().get('expected_chapters'), skip_lines, 3.0 if globals().get('lead_kind') == 'セールスレター' else 1.5, globals().get('lead_kind') == 'セールスレター', _tk)\nassert globals().get('lead_kind') == 'セールスレター' or not checks['章構成が未指定'], '有料noteは執筆前の採用記録からexpected_chaptersを渡す'\nassert not checks['章題の不一致'], checks['章題の不一致']\nassert not checks['字数が9割未満'], checks['文字数']\nassert not checks['句点後の未改行'], checks['句点後の未改行']\nassert not checks['長すぎる塊'], (checks['長すぎる塊'], _amb_how('長すぎる塊', checks['長すぎる塊']))\nassert not checks['囲みにしていない並び'], checks['囲みにしていない並び']\nassert not checks['長い行'], checks['長い行']\nfor key in ('閉じていない「」', '文の途中の空行', '短い受けの前の空行', '複数行の文と別の文', '「」の途中の改行', '長すぎる一文（話し直す）', '囲みの頭の接続詞', '囲みの中の前置き', '文の続きの箇条',\n   '囲みをまたぐ文', '下書きに無い句点', '引用のあとの空行', '人の主語だけの行', '行末の読点を外した', '述語だけの行', '行の頭の「とか」', '長い行が多い'):\n assert not checks[key], (key, checks[key][:20], _amb_how(key, checks[key]))\nassert not checks['接続詞の置き方'], checks['接続詞の置き方']\nassert not checks['数の予告と項目数のずれ'], checks['数の予告と項目数のずれ']\nassert not checks['一般論の囲みが多い章'], checks['一般論の囲みが多い章']\nassert not checks['数え方の表記ゆれ'], checks['数え方の表記ゆれ']\nassert not checks['絵文字'], ('絵文字は使わない（まとめの\u2705だけ）', checks['絵文字'])\nassert not checks['イニシャルで呼ぶ人'], ('イニシャルで呼ぶ人', checks['イニシャルで呼ぶ人'][:20], fix_how('イニシャルで呼ぶ人'))\nfor key in PART_STYLE_KEYS:\n if key in BODY_COUNT_ONLY and globals().get('lead_kind') in ('有料note', '無料note'):\n  continue\n assert not checks[key], (key, checks['人の文章との違い'], fix_how(key))\nfor key in PART_SHAPE_KEYS:\n assert not checks[key], (key, checks[key] if isinstance(checks[key], list) else checks['文のリズム'], fix_how(key))\nassert not checks['物が主語の言い回し'], (checks['物が主語の言い回し'], fix_how('物が主語の言い回し'))\nfor key in PART_COMMA_KEYS:\n assert not checks[key], (key, checks['読点の打ち方'], checks[key] if isinstance(checks[key], list) else '', fix_how(key))\nfor key in ('因果の行の分け方', '囲みのない地の文が続く', '読点のあとの切れ端', '長い「」'):\n assert not checks[key], (key, checks[key])\nassert not checks['並び'], checks['並び']\nassert not checks['くり返し語'], checks['くり返し語']\nassert not checks['たとえの使い回し'], (checks['たとえの使い回し'], fix_how('たとえの使い回し'))\nassert not checks['並べ直し'], checks['並べ直し']\nassert not checks['囲みの言い直し'], checks['囲みの言い直し']\nassert not checks['確認データのエラー'], checks['確認データのエラー']\nassert not checks['要確認'], checks['要確認']\nassert not checks['仮定の前置き'], checks['仮定の前置き']\ntalk_dir = globals().get('talk_dir') or ('talk_free' if globals().get('lead_kind') == '無料note' else 'talk')\nif globals().get('lead_kind') in ('有料note', '無料note') and _talk_text(talk_dir).strip():\n talk_errors = talk_diff(talk_dir, body, skip=globals().get('talk_skip', (NO_TALK_SECTION,)))\n _first = [e['本文で先に書いた文'] for e in talk_errors if '本文で先に書いた文' in e]\n assert not _first, {'本文で先に書いた文': _first[:20], '直し方': LEDGER_FIX}\n assert not talk_errors, {'下書きに無い語・文': talk_errors[:20], '直し方': 'その文を、下書き（talk/）の言葉に戻す。言い換えない'}\n _talk_found = talk_checks(talk_dir, target, globals().get('lead_kind'), globals().get('concept_phrase'))\n assert not _talk_found, {'下書きの検査': _talk_found, '直し方': '返った項目を、fix_part の talk_pairs= で下書きを話し直して直し（本文も変えるときは、同じ呼び出しの pairs に整え直した本文を渡す）、run_text_checks をもう一度通す'}\nif globals().get('lead_kind') in ('有料note', 'セールスレター'):\n import unicodedata\n _got = concept_number(given=globals().get('concept_phrase'))\n assert _got is not None, '引き継ぎで始めたチャットでは、先に concept_import(引き継ぎの「コンセプトの数字」の行) を実行する（その行のない前の引き継ぎなら、concept_phrase に句と種類を渡す。数字なしなら concept_phrase=(\\'\\', \\'\\')）'\n _core, _kind = _got\n _f = lambda t: re.sub(r'[\\s*_`>]', '', unicodedata.normalize('NFKC', t))\n assert not _core or _kind in ('型の数', '物の数') or _f(_core) in _f(body), {'コンセプトの数字の句がない': _core, '直し方': '採用したコンセプトの数字の句を、句のまま1回以上言う（何を数えたかの語を落とさない・別の語に替えない）。有料noteは、下書き（talk/）のその話の所で話し直してから整える'}\n _swaps = money_swaps(body, _core if _kind == '金額' else '')\n assert not _swaps, {'金額の言い換え': _swaps, '直し方': MONEY_FIX}\nif globals().get('lead_kind') == '有料note':\n _ahead = ahead_checks(body)\n assert not _ahead, _ahead\nif 'title' in globals() or 'expected_title' in globals():\n title_errors = title_checks(globals().get('title'), globals().get('expected_title'))\n assert not title_errors, title_errors\nif 'lead_kind' in globals():\n lead_errors = lead_checks(body, lead_kind, keep=globals().get('lead_keep', ()), chapters=globals().get('lead_chapters'), items=globals().get('lead_items'), concept_phrase=globals().get('concept_phrase'))\n assert not lead_errors, lead_errors\n if lead_kind == 'セールスレター':\n  letter_errors = letter_checks(body, target, skip_lines)\n  assert not letter_errors, letter_errors\n  raw_lines = body.split('\\n')\n  alone = {re.sub(r'\\*\\*|\\s|、', '', x) for i, x in enumerate(raw_lines) if x.strip() and (i + 1 >= len(raw_lines) or not raw_lines[i + 1].strip())}\n  letter_lines = [re.sub(r'\\*\\*|\\s', '', x) for i, x in enumerate(raw_lines) if i not in skip_lines]\n  letter_lines = [x for x in letter_lines if x and not re.match(r'(?:#|>|・|-|[\u2460-\u2473]|[0-9０-９]+[.．、]|\u25bc|\u25b2|\u2705)', x)]\n  letter_short = {y for y in (x.replace('、', '') for x in letter_lines) if y and len(y) <= 8 and (y.endswith(('。', '！', '？', '!', '?', '\u2026', '」', '』')) or y in alone)}\n  if len(letter_lines) >= 30:\n   assert len(letter_short) >= 0.05 * len(letter_lines), {'レターの短い一言が少ない': f'8字以下の行が{len(letter_short)}種類（{len(letter_lines)}行の5%以上にする）',\n    '直し方': '読者への声かけ（同意を求める・念を押す・問い返す）、売り手の気持ちの一言、前置きだけの一言（次の行の主張を立てる）を、8字以下の1行で置く。前の文の様子を評する一言・言い直し・同じ一言のくり返しにしない'}\njimaku_files = sorted(Path('.').glob('youtube_jimaku_*.txt')) + sorted(Path('.').glob('YouTube字幕/*.txt'))\nif jimaku_files:\n flat = lambda text: re.sub(r'[\\s、。，．「」『』（）()【】［］\\[\\]〔〕〈〉《》？！?!\u2026・／/〜~>*#＊\\-ー0-9０-９:：]', '', text)\n head = re.compile(r'^(# .*|- (チャンネル|公開日|検索語)：.*)$', re.M)\n grams = set()\n for p in jimaku_files:\n  src = flat(head.sub('', p.read_text(errors='ignore')))\n  grams |= {src[i:i + 12] for i in range(len(src) - 11)}\n mine, copied, end = flat(body), [], -1\n for i in range(len(mine) - 11):\n  if mine[i:i + 12] in grams:\n   copied.append(mine[i:i + 12]) if i > end else copied.__setitem__(-1, copied[-1] + mine[end + 1:i + 12])\n   end = i + 11\n assert not copied, {'字幕の写し': copied[:15], '直し方': '字幕と同じ並びの文を、自分の言葉と別の場面・題材に書き直す'}\nbonus_file = Path('bonus_adopted.json')\nif bonus_file.exists() and globals().get('lead_kind') in ('有料note', 'セールスレター'):\n bonus = json.loads(bonus_file.read_text(encoding='utf-8'))\n flat_name = lambda text: re.sub(r'[\\s*「」『』]', '', re.sub(r'【[^】]*】', '', text))\n adopted = bonus['採用']['name'] if bonus.get('採用') else None\n wrong_bonus = [name for name in bonus['候補の名前'] if name != adopted and flat_name(name) in flat_name(body)]\n assert not wrong_bonus, {'選ばれなかった特典の名前': wrong_bonus, '採用した特典': adopted or 'なし', '直し方': '採用した特典の名前に直す（bonus_adopted.jsonの採用）'}\n if lead_kind == '有料note':\n  bonus_guide = re.search(r'^##[ \\t]+[^\\n]*特典のご案内[^\\n]*\\n(.*?)(?=^##[ \\t]|\\Z)', body, re.M | re.S)\n  if adopted:\n   assert bonus_guide and flat_name(adopted) in flat_name(bonus_guide.group(1)), {'特典のご案内に採用した特典の名前がない': adopted, '直し方': '「おわりに」の直前に「## 特典のご案内」を置き、採用した特典の名前をそのまま書く'}\n  else:\n   assert not bonus_guide, '特典なしが選ばれたので「特典のご案内」を置かない'\n_work_close(body)\nprint('通った：' + _body_print(body)[:12])"
checks = None

def _run(src, variables, result):
 g = dict(globals())
 g.update(variables)
 try:
  exec(compile(src, 'note_check', 'exec'), g)
 finally:
  globals()['checks'] = g.get('checks')
 return g.get(result)

def run_lead_plan(kind, key, sections=None, omit=(), price=None, redo=False, letter_prev=None):
    return _run(_LEAD_RUN, {'kind': kind, 'key': key, 'sections': sections, 'omit': omit, 'price': price, 'redo': redo, 'letter_prev': letter_prev}, 'plan')

def run_text_checks(**variables):
    return _run(_CHECK_RUN, variables, 'checks')

__all__ = [n for n in list(globals()) if not n.startswith('__')]
