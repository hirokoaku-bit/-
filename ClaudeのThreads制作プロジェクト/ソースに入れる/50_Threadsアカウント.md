# 50 Threadsアカウント

無料noteのサムネイルの採用後に、Threadsアカウントを設計する。投稿の本文はここでは作らない。

## 手順

次の順に、一回答で一項目だけを出す。採用されたら次の項目をそのまま出す。

1. アカウントコンセプト
2. 表示名
3. プロフィール
4. 発信方針
5. アイコン

発信方針の採用後にアイコンを作り、アイコンの採用後にアカウント設計の完了を記録する。一連制作では`01_共通の決まり.md`の「アイコンを採用したら」で更新した案件カードを渡し、そのカードを貼った新しいチャットで、作るもの（Threads投稿など）を番号で聞き、Threads投稿なら`51_Threads投稿.md`の最初の項目へ進む（プロジェクト指示の起動の判定。ローカルでは保存してそのまま51へ進む）。アカウント設計だけの依頼なら、アイコンの採用と記録で止まる。

### 1. アカウントコンセプト（表示の前に内部で行うこと）

- 案件カード（ローカルでは案件フォルダの記録）から、noteの約束と章の要点・セールスレター・口調・話し手・読者の言葉・教育マップを読む。再入力させない。
- 現状・読者・方針・ゴールは、案件カードの「一貫させる軸」をそのまま使い、作り直さない。`K5_Threadsアカウントの知識.md`の「コンセプトの作り方」で、その現状→ゴールを書き出し、読者の言葉を3種類以上の情報源で集め（新しく全体を設計するときは省かない。競合のプロフィールは調べない）、判定テスト10項目を通った3案を作る。
- 表示の直前に「表示前の6点」を確かめる。表示は一文とターゲット（読者）だけにし、立場と信頼材料・フォローし続ける価値・切り口・扱わない範囲は内部に記録する。
- 「別の案を見る」「3案とも別案にする」は、「一貫させる軸」を保ったまま、前に出した3案と言い方・立場の見せ方・フォローし続ける価値が重ならない3案を作り、`fix_check('コンセプト', 前の3案, 新しい3案, 'all', keep=[案件カードの一貫させる軸の現状・ゴール・読者の原文の語])`（`01_共通の決まり.md`の「修正の画面」）と同じ判定テストと「表示前の6点」を通して同じ画面を出す（「これからThreadsアカウントを作ります。」の一行は付けない）。「修正する」は「修正の画面」の`fix_menu('コンセプト', …)`で聞き、その1案だけを直して`fix_check('コンセプト', 前, 後, 'one', target=番号)`を通す。

```text
これからThreadsアカウントを作ります。

アカウントのコンセプトを一つ選んでください。
選ぶと、表示名の候補を出します。

1. **［現状→ゴールの一文］**
   **ターゲット**
   ［一文］

2. **［現状→ゴールの一文］**
   （同じ形）

3. **［現状→ゴールの一文］**
   （同じ形）

4. 別の案を見る
5. 修正する（→ 直したい案と方向を聞きます）

どのコンセプトで進めますか？
番号で回答してください。
```

### 2. 表示名

- 名前は商品設計で採用した話し手の名前を使う。未設定の場合だけ、`K3_口調7パターン.md`の「話し手」の名前の決まり（ひらがなかカタカナの3文字）で作る。
- 表示名は「名前｜肩書き」。肩書きは、読者の得・対象・話し手の特徴のどれかを言うもので、`K5_Threadsアカウントの知識.md`の「プロフィールの作り方」の「表示名」で、採用したコンセプトから3案作る。IDは作らない（購入者がThreadsの登録画面で決める）。
- 肩書きを書く前に、下の「表示名とプロフィールのコード検査」の定義を実行して`account_words({'活動名の締め': [6つ以上], '抜け出す言い方': [6つ以上]})`を1回実行し、欄ごとにくじで選ばれた1語を受け取る（候補は、この話し手と読者に自然な、目立つ決まり文句（名詞か「脱・」「元・」のような印。2文字以上。ひらがなだけや「やめた」のような動詞の形は挙げない）を毎回考えて挙げる。選ばれた語は使ってよく、挙げて選ばれなかった語は表示名・プロフィールのどこにも使わない。候補に挙げていない言い方は自由）。続けて、次のコードを実行して3案の型を決める。選ばれた型で自然な肩書きが作れないとき（K5「表示名」の決まりに当たるとき）は、`pick_name_types(skip=[その型])`で選ばれていない型から足りない分を選ぶ。「別の案を見る」「3案とも別案にする」は`pick_name_types(redo=True)`で選び直し、新しい3案を同じ検査（`check_display_names(…, previous=前の3案)`）に通して同じ画面を出す（それまでに出した型はファイルに残っていて、自動で避ける）。「修正する」は`01_共通の決まり.md`の「修正の画面」の`fix_menu('表示名', …)`で聞き、その1案だけを直して`fix_check('表示名', 前, 後, 'one', target=番号)`を通す（選んだ方向にない所は変えない）。

```python
# 動かすとき：このコードの関数を呼ぶ行と実行の行は try: の中に書き、except AssertionError as e: print('止まる：', *(e.args or ('直す所がある',))) で受ける。
import json, random, secrets
from pathlib import Path
NAME_TYPES = ['脱型', '活動名型', '人物ラベル型', '対象＋ジャンル型', '掛け合わせ型', '弱さOK型', '得＋ジャンル型', '手軽さ＋ゴール型']

def pick_name_types(store='display_name_types.json', redo=False, skip=()):
    # 3案の型を選ぶ（AIが選ぶと同じ型に寄るため）。結果はstoreに残り、同じチャットでは同じ型を返す。
    # redo=True：「別の案を見る」・全体の作り直し。それまでに出した型をなるべく避けて選び直す。
    # skip：選ばれたが自然な案が作れなかった型。外して、まだ出していない型から足りない分だけ足す。
    saved = json.loads(Path(store).read_text(encoding='utf-8')) if Path(store).exists() else {}
    shown = list(saved.get('shown', []))
    if saved.get('picked') and not redo and not skip:
        return saved['picked']
    rng = random.Random(secrets.token_hex(8))
    keep = [x for x in saved.get('picked', []) if x not in skip] if skip and not redo else []
    rest = [x for x in NAME_TYPES if x not in keep and x not in skip]
    rng.shuffle(rest)
    rest.sort(key=lambda x: x in shown)
    picked = keep + rest[:3 - len(keep)]
    # 選び直しの直後だけ、検査が前の3案と照らす（通ったら旗を消す）
    Path(store).write_text(json.dumps({'picked': picked, 'shown': list(dict.fromkeys(shown + picked)), 'check_previous': bool(redo and saved.get('picked')) or bool(skip and saved.get('check_previous'))}, ensure_ascii=False), encoding='utf-8')
    return picked

print(pick_name_types())
```

- 選ばれた3つの型で、型ごとに2案ずつ内部で書く（計6案。画面には出さない）。6案を下の検査と読み直しに当て、当たった案は直さずに捨てる。型ごとに通った案のうち、参考の肩書きに近い自然な方を1つ選ぶ。両方とも当たった型は`pick_name_types(skip=[その型])`で選び直し、同じように2案書く。
- 3案を表示する前に、下の「表示名とプロフィールのコード検査」の定義を実行し、`check_display_names([3案の表示名], ignore=案件カードの読者・読者の言葉・コンセプト・話し手の設定の文)`の戻り値が空になるまで直す（3案で同じ言い回し・同じ終わり方を使い回すと止まる。テーマや話し手の設定の語は数えない）。直せない型は`pick_name_types(skip=[その型])`で選び直す。成り立つ型が3つ未満なら、案の数を減らしてよい。あわせて1案ずつ、肩書きだけでジャンルが分かるか、縮めた語が読者の目標と同じ意味かを読み直す。人物ラベル型は、プロフィールの人物の行に使える別の背景が話し手の設定にあるときだけ出す。

```text
表示名を一つ選んでください。
選ぶと、プロフィールの候補を出します。

1. ［名前｜肩書き］
2. ［名前｜肩書き］
3. ［名前｜肩書き］

4. 別の案を見る
5. 修正する（→ 直したい案と方向を聞きます）

どの表示名にしますか？
番号で回答してください。
```

### 3. プロフィール

- 候補を出す前に、記録に実績の扱いがなければ、一度だけ次を聞く（案件カードの「プロフィールの実績」に「なし」か実績が書いてあれば、聞かずにそれを使う）。「2」なら追加提出を求めず、実績なしで作る。答えは`record('プロフィールの実績', …)`で保存し（`01_共通の決まり.md`の「採用と版」）、同じアカウントでは聞き直さない。

```text
プロフィールに、ご本人の実績（数字）を入れますか？
本当にあったことだけを使います。

1. 入れる（このあと、実績を短く送ってください）
2. 入れずに進める

実績を入れますか？
番号で回答してください。
```

- 本文を書く前に、次のコードを実行して3案の型を決める。「別の案を見る」「3案とも別案にする」は`pick_profile_types(redo=True)`で選び直し、新しい3案を同じ検査（`check_profiles(…, previous=前の3案)`）に通して同じ画面を出す（それまでに出した型はファイルに残っていて、自動で避ける）。「修正する」は`01_共通の決まり.md`の「修正の画面」の`fix_menu('プロフィール', …)`で聞き、その1案だけを直して`fix_check('プロフィール', 前, 後, 'one', target=番号)`を通す。

```python
# 動かすとき：このコードの関数を呼ぶ行と実行の行は try: の中に書き、except AssertionError as e: print('止まる：', *(e.args or ('直す所がある',))) で受ける。
import json, random, secrets
from pathlib import Path
PROFILE_TYPES = ['人物＋発信型', '人物の箇条型', '呼びかけ型', 'フォローの約束型', '｜区切り型']

def pick_profile_types(store='profile_types.json', redo=False, skip=()):
    # 3案の型を選ぶ（AIが選ぶと同じ型に寄るため）。結果はstoreに残り、同じチャットでは同じ型を返す。
    # redo=True：「別の案を見る」・全体の作り直し。それまでに出した型をなるべく避けて選び直す。
    # skip：選ばれたが自然な案が作れなかった型。外して、まだ出していない型から足りない分だけ足す。
    saved = json.loads(Path(store).read_text(encoding='utf-8')) if Path(store).exists() else {}
    shown = list(saved.get('shown', []))
    if saved.get('picked') and not redo and not skip:
        return saved['picked']
    rng = random.Random(secrets.token_hex(8))
    keep = [x for x in saved.get('picked', []) if x not in skip] if skip and not redo else []
    rest = [x for x in PROFILE_TYPES if x not in keep and x not in skip]
    rng.shuffle(rest)
    rest.sort(key=lambda x: x in shown)
    picked = keep + rest[:3 - len(keep)]
    # 選び直しの直後だけ、検査が前の3案と照らす（通ったら旗を消す）
    Path(store).write_text(json.dumps({'picked': picked, 'shown': list(dict.fromkeys(shown + picked)), 'check_previous': bool(redo and saved.get('picked')) or bool(skip and saved.get('check_previous'))}, ensure_ascii=False), encoding='utf-8')
    return picked

print(pick_profile_types())
```

- `K5_Threadsアカウントの知識.md`の「プロフィールの作り方」で、採用したコンセプト・話し手・口調で本文を作る。活動名の締め・抜け出す言い方は「2. 表示名」の`account_words`のとおり。最大3案を出す。表示名は2で採用したものを使い、案ごとに変えない。表示するのは採用した表示名と本文だけ。リンク先・使った要素・文字数は内部に記録する。表示は「プロフィールを一つ選んでください。」の問いから始め、案の後に「別の案を見る」、最後に「修正する」の番号を置く（案が3つ未満のときは番号を詰める。表示名も同じ）。各案は次の形にし、番号のあとに本文をそのまま続ける（型の名前や見出しを付けない）。

```text
プロフィールを一つ選んでください。

表示名：［採用した表示名］

1. ［プロフィール本文］

2. （同じ形）

3. （同じ形）

4. 別の案を見る
5. 修正する（→ 直したい案と方向を聞きます）

どのプロフィールで進めますか？
番号で回答してください。
```

- 選ばれた3つの型で、型ごとに2案ずつ内部で書く（計6案。画面には出さない）。6案を下の検査と3つの照合に当て、当たった案は直さずに捨てる。型ごとに通った案のうち自然な方を1つ選ぶ。両方とも当たった型は`pick_profile_types(skip=[その型])`で選び直して2案書く。
- 3案を表示する前に、`check_profiles([3案の本文], types=[3案の型], display=採用した表示名, keywords=[対象・ジャンルのキーワード（呼びかけの大きなゴールの語は入れない）], ignore=案件カードの読者・読者の言葉・コンセプト・話し手の設定の文)`の戻り値が空になるまで直す（3案で同じ言い回し・同じ終わり方を使い回すと止まる。話し手の設定やテーマの語は共通でよいので数えない）。コードは文字列で確かめられる所だけを見る。通っても、1案ずつ次の3つを照らす：①人物の行が出来事の説明（〜された、〜が止まらなかった、〜につぶれてた）でなく状態の呼び名か ②人物の行・箇条の語を1つずつ案件カードの話し手の設定の原文と対応させ、原文にない具体化（時間・行動・場面を足したもの）や商品の章の中身を消したか ③縮めた語が読者の目標と同じ意味か。表示名にも③を当て、肩書きだけでジャンルが分かるかも確かめる。

#### 表示名とプロフィールのコード検査

```python
# 動かすとき：このコードの関数を呼ぶ行と実行の行は try: の中に書き、except AssertionError as e: print('止まる：', *(e.args or ('直す所がある',))) で受ける。
import json, random, re, secrets
from pathlib import Path
# 表示名・プロフィールのうち、文字列で確かめられる決まり（K5「プロフィールの作り方」）。意味の確認を省くものではない。
BANNED = ('側', 'ぶっちゃけ', '正直', 'ワケ', '理由', '＼', '／', 'だからわかる', 'だから言える', 'ゆる')
def same_wording(texts, ignore='', tail=3, span=6):
    # 同じ画面の候補どうしの、同じ言い回しの使い回しを探す（言葉の表は持たない）。
    # ignore（テーマ・読者の言葉・割り当てた数字や語の文）から漢字・カタカナ・英数字の語を取り出し、候補の中のその語を伏せてから比べる
    # （共通で当然の語は数えず、残った言い回し＝つなぎ方・終わり方と、入力にない語だけを比べる）。
    # ① 終わりのtail文字が同じ候補が2つ以上 ② span文字以上の同じ並びを2つ以上の候補が共有。
    norm = lambda s: re.sub(r'[\s。、．，・！？!?「」『』（）()【】〜～…ー\-｜|▶︎▶]', '', s)
    segs = [s for s in re.split(r'[\s。、．，・！？!?「」『』（）()【】〜～…\-｜|／/＝=：:；;]+', ignore) if s]
    words = sorted({w for s in segs for w in re.findall(r'[一-龥々]{2,}|[ァ-ヴ]{2,}|[A-Za-z0-9０-９]+(?:[ヶか]?[月日年週分時]|kg|円|%)?', s)}, key=len, reverse=True)
    grams = {s[k:k + 4] for s in segs for k in range(len(s) - 3)}
    grams = {g for g in grams if re.search(r'[^ぁ-ゖ]', g)}  # 漢字・カタカナ・英数字を含む4文字の並び（寝かしつけ のような混ざった語も伏せる）
    def mask(s):
        s = norm(s)
        for w in words:
            s = s.replace(w, '〓' * len(w))
        hide = [False] * len(s)
        for k in range(len(s) - 3):
            if s[k:k + 4] in grams:
                for j in range(k, k + 4):
                    hide[j] = True
        return ''.join('〓' if h else c for c, h in zip(s, hide))
    ts = [mask(t) for t in texts]
    found, ends, seen = [], {}, {}
    for i, t in enumerate(ts):
        if len(t) >= tail and '〓' not in t[-tail:]:
            ends.setdefault(t[-tail:], []).append(i)
        for k in range(len(t) - span + 1):
            g = t[k:k + span]
            if '〓' not in g and not re.fullmatch(r'[0-9０-９]+', g):
                seen.setdefault(g, set()).add(i)
    found += [f'終わり方「{e}」' for e, v in ends.items() if len(v) >= 2]
    shared, merged = sorted(g for g, v in seen.items() if len(v) >= 2), []
    for g in shared:
        if not any(g in m for m in merged):
            merged = [m for m in merged if m not in g] + [g]
    found += [f'同じ言い回し「{g}」' for g in merged]
    return found

# 表示名・プロフィールで1語を選ぶ所（AIが毎回同じ語に寄る所）。語の表は持たず、案件ごとにAIが候補を6つ以上挙げ、コードがくじで選ぶ。
# 2026-10-31の試験で、5アカウント中「ラボ」3・「脱・」3・「卒業」4に寄った。候補にAIの好きな語が入っていても、選ばれるのは数回に1回になる。
WORD_SLOTS = {
    '活動名の締め': '活動名型の肩書きの最後に付ける名詞（〇〇ラボ・〇〇ノートの「ラボ」「ノート」に当たる語）',
    '抜け出す言い方': '今の悩みから抜けたことを言う短い言い方（脱・〇〇／〇〇卒業／元・〇〇 の「脱・」「卒業」「元・」に当たる言い方）',
}

def account_words(candidates, store='account_words.json', redo=False):
    # 表示名・プロフィールを書く前に1回実行する。candidates：WORD_SLOTSの欄ごとに、この話し手と読者に自然な語を6つ以上（別々の語。同じ語の言い換えを並べない）。
    # 欄ごとに1語をくじで選ぶ。選ばれた語は使ってよく、候補に挙げて選ばれなかった語は、表示名・プロフィールのどこにも使わない（_commonが止める）。候補に挙げていない言い方は自由。
    # 候補に挙げるのは、AIが寄りやすい目立つ決まり文句（〇〇ラボの「ラボ」、〇〇卒業の「卒業」、「脱・」など）だけ。普通の言い方（〜をやめた など）は挙げない。
    # 同じチャットでは同じ。別の案・作り直しではredo=True（前に選んだ語をなるべく避ける）。
    assert set(candidates) == set(WORD_SLOTS), ('WORD_SLOTSの欄ごとに候補を渡す', sorted(candidates), list(WORD_SLOTS))
    words = {k: list(dict.fromkeys(str(w).strip() for w in v if str(w).strip())) for k, v in candidates.items()}
    for k, v in words.items():
        assert len(v) >= 6, (f'{k}の候補を6つ以上（この話し手と読者に自然な語）', v)
        dup = [(a, b) for i, a in enumerate(v) for b in v[i + 1:] if a in b or b in a]
        plain = [w for w in v if (len(w) < 2 and not w.endswith('・')) or (len(w.replace('・', '')) < 1) or re.fullmatch(r'[ぁ-ゖー・]+', w) or re.search(r'[たるすいう]$', w)]
        assert not plain, (f'{k}の候補は、目立つ決まり文句（名詞か「脱・」「元・」のような印）だけにする。1文字・ひらがなだけ・動詞の形（やめた・手放す など）は候補にしない（普通の言い方まで止めてしまうため）', plain)
        assert not dup, (f'{k}の候補に同じ語の言い換えがある（別々の語にする）', dup)
    saved = json.loads(Path(store).read_text(encoding='utf-8')) if Path(store).exists() else {}
    if saved.get('words') == words and saved.get('picked') and not redo:
        return saved['picked']
    rng = random.Random(secrets.token_hex(8))
    shown = set(saved.get('shown', []))
    picked = {}
    for k, v in words.items():
        pool = list(v)
        rng.shuffle(pool)
        pool.sort(key=lambda w: w in shown)
        picked[k] = pool[0]
    Path(store).write_text(json.dumps({'words': words, 'picked': picked, 'shown': sorted(shown | set(picked.values()))}, ensure_ascii=False), encoding='utf-8')
    return picked

def _common(text):
    ng = [f'使わない語「{w}」' for w in BANNED if w in text]
    if not Path('account_words.json').exists():
        ng.append('account_wordsを実行していない（表示名・プロフィールを書く前に、欄ごとの候補を挙げて1回実行する）')
    else:
        aw = json.loads(Path('account_words.json').read_text(encoding='utf-8'))
        for slot, ws in aw['words'].items():
            ng += [f'候補に挙げて選ばれなかった語「{w}」（{slot}は「{aw["picked"][slot]}」。候補に挙げていない言い方ならよい）' for w in ws if w != aw['picked'][slot] and w in text]
    # 子どもの年齢（6歳まで）は「〇〜〇歳児の〇〇」と書く。大人の年齢（30〜40歳 など）は対象外。
    if (re.search(r'(?<![0-9０-９])[0-6０-６][〜~～][0-9０-９]+歳(?!児)', text)
            or re.search(r'(?<![0-9０-９〜~～])[0-6０-６]歳(?:ママ|パパ)', text) or re.search(r'歳児(?:ママ|パパ)', text)):
        ng.append('子どもの年齢のかかる相手が分からない（〇〜〇歳児のママ のように書く）')
    if re.search(r'元・?[^｜\s]*(?:[0-9０-９]|地獄|常習)', text):
        ng.append('「元」を人の呼び名以外に付けた')
    return ng
def _against_previous(texts, previous, store, ignore, span):
    # 「別の案を見る」「3案とも別案にする」の直後（pick_*_types(redo=True)の後）だけ、前の3案と同じ言い回し（span字以上）を止める。通ったら旗を消す。
    saved = json.loads(Path(store).read_text(encoding='utf-8')) if Path(store).exists() else {}
    if not saved.get('check_previous'):
        return []
    if not previous:
        return ['選び直しの直後は previous に前の3案を渡す']
    hit = lambda t: [x for x in same_wording(['\n'.join(previous), t], ignore, tail=999, span=span) if re.search(r'[一-龥々ァ-ヴ]', x[7:])]  # ひらがなだけの語尾は口調で重なるので数えない
    ng = [f'{i}案目：前の案と同じ言い回し：' + '、'.join(x[:5]) for i, t in enumerate(texts, 1) for x in [hit(t)] if x]
    ng += [f'{i}案目：前の案と同じ' for i, t in enumerate(texts, 1) if t in previous]
    if not ng:
        saved['check_previous'] = False
        Path(store).write_text(json.dumps(saved, ensure_ascii=False), encoding='utf-8')
    return ng
def check_display_names(names, ignore='', previous=None, store='display_name_types.json'):
    errors = {}
    titles = []
    for n in names:
        ng = []
        if '｜' not in n:
            ng.append('「名前｜肩書き」の形でない'); titles.append(n); errors[n] = ng; continue
        title = n.split('｜', 1)[1].strip(); titles.append(title)
        if len(title) > 15: ng.append(f'肩書きが15字を超える（{len(title)}字）')
        ng += _common(title)
        if re.search(r'になる方法$|な女$', title): ng.append('説明の形（〜になる方法、〜な女）')
        if re.search(r'OL|会社員|販売員|事務|看護|保育|教諭|講師|先生|美容部員|ナース|カウンセラー|コーチ|専門家|薬剤師|医師|栄養士|美容師|療法士|税理士|社労士|FP', title): ng.append('肩書きに職業名・資格を使った')
        if re.search(r'になれる|で会える|できる肌', title): ng.append('結果を断定している')
        for m in re.finditer(r'([^\s×]+)×([^\s×]+)', title):
            left, right = m.group(1), m.group(2)
            if any(re.fullmatch(r'朝|昼|夕方|夜|週末|毎日|.*期間|.*[日回通週]目|.*段階|.*時間', side) for side in (left, re.split(r'の', right)[0])):
                ng.append('×の二語が手段どうしでない（期間・時間帯・段階を使った）')
        if ng: errors[n] = ng
    starts = [t[:2] for t in titles]; ends = [t[-2:] for t in titles]
    if len(set(starts)) < len(starts): errors['3案'] = errors.get('3案', []) + ['同じ語で始まる肩書きがある']
    if len(set(ends)) < len(ends): errors['3案'] = errors.get('3案', []) + ['同じ終わりの語の肩書きがある']
    same = same_wording(titles, ignore)
    if same: errors['3案'] = errors.get('3案', []) + ['3案で同じ言い回しか終わり方を使い回している：' + '、'.join(same[:5])]
    old = [] if errors else _against_previous(titles, [n.split('｜', 1)[-1] for n in previous or []], store, ignore, 6)
    if old: errors['前の案'] = old
    return errors
def check_profiles(bodies, types=(), display='', keywords=(), ignore='', previous=None, store='profile_types.json'):
    # display＝採用した表示名、keywords＝対象・ジャンルのキーワード（回避型、毛穴 など。呼びかけに入れる読者の大きなゴールの語（復縁 など）は入れない）。表示名と本文を合わせて1回まで。
    errors = {}
    for i, body in enumerate(bodies, 1):
        ng = [f'キーワード「{k}」が表示名と本文で2回以上' for k in keywords if (display + body).count(k) > 1]
        if i <= len(types) and types[i - 1] == '｜区切り型':
            parts = [x.strip() for x in re.split(r'[｜\n]', body.strip()) if x.strip()]
            if len(parts) < 4 or '｜' not in body:
                ng.append('｜区切り型なのに4つの部品（人物・手軽さか条件・中身・呼びかけ）がそろっていない')
        lines = [l.strip() for l in body.strip().split('\n') if l.strip()]
        for l in lines:
            core = re.sub(r'^[▶◎・]\s*', '', l)
            if len(core) > 25: ng.append(f'25字を超える行：{l}')
            if re.search(r'[がをのにで]$', core) and not core.endswith('おいで'): ng.append(f'途中で切れた行：{l}')
        for prev, line in zip(lines, lines[1:]):
            if line.startswith('フォロー') and len(line) <= 10 and re.search(r'(?:たい|ほしい|な)(?:人|方)$|ママ$|子$|方$', prev):
                ng.append(f'呼びかけが2行に割れている：{prev}／{line}')
        text = '\n'.join(lines)
        ng += _common(text)
        for w in ('一緒に', '付き合お', 'それ、直せる', '話し方'):
            if w in text: ng.append(f'使わない言い方「{w}」')
        if ng: errors[i] = ng
    # プロフィールは3案とも同じ人物の紹介なので、話し手の呼び名（30代会社員・2歳児のママ など、7字まで）の重なりは数えず、8字以上の使い回しだけを止める。
    same = same_wording(bodies, ignore + display, span=8)
    if same: errors['3案'] = ['3案で同じ言い回しか終わり方を使い回している：' + '、'.join(same[:5])]
    old = [] if errors else _against_previous(bodies, previous, store, ignore + display, 8)
    if old: errors['前の案'] = old
    return errors
```

- noteへの案内を置くときは下の決まりに従う。

### 4. 発信方針

- 主テーマ（現状→ゴール）とサブテーマ（途中の段階・場面と、並べた切り口）を出す。主テーマは採用したコンセプトの軸なので、「修正する」の「全体を別案にする」でも変えず、サブテーマを全部作り直す（`fix_check('発信方針', 前の発信方針, 新しい発信方針, 'all', keep=[主テーマ])`）。「修正する」は「修正の画面」の`fix_menu('発信方針', directions=[…])`で聞く。使わない言葉は内部で決め、noteへの導線、教育マップ・切り口との対応とあわせて`record('発信方針の内部', {…})`で保存し（`01_共通の決まり.md`の「採用と版」）、案件カードに載せる。画面には出さない（見出しも付けない）。教育投稿の内容は教育マップから選ぶ。有料noteの章に直接対応するテーマだけで組まない。表示は次の形にする。

```text
この発信方針で進めますか？
進めると、アカウントのアイコンを作ります。

［主テーマ・サブテーマ］

1. この内容で進める
2. 修正する

この発信方針で進めますか？
番号で回答してください。
```

### 5. アイコン

- 採用したコンセプト・プロフィール・発信方針、話し手の属性と口調、既存の画像の画風を読み、`K8_Threadsアイコンの知識.md`の「Threadsアイコンの作り方」で主役・画風・構図・配色を内部で決める。主役の種類と描き方は、同K8の「主役の種類と描き方の抽選」で乱数で決め、話し手やジャンルに合わせて選び直さない。参考画像の提出、画風の選択、開始の許可は求めない。
- アイコンはChatGPTの画像用プロジェクトで作る（生成と確認はK8と画像用プロジェクトの指示）。本編では作らず、下の「本編では」の項目のとおり【画像の依頼】を出す。次の修正画面は、画像用プロジェクトでも本編でも使う（本編での確認の形はその下）。

```text
アイコンのどこを直しますか？
1〜4は、その部分を変えて出し直します（このチャットでは依頼文を出し直します）。5は本編で依頼文から作り直します。

1. 表情・ポーズ
2. 配色・背景
3. 主役の大きさ・構図
4. 画風
5. 全体を別案にする

どこを直しますか？
番号で回答してください。
```

- 本編では、同K8の「アイコンの依頼文」をコピー欄に出し、`K4_図解とサムネイルの依頼文.md`の「環境ごとの作り方」の貼る場所の案内を付ける。その後の確認は次の形にする。修正画面の1〜4の小さな直しは、基本はChatGPT側で行う。「2」なら上の修正画面で方向を選び、依頼文を出し直す（選んだ所の欄だけを変え、「既存画像の世界観」の欄は「直す画像にそろえる（修正の行の所だけ変える）」、構図の欄に「前の構図は引き継がない」とあれば「直す画像のまま」にし、最後の行に「修正：［選んだ所］を直す。［変えた中身］。ほかは直す画像のまま（直す画像を編集して変える）」を足す）。「5. 全体を別案にする」（ChatGPT側で選ばれて戻ってきたときも）は、有料noteのサムネイルと同じく`K4_図解とサムネイルの依頼文.md`の「採用の確認」の「全体を別案にする」のとおり、K8の抽選を`prev_kind`・`prev_style`に今の主役の種類と描き方、`mode = 'all'`で実行して新しい依頼文を出し、画像用プロジェクトの新しいチャットに貼ってもらう。

```text
ChatGPTで作ったアイコンで進めますか？
進めると、アイコンを含めたアカウント設計を案件カードにまとめます。

1. 作れたので進める
2. 依頼文を直す

どちらにしますか？
番号で回答してください。
```

- 「作れたので進める」は採用として扱う。依頼文を出しただけではアイコンもアカウント設計も完了にしない。Claude側で完成画像を見ていなければ、自分が画像を検査したとは記録しない。
- 採用後は`K6_記録の書式.md`に従い、アイコンの主役の種類・描き方・表情・画風・構図・配色・版・採用状態を`record('アイコン', {…})`で保存する（`01_共通の決まり.md`の「採用と版」）。【アイコンの記録】が貼られたら、その主役の種類・描き方・表情・姿で記録する（貼られなければ依頼文の設定のまま）。無料noteのサムネイルでキャラクターを描くときは、この姿を使う。「5. 全体を別案にする」の前に貼られたら、その値を`prev_kind`・`prev_style`・`prev_face`に入れて引き直す。PNGの保存と設定の案内は、`01_共通の決まり.md`の「アイコンを採用したら」の案内の一行で出す。設定済みとは扱わない。
- 採用済みのアイコンがある同じアカウントでは再生成しない。名前だけ・プロフィールだけなどの限定修正ではアイコン工程を追加しない。アイコンだけの依頼なら、必要な採用設定を読んでこの項目だけを実行し、採用後に止まる。

### 後続のnoteの反映

案件カードに「同じアカウントの前のnote」があり、「このnoteの反映」がまだのときに、1〜5の代わりに行う。コンセプト・表示名・アイコンは作り直さない。

- 内部で（表示しない）：このnoteは、note制作の市場選定で案件カードの「一貫させる軸」に収まることを確かめ済み。ここで判定し直さず、軸・コンセプト・主テーマを保ったまま加える。ただしカードに「軸の作り直し：あり」があれば、表示名・アイコンは保ち、下の発信方針の前に「1. アカウントコンセプト」を新しい軸で作り直して選ばせ（ひな形の1行目は「これからThreadsアカウントにこのnoteを加えます。」）、主テーマも新しい軸から作り直す。採用したら「軸の作り直し」を「Threadsに反映済み」にする。
- 発信方針：主テーマは変えない。サブテーマに、このnoteの段階・場面を前のサブテーマと重ねずに足す。使わない言葉は前のものを保ち、このnoteのジャンルの注意から足りない分だけを足す。4のひな形の1行目に「これからThreadsアカウントにこのnoteを加えます。」と空行を置いて出す。プロフィール本文に案内の行（👇か↓で記事へ送る行）がなければ、ひな形の2行目は「進めると、案件カードにまとめます。」、あれば「進めると、プロフィールのnoteの案内を選びます。」にする。
- プロフィールの案内（プロフィール本文に案内の行があるときだけ）：案内の行だけを、このnoteの記事（前の案内先と同じ無料／有料の区分。区分が分からなければ無料note）に向けて書き換え、ほかの行は変えない。書き換えた本文は3の検査（`check_profiles`）と読み直しを通す。次の形で出す。

```text
プロフィールのnoteの案内を選んでください。
選ぶと、案件カードにまとめます。

1. このnoteを案内する
   ［案内の行を書き換えたプロフィール本文］

2. 今の案内のまま
   ［今のプロフィール本文］

どちらにしますか？
番号で回答してください。
```

- 採用したら、発信方針・プロフィール・プロフィールの案内先（「今の案内のまま」なら、カードの「プロフィールの案内先」の値を一字も変えずに残す。案内の行がなければ「なし」）を更新し、「このnoteの反映」を済みにして、`01_共通の決まり.md`の「後続のnoteの反映を終えたら」のとおりカードを出す（ローカルでは保存してそのまま51へ進む）。

## 決まり

### 引き継ぎ

- 性別表現・口調・一人称・話し手・読者の呼び方・世界観は、商品設計で採用したものを引き継ぐ。選び直さない。競合を理由に上書きしない。案件カードがなければ、`01_共通の決まり.md`のとおりカードの貼り付けを求める。
- アカウントコンセプトと有料noteの商品コンセプトは分けて記録する。コンセプトは有料noteのタイトル・切り口・章題の言い換えにしない。
- 実績・経歴・資格・効果の証拠となる体験を作らない。話し手の背景とエピソードは`03_AI感を消す文章ルール.md`の1.1の範囲で使える。確認済みの事実がなければ、調査範囲・比較や検証の量・手順の具体性など実際に示せる信頼材料で代える。
- 競合のプロフィールは調べない（`K5_Threadsアカウントの知識.md`のとおり）。
- 既存のプロフィールの修正や、名前だけ・プロフィールだけの依頼では、その部分だけを補い、3案を強制しない。

### プロフィールのnote案内とnoteの公開前提

- プロフィール本文にnoteへの案内を置くかは、`K5_Threadsアカウントの知識.md`の「プロフィールの作り方」の「置くリンク」で案ごとに決める（毎回置かない）。置くときは、その先に何があるかを話し手の言葉で言い、👇か↓を付ける。「プロフィールから」「プロフィールのnoteへ」と自分を指さない。準備中の表記を足さない。投稿本文のCTAは別で、実際の導線に合わせてプロフィールを案内してよい。
- 無料／有料の区分と提供条件はリンク先と管理情報で正確に保つ。有料記事を無料と書かない。
- プロフィール・投稿・CTAは、運用開始時には対応するnoteが公開され、導線に置かれている前提で書く。「作成中」「準備中」「近日公開」「公開後に読めます」と書かない。「契約を探す手順はプロフィールの無料noteへ」のように、実際の記事の内容と区分に合う現在形で案内する。記事が未公開・URLが未取得というだけで文面の制作や採用を止めない。
- 設計上の前提と実際の公開状態は分けて管理する。管理情報に「文面前提：note公開・導線設置済み」と「実際の公開状態・URL・設置の確認：確認結果または未確認」を分けて記録する。未取得のURLは作らず、本文に仮リンクや制作メモを混ぜない。外部に投稿するときだけ、実在するURL・記事の内容・導線の設置を確かめる。公開済みを前提にした文面の完成を、公開の確認済みとは報告しない。
- リンクは、プロフィールの約束と一致するnote記事への直リンクにする。noteのプロフィールトップに送らない。
- CTAの数字・提供物・約束（「3作業」「7日間」など）は、対応するnoteの実際の内容と一致する場合だけ使う。
- 表示名・本文の文字数と入力の制約を、実際の編集画面か最新の公式情報で確かめる。確かめられなければ表示確認待ちとし、完成にしない。

## 確認項目

- コンセプトが判定テスト10項目と表示前の6点を満たす。
- 同じコンセプトの下に、今回とは別の悩み・段階の有料noteを3本以上挙げられる（同じ悩みの手順違い・延長は数えない）。一段手前の悩みまで扱える。noteを読まない人にもフォローを続ける理由がある。
- 読者の言葉を独立した3種類以上の情報源で集め、発信者の投稿を根拠にしていない。届かなければLIMITEDとした。
- プロフィール・発信テーマがコンセプトから導かれている。プロフィールの型からコンセプトを逆算していない。
- 表示名が「名前｜肩書き」（K5「表示名」の型）で、プロフィールが短く分かり、フォローの価値がはっきりしている。
- noteとずれていない：案件カードの有料note・無料note（読者・到達点・約束・対象外・タイトル・CTA先）と照らし、ずれた言い方・noteにない約束・数字がない。ずれていればThreads側を直す。noteは直さない。
- 口調・一人称と、読者を一人として呼ぶ語がnoteと一致している（プロフィールの呼びかけは`K5_Threadsアカウントの知識.md`の型のとおり）。性別を推測せず、固定観念で語尾や人格を決めていない。
- 公開用の文面に内部の指示・角括弧・仮URLがない。
- 健康・美容・恋愛・スピリチュアル・お金・転職で成果・治療・未来・利益を保証していない。
- 後続のnoteの反映では、コンセプト・表示名・アイコンを作り直さず、主テーマを変えずにサブテーマへこのnoteを足した。プロフィールは案内の行だけを書き換えた。
- アイコンは発信方針の採用後に作り、採用前に投稿制作へ進んでいない。依頼済み・生成済み・採用済み・設定済みを区別した。
- アイコンの主役・画風が話し手とアカウントの雰囲気に合い、同K8の「アイコンの合格基準」を満たす。採用済みのnote画像は変更せず、その色や温度感を手がかりにした。

## 読む知識

- `K5_Threadsアカウントの知識.md`
- `K1_市場とジャンルの調査.md`：ジャンル調査ブリーフ
- `K3_口調7パターン.md`：口調の確認
- `K8_Threadsアイコンの知識.md`：アイコンの作り方・抽選・合格基準・依頼文（アイコン工程で読む）
