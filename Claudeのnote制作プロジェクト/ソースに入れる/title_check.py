# ---- 部品 1/4 ----
# K2_コピーの知識.md「タイトルのコード検査」のコードをbuild.pyが書き出したもの。直すときはK2を直す。
# 動かすとき：このコードの関数を呼ぶ行は try: の中に書き、except AssertionError as e: print('止まる：', *(e.args or ('直す所がある',))) で受ける。
import json
import re
from pathlib import Path
TITLE_WORDS = {
 '学ぶ内容と形式': (['講座', '教科書', 'マニュアル', 'ロードマップ', 'プログラム', '手順書', '実践講座', '作り方'], 3),
 '全体像・深さ': (['大全', '完全ガイド', '完全版', '攻略本', 'バイブル', '徹底解説', '全公開'], 2),
 '方法への関心': (['秘訣', 'コツ', '極意', 'ルール', '仕組み', 'メソッド', '戦略', 'レシピ', 'テクニック', '鉄板パターン', '攻略法'], 3),
 '手間を小さく': (['サクッと', 'テンプレート', 'コピペで', 'なぞるだけ', 'たった'], 2),
 '取り組める': (['初心者OK', '知識ゼロから', '実績ゼロから', 'スキマ時間で'], 2),
 '時間・量': (['今すぐ', '今日から', '最短', '短期集中'], 2),
 '好奇心・秘密': (['裏ワザ', '裏側', '裏メソッド', '秘密', '秘伝', '奥義', '禁断', '意外な', '丸わかり', '誰も教えてくれない'], 2),
 '秘匿': (['99%が知らない', '本当は教えたくない', 'ひた隠しにしている', 'ズルい', 'だけが知っている', 'マル秘', '悪用厳禁'], 2),
 '勢い': (['グッと', 'サクッと', 'ピタッと', 'スッと', '爆増'], 2),
 '強さ・変化': (['圧倒的', '劇的', '衝撃', '究極', '激変'], 1),
 '信頼': (['決定版', '体験談', '調査結果', '専門家監修'], 1),
}
TITLE_OTHER_WORDS = ['コツコツ']
def pick_words(table, key, store, redo=False, avoid=()):
 import hashlib
 saved = json.loads(open(store, encoding='utf-8').read()) if store and Path(store).exists() else None
 if saved and saved.get('key', key) != key:
  saved = None
 if saved and not redo:
  return saved['words']
 round_ = saved['round'] + 1 if saved else 0
 seen = set(saved['seen']) if saved else set(avoid)
 digest = lambda text: hashlib.sha256(text.encode()).hexdigest()
 import secrets
 salt = saved.get('salt') if saved and saved.get('salt') else secrets.token_hex(8)
 seed = digest(f'{key}-{round_}-{salt}')
 chosen = {row: sorted(words, key=lambda word: (word in seen, digest(f'{seed}-{row}-{word}')))[:count]
    for row, (words, count) in table.items()}
 if store:
  seen |= {word for words in chosen.values() for word in words}
  Path(store).write_text(json.dumps({'key': key, 'salt': salt, 'round': round_, 'words': chosen, 'seen': sorted(seen)}, ensure_ascii=False), encoding='utf-8')
 return chosen
def saved_words(store):
 return json.loads(open(store, encoding='utf-8').read())['words'] if Path(store).exists() else None
def _word_fits(name, i, word):
 before = name[i - 1] if i else ''
 after = name[i + len(word)] if i + len(word) < len(name) else ''
 alnum = lambda c: bool(c) and (c.isascii() and c.isalnum() or '０' <= c <= '９' or 'Ａ' <= c <= 'Ｚ' or 'ａ' <= c <= 'ｚ')
 return not ((alnum(word[0]) and alnum(before)) or (alnum(word[-1]) and alnum(after)))
def words_in(name, table, others=()):
 def spans_of(words, check=lambda start, word: True):
  return [(start, start + len(word), word) for word in words
    for start in range(len(name)) if name.startswith(word, start) and check(start, word)]
 other_spans = spans_of(others)
 words = {word for words, _ in table.values() for word in words}
 spans = [span for span in spans_of(words, lambda start, word: _word_fits(name, start, word))
    if not any(s <= span[0] and span[1] <= e for s, e, _ in other_spans)]
 return {word for start, end, word in spans
   if not any(s <= start and end <= e and (e - s) > (end - start) for s, e, _ in spans)}
def title_words(materials, store='title_words.json', redo=False):
 return pick_words(TITLE_WORDS, json.dumps(materials, ensure_ascii=False), store, redo)
MIMETIC_WORDS = '''
すやすや ぐっすり こてん こてっと ことん ころん ごろん ごろごろ からんころん ぴょん ぴょんと ぴょこん ぽーん どかーん ぼーん うとうと とろん すとん ぱたん ばたん ぱったり ばったり のんびり ゆったり まったり ほっこり ぽかぽか ぬくぬく ふかふか ふわふわ ふわっと ふわり ふんわり ほわっと
さっと さっさと さくっと さくさく さらっと さらり さらさら すっと するっと するする するり すっきり すっかり さっぱり ぱっと ぱぱっと ぱきっと ぱっきり ぴたっと ぴたり ぴったり ぴしっと ばしっと びしっと ばっちり きっちり きっぱり きっかり しっかり はっきり くっきり
ぐっと ぐんと ぐんぐん ぐいぐい ぐいっと ずばっと ずばり ずばずば すぱっと ばっさり ざっくり がっつり たっぷり ごっそり どっさり こっそり そっと そろっと そろそろ じわじわ じわっと じんわり じっくり じっと ちゃっかり ちゃちゃっと ちょこっと ちょこちょこ ちょっぴり ちらっと ちらり ちらちら ちらほら
めきめき めきっと みるみる どんどん どんと ぎゅっと きゅっと きゅんと きゅんきゅん どきっと どきどき どきり わくわく うきうき るんるん にこにこ にっこり にやり にやにや にやっと にんまり うっとり ほれぼれ めろめろ けろっと けろり ころっと ころり がらっと がらり ぱあっと きらきら きらり きらっと
つやつや つやっと つるつる つるっと つるん つるんと すべすべ もちもち もちっと ぷるぷる ぷるん ぷるんと ぷりぷり ぷりっと ぴかぴか ぴかっと てかてか しっとり もっちり ふっくら ぽっちゃり ほっそり すらっと すらり しゅっと ぺたんこ ぺたん ぺったんこ すとんと するんと ごそっと がくっと がくん がくんと
だらだら ぐだぐだ もたもた もやもや いらいら くよくよ うじうじ びくびく おどおど そわそわ はらはら ひやひや ぞっと ぞくぞく ぞわぞわ へとへと くたくた ぐったり げっそり がっかり がっくり ずるずる だらっと ぼーっと ぼんやり うっかり こっくり こくり ぱちっと ぱちぱち ばちっと かちっと かちかち かちり
ぴこん ぴろん ぽんと ぽんぽん ぽいっと ぽいと ぽろっと ぽろり ぽろぽろ ぼろぼろ ほろり ほろっと はらり ひらり ひらひら ふらっと ふらり ふらふら ゆらゆら ゆらり ぶらぶら ぶらり ぶらっと ぷらっと ぷらり ぱたぱた ばたばた どたばた てきぱき ちょこん ちょこんと ぽつん ぽつり ぽつぽつ ぽっと
しゃきっと しゃきしゃき しゃっきり きりっと きりり ぱりっと ぱりぱり かりっと かりかり こんがり とろとろ とろっと とろり ほくほく じゅわっと がばっと がばり がつんと がつん ずどん どかん どかんと どーん ばーん ぐさっと ぐさり ぐさぐさ ずきっと ずきずき ちくっと ちくちく ちくり ぴりっと ぴりぴり むかっと むかむか かっと
ぎゅうぎゅう ぎっしり びっしり みっちり ざくざく がっぽり がっぽがっぽ ちゃりん ちゃりんちゃりん ぽっかり すかすか がらがら がらんと しーん ぷつっと ぷつり ぷっつり すっぱり ずっしり どっしり ずっぽり どっぷり ずぶずぶ ぐるぐる くるっと くるり くるくる ころころ ちまちま こつこつ もりもり もくもく
ぐびぐび ごくごく ぱくぱく むしゃむしゃ もぐもぐ すいすい のびのび いきいき きびきび はきはき ほかほか ひんやり あっさり こってり ぴっちり ぱっちり ゆっくり ゆるっと ゆるゆる ゆるり ふっと ぼそっと ぼそり ぼそぼそ ぐすん しくしく めそめそ わっと がっと どっと はっと むっと ずらっと ずらり ざっと からっと からり からから
ぐにゃり ぐにゃぐにゃ ふにゃふにゃ ぷにぷに ぷよぷよ むちっと むちむち ぱんぱん ぺこぺこ ぺこり ぺこっと ぺろり ぺろっと ぱくっと がぶっと がぶり つんと ぴんと ぴんぴん しゃんと しゃきん びしばし ばしばし ぽかん ぽかんと きょとん きょとんと にこっと にこり はまり
ふわりと さらりと ぴたりと ずばりと きらりと すらりと ふんわりと ほんのり こんがりと しんなり ぼんやりと じんわりと ゆっくりと しっかりと たっぷりと ぎっしりと ころりと ぽろりと ほろりと ひらりと ふらりと ゆらりと くるりと するりと ぐんぐんと どんどんと すやすやと ごろんと ことんと ころんと ぱたんと ばたんと ぐっすりと すっきりと ぱっと ぽんと がらりと けろりと
'''.split()
MIMETIC = r'(?<![ァ-ヴー])([ァ-ヴ]{2})\1(?![ァ-ヴー])|(?<![ぁ-ゖ])(?!なかなか|くなくな|ないない)([ぁ-ゖ]{2})\2|(?<![ァ-ヴー])[ァ-ヴ]{1,3}ッと'
MIMETIC_PLAIN = '''
いらいら もやもや わくわく どきどき うきうき るんるん くよくよ うじうじ びくびく おどおど そわそわ はらはら ひやひや ぞくぞく ぞわぞわ へとへと くたくた ぐったり げっそり がっかり がっくり だらだら ぐだぐだ もたもた ぼんやり ぼーっと うっかり ほっと ほっこり のんびり ゆったり まったり
めろめろ らぶらぶ もてもて どろどろ ずぶずぶ ばらばら ぺらぺら ぎりぎり いきいき のびのび きびきび はきはき にこにこ にっこり うっとり ほれぼれ ぞっと むかむか むかっと ずきずき ちくちく ぴりぴり いやいや ばいばい ガチガチ がちがち
しっかり はっきり ゆっくり そろそろ あっさり こっそり きっちり きっぱり すっかり さっぱり ばっちり ぴったり たっぷり がっつり ざっくり ちゃっかり ちょっぴり らくらく こつこつ じっくり じっと ずっしり どっしり きっかり ちゃんと やっぱり すっきり くっきり しっとり こってり
'''.split()
def mimetics_in(text):
 kata = lambda w: ''.join(chr(ord(c) + 0x60) if 'ぁ' <= c <= 'ゖ' else c for c in w.rstrip('と')) + ('と' if w.endswith('と') else '')
 hira = lambda w: ''.join(chr(ord(c) - 0x60) if 'ァ' <= c <= 'ヶ' else c for c in w)
 found = {m.group(0) for m in re.finditer(MIMETIC, text)}
 for w in MIMETIC_WORDS:
  for form, pat in ((w, re.escape(w) + r'(?![くいぶ])'), (kata(w), r'(?<![ァ-ヴー])' + re.escape(kata(w)) + r'(?![ァ-ヴー])')):
   if re.search(pat, text):
    found.add(form)
 plain = {hira(w).rstrip('と') for w in MIMETIC_PLAIN + TITLE_OTHER_WORDS}
 found = {f for f in found if hira(f).rstrip('と') not in plain}
 return {f for f in found if not any(f != g and f in g for g in found)}
def _pain_words(pain_text, card_text='', genres=()):
 pain = {w for w in re.findall(r'[一-龥々ァ-ヴーA-Za-z](?:[いきしちみりえけせべめれ]?[一-龥々ァ-ヴーA-Za-z]){2,}', pain_text or '')
   if not re.fullmatch(r'[A-Za-z]+', w) and not any(g and (w in g or g in w) for g in genres)}
 rest = (card_text or '').replace(pain_text or '', '')
 pain |= {w for w in re.findall(r'(?<![一-龥々])[一-龥々]{2}(?![一-龥々])', pain_text or '')
    if not re.fullmatch(r'元彼|元カレ|元カノ|彼氏|彼女|上司|同僚|部下|子供|女性|男性|毎日|毎晩|毎朝|自分|在宅|仕事|時間|今日|返事|返信|連絡', w)
    and w not in rest and not any(g and (w in g or g in w) for g in genres)}
 return pain
def title_fact_phrases(starts, burdens, materials, pain_text='', card_text='', genre_word='', store='title_fact_phrases.json', redo=False):
 pain = _pain_words(pain_text, card_text, [genre_word])
 table = {}
 for kind, words in (('弱い出発点', starts), ('負担', burdens)):
  words = sorted({w.strip() for w in words if w.strip()})
  if not words:
   continue
  assert len(words) >= 4, (f'{kind}の言い方の候補が4つない（カードの意味から言い換えて4つ以上挙げる）', words)
  if kind == '弱い出発点':
   assert all('でも' in w for w in words), ('弱い出発点の候補は「〇〇でも\u25b3\u25b3」（出発点＋でも＋手に入る得）の形にする', words)
   _assert_distinct('得（でもの後）', [w.split('でも', 1)[1] for w in words], genre_word)
   _assert_distinct('出発点（でもの前）', [w.split('でも', 1)[0] for w in words], genre_word)
  else:
   _assert_distinct('負担', words, genre_word)
  ok = [w for w in words if _phrase_ok(kind, w, pain)]
  assert ok, (f'{kind}の言い方の候補が、どれもその置き場で使えない（悩みの欄の語・数字・秘匿の語・擬態語・なし／でも・負担の語を含まない核の語句にする）', words, sorted(pain))
  table[kind] = (ok, 1)
 key = json.dumps([materials, sorted(set(starts)), sorted(set(burdens)), pain_text or '', card_text or '', genre_word or ''], ensure_ascii=False)
 if not table:
  Path(store).write_text(json.dumps({'key': key, 'words': {}}, ensure_ascii=False), encoding='utf-8')
  return {}
 return {k: v[0] for k, v in pick_words(table, key, store, redo).items()}
# ---- 部品 2/4 ----
def _assert_distinct(label, parts, genre_word=''):
 norm = lambda t: re.sub(r'[【】！!\s]', '', t)
 content = lambda t: {w for w in re.findall(r'[一-龥々ァ-ヴー]{2,}|[一-龥々ァ-ヴーぁ-ゖ]{3,}', re.sub(r'(?<=[ぁ-ゖ一-龥ァ-ヴー])(?:が|を|に|で|と|は|も|の)(?=[ぁ-ゖ一-龥ァ-ヴー])', ' ', t))
       if not (genre_word and (w in genre_word or genre_word in w))}
 for i, a in enumerate(parts):
  for b in parts[i + 1:]:
   shared = content(a) & content(b)
   assert norm(a) != norm(b) and not shared, (f'{label}の候補が同じ中身の言い換えになっている（別の{label}にする）', a, b, sorted(shared))
def _phrase_ok(kind, w, pain):
 if any(pw in w for pw in pain) or mimetics_in(w) or _secret(w) or _numbered(w):
  return False
 if kind == '弱い出発点' and (_light(w) or _endured(w)):
  return False
 slots = {'弱い出発点': [dict(sub_from='弱い出発点', sub_form='【〇〇でも〜】', sub='【{}】', main='ケンカ別れした元彼との再会が決まる復縁の方法', type='弱さ前置き型'),
      dict(sub_from='弱い出発点', sub_form='〇〇でも〜！', sub='{}！', main='ケンカ別れした元彼との再会が決まる復縁の方法', type='弱さ前置き型')],
    '負担': [dict(sub_from='負担', sub_form='【〇〇なしで】', sub='【{}なしで】', main='ケンカ別れした元彼との再会が決まる復縁の方法', type='負担なし前置き型'),
     dict(sub_from='負担', sub_form='〇〇なしで〜！', sub='{}なしで仲直り！', main='ケンカ別れした元彼との再会が決まる復縁の方法', type='負担なし前置き型'),
     dict(sub_from='欲しい未来', sub='週末のデートが戻る', main='{}なしで元彼との再会が決まる復縁の方法', type='常識破壊型')]}
 for slot in slots[kind]:
  def ngs(text):
   text = text if kind != '弱い出発点' or 'でも' in text else text + 'でも仲直り'
   x = dict(slot, angle='目に見える変化', ending='方法', readback='一文。', missing=[], number='', number_kind='')
   x['sub'] = x['sub'].format(text); x['main'] = x['main'].format(text)
   return {re.sub(r'[0-9０-９]+', '', m) for m in check_title(x, [], [])}
  if ngs(w) - ngs('〇〇'):
   return False
 return True
def title_mimetics(candidates, materials, store='title_mimetics.json', redo=False):
 words = sorted({w.strip() for w in candidates if w.strip()})
 assert len(words) >= 8, ('擬態語の候補が8つない（テーマに合う語を8つ以上挙げる）', words)
 return pick_words({'擬態語': (words, 2)}, json.dumps(materials, ensure_ascii=False), store, redo)['擬態語']
TITLE_TYPES = ['期間前置き型', '弱さ前置き型', '負担なし前置き型', '数え型', 'されたい型', '常識破壊型', 'アカウント名式型']
TITLE_PROOF_TYPES = ['立場が教える型', '実績前置き型', '私でもできた型', '立場と勢い型']
TITLE_TYPE_CHECKS = {
 '期間前置き型': lambda s, m: re.search(r'たった|最短|[0-9０-９一二三四五六七八九十]', s),
 '弱さ前置き型': lambda s, m: 'でも' in s,
 '負担なし前置き型': lambda s, m: re.search(r'なし|ナシ|ゼロ|不要|いらず|OK', s),
 '数え型': lambda s, m: re.search(r'[0-9０-９]+選$', m.strip()),
 'されたい型': lambda s, m: re.search(r'(?:される|れる|られる)[^をにが]{1,12}$', m.strip()),
 '常識破壊型': lambda s, m: re.search(r'(?:なし|せず|ない|ずに|なくても)[^。]{0,4}(?:で|の)', m),
 'アカウント名式型': lambda s, m: '式' in m,
 '立場が教える型': lambda s, m: s.strip().endswith('教える') and 'たった' in m,
 '実績前置き型': lambda s, m: re.search(r'(?:できた|えた|れた|した)$', s.strip()),
 '私でもできた型': lambda s, m: s.strip().endswith('でもできた'),
 '立場と勢い型': lambda s, m: re.fullmatch(r'【[^】]+が教える】', s.strip()),
}
def title_types(materials, store='title_types.json', redo=False, proof=False, burdens=(), starts=()):
 types = [t for t in TITLE_TYPES if not (t in ('負担なし前置き型', '常識破壊型') and not set(burdens)) and not (t == '弱さ前置き型' and not set(starts))]
 types += TITLE_PROOF_TYPES if proof else []
 key = json.dumps([materials, types], ensure_ascii=False)
 saved = json.loads(Path(store).read_text(encoding='utf-8')) if Path(store).exists() else None
 previous = _four_types(saved['words']['型']) if saved else None
 four = _four_types(pick_words({'型': (types, len(types))}, key, store, redo)['型'])
 for _ in range(20):
  if len(four) == 3 and not (redo and four == previous):
   break
  four = _four_types(pick_words({'型': (types, len(types))}, key, store, True)['型'])
 return four
def _four_types(picked):
 stance = [t for t in picked if t in TITLE_PROOF_TYPES]
 picked = [t for t in picked if t not in stance[1:]]
 both = [t for t in picked if t in ('負担なし前置き型', '常識破壊型', '実績前置き型')]
 keep = both[:1] if both and picked.index(both[0]) < 2 else []
 picked = [t for t in picked if t not in both or t in keep]
 timed = [t for t in picked if t in ('期間前置き型', '立場が教える型')]
 picked = [t for t in picked if t not in timed[1:]]
 weak = [t for t in picked if t in ('弱さ前置き型', '私でもできた型')]
 picked = [t for t in picked if t not in weak[1:]]
 fact = [t for t in picked if t in ('期間前置き型', '弱さ前置き型', '負担なし前置き型', '常識破壊型')]
 return [t for t in picked if t not in fact[2:]][:3]
SECRET_RE = r'99%|(?:割|誰も|ほとんど|みんな)(?:の人)?が?知らない|教えたくない|教えてくれない|ひた隠し|ズルい|ずるい|だけが知って|マル秘|悪用厳禁|禁断|秘密|内緒'
def _endured(t):
 return bool(re.search(r'沈黙|黙る|黙って|我慢|ガマン|しない|送らない|追わない|ないのに|ずに|せずに|が勝ち', re.sub(r'(?:迷わ|焦ら|悩ま|ブレ|怖く|疲れ|落ち込ま|後悔し|失敗し|太ら|リバウンドし)ない|教えずに', '', t)))
def _numbered(t):
 return bool(re.search(r'[0-9０-９]|ひと言|[一二三四五六七八九十百]+(?:日|週間|週|ヶ月|か月|年|分|時間|秒|回|通|kg|キロ|万|円|歳|人|件)', re.sub(r'[0-9０-９]+選|99%|9割|三日坊主|[0-9０-９]+(?:〜|~)[0-9０-９]+歳', '', t)))
def _secret(t):
 return bool(re.search(SECRET_RE, t))
def _light(t):
 return bool(re.search(r'(?<![はこ])なし|ナシ|無し|ゼロ|不要|いらず|なぞる|なぞって|なぞるだけ|コピペ|そのまま送|送るだけ|送信OK|サクッと送|写すだけ|真似するだけ', t))
TITLE_SUB_FROM_TYPE = {'期間前置き型': '期間', '弱さ前置き型': '弱い出発点', '負担なし前置き型': '負担',
      '立場が教える型': '立場', '実績前置き型': '立場', '私でもできた型': '立場', '立場と勢い型': '立場'}
TITLE_SUB_MATERIALS = ['欲しい未来', '感情の山', '秘匿の語', 'サブなし']
_BENEFIT_NAI = r'(?:迷わ|焦ら|悩ま|ブレ|怖く|疲れ|落ち込ま|後悔し|失敗し|太ら|リバウンドし|動じ|振り回され|嫌われ|揺れ)な[いく]'
TITLE_SUB_CHECKS = {
 '期間': lambda s: re.search(r'[0-9０-９一二三四五六七八九十]+(?:日|週間|週|ヶ月|か月|年|分|時間|秒)|たった|最短|今日から|今すぐ', s),
 '弱い出発点': lambda s: re.search(r'でも', s),
 '負担': lambda s: re.search(r'(?<![はこ])なし|ナシ|無し|ゼロ|不要|いらず|だけ|OK', s),
 '欲しい未来': lambda s: len(re.sub(r'[【】！!「」]', '', s)) >= 5 and not re.search(r'で[】！!]?$', s.strip()) and not re.search(r'(?<![はこ])なし|ナシ|無し|ゼロ|不要|いらず|なぞ|コピペ|だけ|でも|ない|ず[にで】！!]|せず|卒業|終止符|サヨナラ|さよなら|終わり|から大?逆転', re.sub(_BENEFIT_NAI, '', s)),
 '感情の山': lambda s: len(re.sub(r'[【】！!「」]', '', s)) >= 5 and not re.search(r'で[】！!]?$', s.strip()) and not re.search(r'(?<![はこ])なし|ナシ|無し|ゼロ|不要|いらず|なぞ|コピペ|だけ|でも|ない|ず[にで】！!]|せず|卒業|終止符|サヨナラ|さよなら|終わり|から大?逆転', re.sub(_BENEFIT_NAI, '', s)),
 'サブなし': lambda s: s == '',
 '秘匿の語': lambda s: re.search(SECRET_RE, s),
}
TITLE_SUB_FORM_VARIANTS = {
 '期間': ['【たった〇〇で】', '【〇〇で】', '〇〇で〜！', '最短〇〇で〜'],
 '弱い出発点': ['【〇〇でも〜】', '〇〇でも〜！'],
 '負担': ['【〇〇なしで】', '〇〇なしで〜！'],
}
TITLE_SUB_FORM_CHECKS = {
 '【たった〇〇で】': lambda s: re.fullmatch(r'【たった[^】]+で】', s),
 '【〇〇で】': lambda s: re.fullmatch(r'【(?!たった)(?!最短)[^】]+で】', s),
 '〇〇で〜！': lambda s: re.fullmatch(r'(?!たった)(?!最短)[^【】]*で[^【】]+[！!]', s),
 '最短〇〇で〜': lambda s: re.fullmatch(r'【?最短[^【】]+で[^【】]*', s),
 '【〇〇でも〜】': lambda s: re.fullmatch(r'【[^】]+でも[^】]+】', s),
 '〇〇でも〜！': lambda s: re.fullmatch(r'[^【】]*でも[^【】]+[！!]', s),
 '【〇〇なしで】': lambda s: re.fullmatch(r'【[^】]*(?:なし|ナシ|ゼロ|不要|いらず)(?:で|でOK)】', s),
 '〇〇なしで〜！': lambda s: re.fullmatch(r'[^【】]*(?:なし|ナシ|ゼロ|不要|いらず)[^【】]+[！!]', s),
}
def title_sub_forms(types, materials, store='title_sub_forms.json', redo=False):
 picked = pick_words({k: (v, len(v)) for k, v in TITLE_SUB_FORM_VARIANTS.items()}, json.dumps(materials, ensure_ascii=False), store, redo)
 return _sub_form_combo(picked, types)
def _sub_form_combo(picked, types=()):
 import itertools
 used = {TITLE_SUB_FROM_TYPE.get(t) for t in types} if types else set(picked)
 brackets = sum(t == '立場と勢い型' for t in types)
 bare = sum(t in ('立場が教える型', '実績前置き型', '私でもできた型') for t in types)
 for combo in itertools.product(*picked.values()):
  forms = dict(zip(picked, combo))
  live = [f for k, f in forms.items() if k in used]
  if (brackets + sum(f.startswith('【') for f in live) <= 2 and sum(f.endswith('！') for f in live) <= 1
    and bare + sum(f == '最短〇〇で〜' for f in live) <= 1):
   return forms
TITLE_RESULT_ANGLES = ['周りの反応', '自分の気持ち', '目に見える変化', '毎日の得']
TITLE_ANGLE_CHECKS = {
 '周りの反応': lambda t: re.search(r'」(?:と|が|を)|言われ|褒められ|ほめられ|誘われ|聞かれ|頼まれ|頼られ|選ばれ|される|二度見|ざわつ|驚かれ|好かれ|求められ|追われ', t),
 '自分の気持ち': lambda t: re.search(r'楽しみ|堂々|平気|安心|自信|ドキドキ|ワクワク|スッキリ|ラク|余裕|笑顔|好きに|迷わ|焦ら|怖くな|気にならな|ホッと', t),
}
def title_angles(types, materials, store='title_angles.json', redo=False):
 pool = [a for a in TITLE_RESULT_ANGLES if a != '毎日の得' or re.search(r'時間|[0-9０-９]+分|お金|円|手間|毎日|毎晩|毎朝|残業|定時|家事|節約|稼', json.dumps(materials, ensure_ascii=False))]
 picked = pick_words({'切り口': (pool, len(pool))}, json.dumps(materials, ensure_ascii=False), store, redo)['切り口']
 return _assign_angles(types, picked)
# ---- 部品 3/4 ----
def _assign_angles(types, picked):
 rest = [a for a in picked if a != '周りの反応' or 'されたい型' not in types]
 return ['周りの反応' if t == 'されたい型' else rest.pop(0) for t in types]
def title_subs(types, materials, store='title_subs.json', redo=False):
 return _assign_subs(types, pick_words({'サブ': (TITLE_SUB_MATERIALS, len(TITLE_SUB_MATERIALS))}, json.dumps(materials, ensure_ascii=False), store, redo)['サブ'])
def _assign_subs(types, free):
 if '立場が教える型' in types:
  free = [f for f in free if f != '秘匿の語']
 out, i = [], 0
 for t in types:
  if t in TITLE_SUB_FROM_TYPE:
   out.append(TITLE_SUB_FROM_TYPE[t])
  else:
   out.append(free[i % len(free)]); i += 1
 return out
TITLE_SUB_FORMS = ['【】の短い言葉', '言い切り！', '前\u2192後の数', '「」のセリフ']
TITLE_MAIN_FORMS = ['〜する方法', '〇選・〇つの中身', '〇〇術・〇〇法', '「」の名前', '〜の作り方・ロードマップ', '呼び名の中身']
def title_forms(materials, store='title_forms.json', redo=False):
 picked = pick_words({'サブ': (TITLE_SUB_FORMS, 4), 'メイン': (TITLE_MAIN_FORMS, 4)}, json.dumps(materials, ensure_ascii=False), store, redo)
 return [{'sub': a, 'main': b} for a, b in zip(picked['サブ'], picked['メイン'])]
TITLE_ENDINGS = {
 '方法': r'方法$',
 '〜術・〜法': r'(?:術|(?<!方)法)$',
 'コツ・秘訣': r'(?:コツ|秘訣|極意)$',
 'テク・テクニック': r'(?:テク|テクニック)$',
 'ルール・習慣': r'(?:ルール|習慣)$',
 'ロードマップ・教科書・攻略本': r'(?:ロードマップ|教科書|攻略本)$',
}
def title_endings(types, materials, store='title_endings.json', redo=False):
 return _assign_endings(types, pick_words({'締め': (list(TITLE_ENDINGS), 4)}, json.dumps(materials, ensure_ascii=False), store, redo)['締め'])
def _assign_endings(types, picked):
 out, rest = [], list(picked)
 for t in types:
  pick = next((e for e in rest if not (t in ('立場が教える型', '期間前置き型') and e == '方法')), rest[0] if rest else None)
  out.append(pick); rest = [e for e in rest if e != pick]
 return out
def _form_ok(kind, form, text):
 t = text.strip()
 rules = {
  '【】の短い言葉': lambda: t.startswith('【') and t.endswith('】'),
  '言い切り！': lambda: re.search(r'[！!]$', t),
  '前\u2192後の数': lambda: '\u2192' in t,
  '「」のセリフ': lambda: '「' in t,
  '〜へ（なりたい状態）': lambda: t.endswith('へ') and not re.search(r'(?:私|女|女性|主婦|ママ|パパ|派|人|あなた|さん|投資家|会社員|女子|男子)へ$|卒業へ$', t),
  '〜する方法': lambda: re.search(r'方法$', t),
  '〇選・〇つの中身': lambda: re.search(r'[0-9０-９一二三四五六七八九十]+(?:選|つ)', t),
  '〇〇術・〇〇法': lambda: re.search(r'(?:術|法)[」』]?$', t) and not t.endswith('方法'),
  '「」の名前': lambda: re.search(r'「[^」]+」$', t),
  '〜の作り方・ロードマップ': lambda: re.search(r'(?:作り方|ロードマップ)$', t),
  '呼び名の中身': lambda: True,
 }
 return bool(rules.get(form, lambda: False)())
def ai_shapes(text):
 t = re.sub(r'\s', '', text)
 hits = []
 if (re.search(r'[一-龥ァ-ヴ][ぁ-ん一-龥ァ-ヴー]{0,6}か[一-龥ァ-ヴ][ぁ-ん一-龥ァ-ヴー]{0,6}か(?=[をでがのに迷決分0-9０-９]|$)', t)
   or re.search(r'[一-龥][ぁ-ん]{0,3}[うくぐすつぬぶむる]・[一-龥][ぁ-ん]{0,3}[うくぐすつぬぶむる](?![ぁ-ん])', t)):
  hits.append('決める中身を「AかBか」で並べている（ジャンルの呼び名で言う）')
 if (re.search(r'(?:[たるいくすつうむぶぐぬ]|」)(?:夜|朝|晩|夜中|週末|休日|日)(?:に|の|は|を|こそ|も)', t) or '今夜の' in t
   or re.search(r'の(?:夜|朝|晩|夜中)(?:に|の)', t)):
  hits.append('動作や心の声で時間・場面を飾っている（〜ときの・〜と思ったらで言う）')
 if re.search(r'[0-9０-９一二三四五六七八九十]+(?:要素|本柱|段(?!階)|大原則)', t):
  hits.append('漢語の数のラベル（「〇つの」＋普段の名詞で言う）')
 if re.search(r'(?:要素|原理|方程式|真髄|伝授|施策|戦術|種明かし|全工程|裏ルート|カリキュラム)[」』！!]?$', t):
  hits.append('中身に結びつかない締めの語（原因・ルール・手順など中身を指す名詞にする）')
 if re.search(r'ても[ぁ-ん一-龥ァ-ヴー]{0,6}ない(?=[一-龥ァ-ヴ])', t):
  hits.append('「〜ても〜ない」の打ち消しで飾っている（守れること・手に入るもので言う）')
 u = re.sub(r'もう|すぐ|全く|たった|まだ|よく|早く|深く|強く|長く|少し|間違った', '', t)
 links = [m for m in re.finditer(r'(?:[一-龥ァ-ヴ][ぁ-ん]{0,3}(?:る|う|ぐ|す|つ|ぬ|ぶ|む|た|だ|ない)|する|なる|できる|れる|せる)(?=[一-龥ァ-ヴA-Za-z0-9０-９])', u)
    if not re.match(r'(?:女|男|人|私|僕|俺|彼|ママ|パパ|主婦|夫|妻|子|自分|側|女性|男性|会社員|者|前|後|時|間|度|瞬間|直後|直前)', u[m.end():])]
 if len(links) >= 2:
  hits.append('動詞の句を2つ重ねて名詞にかけている（修飾は1つにする）')
 for verb in re.finditer(r'回す|回せる|当てはめる|仕込む|そろえる', t):
  if not re.search(r'(?:を|から)[^をから]{0,10}$', t[:verb.start()]):
   hits.append('「何を」が抜けた動詞（回す・逆算する・当てはめるなど）')
   break
 if re.search(r'逆算', t) and not re.search(r'から[^から]{0,6}逆算', t):
  hits.append('「何から」が抜けた逆算')
 if re.search(r'(?<![ぁ-んれ])続ける', t) and not re.search(r'を[^を]{0,10}続ける', t):
  hits.append('「何を」が抜けた動詞（続ける）')
 if re.search(r'(?:でいい|で済む|でOK|だけでいい)(?=[一-龥ァ-ヴ])', t):
  hits.append('「〜でいい・〜で済む」と言い切ってから名詞を付けている')
 if any(not re.search(r'(?<!とき)(?<!時)(?<!後)(?<!前)(?<!日)(?<!うち)(?<!よう)[にへ][^にへ]{0,8}$', t[:m.start()]) for m in re.finditer(r'戻(?:る|れる|せる)', t)):
  hits.append('「何に」戻るかが抜けている')
 if re.search(r'(?:スルー|無視|冷却期間|片思い|ケンカ|喧嘩|含み損|イヤイヤ期)中', t):
  hits.append('状態に「中」を付けている（〜の彼・〜されてもで言う）')
 if re.search(r'(?<!ロード)マップ[」』！!]?$', t):
  hits.append('中身の分からない「〇〇マップ」で締めている')
 return hits
def check_title(x, excluded_terms, redundant_terms=()):
 s,m=x['sub'],x['main']; one=s+m; ng=[]
 angle = x.get('angle')
 if angle not in TITLE_RESULT_ANGLES:
  ng.append('結果の切り口（angle）がない（title_anglesで割り当てた切り口を書く）')
 elif angle in TITLE_ANGLE_CHECKS and not TITLE_ANGLE_CHECKS[angle](m):
  ng.append(f'結果を割り当てた切り口（{angle}）で言っていない')
 sub_from = x.get('sub_from')
 if sub_from not in TITLE_SUB_CHECKS and sub_from != '立場':
  ng.append('サブの材料（sub_from）がない（title_subsで割り当てた材料を書く）')
 elif sub_from == '弱い出発点' and re.search(r'でも(?:まだ)?(?:間に合う|OK|大丈夫|できる)', s):
  ng.append('「〜でも」のあとを間に合う・OK・大丈夫で済ませている（何が手に入るかを言う）')
 elif sub_from in ('期間', '負担') and re.search(r'(?<![どいだ誰])でも', s):
  ng.append('サブの材料が期間・負担なのに、弱さ（〜でも）を混ぜている（前置きの材料は1つ）')
 elif sub_from in TITLE_SUB_FORM_VARIANTS and not (x.get('sub_form') in TITLE_SUB_FORM_CHECKS and TITLE_SUB_FORM_CHECKS[x['sub_form']](s.strip())):
  ng.append(f"サブが割り当てた前置きの言い方（{x.get('sub_form')}）になっていない（title_sub_formsの言い方で書く）")
 elif sub_from in TITLE_SUB_CHECKS and not TITLE_SUB_CHECKS[sub_from](s):
  ng.append(f'サブが割り当てた材料（{sub_from}）で書かれていない（欲しい未来・感情の山のサブには、負担・我慢・状況の語を入れない）')
 if re.search(r'[、，]', one): ng.append('16 読点がある（読点は使わない。語順を変えるか【】・！で区切る）')
 if any(re.search(r'[^・、｜\s]{1,12}[・、][^・、｜\s]{1,12}[・、][^・、｜\s]{1,12}', part) for part in (s, m)):
  ng.append('16 3つの並列がある（くくる言葉にするか2つまでにする）')
 letters = re.sub(r'[\s【】「」『』｜|！!？?、。〜～・\u2026]', '', one)
 if letters and len(re.findall('[ぁ-ん]', letters)) / len(letters) > 0.5:
  ng.append('23 ひらがなが半分を超えている（助詞でつなぐ説明にせず、名詞でまとめる）')
 if len(re.findall(r'から|まで|ても|でも|ながら|ために|ための|だけで', one)) > 1:
  ng.append('23 条件のつなぎ（〜ても・〜でも・〜から・〜ながら・〜ために）が2つ以上（条件を1つに絞る）')
 if any(len(b) > 14 for b in re.findall(r'【([^】]*)】', one)):
  ng.append('23 【】の中が14字を超えている（短い言葉にして、文にしない）')
 if len(s.strip()) > 16: ng.append(f'27 サブが16字を超えている（{len(s.strip())}字）')
 limit = 36 if s == '' else 28
 if len(m.strip()) > limit: ng.append(f'27 メインが{limit}字を超えている（{len(m.strip())}字。条件を1つ削る）')
 if re.search(r'[｜|]|[〜～].+[〜～]', m): ng.append('27 メインに「｜」「〜〜」の副題がある（サブと合わせて3層になる）')
 repeated = sorted(w for w in set(re.findall(r'[一-龥々ァ-ヴーA-Za-z]{2,}', s)) if w in m)
 for group in (r'稼|収入|収益|副収入|入金|お金', r'痩せ|やせ|減量|[0-9０-９.]+\s*(?:kg|キロ)'):
  if re.search(group, s) and re.search(group, m): repeated.append(f'同じ意味（{group.split("|")[0]}\u2026）')
 if repeated: ng.append(f'27 サブとメインで同じ語をくり返している{repeated}')
 for part in (s, m):
  if len(re.findall(r'(?<=[一-龥々ァ-ヴーA-Za-z0-9０-９」』])の', part)) >= 2 or re.search(r'の[0-9０-９一二三四五六七八九十]+つの', part):
   ng.append('31 「の」が続いて読みにくい（名詞＋数の「の」を省くか、語を削る）')
   break
 if re.search(r'完全版|大全|完全ガイド|全手順|すべて|全部', one) and re.search(r'1通目|最初の1|[1１一]通の|[1１一]つだけ', one):
  ng.append('31 範囲を言う語（完全版・大全など）と、1つの場面だけの中身が食い違っている')
 if re.search(r'を(?:やめ|止め)て', one): ng.append('33 「〜をやめて」を使っている（「〜なしで」などの一言に縮める）')
 if '嘘' in one: ng.append('33 「嘘」は「ウソ」と書く（視認性）')
 if re.search(r'(?:ネット|SNS)の(?:意見|声)(?:なし|ナシ|ゼロ)', one): ng.append('33 「ネットの意見なし」は意味が一度で取れない（SNS見てブレない のように言う）')
 if re.search(r'通知が鳴|通知を鳴', one): ng.append('33 「通知が鳴る」は意味が一度で取れない（相手から何が来るかを言う）')
 if re.search(r'(?:元彼|元カレ|元カノ|彼氏|彼女|上司|同僚|夫|妻)(?:LINE|ライン|メール|DM)', one): ng.append('33 相手の語と手段の語をつないだ造語がある（〇〇に送るLINE のように助詞で言う）')
 sub_t = s.strip()
 if (re.fullmatch(r'【[^】]*(?:派|女子|女|ママ|パパ|会社員|主婦|人|さん|初心者|向け|にも|から)】', sub_t)
   or re.search(r'(?:主婦|ママ|パパ|会社員|女子|女性|男性|人)$', sub_t) or re.search(r'[？?]$', sub_t)):
  ng.append('34 サブが読者の呼び名・状態・問いかけだけになっている（手に入る未来か、期間・負担なしの前置きにする）')
 if re.search(r'(?:理由|ワケ|わけ|原因|正解)[」』！!？?]*$', m.strip()) or re.search(r'のが正解', one): ng.append('35 原因を明らかにする系で締めている（ベネフィットで締める）')
 if re.search(r'使える|効果的な|超具体的|になるための|設計図|あなたの', one): ng.append('35 「使える」「効果的な」「〜になるための」「設計図」「あなたの」など中身のない語・自己満の語を使っている（ベネフィットの言葉にする）')
 if re.search(r'(?:既読スルー|既読無視|スルー|無視|返信|返事)(?:なし|ゼロ)(?!から)', one): ng.append('33 相手がすることに「なし・ゼロ」を付けている（読者が自分でやめられる行動に付ける）')
 if re.search(r'[0-9０-９一二三四五六七八九十]+つの[^でにを]{1,8}で[^。]{1,14}方法$', m.strip()):
  ng.append('33 「〇つの〇〇で〜する方法」になっている（「〜する〇つの〇〇」にする）')
 if re.search(r'(?:私|女|女性|主婦|ママ|パパ|派|人|あなた|さん|投資家|会社員|女子|男子|毎日|日々)へ[！!]?$|卒業へ[！!]?$', s.strip()):
  ng.append('32 サブの「〜へ」が人への呼びかけか「卒業へ」になっている（なりたい状態＋へにする）')
 if re.search(r'(?:通|通目|返信|返事|ラリー|件)[^\u2192]{0,3}\u2192|\u2192[^\u2192]{0,6}(?:通|通目|返信|返事|ラリー)', one):
  ng.append('32 やり取りの数（通・返信）を前と後の数にしている（成果として測る量にだけ使う）')
 if re.search(r'[0-9０-９]+\s*[〜～\-－]\s*[0-9０-９]+\s*(?:時間|分|万円|円|kg|キロ|回|通|件)', one):
  ng.append('32 幅のある数（〇〜〇時間など）を入れている（一言にするか1つの数にする）')
 for a, b in re.findall(r'([^\u2192【】！!？?\s]{0,8})\u2192([^\u2192【】！!？?\s]{0,8})', one):
  if not (re.search(r'[0-9０-９]', a) and re.search(r'[0-9０-９]', b)):
   ng.append('25 「\u2192」が数と数をつないでいない（状態を矢印で飛ばさない）')
   break
 if re.search(r'【(?:全公開|暴露|大公開)】', one) and not x.get('proof'):
  ng.append('25 【全公開】【暴露】は確かめた実績があるときだけ（proofに記録の語句を書く）')
 ng += [f'AI感 {hit}' for part in (s, m) for hit in ai_shapes(part)]
 bare = s.strip().rstrip('！!')
 if not s.strip().startswith('【'):
  if re.search(r'(?:(?<!も)の|で|を|に|が|と|から|まで|より|ば|たら|なら)$', bare): ng.append('1 サブが助詞で切れている')
 if not str(x.get('readback', '')).strip().endswith('。'): ng.append('書き戻しの一文（readback）がない')
 if x.get('missing'): ng.append(f"書き戻しで補った語がある{x['missing']}（作り直す）")
 if '\u00d7' in one: ng.append('AI感 「\u00d7」で掛け合わせている（助詞でつなぐ）')
 if re.search(r'(?:攻略法|攻略本|講座|教科書|マニュアル|ロードマップ|手順書|方法|コツ|秘訣|極意|メソッド|レシピ|ルール|テクニック|パターン|入門|ガイド)[】！!]*$', s.strip()):
  ng.append('1 サブが商品の形・方法の呼び名で終わっている（ベネフィットにする）')
 if re.search(r'(?:でも|ても)$', bare.strip('【】').rstrip('！!')): ng.append('1 サブが「〜でも・〜ても」の弱さだけで終わっている')
 if re.search(r'こらえ|我慢する|耐え|せずに待て|踏ん張', one): ng.append('35 読者に頑張らせる言い方をしている（こらえる・耐える など。出来ちゃった形にする）')
 for hit in re.finditer(r'(?:返信|連絡|返事|LINE|「[^」]+」)(?:が|を)?(?:来る|届く|もらえる)', one):
  before = one[:hit.start()]
  if not re.search(r'(?:彼|元彼|元カレ|元カノ|相手|上司|同僚|客|クライアント|夫|妻|先方|企業)(?:から|の)[^から]{0,6}$', before):
   ng.append('35 「来る・届く」の結果に送り手（〇〇から）がない（誰から来るかを言う）')
   break
 if re.search(r'言わせ|(?:連絡|返信|返事|告白|復縁)させ', one): ng.append('35 相手の行動を使役（言わせる・〜させる）で言っている（「〜と言われる」「〜される」の受け身にする）')
 if re.search(r'(?:したく|会いたく|返信したく|連絡したく|追いたく|戻りたく)なる', one): ng.append('35 結果を相手の気持ち（〜したくなる）で言っている（読者に起きる出来事で言う：連絡が来る など）')
 if 'たった' in one and re.search(r'方法[」』！!]*$', m.strip()): ng.append('35 「たった〇〇で」の技を「方法」で締めている（極意・マル秘テク・秘訣のような技の名前で締める）')
 if re.search(r'(?<!方)方(?:[0-9０-９]+選)?[」』！!]*$', m.strip()): ng.append('35 「〜方」（過ごし方・やり方 など）で締めている（title_endingsの締めにする）')
 hit = re.search(r'(?:(?:ない|ないで|ずに|せずに)(?:過ごす|待つ|いる|おく)?(?:人|女性|女子|女|ママ|主婦|私|派)?の?|(?:なし|ナシ|ゼロ|不要)の)(?:[^\s【】ぁ-ん]{1,6}式)?(?:[一-龥々ァ-ヴーA-Za-zＡ-Ｚ0-9０-９]|の|(?<=[一-龥])[りきしみいえけせちびひつ](?=[一-龥ァ-ヴー])){1,14}(?:[0-9０-９]+選)?[」』！!]*$', m.strip())
 if (hit and not re.search(r'99%|知らない|教えたくない|ひた隠し|ズルい|ずるい|だけが知って|マル秘|悪用厳禁|秘訣|極意|裏|グッと|サクッと|ピタッと|スッと|爆|秘密|禁断', m)
   and not re.search(r'(?:迷わ|焦ら|悩ま|ブレ|怖く|疲れ|落ち込ま|後悔し|失敗し|太ら|リバウンドし|れ)な', m.strip()[max(0, hit.start() - 6):hit.start() + 1])
   and not re.search(r'(?:できる|える|れる|来る|届く|決まる|なる)(?=[^ぁ-ん])|(?:できる|える|れる|来る|届く|決まる|なる)$', m.strip()[:hit.start()])):
  ng.append('35 方法の名前の前が「〜しない・〜なしの」だけ（結果か、秘匿・勢いの語で中身のうまみを言う）')
 if re.fullmatch(r'(?:[一-龥々ァ-ヴーA-Za-zＡ-Ｚ0-9０-９]|の|(?<=[一-龥])[りきしみいえけせちびひつ](?=[一-龥ァ-ヴー]))+[」』！!]*', m.strip()) and not re.search(r'99%|知らない|教えたくない|ひた隠し|ズルい|ずるい|マル秘|悪用厳禁|秘訣|極意|裏|爆|秘密|禁断|鉄板|最強', m):
  ng.append('35 メインが方法の名前だけ（前に結果か中身のコピーを置く）')
 if re.search(r'(?:毎日|日々|毎晩|夜|生活|後悔|不安|モヤモヤ|イライラ|罪悪感)(?:とは|とも|に|は|よ|の)?(?:もう|今日で)?(?:終止符|サヨナラ|さよなら|バイバイ|卒業|おさらば|終わり)', one):
  ng.append('AI感 状況を言ってから終わらせている（終わった先に手に入る得で言う）')
 if (set(re.findall(r'([一-龥])[わらかさたまがばなけせてねめれえ]ない', one)) & set(re.findall(r'([一-龥])[わらかさたまがばな]?れる', one))) and 'のに' not in one:
  ng.append('AI感 同じ動詞の受け身と否定が並んでいる（対比は「〜ないのに〜れる」で1回だけ）')
 if re.search(r'[！!](?=.)', m.strip()): ng.append('27 メインの途中に「！」がある（サブとメインの2層にする）')
 if re.search(r'(?:でも|ても|なしで|ずに|のに)[^｜】！!]{0,12}?[^\sをと｜【】]{2,8}と[^\sをと｜【】]{2,8}を', m):
  ng.append('27 メインに条件と2つの並列が両方ある（どちらか1つにする）')
 if re.search(r'20[0-9]{2}年?(?:ver|版|最新|度)|最新版|ver\.?[0-9]', one, re.I): ng.append('35 時期の限定（〇年ver・最新版）を入れている（タイトルに要らない）')
 if re.search(r'人生(?:を|が)?(?:変え|変わ|逆転|好転|激変)|幸せな', one): ng.append('35 結果が抽象的（人生を変える・幸せな など）。何ができるようになるか具体的に言う（金額・転職・禁酒できた・一生大事にされる など）')
 if '必見' in one: ng.append('35 「〜な人必見」を入れている（対象の呼びかけは要らない）')
 if re.search(r'プレミアム|ガイドブック', one): ng.append('35 読者に分からない自己満の語を使っている')
 if len(re.findall(r'取説|取扱説明書|ロードマップ|教科書|マニュアル|攻略本|ガイドブック|ルールブック|手引き|完全攻略|バイブル|大全', one)) >= 2: ng.append('35 形の名詞を2つ重ねている（1つにする）')
 if re.search(r'夜(?!泣|勤|職)', one): ng.append('AI感 「夜の〜・夜中の〜」で場面を飾っている（場面を外し、その裏の気持ちか得で言う）')
 if re.search(r'(?:後悔|ヘトヘト|クタクタ|イライラ|モヤモヤ|罪悪感|自己嫌悪)(?:ゼロ|なし|ナシ)', one): ng.append('33 気持ちに「ゼロ・なし」を付けている（何が手に入るかで言う）')
 if re.search(r'(?:既読スルー|既読無視|未読無視|音信不通|ブロック|振られ|失恋|含み損|赤字)(?:で|を)(?:大)?逆転', one): ng.append('33 悪い出発点に「で・を逆転」を付けている（「〜から大逆転」にする）')
 if re.search(r'[一-龥][いきしちにひみりえけせてねべめれぎじび]方(?!法)', one): ng.append('35 「〜方」（断り方・過ごし方など）を使っている（中身の名詞か結果で言う）')
 gw = x.get('genre_word') or ''
 if gw and re.search(r'[一-龥ァ-ヴーA-Za-z](?:[ぁ-ん]?[一-龥ァ-ヴーA-Za-z])+の' + re.escape(gw), one) and not re.search(r'(?:毎日|毎晩|毎朝|大人|ママ|主婦|女性|男性|女子|社会人|会社員|以上|以内|時間|分)の' + re.escape(gw), one):
  ng.append('31 ジャンル語に「〇〇の」を前からかけている（「ジャンル語の〇〇」の順にする）')
 if re.fullmatch(r'【?(?:振られて|別れて|失恋して|離婚して|始めて)[^】！!]{0,6}】?[！!]?|【?[0-9０-９一]日[0-9０-９]+(?:時間|分)の[^】！!]{1,8}】?[！!]?', s.strip()):
  ng.append('34 サブが経過の期間・状態の説明だけ（状況の裏の気持ちか得に訳す：毎月頼まれる\u2192営業なし、アプリを何度も開く\u2192値動きにメンタルを削られない）')
 if re.search(r'(?:なし|ナシ|ゼロ|不要|いらず)', s) and x.get('type') != '負担なし前置き型':
  ng.append('24 負担なし前置き型でない案のサブに「〜なし・〜ゼロ」がある（割り当てた型の前置きにする）')
 if re.search(r'(?:でも|ても)(?:間に合う|OK|大丈夫)?[】！!]?$', s.strip()) and x.get('type') != '弱さ前置き型':
  ng.append('24 弱さ前置き型でない案のサブが「〜でも」の前置き（割り当てた型の前置きにする）')
 if re.search(r'待つ|待てる|待って', one): ng.append('35 「待つ」をコピーにしている（待った先に手に入る得で言う）')
 if re.search(r'止まる|止められる|やめられる|我慢できる|ガマンできる', s):
  ng.append('21 サブで読者の行動が止まる（やめた行動でなく、その先に手に入る得で言う。メインの方法と食い違わせない）')
 genre = x.get('genre_word') or ''
 if (genre and re.search(re.escape(genre) + r'(?:は|も)?(?:[0-9０-９一二三四五六七八九十]+(?:時間|分|日|回|週間|ヶ月|か月)(?:以上)?(?:も|は)?)?(?:ゼロ|なし|ナシ|無し|不要)', one)) or re.search(r'[0-9０-９]+(?:時間|分|日|回|週間|ヶ月|か月)の[^\s【】]{1,8}(?:ゼロ|なし|ナシ|不要)', one):
  ng.append('33 「ゼロ・なし」を題材そのもの（ジャンル語）か「数＋の＋行動」に付けている（読者の負担になっている行動に付ける）')
 if re.search(r'(?:スルー|無視)された(?:後|あと)', one): ng.append('35 当たり前の受け身（〜された後）を使っている（〜後で足りる）')
 if re.search(r'(?<!して)(?<!別れて)(?<!から)(?:半年|[0-9０-９]+ヶ月|[0-9０-９]+か月|[0-9０-９]+年)後も', one): ng.append('35 起点のない期間（半年後も など）（何からどれだけかを言う）')
 number = x.get('number', '')
 kinds = ('期間', '回数', '頻度', '手間', '費用', '手順数', '数え', '結果の量', '成果までの期間')
 if number:
  if number not in one or not re.search(r'[0-9０-９]', number):
   ng.append('5 数字の句（number）がタイトルにない')
  if x.get('number_kind') not in kinds: ng.append('5 数字が読者の現状か意味が未確認')
 if re.search(r'のを目指|[るたいう]を?目指', one): ng.append('18 文を名詞にして「目指す」につないでいる（名詞のゴール＋を目指す、か方法の名詞にかける）')
 if re.search(r'日が増え|しやすくな|やすくなる|自然に(?:減|な)|できるようにな|が減る|を減らす', one):
  ng.append('29 慎重な言い方（〜日が増える・〜やすくなる・自然に減る など）をしている（同じゴールを勢いのある言葉で言い切る）')
 if re.search(r'【(?:短期集中|今すぐ|今日から|今夜|最短|秘密|秘伝|裏ワザ|裏側|裏メソッド|初心者OK|知識ゼロから|実績ゼロから|スキマ時間で|サクッと|徹底解説|丸わかり|圧倒的|劇的|衝撃|究極|激変|禁断|奥義)】', one):
  ng.append('29 【】の中が語の表の語だけ（読者が手に入れるものを言う）')
 br=one.count('【')+one.count('「')
 if br>1: ng.append('6 括弧が2か所以上')
 if '【' in m: ng.append('6 メインに【】')
 if '【' in s and not re.fullmatch(r'【[^】]*】',s.strip()): ng.append('6 サブの【】の後ろに文')
 if re.search(r'【[^】]*「',one): ng.append('6 【】の中に「」')
 if len(s)>len(m): ng.append(f'7 サブ{len(s)}字>メイン{len(m)}字')
 for term in redundant_terms:
  if term and term in one: ng.append(f'10 省いても伝わる語句「{term}」')
 for term in excluded_terms:
  if term and term in one: ng.append(f'14 コンセプトからの流用「{term}」')
 return ng
# ---- 部品 4/4 ----
def _assignment_words(x):
 words = set()
 if x.get('type') == '立場が教える型' or x.get('sub_form') == '【たった〇〇で】':
  words.add('たった')
 if x.get('sub_form') == '最短〇〇で〜':
  words.add('最短')
 if x.get('type') != '数え型' and x.get('ending') in TITLE_ENDINGS:
  words |= set(re.findall(r'[一-龥々ァ-ヴー]+', TITLE_ENDINGS[x['ending']]))
 return words
def same_wording(texts, ignore='', tail=3, span=6):
 norm = lambda s: re.sub(r'[\s。、．，・！？!?「」『』（）()【】〜～\u2026ー\-｜|\u25b6\ufe0e\u25b6]', '', s)
 segs = [s for s in re.split(r'[\s。、．，・！？!?「」『』（）()【】〜～\u2026\-｜|／/＝=：:；;]+', ignore) if s]
 words = sorted({w for s in segs for w in re.findall(r'[一-龥々]{2,}|[ァ-ヴ]{2,}|[A-Za-z0-9０-９]+(?:[ヶか]?[月日年週分時]|kg|円|%)?', s)}, key=len, reverse=True)
 grams = {s[k:k + 4] for s in segs for k in range(len(s) - 3)}
 grams = {g for g in grams if re.search(r'[^ぁ-ゖ]', g)}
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
def render_title_choices(options, excluded_terms, redundant_terms=(), chosen=None, requested=(), card_text=None, previous=(), pain_text=None):
 assert len(options) == 3, ('候補が3案ない（落ちた案を直して3案そろえる）', len(options))
 for x in options:
  assert not check_title(x, excluded_terms, redundant_terms), check_title(x, excluded_terms, redundant_terms)
 assert Path('title_types.json').exists() and Path('title_subs.json').exists(), 'title_types・title_subsを実行していない（型とサブの材料は自分で選ばない）'
 assigned = _four_types(json.loads(Path('title_types.json').read_text(encoding='utf-8'))['words']['型'])
 subs = _assign_subs(assigned, json.loads(Path('title_subs.json').read_text(encoding='utf-8'))['words']['サブ'])
 for x in options:
  assert x.get('type') in assigned, ('型がtitle_typesの割り当てにない', x.get('type'), assigned)
 assert [x['type'] for x in options] == assigned, ('30 3案の型の並びがtitle_typesの順と違う（割り当ての順に並べる）', [x['type'] for x in options], assigned)
 assert Path('title_endings.json').exists(), 'title_endingsを実行していない（締めの形は自分で選ばない）'
 endings_assigned = _assign_endings(assigned, json.loads(Path('title_endings.json').read_text(encoding='utf-8'))['words']['締め'])
 for x in options:
  if x['type'] != '数え型':
   assert x.get('ending') == endings_assigned[assigned.index(x['type'])], ('30 締めの形が割り当てと違う', x['type'], x.get('ending'), endings_assigned[assigned.index(x['type'])])
 assert Path('title_angles.json').exists(), 'title_anglesを実行していない（結果の切り口は自分で選ばない）'
 angles = _assign_angles(assigned, json.loads(Path('title_angles.json').read_text(encoding='utf-8'))['words']['切り口'])
 for x in options:
  assert x.get('angle') == angles[assigned.index(x['type'])], ('結果の切り口が割り当てと違う', x['type'], x.get('angle'), angles[assigned.index(x['type'])])
 needs_fact = any(x.get('sub_from') in ('弱い出発点', '負担') or x.get('type') == '常識破壊型' for x in options)
 if needs_fact:
  assert Path('title_fact_phrases.json').exists(), 'title_fact_phrasesを実行していない（弱い出発点・負担の言い方は自分で選ばない。カードにないときは空の配列で実行する）'
  facts = {k: v[0] for k, v in json.loads(Path('title_fact_phrases.json').read_text(encoding='utf-8'))['words'].items()}
  for x in options:
   if x.get('sub_from') in ('弱い出発点', '負担'):
    assert x['sub_from'] in facts, ('弱い出発点・負担の言い方がtitle_fact_phrasesに渡されていない', x['sub_from'])
    assert facts[x['sub_from']] in x['sub'], ('サブが選ばれた言い方を含んでいない', x['sub_from'], facts[x['sub_from']], x['sub'])
   if x.get('type') == '常識破壊型':
    assert '負担' in facts, ('常識破壊型には負担の言い方が要る（title_fact_phrasesに負担の候補を渡す）', facts)
    assert re.search(re.escape(facts['負担']) + r'[^\s【】]{0,3}(?:なし|ナシ|ゼロ|不要|いらず|せず|しない|ない|ずに|なくても)', x['main']), ('常識破壊型のメインの否定が「選ばれた負担の言い方＋なし／せず／しない」になっていない', facts['負担'], x['main'])
 if chosen is None:
  chosen = saved_words('title_words.json')
 goal = re.search(r'読者のゴール[＝:：]([^／]+)', card_text or '')
 peak = [c for c in re.split(r'[、。,]', goal.group(1)) if c.strip()][-1] if goal else ''
 if len(peak) >= 6:
  g7 = {peak[i:i+6] for i in range(len(peak) - 5)}
  copied = [x['sub'] + x['main'] for x in options if any(w in x['sub'] + x['main'] for w in g7)]
  assert len(copied) <= 1, ('35 カードのゴールの言葉をそのまま写す案が2案以上（3案で1案まで。ほかは割り当てた切り口で言い直す）', copied)
 for x in options:
  want = subs[assigned.index(x['type'])]
  assert x.get('sub_from') == want, ('サブの材料が割り当てと違う', x['type'], x.get('sub_from'), want)
  if want in TITLE_SUB_FORM_VARIANTS:
   assert Path('title_sub_forms.json').exists(), 'title_sub_formsを実行していない（前置きの言い方は自分で選ばない）'
   saved_forms = json.loads(Path('title_sub_forms.json').read_text(encoding='utf-8'))['words']
   form = _sub_form_combo(saved_forms, assigned)[want]
   assert x.get('sub_form') == form, ('前置きの言い方が割り当てと違う', want, x.get('sub_form'), form)
 if pain_text:
  pain = _pain_words(pain_text, card_text, {x.get('genre_word') or '' for x in options})
  used = [x['sub'] + x['main'] for x in options if any(w in x['sub'] + x['main'] for w in pain)]
  assert not used, ('22 読者の悩み・状況の語を使っている（裏の気持ちか得に訳す）', sorted(w for w in pain if any(w in t for t in used)), used)
 endured = [x['sub'] + x['main'] for x in options if _endured(x['sub'] + x['main'])]
 assert len(endured) <= 1, ('35 読者の我慢・作業の語を使う案が2案以上（主役は読者に起きること。我慢は条件の1語で1案まで）', endured)
 numbered = [x['sub'] + x['main'] for x in options if _numbered(x['sub'] + x['main'])]
 assert len(numbered) <= 1, ('35 数字（期間・成果の数・手間の数）を入れる案が2案以上（3案で1案まで。〇選は数えない）', numbered)
 secret = [x['sub'] + x['main'] for x in options if _secret(x['sub'] + x['main'])]
 assert len(secret) <= 1, ('35 秘匿の語を使う案が2案以上（サブでもメインでも3案で1案まで。ほかの案は欲しい未来・感情の山で書く）', secret)
 light = [x['sub'] + x['main'] for x in options if _light(x['sub'] + x['main'])]
 assert len(light) <= 1, ('33 負担の軽さを言う案が2案以上（サブでもメインでも3案で1案まで。ほかの案は別の材料で書く）', light)
 for x in options:
  if x.get('sub_from') != '負担' and x.get('type') not in ('常識破壊型', '実績前置き型'):
   assert x['sub'] + x['main'] not in light + endured, ('33 負担・我慢の語を、負担の案と常識破壊型の案のほかで使っている', x['sub'], x['main'])
 named = [x['sub'] + x['main'] for x in options if '「' in x['sub'] + x['main']]
 assert len(named) <= 1, ('「」の名前を付けた案が2つ以上', named)
 if card_text is not None:
  for x in options:
   for c in x.get('conditions', []):
    assert c.get('title') and c['title'] in x['sub'] + x['main'], ('条件の語句がタイトルにない', c)
    assert c.get('card') and c['card'] in card_text, ('条件の元の語句が案件カードにない（カードにない条件を足した）', c)
   text = x['sub'] + x['main']
   covered = set()
   for c in x.get('conditions', []):
    start = text.find(c.get('title', ''))
    while c.get('title') and start >= 0:
     covered.add((start, start + len(c['title'])))
     start = text.find(c['title'], start + 1)
   for hit in re.finditer(r'ゼロ|なし|無し|不要|でもOK|せずに|せず|なくても|スキマ時間|すきま時間|ズボラ', text):
    assert any(a < hit.start() and hit.end() <= b for a, b in covered) or (hit.group() in ('スキマ時間', 'すきま時間', 'ズボラ') and any(a <= hit.start() and hit.end() <= b for a, b in covered)), ('限定の語が、カードの語句と組にした条件の句に入っていない', hit.group(), x['sub'], x['main'])
 if previous:
  for x in options:
   assert x.get('changed') in ('訴求', '条件', '方法') and x.get('from'), ('別の案で、前の案から何を変えたかの記録がない', x.get('sub'), x.get('main'))
   before, after = x.get('before', ''), x.get('after', '')
   assert before and after and re.sub(r'\s', '', before) != re.sub(r'\s', '', after), ('別の案で、変えた中身の前後（before・after）がないか同じ', x.get('sub'), x.get('main'))
  prev_mains = {re.sub(r'\s', '', p) for p in previous}
  same = [x['main'] for x in options if re.sub(r'\s', '', x['main']) in prev_mains]
  assert not same, ('別の案に前と同じメインタイトルがある', same)
 if card_text is not None:
  roles = ('結果', '条件', '方法', '場面', '数字', 'フック')
  for x in options:
   text = x['sub'] + x['main']
   parts = x.get('parts') or []
   assert parts, ('部品の出どころ（parts）がない', x['sub'], x['main'])
   results = [p.get('text') for p in parts if p.get('role') == '結果']
   assert len(results) == 1, ('21 結果が1つでない（約束を1つにして、ほかは条件・方法にする）', results, x['sub'], x['main'])
   for p in parts:
    assert p.get('role') in roles and p.get('text') and p['text'] in text, ('部品の語句か役割が違う', p)
    if p['role'] == 'フック':
     continue
    own = p['role'] == '数字' and x.get('number_kind') in ('手順数', '数え') and p.get('card') == '本文の作り'
    assert own or (p.get('card') and p['card'] in card_text), ('22 部品の元の語句が案件カードにない（カードにない中身を作った）', p)
 if len(options) == 3:
  joined = [x['sub'] + x['main'] for x in options]
  once = {
   '「も」を使う案': [t for t in joined if re.search(r'(?<=[一-龥々ァ-ヴーA-Za-z0-9０-９」』])も(?![うっのらし])|[てで]も(?![のう])', t)],
   '「〜でも」を使う案': [t for t in joined if 'でも' in t],
   '素の文のサブを半角スペースでつなぐ案': [x['sub'] for x in options if x['sub'].strip() and not re.search(r'[】！!？?]$', x['sub'].strip())],
   '提供の形で締める案': [x['main'] for x in options if re.search(r'(?:講座|入門|教科書|マニュアル|ロードマップ|手順書|ガイド|攻略本)[」』！!]*$', x['main'].strip())],
   '手順数（〇ステップ）の案': [t for t in joined if re.search(r'[0-9０-９]+\s*(?:ステップ|STEP)', t)],
  }
  for label, hits in once.items():
   assert len(hits) <= 1, (f'24 {label}が2案以上（3案で1案まで）', hits)
  lengths = [len(t) for t in joined]
  assert max(lengths) - min(lengths) >= 6, ('24 3案の字数がそろっている（最長と最短で6字以上の差をつける）', lengths)
  bracketed = [t for t in joined if '【' in t]
  assert len(bracketed) <= 2, ('24 【】を使う案が3案すべて（2案まで）', bracketed)
  counts = [c for t in joined for c in set(re.findall(r'[0-9０-９一二三四五六七八九十]+(?:つ|選|か条)', t))]
  assert all(counts.count(c) <= 2 for c in counts), ('32 同じ数え（〇つ・〇選）が3案すべてにある', counts)
  neg = [re.sub(r'[【】\s]', '', h) for t in joined for h in set(re.findall(r'[^\s【】！!？?、。]{2,10}?(?:なしで|なし|ナシ|ゼロで|ゼロ|卒業)', t))]
  dup_neg = sorted({h for h in neg if neg.count(h) >= 2})
  assert not dup_neg, ('24 同じ「〜なし・〜ゼロ・〜卒業」の句が2案以上にある（悩みの行動ではなく未来を主役にする）', dup_neg)
  secret = [w for t in joined for w in TITLE_WORDS['秘匿'][0] if w in t]
  assert all(secret.count(w) <= 1 for w in secret), ('24 同じ秘匿の語を2案以上で使っている（散らす）', secret)
  exclaimed = [t for t in joined if re.search('[！!]', t)]
  assert len(exclaimed) <= 1, ('17 「！」を付けた案が2案以上（1案まで）', exclaimed)
 items13 = ('欲求が強い', '悩みが深い', 'ターゲットを絞る', '期間を絞る', '数字を入れる', 'キーワードを入れる', '簡単', '即効性', 'メリットが明確', '100人中99人が読みたい', 'ゴールを絞る', '常識を壊す', '視点を一段下げる')
 for x in options:
  text = x['sub'] + x['main']
  offer = x.get('offer') or []
  for o in offer:
   assert o.get('item') in items13 and o.get('text') and o['text'] in text, ('28 offerの項目名か語句が違う', o, text)
  assert 'メリットが明確' in {o['item'] for o in offer}, ('28 メリットが明確（欲しい結果）が offer にない', text)
 explained = [x['main'] for x in options if re.search(r'が[^が]{2,}(?:する|できる|れる|る|せる)(?:方法|やり方)$', x['main'].strip())]
 assert len(explained) <= 1, ('34 「〇〇が〇〇する方法」の説明文が2案以上', explained)
 if card_text is not None:
  name = re.search(r'話し手[＝=:：]([^（(\s／]+)', card_text)
  for x in options:
   for hit in re.finditer(r'([^\s【】「」！!？?・]{1,10})式', x['sub'] + x['main']):
    assert name and hit.group(1).endswith(name.group(1)), ('30 「〇〇式」の〇〇がアカウント名でない（アカウント名＋式にする）', hit.group(0), name.group(1) if name else None)
 endings = [x.get('ending') for x in options if x.get('type') != '数え型']
 for x in options:
  if x.get('type') == '数え型':
   continue
  pattern = TITLE_ENDINGS.get(x.get('ending'))
  assert pattern and re.search(pattern, re.sub(r'[」』！!]+$', '', x['main'].strip())), ('30 割り当てた締めの形で終わっていない', x.get('ending'), x['main'])
 assert len(set(endings)) == len(endings), ('30 3案で締めの形が重なっている', endings)
 if card_text is not None:
  card_flat = re.sub(r'\s', '', card_text)
  for x in options:
   num = re.sub(r'\s', '', x.get('number') or '')
   if num and x.get('number_kind') not in ('手順数', '数え'):
    for core in re.findall(r'[0-9０-９.]+[^0-9０-９.\u2192〜～・]{0,3}', num):
     head = re.match(r'[0-9０-９.]+[^0-9０-９.]?', core).group()
     assert head in card_flat, ('22 案件カードにない数をタイトルに入れている（手間・期間・回数・結果の量はカードの数だけ）', x.get('number'), x['sub'], x['main'])
  for x in options:
   for hit in re.finditer(r'(?:たった|1日)[0-9０-９]+\s*(?:分|秒|行|通|回|日|週間|ヶ月|か月)', x['sub'] + x['main']):
    head = re.search(r'[0-9０-９]+\s*(?:分|秒|行|通|回|日|週間|ヶ月|か月)', hit.group()).group()
    if not re.search(r'[0-9０-９]+\s*(?:ステップ|選|つ)', hit.group()):
     assert head.replace(' ', '') in card_flat or x.get('number_kind') in ('手順数', '数え') and head in (x.get('number') or ''), ('22 カードにない手間・期間の数（たった〇分・1日〇分など）', hit.group(), x['sub'], x['main'])
 for x in options:
  g = (x.get('genre_word') or '').strip()
  assert g and g in x['sub'] + x['main'], ('36 ジャンル語（genre_word）がタイトルにない（何のnoteか一度で分かるようにする）', g, x['sub'], x['main'])
 for x in options:
  if x.get('type') == '数え型' or not TITLE_ENDINGS.get(x.get('ending')):
   continue
  main = re.sub(r'[」』！!]+$', '', x['main'].strip())
  hit = re.search(TITLE_ENDINGS[x['ending']], main)
  head = re.search(r'[一-龥々ァ-ヴーA-Za-zＡ-Ｚａ-ｚ0-9０-９の]*$', main[:hit.start()] if hit else '').group()
  head = re.sub(r'^の+', '', head)
  if not head or head.endswith('式'):
   continue
  what = [(x.get('genre_word') or '').strip()] + [q.get('text', '') for q in (x.get('parts') or []) if q.get('role') == '方法']
  assert any(w and (w in head or head.rstrip('の') in w and len(head.rstrip('の')) >= 2) for w in what) or re.search(r'[A-Za-zＡ-Ｚａ-ｚ]', head), (
   '36 締めの直前が何の秘訣・テクか言っていない（読者や人の呼び名に締めを付けず、ジャンル語か方法の語を締めの直前に置く。例の形：〇〇の［ジャンル語］＋締め）', head + x['main'][hit.start():] if hit else head, x['main'])
 for x in options:
  if '式' in x['main'] and not re.search(r'式[^\s、。]{1,10}$', x['main'].strip()):
   raise AssertionError(('36 「〇〇式」が方法の名前の直前にない', x['main']))
 types = [x.get('type') for x in options]
 for x in options:
  check = TITLE_TYPE_CHECKS.get(x.get('type'))
  assert check, ('30 type（割り当てた骨組みの型）がないか、表にない型', x.get('type'), x['sub'], x['main'])
  assert check(x['sub'], x['main']), ('30 割り当てた骨組みの型になっていない', x.get('type'), x['sub'], x['main'])
 assert len(set(types)) == len(types), ('30 3案で型が重なっている', types)
 forms = [x.get('form') or {} for x in options]
 if any(forms):
  for x, f in zip(options, forms):
   assert not x['sub'] or f.get('sub') in TITLE_SUB_FORMS and _form_ok('sub', f['sub'], x['sub']), ('30 サブが割り当てた形になっていない', f.get('sub'), x['sub'])
   assert f.get('main') in TITLE_MAIN_FORMS and _form_ok('main', f['main'], x['main']), ('30 メインが割り当てた形になっていない', f.get('main'), x['main'])
  for part in ('sub', 'main'):
   used = [f[part] for f in forms]
   assert len(set(used)) == len(used), (f'30 3案で{"サブ" if part == "sub" else "メイン"}の形が重なっている', used)
 tail = lambda text: re.sub(r'[！!？?」』】\s]+$', '', text.strip().lstrip('【'))[-3:]
 for part, label in (('sub', 'サブの語尾'), ('main', 'メインの締め')):
  ends = [tail(x[part]) for x in options]
  assert len(set(ends)) == len(ends), (f'15 {label}が重複', ends)
 if chosen is not None:
  allowed = {word for words in chosen.values() for word in words} | set(requested)
  off = sorted({word for x in options for part in (x['sub'], x['main'])
      for word in words_in(part, TITLE_WORDS, TITLE_OTHER_WORDS) if word not in allowed | _assignment_words(x)})
  assert not off, ('今回選ばれていない語を使った（title_wordsの語から選ぶ）', off, chosen)
  assert Path('title_mimetics.json').exists(), 'title_mimeticsを実行していない（擬態語の候補を挙げてから選ばせる）'
  mimetic = set(json.loads(Path('title_mimetics.json').read_text(encoding='utf-8'))['words']['擬態語']) | set(chosen.get('勢い', []))
  stray = sorted({h for x in options for h in mimetics_in(x['sub'] + x['main'])
      if not any(h in w or w in h for w in mimetic)})
  assert not stray, ('選ばれていない擬態語を使った（title_mimeticsで選んだ語か勢いの語だけ）', stray, sorted(mimetic))
 common = ' '.join([card_text or '', pain_text or ''] + [w for ws in (chosen or {}).values() for w in ws] + list(requested))
 same = same_wording([(x.get('sub', '') + ' ' + x['main']).strip() for x in options], common)
 assert not same, ('3案のタイトルで同じ言い回しか終わり方を使い回している（言い回しと終わり方を3案で変える）', same[:5])
 lines = ['タイトルを選んでください。', '選ぶと、価格の候補を出します。', '']
 for i, x in enumerate(options, 1):
  if x['sub'].strip():
   lines += [f"{i}. **サブタイトル**", x['sub'], '', '**メインタイトル**', x['main'], '']
  else:
   lines += [f"{i}. **タイトル**", x['main'], '']
 lines += [f'{len(options)+1}. 別の案を見る', '', 'どのタイトルで進めますか？', '番号で回答してください。']
 return '\n'.join(lines)
__all__ = [n for n in list(globals()) if not n.startswith('__')]
