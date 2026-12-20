# ---- 部品 1/2 ----
# K4_図解とサムネイルの依頼文.md「画像の抽選」のコードをbuild.pyが書き出したもの。直すときはK4を直す。
# from gazou_chusen import * のあと、theme_color・zukai_style・zukai_plan・thumb_pattern・thumb_layout をそのまま呼ぶ。
# 動かすとき：このコードの関数を呼ぶ行は try: の中に書き、except AssertionError as e: print('止まる：', *(e.args or ('直す所がある',))) で受ける。
import hashlib, json, re, secrets
from pathlib import Path
ZUKAI_LAYOUTS = {'cycle': 'ABCD', 'table': 'ABC', 'branch': 'AB', 'steps': 'ABCDE', 'pyramid': 'ABC', 'funnel': 'ABC', 'matrix': 'ABC', 'venn': 'AB', 'rings': 'AB', 'radial': 'ABC', 'iceberg': 'AB', 'keylist': 'ABC', 'compare': 'ABC'}
COLOR_SYSTEMS = ['ローズ', 'オレンジ', '紺', '緑', '青緑', '紫']
ZUKAI_STYLES = ['standard', 'soft', 'sharp', 'dark']
def _salted(store, key, choose, redo=False):
 saved = json.loads(Path(store).read_text(encoding='utf-8')) if Path(store).exists() else {}
 if saved.get('key') == key and not redo:
  return saved['picked']
 salt = saved.get('salt') or secrets.token_hex(8)
 round_ = saved.get('round', -1) + 1
 seen = set(saved.get('seen', []))
 digest = lambda t: int(hashlib.sha256(t.encode()).hexdigest()[:12], 16) / 16 ** 12
 picked = choose(lambda item: digest(f'{key}-{round_}-{salt}-{item}'), seen)
 Path(store).write_text(json.dumps({'key': key, 'picked': picked, 'salt': salt, 'round': round_, 'seen': sorted(seen | {str(picked)})}, ensure_ascii=False), encoding='utf-8')
 return picked
def theme_color(weights, store='theme_color.json', redo=False):
 assert set(weights) == set(COLOR_SYSTEMS) and all(w in (1, 2, 3) for w in weights.values()), ('6つの系統すべてに1〜3の重みを付ける', weights)
 assert sum(w >= 2 for w in weights.values()) >= 3, ('重み2以上の系統を3つ以上にする', weights)
 key = json.dumps(weights, ensure_ascii=False, sort_keys=True)
 def choose(rnd, seen):
  return max(COLOR_SYSTEMS, key=lambda c: rnd(c) ** (1 / weights[c]))
 picked = _salted(store, key, choose, redo)
 print('テーマカラー：' + picked)
 return picked
def _zukai_store(kind, note):
 name = str(note).strip()
 p = Path(f"{kind}_{re.sub(r'[^0-9A-Za-zぁ-んァ-ン一-龥ー]+', '_', name)[:20]}_{hashlib.sha256(name.encode()).hexdigest()[:8]}.json")
 if not p.exists():
  safe = re.sub(r'[^0-9A-Za-zぁ-んァ-ン一-龥ー]+', '_', name)
  mid = Path(f'{kind}_{safe}.json')
  old = Path(f'{kind}.json')
  if safe == name and mid.exists():
   p.write_text(mid.read_text(encoding='utf-8'), encoding='utf-8')
  elif old.exists() and not list(Path('.').glob(f'{kind}_*.json')):
   p.write_text(old.read_text(encoding='utf-8'), encoding='utf-8')
 return str(p)
def _zukai_avoid(avoid, what):
 assert avoid is not None, (f'avoid に、案件カードの「同じアカウントの前のnote」の{what}を古い順に全部入れる。前のnoteがなければ avoid=[] と書く',)
 assert isinstance(avoid, (list, tuple)), (f'avoid は {what} を並べたリスト（例：avoid=[...]）で書く。文字列1つのままにしない', avoid)
 out, bad = [], []
 for a in avoid:
  s = re.sub(r'[（(].*?[）)]', '', str(a)).strip().replace('－', '-').replace('ー', '-').replace('\u2010', '-')
  out.append(s) if s else bad.append(a)
 assert not bad, (f'avoid に読めない値がある。{what}を書く', bad)
 return out
def zukai_style(theme, note=None, redo=False, avoid=None, store=None):
 assert note, ("note に記事の名前を入れる（例：note='有料note'、note='無料note1'）",)
 store = store or _zukai_store('zukai_style', note)
 used = [s.lower() for s in _zukai_avoid(avoid, '見た目の型（standard・soft・sharp・dark）')]
 unknown = [s for s in used if s not in ZUKAI_STYLES]
 assert not unknown, ('avoid の見た目の型は standard・soft・sharp・dark のどれか', unknown)
 w = {}
 for i, s in enumerate(used):
  w[s] = w.get(s, 0) + 1 + i / max(len(used), 1)
 key = theme if not used else json.dumps([theme, used], ensure_ascii=False)
 saved = json.loads(Path(store).read_text(encoding='utf-8')) if Path(store).exists() else {}
 if saved.get('key') == key and not redo:
  picked = saved['picked']
 else:
  salt = saved.get('salt') or secrets.token_hex(8)
  round_ = saved.get('round', -1) + 1
  seen = set(saved.get('seen', []))
  now = saved.get('picked') if redo else None
  rnd = lambda s: hashlib.sha256(f'{key}-{round_}-{salt}-{s}'.encode()).hexdigest()
  picked = min([s for s in ZUKAI_STYLES if s != now], key=lambda s: (s in seen, w.get(s, 0), rnd(s)))
  Path(store).write_text(json.dumps({'key': key, 'picked': picked, 'salt': salt, 'round': round_, 'seen': sorted(seen | {picked})}, ensure_ascii=False), encoding='utf-8')
 print(f"zukai.style('{picked}')")
 return picked
ZUKAI_RELATION = {'順番': ({'steps'}, {}), 'くり返し': ({'cycle', 'steps'}, {'cycle': ['C']}), '悪い流れ': ({'steps', 'cycle', 'branch'}, {'steps': ['B'], 'cycle': ['C']}), 'そのほか': (set(ZUKAI_LAYOUTS), {})}
def zukai_plan(figures, note=None, redo=False, avoid=None, store=None):
 assert note, ("note に記事の名前を入れる（例：note='有料note'、note='無料note1'）",)
 store = store or _zukai_store('zukai_plan', note)
 used = []
 bad = []
 for s in _zukai_avoid(avoid, '図解（型-構図。例：table-A）'):
  m = re.fullmatch(r'([A-Za-z]+)\s*-\s*([A-Ea-e])', s)
  if m and m.group(1).lower() in ZUKAI_LAYOUTS and m.group(2).upper() in ZUKAI_LAYOUTS[m.group(1).lower()]:
   used.append((m.group(1).lower(), m.group(2).upper()))
  else:
   bad.append(s)
 assert not bad, ("avoid の図解は 'table-A' の形（zukai.py にある型の名前-その型の構図）で書く", bad)
 figs, old_figs = [], []
 for n, f in enumerate(figures, 1):
  assert isinstance(f, dict) and f.get('関係') in ZUKAI_RELATION, (f"図{n}を {{'候補': [...], '関係': '順番'／'くり返し'／'悪い流れ'／'そのほか'}} の形で書く（順番・くり返し・悪くなっていく流れの図かをコードが見て、合わない型を外すため）", f)
  raw = sorted({str(x).strip() for x in (f.get('候補') or [])})
  ex = f.get('exclude', {}) or {}
  assert 1 <= len(raw) <= 4 and all(x in ZUKAI_LAYOUTS for x in raw), (f'図{n}の候補は zukai.py の型の名前で1〜4つ（関係を崩さない型が1つしかないときだけ1つ）', raw)
  assert isinstance(ex, dict) and all(k in raw for k in ex), (f"図{n}の exclude は {{'型の名前': ['外す構図']}} の形で、候補にある型だけ", ex)
  old_figs.append((raw, {k: sorted({str(e).upper() for e in v}) for k, v in sorted(ex.items())}))
  ok, ex2 = ZUKAI_RELATION[f['関係']]
  cands = [x for x in raw if x in ok]
  assert cands, (f"図{n}は「{f['関係']}」なので、候補に {'・'.join(sorted(ok))} のどれかを入れる", raw)
  exm = {k: sorted({str(e).upper() for e in list(ex.get(k, [])) + list(ex2.get(k, []))}) for k in cands}
  assert any(set(ZUKAI_LAYOUTS[k]) - set(exm[k]) for k in cands), (f'図{n}で使える構図が残らない。候補を足す', raw)
  figs.append((cands, exm))
 key = json.dumps([figs, used], ensure_ascii=False)
 saved = json.loads(Path(store).read_text(encoding='utf-8')) if Path(store).exists() else {}
 opts = [[(t, l) for t in c for l in ZUKAI_LAYOUTS[t] if l not in ex[t]] for c, ex in figs]
 plan = None
 if not redo and saved.get('plan'):
  old = [tuple(x) for x in saved['plan']]
  valid = len(old) == len(opts) and len(set(old)) == len(old) and all(o in op for o, op in zip(old, opts))
  saved_used = saved.get('used')
  if saved_used is None:
   try:
    k0 = json.loads(saved.get('key', 'null'))
    saved_used = k0[1] if isinstance(k0, list) and len(k0) == 2 and isinstance(k0[1], list) and all(isinstance(u, list) and len(u) == 2 for u in k0[1]) else []
   except ValueError:
    saved_used = []
  if valid and [tuple(u) for u in saved_used] == used:
   plan = old
 if plan is None:
  salt = saved.get('salt') or secrets.token_hex(8)
  round_ = saved.get('round', -1) + 1
  prev = [tuple(x) for x in saved.get('plan', [])] if redo else []
  rnd = lambda t: hashlib.sha256(f'{key}-{round_}-{salt}-{t}'.encode()).hexdigest()
  n_used = len(used)
  type_w = {}
  for i, (k, _) in enumerate(used):
   type_w[k] = type_w.get(k, 0) + 1 + i / max(n_used, 1)
  pairs = set(used)
  def one(i, o):
   return (int(i < len(prev) and o == prev[i]), 0, int(o in pairs), round(type_w.get(o[0], 0), 3))
  opts = [sorted(op, key=lambda o, i=i: (one(i, o), rnd(f'{i}-{o}'))) for i, op in enumerate(opts)]
  union = {o for op in opts for o in op}
  assert len(union) >= len(opts), ('図の枚数より使える構図が少ない。関係を崩さない別の型を候補に足すか、図を分ける', figs)
  best, best_cost, nodes = None, None, [0]
  def search(i, chosen, cost, types):
   nonlocal best, best_cost
   if best_cost is not None and cost >= best_cost:
    return
   if i == len(opts):
    best, best_cost = list(chosen), cost
    return
   for o in opts[i]:
    nodes[0] += 1
    if nodes[0] > 200000:
     return
    if o in chosen:
     continue
    c1 = one(i, o)
    c = (cost[0] + c1[0], cost[1] + int(o[0] in types), cost[2] + c1[2], round(cost[3] + c1[3], 3))
    search(i + 1, chosen + [o], c, types | {o[0]})
  search(0, [], (0, 0, 0, 0), frozenset())
  plan = best
  assert plan, ('全部の図を違う構図にする組を見つけられない。関係を崩さない別の型を候補に足すか、図を分けて実行し直す', figs)
  Path(store).write_text(json.dumps({'key': key, 'plan': plan, 'used': used, 'salt': salt, 'round': round_}, ensure_ascii=False), encoding='utf-8')
 for n, (k, l) in enumerate(plan, 1):
  print(f'図{n}：{k}（layout={l!r}）')
 print('案件カードに残す図解：' + '・'.join(f'{k}-{l}' for k, l in plan))
 return plan
# ---- 部品 2/2 ----
THUMB_GENRES = {
 'AI活用・仕事効率化': 'P11 P12 P42 P45 P53 P54 P55 P56',
 'スキル習得': 'P15 P18 P24 P26 P33 P42 P44 P46 P52 P53 P54 P55 P56 P64',
 'ダイエット・筋トレ': 'P17 P27 P28 P29 P30 P31 P32 P48 P70',
 'メンタル・心のケア': 'P33 P34 P35 P36 P38 P39 P65 P69',
 '介護': 'P35 P36 P37 P38 P39 P49',
 '健康・体調': 'P16 P19 P27 P28 P29 P30 P31 P70',
 '副業・個人収入': 'P06 P11 P12 P13 P21 P33 P42 P45 P47 P54 P55 P57 P60 P61 P64 P67 P68 P72',
 '友人・コミュニケーション': 'P03 P07 P14 P23 P34 P37 P39 P66',
 '女性の体': 'P16 P27 P28 P29 P30 P69',
 '子育て・親子関係': 'P15 P19 P25 P35 P36 P38 P49 P50 P51 P54 P65 P72',
 '就職・転職': 'P32 P37 P40 P41 P42 P43 P44 P45 P53 P64',
 '恋愛': 'P01 P02 P03 P04 P05 P06 P07 P08 P09 P10',
 '投資・資産形成': 'P13 P21 P58 P59 P60 P61 P62',
 '節約・家計管理': 'P20 P32 P45 P62 P63 P64 P72',
 '美容': 'P04 P09 P16 P17 P34 P69 P70 P71',
 '職場の人間関係': 'P03 P07 P14 P23 P34 P37 P40 P66 P67',
 '自己啓発': 'P10 P14 P18 P20 P22 P23 P24 P26 P35 P41 P57 P65 P66',
 '英語・語学': 'P15 P18 P26 P46 P47 P48 P50 P51 P52',
 '資格・試験': 'P15 P18 P26 P32 P33 P40 P43 P44 P46 P47 P48 P49 P51 P52 P62',
 '起業・小規模ビジネス': 'P06 P11 P12 P13 P21 P41 P43 P57 P58 P59 P67 P68',
}
def thumb_pattern(genre, theme, store='thumb_pattern.json', redo=False, avoid=None, candidates=None):
 assert candidates is None and not isinstance(genre, (list, tuple, set)) and not re.fullmatch(r'\s*[Pp]\s*\d.*', str(genre)), ('候補の番号は渡さない。thumb_pattern(案件カードのジャンル名, テーマ, avoid=[前のnoteのサムネイルの記録]) の形で呼ぶ', genre)
 assert avoid is not None and isinstance(avoid, (list, tuple)), ('avoid を書く（同じアカウントの前のnoteのサムネイルの記録を全部のリスト。前のnoteがなければ avoid=[]）', avoid)
 av = set()
 for x in avoid:
  nums = re.findall(r'P\s*(\d{1,2})', str(x), re.I)
  assert nums, ('avoid に番号（P01〜P72）の読めない記録がある（案件カードのサムネイルの記録をそのまま渡す）', x)
  av |= {'P%02d' % int(n) for n in nums}
 genre = re.sub(r'（[^）]*）|\([^)]*\)', '', str(genre)).strip()
 assert genre in THUMB_GENRES, ('ジャンル名が表にない（K1「領域とジャンルの例」のジャンル名をそのまま渡す。「その他」の領域や表にないジャンルは、案件カードの「サムネイル」の記録の頭に残したジャンル名）', genre, sorted(THUMB_GENRES))
 cands = THUMB_GENRES[genre].split()
 key = json.dumps([genre, str(theme).strip()], ensure_ascii=False)
 saved = json.loads(Path(store).read_text(encoding='utf-8')) if Path(store).exists() else {}
 picks, cycles = saved.get('picks', {}), saved.get('cycles', {})
 if key in picks and not redo:
  print('デザインパターン：' + picks[key])
  return picks[key]
 salt = saved.get('salt') or secrets.token_hex(8)
 round_ = saved.get('round', -1) + 1
 rnd = lambda c: hashlib.sha256(f'{key}-{round_}-{salt}-{c}'.encode()).hexdigest()
 last = picks.get(key) if redo else None
 pool = [c for c in cands if c not in av]
 if len([c for c in pool if c != last]) < 1:
  pool = cands
 shown = set(cycles.get(key, [])) & set(pool)
 if set(pool) <= shown | {last}:
  shown = set()
 picked = min(pool, key=lambda c: (c == last, c in shown, rnd(c)))
 picks[key] = picked
 cycles[key] = sorted(shown | {picked})
 Path(store).write_text(json.dumps({'picked': picked, 'picks': picks, 'cycles': cycles, 'salt': salt, 'round': round_}, ensure_ascii=False), encoding='utf-8')
 print('デザインパターン：' + picked)
 return picked
THUMB_PLACE = ['そのまま：パターンの構図のとおりの位置に置く',
    '左右反転：パターンの構図の左と右を入れ替えて置く（文字が左なら右へ、人物や絵が右なら左へ。中央の構図はそのまま）']
THUMB_HEAD = ['パターンどおり：主題の行数・大きさ・強調はパターンのとおり']
def thumb_layout(pattern, parts, person=False, avoid=(), store='thumb_layout.json', redo=False):
 assert person is True or person is False or person == 'マスコット', ("person は True・False・'マスコット' のどれか", person)
 parts = [str(p).strip() for p in parts if str(p).strip()]
 assert len(set(parts)) == len(parts), ('parts はパターンの部品を表の言葉のまま（同じものを重ねない）', parts)
 short = lambda s: str(s).split('：')[0].strip()
 names = {short(x) for x in THUMB_PLACE}
 past = []
 for a in avoid:
  bits = [short(b) for b in re.split('[／/]', re.sub(r'^\s*P\d{2}\s*[・:：、 ]\s*', '', str(a))) if b.strip()]
  if bits and bits[0] in names:
   past.append(bits[0])
 key = json.dumps([str(pattern).strip().upper(), sorted(parts), str(person), past], ensure_ascii=False)
 saved = json.loads(Path(store).read_text(encoding='utf-8')) if Path(store).exists() else {}
 if saved.get('key') == key and not redo:
  lay = saved['layout']
 else:
  salt = saved.get('salt') or secrets.token_hex(8)
  round_ = saved.get('round', -1) + 1
  rnd = lambda t: hashlib.sha256(f'{key}-{round_}-{salt}-{t}'.encode()).hexdigest()
  last = past[-1] if past else None
  prev = (saved.get('layout', {}).get('組') or [None])[0] if redo else None
  place = min(THUMB_PLACE, key=lambda c: (short(c) == prev, short(c) == last, rnd(short(c))))
  lay = {'組': [short(place), short(THUMB_HEAD[0])], '配置': place, '主題の組み': THUMB_HEAD[0], '部品': parts}
  Path(store).write_text(json.dumps({'key': key, 'layout': lay, 'salt': salt, 'round': round_}, ensure_ascii=False), encoding='utf-8')
 print('配置：' + lay['配置'])
 print('主題の組み：' + lay['主題の組み'])
 print('部品：パターンの部品をすべて使う（' + ('、'.join(lay['部品']) if lay['部品'] else '地だけのパターン') + '。置き場所はパターンのとおり）')
 print('案件カードに残す組み方：' + '／'.join(lay['組']))
 return lay
__all__ = [n for n in list(globals()) if not n.startswith('__')]
