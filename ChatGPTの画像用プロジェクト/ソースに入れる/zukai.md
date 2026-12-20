# zukai.py（図解を描くプログラム）

ChatGPT向け。このファイルの最後のpythonのコードブロックが図解のプログラム（zukai.py）。図解のコードを実行する前に毎回、下の「用意のしかた」でzukai.pyを用意する。Claudeはこのファイルを使わない。

正しい指紋：30545f75c10f01de8d147abcb2a61b4a8cf18f376bfa57ffdee4b1bd180bd86e

## 用意のしかた

1. 次の「取り出すコード」をそのまま実行する（書き写さない）。「指紋一致」と出たら用意は完了。

```text
import glob, hashlib, os, sys, types
WANT = "30545f75c10f01de8d147abcb2a61b4a8cf18f376bfa57ffdee4b1bd180bd86e"
f = chr(96) * 3
dirs = [".", "project_sources", "/mnt/data", "/mnt/user-data", "/mnt/user-data/uploads"]
dirs += sorted(glob.glob("/workspace/scratch/*/project_sources")) + sorted(glob.glob("/workspace/scratch/*")) + sorted(glob.glob("*/"))
paths = []
for d in dirs:  # 決まった場所を1段だけ見る（奥まで探さない）
    try:
        paths += [os.path.join(d, n) for n in os.listdir(d) if n.lower().endswith(".md")]
    except Exception:
        pass
paths = sorted(set(paths))
hit = None
for p in paths:
    try:
        text = open(p, encoding="utf-8").read()
    except Exception:
        continue
    if f + "python\n" not in text:
        continue
    code = text.rsplit(f + "python\n", 1)[1].rsplit(f, 1)[0]
    if hashlib.sha256(code.encode("utf-8")).hexdigest() == WANT:
        hit = p
        break
if hit is None:
    raise SystemExit("作業フォルダに正しいzukai.mdがありません（手順2へ）")
open("zukai.py", "w", encoding="utf-8").write(code)
m = types.ModuleType("zukai")
m.__file__ = os.path.abspath("zukai.py")
sys.modules["zukai"] = m
exec(compile(code, m.__file__, "exec"), m.__dict__)
print("指紋一致：", hit)
```

2. 「作業フォルダに正しいzukai.mdがありません」と出たら、このプロジェクトのソースにあるこのファイルを読み、最後のpythonのコードブロックの中身を一字も変えずに、作業フォルダへ zukai.py として保存する。続けて次の「確かめるコード」をそのまま実行する。「指紋一致」と出たら用意は完了。「指紋が一致しません」と出たら書き写し直す（3回まで）。

```text
import glob, hashlib, os, sys, types
WANT = "30545f75c10f01de8d147abcb2a61b4a8cf18f376bfa57ffdee4b1bd180bd86e"
code = open("zukai.py", encoding="utf-8").read()
got = hashlib.sha256(code.encode("utf-8")).hexdigest()
if got != WANT:
    raise SystemExit("指紋が一致しません（書き写しに違いがある）")
m = types.ModuleType("zukai")
m.__file__ = os.path.abspath("zukai.py")
sys.modules["zukai"] = m
exec(compile(code, m.__file__, "exec"), m.__dict__)
print("指紋一致")
```

3. 3回とも一致しないときだけ、購入者に「このプロジェクトのソースに入れたzukai.mdを、このチャットに添付して、もう一度送ってください」と伝える。添付されたら1からやり直す。
4. 「指紋一致」が出ていないzukai.pyでは図解を描かない。zukai.pyの中身を直したり、一部だけ写したりしない。

```python
"""図解の型。循環（構図A〜D）・比較表（A〜C）・分岐（A・B）・手順（A〜E）と、ピラミッド・ファネル・マトリクス・ベン図・同心円・中心と周り・氷山・一覧・前後の比較。
構図は各関数の layout='B' などで選ぶ（zukai.layouts()で一覧）。
文言を渡すと、文字の幅を測って重ならないように配置し、1920x1080（16:9）のPNGを書き出す。
描いたあとに、文字どうし・文字と線の重なり、はみ出し、文字の小ささを自動で確かめ、問題があればエラーで止める。
使い方の例：
    import zukai
    zukai.cycle('見出し', ['項目1','項目2','項目3','項目4'], ['中心の','語'], '図1.png')
"""
from PIL import Image, ImageDraw, ImageFont
import math, os, glob, subprocess, io, time, re

W, H, S = 1920, 1080, 2
BG = (250, 242, 239); INK = (70, 57, 49); ACCENT = (214, 88, 116); TINT = (250, 214, 221); SOFT = (253, 232, 236); LINE = (70, 57, 49); SUB = (150, 136, 130); WHITE = (255, 255, 255)
PALE = SOFT; MID = TINT; RING = (236, 178, 192)
MARGIN = 90
VERSION = '2026-11-07.3'
_DONE = set()  # このcolors()のあとに書き出したファイル名（同じ名前で上書きしないため）
MIN_TEXT = 44          # いちばん小さい文字の大きさ（1920x1080でのpx）。スマホ幅390pxで約9px
MIN_TITLE = 60         # 見出しの最小の大きさ
FONT_PATH = os.environ.get('ZUKAI_FONT')  # 書体を指定したいときに使う

# 見た目の型（style）。角の丸み・線の太さ・文字の太さ・背景・見出しの飾りを変える。文字の大きさと配置は変えないので読みやすさは同じ。
# 同じnoteの図は全部同じ型にする。案件ごとに本編が抽選して zukai.style('名前') をコードの最初に書く（書かなければ standard）。
#   standard＝白い面に線、丸い角、薄い色の背景、左の縦棒の見出し
#   soft    ＝線なしの薄い色の面、大きく丸い角、白い背景、細い線、細めの文字
#   sharp   ＝角が四角の白い面に太い線と影、四角い番号、うすい色の背景（格子は描かない）、太い文字、見出しは下線
#   dark    ＝暗い背景に明るい文字、暗い色の面、主の色の帯の見出し（配色は自動で反転）
STYLES = {
    'standard': {'radius': 1.0, 'line': 1.0, 'weight': 600, 'bg': 'tint', 'title': 'bar', 'card': 'outline', 'badge': 'circle', 'shadow': False, 'grid': False, 'dark': False},
    'soft': {'radius': 2.4, 'line': 0.7, 'weight': 500, 'bg': 'white', 'title': 'band', 'card': 'fill', 'badge': 'circle', 'shadow': False, 'grid': False, 'dark': False},
    'sharp': {'radius': 0.0, 'line': 1.6, 'weight': 700, 'bg': 'tint', 'title': 'underline', 'card': 'outline', 'badge': 'square', 'shadow': True, 'grid': False, 'dark': False},
    'dark': {'radius': 1.0, 'line': 1.0, 'weight': 600, 'bg': 'dark', 'title': 'bar', 'card': 'dark', 'badge': 'circle', 'shadow': False, 'grid': False, 'dark': True},
}
_ST = dict(STYLES['standard'])
STYLE = 'standard'
CARD = (255, 255, 255)      # 面の色（白。darkでは暗い色）
INKFILL = (70, 57, 49)      # 文字色で塗る面（番号の丸・表の見出し・起点）。darkでは白い文字が読める中くらいの濃さ
SHADOW = (225, 215, 218)    # sharpの影
GRID = (240, 236, 238)      # sharpの格子
_ACCENT_CUR = None


def _palette(a):
    # 主の色 a と見た目の型から、全部の色を決める。
    global ACCENT, TINT, SOFT, RING, INK, LINE, BG, PALE, MID, SUB, CARD, SHADOW, GRID, INKFILL
    white = (255, 255, 255); black = (0, 0, 0)
    ACCENT = a
    if _ST['dark']:
        BG = _mix(a, black, 0.80)           # 主の色を暗くした背景
        INK = _mix(a, white, 0.92)          # 明るい文字
        TINT = _mix(a, black, 0.40)
        SOFT = _mix(a, black, 0.55)
        RING = _mix(a, white, 0.25)
        CARD = _mix(a, black, 0.62)         # 面は暗い色（白い面は使わない）
        SUB = _mix(INK, BG, 0.35)
        INKFILL = _mix(a, black, 0.30)      # 文字色で塗る面は中くらいの濃さ（上の白い文字が読める）
        while _contrast(ACCENT, BG) < 4.5:  # 墨のような暗い主の色は暗い背景に沈むので、強調の色だけ背景との差が文字の読める差（4.5）になるまで明るくする
            ACCENT = _mix(ACCENT, white, 0.12)
    else:
        INK = _mix(a, black, 0.74)          # 主の色をとても暗くした文字色
        TINT = _mix(a, white, 0.80)
        SOFT = _mix(a, white, 0.90)
        RING = _mix(a, white, 0.58)
        BG = white if _ST['bg'] == 'white' else _mix(a, white, 0.965)   # 主の色をごく薄く混ぜた背景（softは白）
        CARD = white
        SUB = _mix(INK, white, 0.42)
        INKFILL = INK
    SHADOW = _mix(a, white, 0.55) if not _ST['dark'] else black
    GRID = _mix(a, white, 0.84)
    LINE = INK; PALE = SOFT; MID = TINT


def style(name):
    """見た目の型を切り替える（standard・soft・sharp・dark）。colors()の前でも後でもよい。描く前に1回呼ぶ。同じnoteの図は全部同じ型にする。"""
    global _ST, STYLE
    name = str(name).strip().lower()
    if name not in STYLES:
        print('（見た目の型「' + name + '」はないため、standardで描きます）')
        name = 'standard'
    _ST = dict(STYLES[name]); STYLE = name
    _cache.clear()
    if _ACCENT_CUR is not None:
        _palette(_ACCENT_CUR)


def _mix(a, b, t):
    return tuple(int(round(a[k] * (1 - t) + b[k] * t)) for k in range(3))

def _hit(i, highlight):
    """i番目を目立たせるか。highlightは番号1つ（0から）か、番号の並び（[0, 2] など。規則のある所に色をつける）。"""
    if highlight is None:
        return False
    if isinstance(highlight, (list, tuple, set, frozenset)):
        return i in highlight
    return i == highlight

def _contrast(a, b):
    # 2色の明るさの比（WCAGの相対輝度）。1〜21で、大きいほど見分けやすい
    def lum(c):
        v = [x / 255 for x in c]
        v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
        return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)

# 主の色だけを決め、背景・薄い色・文字色はそこから作る（参考図解の色をそのまま使わない）
_ACCENTS = {
    'rose':   (205, 82, 112),
    'orange': (224, 116, 52),
    'navy':   (48, 76, 130),
    'green':  (52, 128, 96),
    'teal':   (28, 128, 140),
    'purple': (120, 86, 168),
    'mono':   (70, 72, 80),
}

def _hex(s):
    s = s.strip().lstrip('#')
    if len(s) == 6:
        try:
            return tuple(int(s[k:k + 2], 16) for k in (0, 2, 4))
        except ValueError:
            return None
    return None


def colors(name):
    """配色を切り替える。名前（rose・orange・navy・green・teal・purple・mono）か、主の色の色番号（'#9E3A55'の形）。描く前に1回呼ぶ。"""
    name = str(name).strip().lower()
    a = _hex(name) if name.startswith('#') else _ACCENTS.get(name)
    if a is None:
        print('（配色「' + name + '」はないため、roseで描きます）')
        a = _ACCENTS['rose']
    _DONE.clear()
    global _ACCENT_CUR
    _ACCENT_CUR = a
    _palette(a)


class ZukaiError(Exception):
    pass

def _has_ja(path, index=0):
    try:
        f = ImageFont.truetype(path, 40, index=index)
        missing = bytes(f.getmask('\uffff'))
        return all(f.getmask(ch).getbbox() is not None and bytes(f.getmask(ch)) != missing
                   for ch in 'あア漢聞約束直骨')
    except Exception:
        return False

def _ja_font_info(path):
    """日本語向けゴシックか、太さが安全かを実際の書体情報で判定する。"""
    import re, unicodedata
    try:
        f = ImageFont.truetype(io.BytesIO(path) if isinstance(path, bytes) else path, 40)
        family, style = f.getname()
        norm = lambda t: re.sub(r'[\s_-]+', '', unicodedata.normalize('NFKC', t)).lower()
        name, weight = norm(family), norm(style)
        if any(tag in name for tag in ('cjk sc'.replace(' ', ''), 'cjktc', 'cjkhk', 'cjkkr', 'sansgb')):
            return None
        allowed = ('notosansjp', 'notosanscjkjp', 'sourcehansansjp', 'sourcehansansjapanese',
                   '源ノ角ゴシック', 'yugothic', '游ゴシック', 'hiraginosans', 'hiraginokakugothic',
                   'ヒラギノ角ゴ', 'ipagothic', 'ipaexgothic', 'bizudgothic', 'bizudpgothic',
                   'mplus1p', 'mplus2p', 'droidsansfallback')
        if not any(tag in name for tag in allowed):
            return None
        try:
            axes = f.get_variation_axes()
        except OSError:
            axes = []
        if axes:
            weights = [a for a in axes if norm(a['name'].decode() if isinstance(a['name'], bytes) else a['name']) in ('weight', 'wght')]
            if len(weights) != 1 or weights[0]['minimum'] > 400 or weights[0]['maximum'] < 600:
                return None
        elif weight not in ('regular', 'normal', 'book', 'medium', 'semibold', 'demibold', 'bold', 'w3', 'w4', 'w5', 'w6', 'w7'):
            return None
        source = io.BytesIO(path) if isinstance(path, bytes) else path
        return (family, style, bool(axes)) if _has_ja(source) else None
    except Exception:
        return None

# 日本語の書体がない環境（ChatGPTのワークモードなど）では、自由に使える書体（SIL Open Font License）を自動で取ってくる
_FONT_URLS = [
    ('NotoSansJP[wght].ttf', 'https://raw.githubusercontent.com/google/fonts/main/ofl/notosansjp/NotoSansJP%5Bwght%5D.ttf'),
    ('NotoSansJP[wght].ttf', 'https://github.com/google/fonts/raw/main/ofl/notosansjp/NotoSansJP%5Bwght%5D.ttf'),
    ('NotoSansCJKjp-Bold.otf', 'https://github.com/notofonts/noto-cjk/raw/main/Sans/OTF/Japanese/NotoSansCJKjp-Bold.otf'),
    ('BIZUDGothic-Bold.ttf', 'https://raw.githubusercontent.com/google/fonts/main/ofl/bizudgothic/BIZUDGothic-Bold.ttf'),
    ('MPLUS1p-Bold.ttf', 'https://raw.githubusercontent.com/google/fonts/main/ofl/mplus1p/MPLUS1p-Bold.ttf'),
]

def _cache_dirs():
    import tempfile
    return [os.path.join(b, 'zukai_fonts') for b in ['/mnt/data', os.path.expanduser('~/.cache'), tempfile.gettempdir()]]

def _download_font():
    """日本語の書体をインターネットから取ってきて、置いた場所を返す。取れなければNone。"""
    import urllib.request, urllib.error, zipfile, sys
    dirs = []
    for d in _cache_dirs():
        try:
            os.makedirs(d, exist_ok=True); w = os.path.join(d, '.w'); open(w, 'w').close(); os.remove(w); dirs.append(d)
        except Exception:
            pass
    if not dirs:
        return None
    d = dirs[0]
    import time
    def online(url):  # つながらない環境で長く待たないよう、先に短く試す（プロキシの設定にも従う）
        try:
            urllib.request.urlopen(urllib.request.Request(url, method='HEAD', headers={'User-Agent': 'Mozilla/5.0'}), timeout=6).close(); return True
        except urllib.error.HTTPError:
            return True  # 返事（400など）が来たのでつながっている
        except urllib.error.URLError as e:
            if 'CERTIFICATE' in str(e) or 'SSL' in str(e):
                return True  # 相手には届いている（証明書の設定がないだけ。取得はcurlでも試す）
        except Exception:
            pass
        try:
            return subprocess.run(['curl', '-sI', '--connect-timeout', '6', '-m', '8', url], capture_output=True, timeout=10).returncode == 0
        except Exception:
            return False
    end = time.time() + 240  # 書体の取得は全部で4分まで
    net = online(_FONT_URLS[0][1])
    for name, url in (_FONT_URLS if net else []):
        if time.time() > end:
            break
        path = os.path.join(d, name)
        if os.path.exists(path) and _ja_font_info(path):
            return path
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=60) as r, open(path, 'wb') as f:
                f.write(r.read())
        except Exception:
            try:
                subprocess.run(['curl', '-sL', '--connect-timeout', '10', '-m', '120', '-o', path, url], timeout=130)
            except Exception:
                pass
        if os.path.exists(path) and _ja_font_info(path):
            return path
    try:  # 最後の手段：pipで書体入りのパッケージを取り、中の日本語の書体を使う
        subprocess.run([sys.executable, '-m', 'pip', 'download', 'japanize-matplotlib', '--no-deps', '-q', '--timeout', '5', '--retries', '0', '-d', d], timeout=60 if net else 15, capture_output=True)
        import tarfile
        for pkg in glob.glob(os.path.join(d, 'japanize*matplotlib*')):
            if pkg.endswith('.whl'):
                z = zipfile.ZipFile(pkg); items = [(n, lambda n=n: z.read(n)) for n in z.namelist()]
            elif pkg.endswith(('.tar.gz', '.tgz')):
                t = tarfile.open(pkg); items = [(m.name, lambda m=m: t.extractfile(m).read()) for m in t.getmembers() if m.isfile()]
            else:
                continue
            for n, read in items:
                if n.lower().endswith('.ttf'):
                    path = os.path.join(d, os.path.basename(n))
                    open(path, 'wb').write(read())
                    if _ja_font_info(path):
                        return path
    except Exception:
        pass
    return None

def _candidates():
    c = []
    try:
        out = subprocess.run(['fc-list', ':lang=ja', 'file'], capture_output=True, text=True, timeout=20).stdout
        c += [l.split(':')[0].strip() for l in out.splitlines() if l.strip()]
    except Exception:
        pass
    # Windowsの書体の置き場所（游ゴシック・メイリオなど）も見る（fc-list はWindowsに無い）
    win = [os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts'), os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Microsoft', 'Windows', 'Fonts')]
    for d in _cache_dirs() + ['.', '/mnt/data', '/mnt/user-data', '/usr/share/fonts', '/usr/local/share/fonts', '/System/Library/Fonts', '/Library/Fonts', os.path.expanduser('~/Library/Fonts'), os.path.expanduser('~/.fonts')] + win:
        if os.path.isdir(d):
            c += glob.glob(d + '/**/*.[oOtT][tT][fFcC]', recursive=True)
    seen = []
    for p in c:
        n = os.path.basename(p)
        if p in seen or any(x in n for x in ['Mincho', '明朝', 'Serif', 'Maru', '丸', 'Mono', 'Emoji']):
            continue
        seen.append(p)
    return seen

# 同梱PDFのNoto Sans JP Regular。内容まで一致した日本語書体だけを使う。
_BUNDLED_FONT_SHA = 'b62117d38d53ea4a08c82ed988d7ad3cae0ce91f9ac8b7572c1bfa48e353db89'

def _pdf_font():
    """同梱PDFの書体が実ファイルとして利用できるときだけ再利用する。"""
    import hashlib, re, zlib
    dirs = ['.', 'project_sources', '/mnt/data', '/mnt/user-data', '/mnt/user-data/uploads']
    dirs += glob.glob('/workspace/scratch/*/project_sources') + glob.glob('/workspace/scratch/*')
    dirs += glob.glob('*/')
    paths = sorted({p for d in dirs for p in glob.glob(os.path.join(d, '*.[pP][dD][fF]'))},
                   key=lambda p: ('部品' not in os.path.basename(p), p))
    limit = 4 * 1024 * 1024
    for path in paths:
        try:
            with open(path, 'rb') as handle:
                data = handle.read()
        except OSError:
            continue
        if b'/EmbeddedFile' not in data:
            continue
        for m in re.finditer(rb'stream\r?\n', data):
            try:
                raw = zlib.decompressobj().decompress(data[m.end():m.end() + limit], limit + 1)
            except zlib.error:
                continue
            if len(raw) <= limit and hashlib.sha256(raw).hexdigest() == _BUNDLED_FONT_SHA and _ja_font_info(raw):
                return raw
    return None

def _builtin_font():
    """PDFの実ファイルがなくても、日本語を収録した内蔵ゴシックを使う。"""
    data = _pdf_font()
    if data:
        return data
    for module in ('pymupdf', 'fitz'):
        try:
            fitz = __import__(module)
        except ImportError:
            continue
        for name in ('japan', 'cjk'):
            try:
                data = bytes(fitz.Font(name).buffer)
                if data and _ja_font_info(data):
                    return data
            except Exception:
                continue
    return None

def _pick(bold, family=None):
    """使う書体を返す。書体ファイルの場所、またはPyMuPDFの書体の中身（bytes）。"""
    if FONT_PATH:
        if _ja_font_info(FONT_PATH):
            return FONT_PATH
        # 過去の環境変数や利用できない指定書体で停止せず、日本語書体を自動で選ぶ。
    cands = [p for p in _candidates() if _ja_font_info(p)]
    def font_family(p):
        return ImageFont.truetype(p, 40).getname()[0]
    if family is not None:
        cands = [p for p in cands if font_family(p) == family]
    if not cands:  # 書体ファイルがなければ、まずネットを使わない同梱PDFの日本語書体、それもなければ取りに行く
        got = _builtin_font() or _download_font()
        if got and _ja_font_info(got):
            return got
        raise ZukaiError('この実行環境には日本語書体と内蔵書体がなく、書体の取得もできませんでした。書体不足のため、依頼文を変更しても解消しません。通常のコード実行環境で同じコードを実行してください。')
    prefer = ['NotoSansJP', 'NotoSansCJKjp', 'NotoSansCJK', 'Noto Sans CJK', 'SourceHanSans', 'YuGothic', 'Hiragino', 'ヒラギノ角ゴ', 'IPAexGothic', 'IPAGothic']
    w_b = ['Bold', 'W6', 'W7', 'SemiBold', 'Medium', 'W5', 'Regular', 'W4']
    w_r = ['Regular', 'W3', 'W4', 'Medium', 'W5', 'Bold', 'W6']
    def score(p):
        n = os.path.basename(p)
        s = 0
        if any(k in n for k in ('Black', 'Heavy', 'ExtraBold', 'W9', 'W8')):
            s -= 100  # 画数の多い漢字の内側をつぶす極太の書体は優先しない
        for i, k in enumerate(prefer):
            if k.lower() in p.lower():
                s += 100 - i; break
        ws = w_b if bold else w_r
        for i, k in enumerate(ws):
            if k in n:
                s += 50 - i; break
        if '[wght]' in n or 'VF' in n or 'Variable' in n:
            s += 30
        return s
    return max(sorted(cands), key=score)

_FB = _FR = None  # 書体は最初に描くときに決める（書体がなくても import zukai と selftest() は動くように）
colors('rose')
_cache = {}

_FONT_GEN = 0  # 書体を選び直すたびに増やす（「この字は描けるか」の覚えを書体ごとに分けるため）

def _fonts():
    global _FB, _FR, _FONT_GEN
    if _FB is None:
        fb = _pick(True)
        fr = fb if isinstance(fb, bytes) else _pick(False, ImageFont.truetype(fb, 40).getname()[0])
        _FB, _FR = fb, fr
        _FONT_GEN += 1
    return _FB, _FR

def _synth_bold():
    """日本語の字の内側を残すため、縁取りによる太字は使わない。"""
    return False

def _font_name(src):
    if not isinstance(src, bytes):
        return os.path.basename(src)
    return '内蔵日本語ゴシック' if 'Droid' in ImageFont.truetype(io.BytesIO(src), 40).getname()[0] else '同梱日本語書体'

def font_report():
    """使った書体・太さ・内容の指紋。PNGにも保存し、別環境の結果と照合できる。"""
    import hashlib
    lines = []
    for bold, src in zip((True, False), _fonts()):
        data = src if isinstance(src, bytes) else open(src, 'rb').read()
        f = _font(40, bold)
        try:
            variable = bool(f.get_variation_axes())
        except OSError:
            variable = False
        label = f.getname()[0] + ' / weight=' + ('600' if bold else '400') if variable else ' / '.join(f.getname())
        lines.append(('見出し' if bold else '本文') + ': ' + label +
                     ' [' + _font_name(src) + '] sha256=' + hashlib.sha256(data).hexdigest())
    return '\n'.join(lines)

def _font(size, bold=True):
    key = (int(size), bold, _ST['weight'])
    if key in _cache:
        return _cache[key]
    path = _fonts()[0 if bold else 1]
    f = ImageFont.truetype(io.BytesIO(path) if isinstance(path, bytes) else path, int(size * S))
    try:
        axes = f.get_variation_axes()
    except OSError:  # 固定の書体には可変軸がない
        axes = []
    if axes:
        values = []
        for axis in axes:
            name = axis['name'].decode() if isinstance(axis['name'], bytes) else axis['name']
            value = (_ST['weight'] if bold else 400) if name.lower() in ('weight', 'wght') else axis['default']
            values.append(max(axis['minimum'], min(axis['maximum'], value)))
        try:
            f.set_variation_by_axes(values)
        except Exception as e:
            raise ZukaiError('書体の太さを固定できません：' + _font_name(path)) from e
    f._zk_bold = bold
    _cache[key] = f
    return f

def _bold_kw(f, fill, bold=True):
    """太さは書体そのものだけで表現し、線を追加して字をつぶさない。"""
    return {}

def _dtext(d, xy, s, font, fill, anchor):
    d.text(xy, s, font=font, fill=fill, anchor=anchor, **_bold_kw(font, fill))

_glyph_ok = {}

def _check_glyphs(s, bold=True):
    """書体にない字があれば止める（豆腐や空白のまま出さない。字を勝手に置き換えない）。"""
    f = _font(20, bold)
    missing = bytes(f.getmask('\uffff'))
    bad = []
    for ch in dict.fromkeys(s):
        if ch.isspace():
            continue
        key = (_FONT_GEN, bold, ch)
        if key not in _glyph_ok:
            mask = f.getmask(ch)
            _glyph_ok[key] = mask.getbbox() is not None and bytes(mask) != missing
        if not _glyph_ok[key]:
            bad.append(ch)
    if bad:
        raise ZukaiError('この環境の書体では描けない字があります：' + '、'.join(f'「{c}」(U+{ord(c):04X})' for c in bad) + '\n→その字を別の字・言い方に変えてください。')


OPEN = '「『（(【〈《“'
CLOSE = '」』）)】〉》、。，．”'
MIDP = '・：；'
SMALL = 'ぁぃぅぇぉっゃゅょゎァィゥェォッャュョヮ'

def _is_kana(ch):
    return '぀' <= ch <= 'ヿ'

def _layout(s, f, track=0.0):
    """文字ごとの描く位置と送り幅（約物とかなを詰める）。"""
    out = []; x = 0.0; ink_right = None
    centered = 'Droid' in f.getname()[0]  # 内蔵書体の約物は中央寄せなので詰めない
    stroke = _bold_kw(f, INK, getattr(f, '_zk_bold', True)).get('stroke_width', 0)
    memo = getattr(f, '_zk_adv', None)  # 同じ書体・大きさの字の幅は、その書体に覚えさせる（同じ計算を何度もしない）
    if memo is None:
        memo = {}
        try:
            f._zk_adv = memo
        except Exception:
            pass
    for ch in s:
        adv = memo.get(ch)
        if adv is None:
            adv = memo[ch] = f.getlength(ch)
        off = 0.0
        if centered and (ch in OPEN or ch in CLOSE or ch in MIDP):
            pass
        elif ch in OPEN:
            off = -adv * 0.5; adv *= 0.5
        elif ch in CLOSE:
            adv *= 0.5
        elif ch in MIDP:
            off = -adv * 0.25; adv *= 0.5
        elif ch in SMALL:
            na = adv * 0.82; off = -(adv - na) / 2; adv = na
        elif _is_kana(ch):
            na = adv * 0.92; off = -(adv - na) / 2; adv = na
        # 詰め幅だけで送ると、かなや極太字の実際の線が隣の字に接する。
        # 測定と描画に同じ位置を使い、字の黒い部分の間に余白を確保する。
        box = f.getbbox(ch, anchor='lm')
        pos = x + off
        if box[2] > box[0] and not ch.isspace():
            if ink_right is not None:
                shift = max(0.0, ink_right + f.size * .015 - (pos + box[0] - stroke))
                x += shift; pos += shift
            ink_right = pos + box[2] + stroke
        out.append((ch, pos)); x += adv + track * f.size
    if ink_right is not None:
        x = max(x, ink_right)
    return out, x

class _Draw:
    """ImageDrawの代理。見た目の型に合わせて、白い面の色（soft＝薄い色の面・dark＝暗い面）、線の太さ、小さな円（番号）の形を変える。文字はそのまま。"""
    def __init__(self, d):
        self._d = d
    def __getattr__(self, name):
        return getattr(self._d, name)
    def _fill(self, c):
        if c is not None and tuple(c) == (255, 255, 255):
            return SOFT if _ST['card'] == 'fill' else CARD
        if c is not None and _ST['dark'] and tuple(c) == tuple(INK):   # dark：文字色で塗る面は中くらいの濃さにする（白い文字が消えないように）
            return INKFILL
        return c
    def _outline(self, fill, outline):
        return None if (_ST['card'] == 'fill' and fill is not None and tuple(fill) == (255, 255, 255)) else outline
    def _w(self, w):
        return max(1, round(w * _ST['line'])) if w else w
    def line(self, xy, fill=None, width=0, **k):
        return self._d.line(xy, fill=fill, width=self._w(width), **k)
    def polygon(self, xy, fill=None, outline=None, **k):
        if 'width' in k:
            k['width'] = self._w(k['width'])
        return self._d.polygon(xy, fill=self._fill(fill), outline=self._outline(fill, outline), **k)
    def rectangle(self, xy, fill=None, outline=None, width=1):
        return self._d.rectangle(xy, fill=self._fill(fill), outline=self._outline(fill, outline), width=self._w(width))
    def rounded_rectangle(self, xy, radius=0, fill=None, outline=None, width=1, **k):
        return self._d.rounded_rectangle(xy, radius=radius, fill=self._fill(fill), outline=self._outline(fill, outline), width=self._w(width), **k)
    def ellipse(self, xy, fill=None, outline=None, width=1):
        (x0, y0), (x1, y1) = (xy[0], xy[1]) if isinstance(xy[0], (tuple, list)) else ((xy[0], xy[1]), (xy[2], xy[3]))
        small = max(x1 - x0, y1 - y0) <= 90 * S
        if _ST['badge'] == 'square' and small:   # 番号の丸を四角い札にする
            return self._d.rounded_rectangle([x0, y0, x1, y1], radius=6 * S, fill=self._fill(fill), outline=self._outline(fill, outline), width=self._w(width))
        return self._d.ellipse([x0, y0, x1, y1], fill=self._fill(fill), outline=self._outline(fill, outline), width=self._w(width))
    def arc(self, xy, start, end, fill=None, width=1):
        return self._d.arc(xy, start, end, fill=fill, width=self._w(width))
    def pieslice(self, xy, start, end, fill=None, outline=None, width=1):
        return self._d.pieslice(xy, start, end, fill=self._fill(fill), outline=outline, width=self._w(width))

class Canvas:
    def __init__(self):
        self.im = Image.new('RGB', (W * S, H * S), BG); self.d = _Draw(ImageDraw.Draw(self.im))
        self.boxes = []; self.sizes = []; self.lines = []; self.rects = []
        if _ST['grid']:   # 格子の背景（今はどの型もgrid=Falseで描かない）
            for gx in range(0, W + 1, 96):
                self.d._d.line([(gx * S, 0), (gx * S, H * S)], fill=GRID, width=1 * S)
            for gy in range(0, H + 1, 96):
                self.d._d.line([(0, gy * S), (W * S, gy * S)], fill=GRID, width=1 * S)
    def tw(self, s, size, bold=True, track=0.0):
        f = _font(size, bold)
        return max(_layout(l, f, track)[1] for l in str(s).split('\n')) / S
    def text(self, x, y, s, size, fill=None, anchor='mm', bold=True, track=0.0):
        fill = INK if fill is None else fill
        if '\n' in s:
            ls = s.split('\n')
            for k, l in enumerate(ls):
                self.text(x, y + (k - (len(ls) - 1) / 2) * size * 1.3, l, size, fill, anchor, bold, track)
            return
        _check_glyphs(s, bold)
        f = _font(size, bold)
        glyphs, w = _layout(s, f, track)
        w /= S
        x0 = x - w / 2 if anchor[0] == 'm' else (x - w if anchor[0] == 'r' else x)
        kw = _bold_kw(f, fill, bold)
        for ch, gx in glyphs:
            self.d.text((x0 * S + gx, y * S), ch, font=f, fill=fill, anchor='lm', **kw)
        self.boxes.append((x0, y - size * 0.55, x0 + w, y + size * 0.55, s)); self.sizes.append((size, s))
    def fit(self, s, maxw, size, bold=True, floor=None, track=0.0):
        floor = floor or MIN_TEXT
        while size > floor and self.tw(s, size, bold, track) > maxw:
            size -= 1
        if self.tw(s, size, bold, track) > maxw:
            raise ZukaiError(f'文言が長すぎて入りません：{s}\n→短くするか、図を2枚に分けてください。')
        return size
    def title(self, s):
        # 見出しは1行で描く作り。改行が入っていたら外す（英数字どうしの間は空白に）。2行のまま描くと下の線と重なる
        s = re.sub(r'(?<=[A-Za-z0-9])\s*\n\s*(?=[A-Za-z0-9])', ' ', str(s).replace('\r', '')).replace('\n', '')
        size = self.fit(s, W - 200, 80, floor=MIN_TITLE, track=-0.01)
        yl = 62 + size * 1.1 + 28
        if _ST['title'] == 'band':      # 主の色の帯に白い見出し
            self.block(60, 56, 60 + self.tw(s, size, True, -0.01) + 80, 62 + size * 1.1 + 6, ACCENT, radius=10)
            self.text(100, 62 + size * 0.55, s, size, WHITE, anchor='lm', track=-0.01)
            return yl
        if _ST['title'] == 'bar':       # 左の短い縦棒
            self.block(60, 62, 76, 62 + size * 1.1, ACCENT, radius=4)
        self.text(100 if _ST['title'] == 'bar' else 60, 62 + size * 0.55, s, size, anchor='lm', track=-0.01)
        width = 4 if _ST['title'] == 'bar' else 8
        self.d.line([(60 * S, yl * S), ((W - 60) * S, yl * S)], fill=TINT if _ST['title'] == 'bar' else ACCENT, width=width * S)
        return yl
    def block(self, x0, y0, x1, y1, fill, radius=14, outline=None, width=0):
        radius = radius * _ST['radius']   # 見た目の型で角を変える（線の太さと面の色は _Draw が変える）
        radius = max(0, min(radius, (y1 - y0) / 2 - 1, (x1 - x0) / 2 - 1))   # 古いPillowは角丸が高さの半分を超えると止まる
        if _ST['shadow'] and fill is not None and tuple(fill) in ((255, 255, 255), tuple(TINT), tuple(SOFT)):   # sharp：面の影
            self.d._d.rounded_rectangle([(x0 + 8) * S, (y0 + 10) * S, (x1 + 8) * S, (y1 + 10) * S], radius=radius * S, fill=SHADOW)
        self.d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=radius * S, fill=fill, outline=outline, width=width * S)
        self.rects.append((x0, y0, x1, y1))
    def icon(self, name, x, y, size, color=None):
        color = INK if color is None else color
        if name not in _ICON_DRAW:
            raise ZukaiError(f'アイコン「{name}」はありません。使える名前：' + '、'.join(sorted(_ICON_DRAW)))
        _ICON_DRAW[name](self.d, x * S, y * S, size * S / 2, color, max(2, int(size * S / 14)))
        self.boxes.append((x - size / 2, y - size / 2, x + size / 2, y + size / 2, f'アイコン{name}'))
    def fat_arrow(self, x1, y1, x2, y2, shaft=26, head=64, hl=46, col=None):
        a = math.atan2(y2 - y1, x2 - x1); L = math.hypot(x2 - x1, y2 - y1)
        if L < hl + 10:
            hl = max(10, L * 0.6)
        ux, uy = math.cos(a), math.sin(a); px, py = -uy, ux
        bx, by = x2 - ux * hl, y2 - uy * hl
        pts = [(x1 + px * shaft / 2, y1 + py * shaft / 2), (bx + px * shaft / 2, by + py * shaft / 2), (bx + px * head / 2, by + py * head / 2), (x2, y2),
               (bx - px * head / 2, by - py * head / 2), (bx - px * shaft / 2, by - py * shaft / 2), (x1 - px * shaft / 2, y1 - py * shaft / 2)]
        self.d.polygon([(x * S, y * S) for x, y in pts], fill=WHITE, outline=INK if col is None else col, width=6 * S)
        self.lines.append([(x1, y1), (x2, y2)])
    def check(self):
        errs = []
        for i in range(len(self.rects)):
            for j in range(i + 1, len(self.rects)):
                a, b = self.rects[i], self.rects[j]
                inside = (a[0] <= b[0] and a[1] <= b[1] and a[2] >= b[2] and a[3] >= b[3]) or (b[0] <= a[0] and b[1] <= a[1] and b[2] >= a[2] and b[3] >= a[3])
                if not inside and a[0] < b[2] - 1 and b[0] < a[2] - 1 and a[1] < b[3] - 1 and b[1] < a[3] - 1:
                    errs.append('面どうしが重なっています（項目が多すぎるか、文言が長すぎます）')
        for (x0, y0, x1, y1) in self.rects:
            if x0 < 10 or y0 < 10 or x1 > W - 10 or y1 > H - 10:
                errs.append('面が画面からはみ出しています（文言を短くしてください）')
        for (x0, y0, x1, y1, s) in self.boxes:
            if x0 < 20 or y0 < 10 or x1 > W - 20 or y1 > H - 10:
                errs.append(f'画面からはみ出し：{s}')
        for i in range(len(self.boxes)):
            for j in range(i + 1, len(self.boxes)):
                a, b = self.boxes[i], self.boxes[j]
                if a[0] < b[2] - 2 and b[0] < a[2] - 2 and a[1] < b[3] - 2 and b[1] < a[3] - 2:
                    errs.append(f'文字どうしが重なる：{a[4]} と {b[4]}')
        for pts in self.lines:
            for k in range(len(pts) - 1):
                (ax, ay), (bx, by) = pts[k], pts[k + 1]
                for (x0, y0, x1, y1, s) in self.boxes:
                    for t in [i / 40 for i in range(41)]:
                        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
                        if x0 + 2 < px < x1 - 2 and y0 + 2 < py < y1 - 2:
                            errs.append(f'線が文字に重なる：{s}'); break
        small = [s for size, s in self.sizes if size < MIN_TEXT]
        if small:
            errs.append('文字が小さすぎる：' + '、'.join(small))
        if errs:
            raise ZukaiError('\n'.join(dict.fromkeys(errs)) + '\n→文言を短くするか、図を2枚に分けてください。')
    def save(self, path):
        self.check()
        out = self.im.resize((W, H), Image.LANCZOS)
        assert out.size == (1920, 1080)
        from PIL.PngImagePlugin import PngInfo
        meta = PngInfo()
        meta.add_text('zukai_version', VERSION)
        meta.add_text('zukai_fonts', font_report())
        out.save(path, pnginfo=meta)
        if SHOW:
            _show(out, path)
        return path

SHOW = False  # 既定はPNGの保存だけ。完成画像は返信本文へ埋め込む（明示的なSHOW=Trueのみ自動表示）

def _show(img, path):
    try:
        from IPython import get_ipython
        if get_ipython() is None:
            return
        from IPython.display import display
        print(os.path.basename(path))
        display(img)
    except Exception:
        pass

def icons():
    """使えるアイコンの名前の一覧。"""
    return sorted(_ICON_DRAW)

def _nonempty(*groups):
    for g in groups:
        for x in (g if isinstance(g, (list, tuple)) else [g]):
            if isinstance(x, (list, tuple)):
                _nonempty(x)
            elif x is not None and not str(x).strip():
                raise ZukaiError('空の文言があります。すべての項目に文言を入れてください。')

def _split2(c, s, maxw, size, strict=False, need=2):
    """1行に入らない文言を、言葉の切れ目で2行に分ける（「\n」で指定してもよい）。"""
    if '\n' in s:
        ps = s.split('\n')
        ps = ps if len(ps) <= 2 else [ps[0], '　'.join(ps[1:])]  # 3行目以降を消さない
        if any(c.tw(x, size) > maxw for x in ps):  # 改行で分けても、どの行も幅に入ること
            if strict:
                return None
            raise ZukaiError(f'文言が長すぎて入りません：{s}\n→短くするか、図を2枚に分けてください。')
        return ps
    if c.tw(s, size) <= maxw:
        return [s]
    if strict:   # 折り方は _wrapn と同じ決まりで選ぶ
        return _wrapn(c, s, maxw, size, 2, 0 if need >= 2 else 1)
    best = None
    for k in range(2, len(s) - 1):
        a, b = s[:k], s[k:]
        if c.tw(a, size) > maxw or c.tw(b, size) > maxw:
            continue
        q = _brk(s, k)
        if strict and q < need:
            continue
        score = abs(len(a) - len(b)) - 4 * q + (10 if q == 0 else 0)
        if best is None or score < best[0]:
            best = (score, [a, b])
    if best is None:
        if strict:
            return None
        raise ZukaiError(f'文言が長すぎて入りません：{s}\n→短くするか、図を2枚に分けてください。')
    return best[1]

def cycle(title, nodes, center, path, subs=None, icons=None, layout=None):
    """循環：nodes（3〜6個）を上から時計回りに輪の上に置き、center（1〜3行）を中央の濃い色の円に置く。
    subs＝各項目の下に添える短い説明（なくてもよい）。icons＝各項目のアイコン名（なくてもよい。zukai.icons()で一覧）。"""
    if not 3 <= len(nodes) <= 6: raise ZukaiError('循環の項目は3〜6個にしてください。')
    if isinstance(center, str): center = [center]
    if subs is not None and len(subs) != len(nodes): raise ZukaiError('subsの数が項目の数と合っていません。')
    if icons is not None and len(icons) != len(nodes): raise ZukaiError('iconsの数が項目の数と合っていません。')
    _nonempty(title, nodes, center, subs or [])
    lay = _lay('cycle', layout)
    if lay != 'A':
        return {'B': _cycle_b, 'C': _cycle_c, 'D': _cycle_d}[lay](title, nodes, center, path, subs, icons)
    c = Canvas(); top = c.title(title) + 30
    n = len(nodes)
    lab = min(c.fit(s, 500, 56) for s in nodes)
    ss = min((c.fit(s, 540, 44, bold=False) for s in (subs or [])), default=44)
    isz = 64 if icons else 0
    tw_ = max([c.tw(s, lab) for s in nodes] + [c.tw(s, ss, bold=False) for s in (subs or [])]) + 80 + (isz + 24 if icons else 0)
    th_ = lab * 1.2 + (ss * 1.5 + 6 if subs else 0) + 64
    cs = min(c.fit(l, 380, 66) for l in center)
    cr = max(max(c.tw(l, cs) for l in center) / 2 + 50, cs * 1.3 * len(center) / 2 + 50, 150)
    cx, cy = W / 2, (top + H - 20) / 2
    ry = (H - 30 - top - th_) / 2
    rx = min((W - 60 - tw_) / 2, max(cr + tw_ / 2 + 120, ry * 1.6))
    def _clash(rx_):   # となり合う面が重なるか
        ps = [(rx_ * math.cos(math.radians(-90 + 360 * k / n)), ry * math.sin(math.radians(-90 + 360 * k / n))) for k in range(n)]
        return any(abs(ps[k][0] - ps[(k + 1) % n][0]) < tw_ + 24 and abs(ps[k][1] - ps[(k + 1) % n][1]) < th_ + 24 for k in range(n))
    while _clash(rx) and rx < (W - 60 - tw_) / 2:
        rx = min(rx + 10, (W - 60 - tw_) / 2)
    cr_max = ry - th_ / 2 - 26          # 上下の面に中央の円が隠れないように
    if cr > cr_max:
        while cs > MIN_TEXT and max(max(c.tw(l, cs) for l in center) / 2 + 40, cs * 1.3 * len(center) / 2 + 36) > cr_max:
            cs -= 1
        cr = cr_max
        if max(c.tw(l, cs) for l in center) / 2 + 30 > cr:
            raise ZukaiError('中心の文言が長すぎて円に入りません。短くするか、行を分けてください。')
    # 輪
    ring = RING
    c.d.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], outline=ring, width=16 * S)
    for i in range(n):
        t = math.radians(-90 + 360 * (i + 0.5) / n)
        mx, my = cx + rx * math.cos(t), cy + ry * math.sin(t)
        dx, dy = -rx * math.sin(t), ry * math.cos(t); d = math.hypot(dx, dy); ux, uy = dx / d, dy / d
        px, py = -uy, ux; L = 40; Wd = 24
        tri = [(mx + ux * L, my + uy * L), (mx - ux * L * .8 + px * Wd, my - uy * L * .8 + py * Wd), (mx - ux * L * .8 - px * Wd, my - uy * L * .8 - py * Wd)]
        c.d.polygon([(x * S, y * S) for x, y in tri], fill=ACCENT)
    c.d.ellipse([(cx - cr) * S, (cy - cr) * S, (cx + cr) * S, (cy + cr) * S], fill=ACCENT)
    c.rects.append((cx - cr * 0.7, cy - cr * 0.7, cx + cr * 0.7, cy + cr * 0.7))
    for k, l in enumerate(center):
        c.text(cx, cy + (k - (len(center) - 1) / 2) * cs * 1.3, l, cs, fill=WHITE)
    for i, s in enumerate(nodes):
        a = math.radians(-90 + 360 * i / n)
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        x0, y0 = x - tw_ / 2, y - th_ / 2
        c.block(x0, y0, x0 + tw_, y0 + th_, WHITE, radius=14, outline=ring, width=4)
        c.d.ellipse([(x0 - 6) * S, (y0 - 22) * S, (x0 + 58) * S, (y0 + 42) * S], fill=INK)
        _dtext(c.d, ((x0 + 26) * S, (y0 + 10) * S), f'{i + 1:02d}', _font(30, True), WHITE, 'mm')
        tx = x + ((isz + 24) / 2 if icons else 0)
        hy = y - (ss * 0.75 if subs else 0)
        if icons:
            c.icon(icons[i], x0 + 40 + isz / 2, y, isz, ACCENT)
        c.text(tx, hy, s, lab)
        if subs:
            c.text(tx, hy + lab * 0.6 + ss * 0.85, subs[i], ss, fill=SUB, bold=False)
    return c.save(path)

def table(title, cols, rows, cells, path, highlight=None, layout=None):
    """比較表：cols（横の見出し2〜4個）×rows（縦の見出し1〜5個）。cells[行][列]。highlightは目立たせる列の番号（0から。[0, 2] のように複数も可）。
    行が1個のときは、A・Cは表の高さを詰めて上下の中央に置く。"""
    if not 2 <= len(cols) <= 4: raise ZukaiError('表の列は2〜4個にしてください。')
    if not 1 <= len(rows) <= 5: raise ZukaiError('表の行は1〜5個にしてください。')
    _nonempty(title, cols, rows, cells)
    if len(cells) != len(rows) or any(len(r) != len(cols) for r in cells): raise ZukaiError('cellsの数が行と列に合っていません。')
    lay = _lay('table', layout)
    if lay != 'A':
        return {'B': _table_b, 'C': _table_c}[lay](title, cols, rows, cells, path, highlight)
    c = Canvas(); top = c.title(title) + 50
    left, right, bottom = 50, W - 50, H - 40
    rsz = min(c.fit(r, 330, 58) for r in rows)
    rw = max(c.tw(r, rsz) for r in rows) + 60
    cw = (right - left - rw) / len(cols)
    hh = 116; rh = (bottom - top - hh) / len(rows)
    if len(rows) == 1:  # 1行だけのときは縦に間延びさせず、表を詰めて上下の中央に置く
        rh0 = rh; rh = min(rh, 300); top += (rh0 - rh) / 2
    cs = min(62, int(rh * 0.4))
    if cs < MIN_TEXT:
        raise ZukaiError('行が多すぎて文字が小さくなります。行を減らすか、図を2枚に分けてください。')
    wrapped = None
    for size in range(cs, MIN_TEXT - 1, -1):  # まず1行で入る大きさを探す（最小の大きさまで）
        if all('\n' not in x and c.tw(x, size) <= cw - 44 for row in cells for x in row):
            wrapped, cs = [[[x] for x in row] for row in cells], size; break
    for need in ([] if wrapped else (2, 1)):
        for size in range(min(cs, int(rh * 0.3)), MIN_TEXT - 1, -1):
            w = [[_split2(c, x, cw - 44, size, strict=True, need=need) for x in row] for row in cells]
            if all(l is not None for row in w for l in row):
                wrapped, cs = w, size; break
        if wrapped:
            break
    if wrapped is None:
        bad = [x for row in cells for x in row if _split2(c, x, cw - 44, MIN_TEXT, strict=True, need=1) is None]
        if not bad:
            raise ZukaiError('行が多くて、2行に折れる文言が入りません。行を減らすか、文言を1行に収まる長さに短くしてください。')
        raise ZukaiError('言葉の途中で折れてしまう文言があります：' + '、'.join(bad) + '\n→短くするか、折りたい位置に「\\n」を入れてください。')
    x0 = left + rw
    if any('\n' in s for s in cols):  # 改行入りの見出しは、帯の高さにも収まる大きさにする（帯からはみ出さないように）
        hs, hl = _flg(c, cols, cw - 40, hh - 20, 62, maxlines=2, lh=1.15)
    else:
        hs = min(c.fit(s, cw - 40, 62) for s in cols); hl = [[s] for s in cols]
    for j, s in enumerate(cols):
        fill = ACCENT if _hit(j, highlight) else INK
        c.block(x0 + cw * j + 6, top, x0 + cw * (j + 1) - 6, top + hh, fill, radius=10)
        _ml(c, x0 + cw * (j + .5), top + hh / 2, hl[j], hs, fill=WHITE, lh=1.15)
    for j in range(len(cols)):
        if not _hit(j, highlight):
            continue
        hx = x0 + j * cw
        c.d.rectangle([(hx + 6) * S, (top + hh + 10) * S, (hx + cw - 6) * S, (top + hh + rh * len(rows)) * S], fill=SOFT)
    for i, rname in enumerate(rows):
        y = top + hh + rh * (i + .5)
        c.text(left + 14, y, rname, rsz, fill=ACCENT, anchor='lm')
        for j, ls in enumerate(wrapped[i]):
            for k, l in enumerate(ls):
                c.text(x0 + cw * (j + .5), y + (k - (len(ls) - 1) / 2) * cs * 1.3, l, cs)
        if i < len(rows) - 1:
            yl = top + hh + rh * (i + 1)
            for xx in range(int(left), int(right), 28):
                c.d.line([(xx * S, yl * S), (min(xx + 14, right) * S, yl * S)], fill=SUB, width=3 * S)
            c.lines.append([(left, yl), (right, yl)])
    return c.save(path)

def branch(title, start, branches, path, focus=None, layout=None):
    """分岐：startから2〜4本に枝分かれし、各枝の答え→次の一手。
    branches=[('答え', ['次の一手の1行目', '2行目']), ('答え', [('小見出し', '中身'), ('小見出し', '中身')]), ...]
    次の一手を（小見出し, 中身）の組で渡すと、小見出しつきの面に分けて縦に並べる（2組まで）。文字だけなら4行まで。"""
    if not 2 <= len(branches) <= 4: raise ZukaiError('分岐は2〜4本にしてください。')
    _nonempty(title, start, [b[0] for b in branches], [b[1] for b in branches])
    for b in branches:
        pairs = [r for r in b[1] if isinstance(r, (list, tuple))]
        if pairs and len(pairs) != len(b[1]): raise ZukaiError('1つの枝の中で、文字だけの行と（小見出し, 中身）の組を混ぜないでください。')
        if pairs and len(pairs) > 2: raise ZukaiError('（小見出し, 中身）の組は1つの枝につき2組までにしてください。')
        if not pairs and len(b[1]) > 4: raise ZukaiError('次の一手は1つの枝につき4行までにしてください。')
    if focus is not None and not (isinstance(focus, int) and 0 <= focus < len(branches)): raise ZukaiError('focusは枝の番号（左または上から0、1、2…）にしてください。')
    if _lay('branch', layout) == 'B':
        return _branch_b(title, start, branches, path, focus)
    c = Canvas(); top = c.title(title) + 40
    n = len(branches); gap = 30
    cw = (W - 100 - gap * (n - 1)) / n
    ss = c.fit(start, 1000, 62)
    bs = min(c.fit(b[0], cw - 60, 62) for b in branches)
    texts = [l for b in branches for r in b[1] for l in ([r] if isinstance(r, str) else [r[1]])]
    rs = min(c.fit(l, cw - 50, 56) for l in texts)
    subs_ = [r[0] for b in branches for r in b[1] if isinstance(r, (list, tuple))]
    ls_ = min((c.fit(l, cw - 50, 46) for l in subs_), default=46)
    def col_h(res, r):
        if res and isinstance(res[0], (list, tuple)):
            return len(res) * (ls_ * 1.2 + r * 1.3 + 50) + (len(res) - 1) * 20
        return len(res) * r * 1.4 + 56
    sh = ss + 56; ah = bs + 60; arrow_h = 96
    avail = H - 40 - top
    need = lambda r: sh + arrow_h + ah + arrow_h + max(col_h(b[1], r) for b in branches)
    while rs > MIN_TEXT and need(rs) > avail:
        rs -= 1
    if need(rs) > avail:
        raise ZukaiError('次の一手が多すぎて入りません。行を減らしてください。')
    sy = top + (avail - need(rs)) / 2
    c.block(50, sy, W - 50, sy + sh, INK, radius=12)
    c.text(W / 2, sy + sh / 2, start, ss, fill=WHITE)
    ay = sy + sh + arrow_h; ry = ay + ah + arrow_h
    hmax = max(col_h(b[1], rs) for b in branches)
    for i, (ans, res) in enumerate(branches):
        x = 50 + cw * i + gap * i + cw / 2; fd = focus is not None and i != focus
        c.fat_arrow(x, sy + sh + 10, x, ay - 10, shaft=24, head=60, hl=40, col=_fade(INK, fd))
        c.block(x - cw / 2, ay, x + cw / 2, ay + ah, _fade(ACCENT, fd), radius=12)
        c.text(x, ay + ah / 2, ans, bs, fill=WHITE)
        c.fat_arrow(x, ay + ah + 10, x, ry - 10, shaft=24, head=60, hl=40, col=_fade(INK, fd))
        if res and isinstance(res[0], (list, tuple)):
            each = (hmax - (len(res) - 1) * 20) / len(res)
            for k, (lab, txt) in enumerate(res):
                y0 = ry + k * (each + 20)
                c.block(x - cw / 2, y0, x + cw / 2, y0 + each, _fade(TINT, fd), radius=12)
                mid = y0 + each / 2
                c.text(x, mid - rs * 0.55, lab, ls_, fill=_fade(ACCENT, fd))
                c.text(x, mid + ls_ * 0.6, txt, rs, fill=_fade(INK, fd))
        else:
            c.block(x - cw / 2, ry, x + cw / 2, ry + hmax, _fade(TINT, fd), radius=12)
            off = (hmax - len(res) * rs * 1.4) / 2
            for k, l in enumerate(res):
                c.text(x, ry + off + rs * 0.7 + k * rs * 1.4, l, rs, fill=_fade(INK, fd))
    return c.save(path)

def steps(title, items, path, descs=None, highlight=None, icons=None, layout=None):
    """手順（2〜5個）：番号の丸を上にのせた面を左から並べ、間を太い矢印でつなぐ。
    descs＝各手順の短い説明（1〜2行、なくてもよい）。highlight＝目立たせる手順の番号（0から。[0, 2] のように複数も可）。icons＝各手順のアイコン名（なくてもよい）。"""
    if not 2 <= len(items) <= 8: raise ZukaiError('手順は2〜8個にしてください（6〜8個は縦の番号リストで描きます）。')
    _nonempty(title, items)
    if icons is not None and len(icons) != len(items): raise ZukaiError('iconsの数が手順の数と合っていません。')
    if descs is not None:
        if len(descs) != len(items): raise ZukaiError('descsの数が手順の数と合っていません。')
        descs = [d if isinstance(d, (list, tuple)) else [d] for d in descs]
        _nonempty(descs)
        if any(len(d) > 2 for d in descs): raise ZukaiError('説明は1つの手順につき2行までにしてください。')
    lay = _lay('steps', layout)
    if len(items) > 5 and lay != 'E':
        lay = 'E'
    if lay != 'A':
        return {'B': _steps_b, 'C': _steps_c, 'D': _steps_d, 'E': _steps_e}[lay](title, items, path, descs, highlight, icons)
    c = Canvas(); top = c.title(title) + 40
    n = len(items); ag = 70
    cw = (W - 120 - ag * (n - 1)) / n
    bottom = H - 50
    hs = min(c.fit(x, cw - 44, 70) for x in items)
    ds = min((c.fit(l, cw - 44, 52, bold=False) for d in (descs or []) for l in d), default=52)
    nr = 46; isz = 130 if icons else 0
    nd = max((len(d) for d in descs), default=0) if descs else 0
    content = nr + 40 + (isz + 30 if icons else 0) + hs * 1.2 + (34 + 40 + nd * ds * 1.45 if descs else 0) + 30
    y0 = top + nr + 10
    card_h = bottom - y0                      # 面は下まで使い、中身を上下の中央に置く
    shift = max(0, (card_h - content) / 2 - 10)
    for i, it in enumerate(items):
        x0 = 60 + i * (cw + ag); xc = x0 + cw / 2
        strong = (_hit(i, highlight))
        c.block(x0, y0, x0 + cw, bottom, ACCENT if strong else TINT, radius=12)
        c.d.ellipse([(xc - nr) * S, (y0 - nr) * S, (xc + nr) * S, (y0 + nr) * S], fill=INK if not strong else WHITE)
        c.text(xc, y0, f'{i + 1:02d}', 44, fill=WHITE if not strong else ACCENT)
        yy = y0 + nr + 20 + shift
        if icons:
            c.icon(icons[i], xc, yy + isz / 2, isz, WHITE if strong else ACCENT)
            yy += isz + 30
        hy = yy + hs * 0.6
        c.text(xc, hy, it, hs, fill=WHITE if strong else INK)
        if descs:
            yl = hy + hs * 0.6 + 34
            c.d.line([((xc - cw * 0.3) * S, yl * S), ((xc + cw * 0.3) * S, yl * S)], fill=WHITE if strong else ACCENT, width=4 * S)
            for k, l in enumerate(descs[i]):
                c.text(xc, yl + 40 + ds * 0.6 + k * ds * 1.45, l, ds, fill=WHITE if strong else INK, bold=False)
        if i < n - 1:
            ax = x0 + cw + 8; ym = (y0 + bottom) / 2
            c.fat_arrow(ax + 4, ym, ax + ag - 20, ym, shaft=24, head=56, hl=32)
    return c.save(path)



# ---- 構図B（同じ型を別の構図で描く。layout='B' か zukai.layout('B') で切り替える） ----
LAYOUT = 'A'

def layout(name):
    """構図を切り替える。'A'＝基本の構図、'B'＝別の構図（循環＝左の帯と縦の輪／比較表＝横の帯／分岐＝左から右／手順＝階段）。描く前に1回呼ぶ。"""
    global LAYOUT
    name = str(name).upper()
    if name not in 'ABCDE' or len(name) != 1:
        raise ZukaiError('構図「' + str(name) + '」はありません。使える名前：A〜E（型ごとに使える構図は zukai.layouts() で確かめる）')
    LAYOUT = name

def layouts():
    """型ごとに使える構図の一覧。"""
    return dict(_LAYS)

SMALL = 'ぁぃぅぇぉっゃゅょゎァィゥェォッャュョヮーｰｧｨｩｪｫｯｬｭｮﾞﾟ」』）)】、。，．！？!?…%％℃°'

def _kind(ch):
    o = ord(ch)
    if 0x30A1 <= o <= 0x30FA or 0xFF66 <= o <= 0xFF9F or ch in 'ーｰ': return 'kata'
    if 0x3041 <= o <= 0x3096: return 'hira'
    if 0x4E00 <= o <= 0x9FFF or ch in '々〆ヶ': return 'kanji'
    if ch.isascii() and ch.isalnum() or 0xFF10 <= o <= 0xFF5A: return 'latin'
    return 'sym'

def _brk(s, k):
    """s[:k]とs[k:]の間で折ってよいか。2＝自然な切れ目（記号・助詞の後）、1＝語の境目らしい所（文字の種類が変わる所）、0＝語の途中。"""
    a, b = s[k - 1], s[k]
    if b in SMALL or a in '「『（(【':
        return 0   # 小さい字・のばす棒・閉じかっこ・句読点・単位の前、開きかっこの後
    ka, kb = _kind(a), _kind(b)
    if a in '.,．，:：' and k >= 2 and _kind(s[k - 2]) == 'latin' and kb == 'latin':
        return 0   # 3.5・1,000・10:30
    if a in '、。！？!?→⇒・／」』）)】…：:' or b in '「『（(【→⇒':
        return 2
    if a in 'おご' and kb == 'kanji':
        return 0   # お金・ご飯
    two = next((w for w in ('だけ', 'まで', 'から', 'より', 'ほど', 'って', 'なら', 'ても', 'でも', 'たら', 'ので', 'のに') if s[:k].endswith(w)), None)
    if two and b not in 'はもをがのー':
        if kb == 'hira' and two not in ('だけ', 'まで', 'ほど', 'より'):
            return 0   # 後ろがひらがなだと語の一部のことが多い（あたらしい・からだ）
        return 2 if k < 3 or _kind(s[k - 3]) != 'hira' else 1   # 2字の助詞の後
    if a in 'のをにがはでともへや' and b not in 'のをにがはでともー':
        if kb == 'hira':
            return 0   # 後ろがひらがなだと語の一部のことが多い（がんばる・やすい）
        return 2 if k < 2 or _kind(s[k - 2]) != 'hira' else 1
    if a == '°' or ka == kb or (ka == 'kanji' and kb == 'hira') or (ka == 'kata' and kb == 'hira') or (ka == 'latin' and kb in ('kanji', 'kata', 'sym')):
        return 0   # カタカナ・漢字・英数字の続き、送りがな、カタカナ語の後の助詞、数と単位は離さない
    return 1

def _badbreak(s, k):
    """語の途中で折るしかないときの悪さ（小さいほどまし）。"""
    a, b = s[k - 1], s[k]
    ka, kb = _kind(a), _kind(b)
    if b in SMALL:
        return 12
    if a in 'おご' and kb == 'kanji':
        return 8   # お金・ご飯の間
    if ka == kb and ka in ('kata', 'latin'):
        return 6   # カタカナ語・英数字の途中
    if ka == kb == 'kanji' or (ka == 'kanji' and kb == 'hira'):
        return 5   # 熟語・送りがなの途中
    if ka == 'hira' and k >= 2 and _kind(s[k - 2]) in ('kanji', 'kata'):
        return 2   # 漢字やカタカナの後のひらがな1字の後（読み／やすい・仕事が／がんばる）
    if ka == 'hira' and kb == 'hira':
        return 3
    return 4

def _wrapn(c, s, maxw, size, maxlines, hard=False):
    """文言を言葉の切れ目でmaxlines行までに分ける。入らなければNone。
    hard：0（False）＝記号・助詞の後だけで折る／1＝文字の種類が変わる語の境目でも折る／2（True）＝それでも入らなければ字の途中で折る。
    選び方：行の少なさ → 切れ目の自然さ → 最後の行が2字以下にならない → 1行目の長さ。"""
    hard = int(hard) * 2 if isinstance(hard, bool) else hard
    if '\n' in s:
        ls = s.split('\n')
        return ls if len(ls) <= maxlines and all(c.tw(l, size) <= maxw for l in ls) else None
    if c.tw(s, size) <= maxw:
        return [s]
    if maxlines == 1:
        return None
    n = len(s); need = 2 if hard == 0 else 1
    widths = {}
    def fits(i, j):
        if (i, j) not in widths:
            widths[(i, j)] = c.tw(s[i:j], size) <= maxw
        return widths[(i, j)]
    def cost(k):   # 折る所の点（小さいほどよい）
        q = _brk(s, k)
        if q >= need:
            return 2 - q
        if hard < 2:
            return None
        bb = _badbreak(s, k)
        if bb >= 6 and not _ALLOW_SPLIT:
            return None
        return 2 + bb
    memo = {}
    def go(i, left):   # s[i:]をleft行以内で折る一番よい形：(行数, 点, 最後の行が短い, [行])
        if (i, left) in memo:
            return memo[(i, left)]
        res = None
        if fits(i, n):
            res = (1, 8 if n - i == 1 and i > 0 else 0, n - i <= 2 and i > 0, [s[i:]])  # 最後の行が1字だけになる折り方は強く避ける（「サインあ／り」。2026-11-07）
        elif left > 1:
            for k in range(i + 1, n):
                if not fits(i, k):
                    break
                ck = cost(k)
                if ck is None:
                    continue
                r = go(k, left - 1)
                if r is None:
                    continue
                cand = (r[0] + 1, r[1] + ck + (6 if k - i == 1 else 0), r[2], [s[i:k]] + r[3])
                if res is None or cand[:3] < res[:3] or (cand[:3] == res[:3] and len(cand[3][0]) > len(res[3][0])):
                    res = cand
        memo[(i, left)] = res
        return res
    r = go(0, maxlines)
    return r[3] if r else None

def _cycle_b(title, nodes, center, path, subs, icons):
    c = Canvas(); top = c.title(title) + 34
    n = len(nodes); bottom = H - 46
    pw = 500; px0 = 60
    # 左の帯：中心の言葉
    c.block(px0, top, px0 + pw, bottom, ACCENT, radius=20)
    cs = min(c.fit(l, pw - 90, 76) for l in center)
    for k, l in enumerate(center):
        c.text(px0 + pw / 2, (top + bottom) / 2 + (k - (len(center) - 1) / 2) * cs * 1.35, l, cs, fill=WHITE)
    # 右：上から下へ並べ、最後から最初へ戻る線
    rx0 = px0 + pw + 70; ret = 120; rx1 = W - 60 - ret
    g = 44 if n <= 4 else 28; rh = (bottom - top - g * (n - 1)) / n
    isz = min(60, rh * 0.5) if icons else 0
    tx0 = rx0 + 118 + (isz + 26 if icons else 0)
    aw = rx1 - 36 - tx0
    lab = min(c.fit(s, aw, 56) for s in nodes)
    under = False
    if subs:
        ss = min(c.fit(s, aw, 44, bold=False) for s in subs)
        lab_u = min(lab, int((rh - 26 - ss * 1.3) / 1.15))   # 説明を下に置けるなら、項目の文字を少し小さくしてでも下に置く
        under = lab_u >= MIN_TEXT
        if under:
            lab = lab_u
        if not under:   # 説明を項目の右に並べる。入るまで項目の文字を小さくする
            ss = MIN_TEXT
            subw = max(c.tw(s, ss, bold=False) for s in subs)
            while lab > MIN_TEXT and max(c.tw(s, lab) for s in nodes) + 40 + subw > aw:
                lab -= 1
            if max(c.tw(s, lab) for s in nodes) + 40 + subw > aw:
                raise ZukaiError('項目と説明が長すぎて入りません。短くしてください。')
    for i, s in enumerate(nodes):
        y0 = top + i * (rh + g); ym = y0 + rh / 2
        c.block(rx0, y0, rx1, y0 + rh, WHITE, radius=14, outline=RING, width=4)
        nr = min(34, rh * 0.3)
        c.d.ellipse([(rx0 + 56 - nr) * S, (ym - nr) * S, (rx0 + 56 + nr) * S, (ym + nr) * S], fill=INK)
        _dtext(c.d, ((rx0 + 56) * S, ym * S), f'{i + 1:02d}', _font(max(24, nr * 0.85), True), WHITE, 'mm')
        if icons:
            c.icon(icons[i], rx0 + 118 + isz / 2, ym, isz, ACCENT)
        if subs and under:
            c.text(tx0, ym - ss * 0.62, s, lab, anchor='lm')
            c.text(tx0, ym + lab * 0.58, subs[i], ss, fill=SUB, anchor='lm', bold=False)
        elif subs:
            c.text(tx0, ym, s, lab, anchor='lm')
            c.text(rx1 - 36, ym, subs[i], ss, fill=SUB, anchor='rm', bold=False)
        else:
            c.text(tx0, ym, s, lab, anchor='lm')
        if i < n - 1:   # 次の項目への小さな矢じり
            ax, ay = rx0 + 56, y0 + rh + g / 2
            c.d.polygon([((ax - 18) * S, (ay - 10) * S), ((ax + 18) * S, (ay - 10) * S), (ax * S, (ay + 12) * S)], fill=ACCENT)
    ya, yb = top + rh / 2, top + (n - 1) * (rh + g) + rh / 2
    xr = rx1 + 66
    pts = [(rx1 + 6, yb), (xr, yb), (xr, ya), (rx1 + 34, ya)]
    c.d.line([(x * S, y * S) for x, y in pts], fill=RING, width=14 * S, joint='curve')
    c.d.polygon([((rx1 + 6) * S, ya * S), ((rx1 + 40) * S, (ya - 22) * S), ((rx1 + 40) * S, (ya + 22) * S)], fill=ACCENT)
    c.lines.append(pts)
    return c.save(path)

def _table_b(title, cols, rows, cells, path, highlight):
    c = Canvas(); top = c.title(title) + 30
    k = len(cols); m = len(rows)
    left, right, bottom = 50, W - 50, H - 40
    tl = [None]
    for hard in (0, 1, 2):
        for tabw in (330, 380, 430):
            for tsz in range(60, MIN_TEXT - 1, -1):
                tl = [_wrapn(c, x, tabw - 50, tsz, 2, hard) for x in cols]
                if all(t is not None for t in tl): break
            if all(t is not None for t in tl): break
        if all(t is not None for t in tl): break
    if any(t is None for t in tl):
        raise ZukaiError('列の見出しが長すぎて入りません。短くしてください。')
    tabw = min(tabw, max(c.tw(l, tsz) for t in tl for l in t) + 70)
    cx0 = left + tabw + 24; cwid = (right - 20 - cx0) / m
    hl = [None]
    for hard in (0, 1, 2):
        for hsz in range(46, MIN_TEXT - 1, -1):
            hl = [_wrapn(c, r, cwid - 24, hsz, 2, hard) for r in rows]
            if all(h is not None for h in hl): break
        if all(h is not None for h in hl): break
    if any(h is None for h in hl):
        raise ZukaiError('行の見出しが長すぎて入りません。短くしてください。')
    hh = hsz * (1.6 if max(len(h) for h in hl) == 1 else 2.9)
    gap = 22; bh = (bottom - top - hh - gap * (k - 1)) / k
    wrapped = None
    for size in range(min(60, int(bh * 0.42)), MIN_TEXT - 1, -1):
        w = [[_wrapn(c, x, cwid - 40, size, 1) for x in row] for row in cells]
        if all(l is not None for row in w for l in row):
            wrapped, cs = w, size; break
    for hard in ((0, 1) if wrapped is None else ()):
        for size in range(56, MIN_TEXT - 1, -1):
            ml = min(3, int((bh - 24) / (size * 1.3)))
            if ml < 2: continue
            w = [[_wrapn(c, x, cwid - 40, size, ml, hard) for x in row] for row in cells]
            if all(l is not None for row in w for l in row):
                wrapped, cs = w, size; break
        if wrapped is not None:
            break
    if wrapped is None:
        bad = [x for row in cells for x in row if _wrapn(c, x, cwid - 40, MIN_TEXT, 3, 1) is None]
        raise ZukaiError('表の中身が言葉の途中で折れるか、長すぎて入りません：' + '、'.join(bad or ['（全体）']) + '\n→短くするか、折りたい位置に「\\n」を入れてください。構図Bの表は、行（rows）が多いほど1マスが狭くなります。')
    for i, r in enumerate(hl):
        for q, l in enumerate(r):
            c.text(cx0 + cwid * (i + .5), top + hh / 2 + (q - (len(r) - 1) / 2) * hsz * 1.25, l, hsz, fill=ACCENT)
    for j, col in enumerate(cols):
        y0 = top + hh + j * (bh + gap); ym = y0 + bh / 2
        strong = (_hit(j, highlight))
        c.block(left, y0, right, y0 + bh, SOFT if strong else WHITE, radius=14, outline=ACCENT if strong else TINT, width=5 if strong else 3)
        c.block(left + 8, y0 + 8, left + tabw, y0 + bh - 8, ACCENT if strong else INK, radius=10)
        for q, l in enumerate(tl[j]):
            c.text(left + 8 + (tabw - 8) / 2, ym + (q - (len(tl[j]) - 1) / 2) * tsz * 1.25, l, tsz, fill=WHITE)
        for i in range(m):
            ls = wrapped[i][j]
            for q, l in enumerate(ls):
                c.text(cx0 + cwid * (i + .5), ym + (q - (len(ls) - 1) / 2) * cs * 1.3, l, cs)
            if i < m - 1:
                xl = cx0 + cwid * (i + 1)
                for yy in range(int(y0 + 22), int(y0 + bh - 22), 22):
                    c.d.line([(xl * S, yy * S), (xl * S, min(yy + 11, y0 + bh - 22) * S)], fill=RING, width=3 * S)
    return c.save(path)

def _branch_b(title, start, branches, path, focus=None):
    c = Canvas(); top = c.title(title) + 34
    n = len(branches); bottom = H - 40
    sw = 330; sx0 = 50
    ssz = None
    for hard in (0, 1, 2):
        for size in range(64, MIN_TEXT - 1, -1):
            ls = _wrapn(c, start, sw - 70, size, 4, hard)
            if ls is not None:
                ssz, sl = size, ls; break
        if ssz is not None: break
    if ssz is None:
        raise ZukaiError(f'起点の文言が長すぎて入りません：{start}')
    c.block(sx0, top, sx0 + sw, bottom, INK, radius=18)
    for q, l in enumerate(sl):
        c.text(sx0 + sw / 2, (top + bottom) / 2 + (q - (len(sl) - 1) / 2) * ssz * 1.35, l, ssz, fill=WHITE)
    g = 26; rh = (bottom - top - g * (n - 1)) / n
    ax0 = sx0 + sw + 84; aw = 390; rx0 = ax0 + aw + 84; rx1 = W - 50
    bsz = None
    for hard in (0, 1, 2):
        for size in range(60, MIN_TEXT - 1, -1):
            ws = [_wrapn(c, b[0], aw - 50, size, max(1, min(3, int((rh - 30) / (size * 1.3)))), hard) for b in branches]
            if all(w is not None and len(w) * size * 1.3 + 30 <= rh for w in ws):
                bsz, al = size, ws; break
        if bsz is not None: break
    if bsz is None:
        raise ZukaiError('答えの文言が長すぎて入りません。短くしてください。')
    pairs_mode = [bool(b[1]) and isinstance(b[1][0], (list, tuple)) for b in branches]
    def layout_res(size, hard):
        out = []
        for b, pm in zip(branches, pairs_mode):
            if pm:
                k = len(b[1]); pw_ = (rx1 - rx0 - 20 * (k - 1)) / k
                ls_ = max(MIN_TEXT, int(size * 0.82))
                segs = []
                for lab, txt in b[1]:
                    lw = _wrapn(c, lab, pw_ - 36, ls_, 2, hard); tw = _wrapn(c, txt, pw_ - 36, size, 3, hard)
                    if lw is None or tw is None: return None
                    if len(lw) * ls_ * 1.25 + len(tw) * size * 1.3 + 30 > rh: return None
                    segs.append((lw, tw))
                out.append(('pairs', segs, ls_))
            else:
                ls = list(b[1])   # 渡された行のまま入るならそのまま、入らなければつなげて折り直す
                if any(c.tw(l, size) > rx1 - rx0 - 60 for l in ls) or len(ls) * size * 1.35 + 30 > rh:
                    ls = _wrapn(c, ''.join(b[1]), rx1 - rx0 - 60, size, max(1, min(4, int((rh - 30) / (size * 1.35)))), hard)
                if ls is None or len(ls) * size * 1.35 + 30 > rh: return None
                out.append(('text', ls, None))
        return out
    res = None
    for hard in (0, 1, 2):
        for size in range(56, MIN_TEXT - 1, -1):
            res = layout_res(size, hard)
            if res is not None:
                rs = size; break
        if res is not None: break
    if res is None:
        raise ZukaiError('次の一手が長すぎて入りません。短くするか、枝を減らしてください。')
    for i, (b, r) in enumerate(zip(branches, res)):
        y0 = top + i * (rh + g); ym = y0 + rh / 2; fd = focus is not None and i != focus
        c.fat_arrow(sx0 + sw + 12, ym, ax0 - 12, ym, shaft=24, head=58, hl=36, col=_fade(INK, fd))
        c.block(ax0, y0, ax0 + aw, y0 + rh, _fade(ACCENT, fd), radius=14)
        for q, l in enumerate(al[i]):
            c.text(ax0 + aw / 2, ym + (q - (len(al[i]) - 1) / 2) * bsz * 1.3, l, bsz, fill=WHITE)
        c.fat_arrow(ax0 + aw + 12, ym, rx0 - 12, ym, shaft=24, head=58, hl=36, col=_fade(INK, fd))
        if r[0] == 'pairs':
            k = len(r[1]); pw_ = (rx1 - rx0 - 20 * (k - 1)) / k; ls_ = r[2]
            for q, (lab, tl) in enumerate(r[1]):
                x0 = rx0 + q * (pw_ + 20)
                c.block(x0, y0, x0 + pw_, y0 + rh, _fade(TINT, fd), radius=14)
                hgt = len(lab) * ls_ * 1.25 + len(tl) * rs * 1.3
                yy = ym - hgt / 2
                for p, l in enumerate(lab):
                    c.text(x0 + pw_ / 2, yy + ls_ * 0.6 + p * ls_ * 1.25, l, ls_, fill=_fade(ACCENT, fd))
                yy += len(lab) * ls_ * 1.25
                for p, l in enumerate(tl):
                    c.text(x0 + pw_ / 2, yy + rs * 0.6 + p * rs * 1.3, l, rs, fill=_fade(INK, fd))
        else:
            c.block(rx0, y0, rx1, y0 + rh, _fade(TINT, fd), radius=14)
            for p, l in enumerate(r[1]):
                c.text((rx0 + rx1) / 2, ym + (p - (len(r[1]) - 1) / 2) * rs * 1.35, l, rs, fill=_fade(INK, fd))
    return c.save(path)

def _steps_b(title, items, path, descs, highlight, icons):
    c = Canvas(); top = c.title(title) + 40
    n = len(items); gp = 44; bottom = H - 46
    cw = (W - 120 - gp * (n - 1)) / n
    hs = min(c.fit(x, cw - 44, 66) for x in items)
    ds = min((c.fit(l, cw - 44, 50, bold=False) for d in (descs or []) for l in d), default=50)
    nr = 46; isz = 104 if icons else 0
    nd = max((len(d) for d in descs), default=0) if descs else 0
    content = nr + 26 + (isz + 22 if icons else 0) + hs * 1.2 + (26 + 30 + nd * ds * 1.4 if descs else 0) + 26
    y_hi = top + nr + 6
    room = bottom - y_hi - content
    if room < 0:
        raise ZukaiError('手順の文言が多すぎて入りません。説明を短くするか、手順を減らしてください。')
    step = min(120, room / max(1, n - 1))
    for i, it in enumerate(items):
        x0 = 60 + i * (cw + gp); xc = x0 + cw / 2
        y0 = y_hi + (n - 1 - i) * step
        strong = (_hit(i, highlight))
        c.block(x0, y0, x0 + cw, bottom, ACCENT if strong else TINT, radius=12)
        c.d.ellipse([(xc - nr) * S, (y0 - nr) * S, (xc + nr) * S, (y0 + nr) * S], fill=WHITE if strong else INK)
        c.text(xc, y0, f'{i + 1:02d}', 44, fill=ACCENT if strong else WHITE)
        yy = y0 + nr + 26
        if icons:
            c.icon(icons[i], xc, yy + isz / 2, isz, WHITE if strong else ACCENT)
            yy += isz + 22
        hy = yy + hs * 0.6
        c.text(xc, hy, it, hs, fill=WHITE if strong else INK)
        if descs:
            yl = hy + hs * 0.6 + 26
            c.d.line([((xc - cw * 0.3) * S, yl * S), ((xc + cw * 0.3) * S, yl * S)], fill=WHITE if strong else ACCENT, width=4 * S)
            for q, l in enumerate(descs[i]):
                c.text(xc, yl + 30 + ds * 0.6 + q * ds * 1.4, l, ds, fill=WHITE if strong else INK, bold=False)
        if i < n - 1:
            ax = x0 + cw + gp / 2; ay = bottom - 70
            c.d.polygon([((ax - 12) * S, (ay - 22) * S), ((ax - 12) * S, (ay + 22) * S), ((ax + 14) * S, ay * S)], fill=ACCENT)
    return c.save(path)


# ---- 構図をそろえるための共通部品 ----
_LAYS = {'cycle': 'ABCD', 'table': 'ABC', 'branch': 'AB', 'steps': 'ABCDE', 'pyramid': 'ABC', 'funnel': 'ABC', 'matrix': 'ABC', 'venn': 'AB', 'rings': 'AB', 'radial': 'ABC', 'iceberg': 'AB', 'keylist': 'ABC', 'compare': 'ABC'}

def _lay(kind, given):
    """その図の構図を決める。layout=で指定があればそれ、なければzukai.layout()の値（その型にない構図ならA）。"""
    if given is not None:
        g = str(given).upper()
        if g not in _LAYS[kind]:
            raise ZukaiError(f'{kind}の構図「{given}」はありません。使える構図：' + '、'.join(_LAYS[kind]))
        return g
    return LAYOUT if LAYOUT in _LAYS[kind] else 'A'

def _fade(col, on):
    return _mix(col, BG, 0.62) if on else col

def _shade(t):
    return _mix(ACCENT, (255, 255, 255), t)

def _on(col):
    """面の色 col の上に置く文字の色（暗い面は白、明るい面は暗い文字。darkでも明るい面には暗い文字）。"""
    return WHITE if sum(col) / 3 < 175 else (_mix(ACCENT, (0, 0, 0), 0.8) if _ST['dark'] else INK)

_ALLOW_SPLIT = True  # False のときは、カタカナ語・英数字の途中と小さい字の前では折らない（先に同じ構図のまま文字を小さくして試すため。2026-11-07：「カレ／ンダー」と折れていた）

def _flg(c, texts, maxw, maxh, big, small=None, maxlines=3, lh=1.3):
    """複数の文言を同じ大きさで、幅maxw・高さmaxhに収める。言葉の切れ目で折れなければ幅で折る。"""
    small = small or MIN_TEXT
    def tryit(size, hard):
        n = max(1, min(maxlines, int((maxh + size * (lh - 1)) / (size * lh))))
        out = [_wrapn(c, s, maxw, size, n, hard) for s in texts]
        return out if all(o is not None for o in out) else None
    for hard in (0, 1, 2):
        # 入る中でいちばん大きい文字を、半分ずつ絞り込んで探す（大きいほど入りにくいので、上から1ずつ試すのと同じ答えになる）
        lo, hi, best = small, int(big), None
        if hi < lo:
            continue
        while lo <= hi:
            mid = (lo + hi) // 2
            out = tryit(mid, hard)
            if out is not None:
                best = (mid, out); lo = mid + 1
            else:
                hi = mid - 1
        if best:
            return best
    raise ZukaiError('文言が長すぎて入りません：' + '、'.join(str(t) for t in texts) + '\n→短くするか、図を2枚に分けてください。')

def _ml(c, x, y, ls, size, fill=None, bold=True, lh=1.3, anchor='mm'):
    for k, l in enumerate(ls):
        c.text(x, y + (k - (len(ls) - 1) / 2) * size * lh, l, size, fill, anchor, bold)

def _arrowhead(c, x, y, ang, size, col):
    ux, uy = math.cos(ang), math.sin(ang); px, py = -uy, ux
    pts = [(x + ux * size, y + uy * size), (x - ux * size * .6 + px * size * .7, y - uy * size * .6 + py * size * .7), (x - ux * size * .6 - px * size * .7, y - uy * size * .6 - py * size * .7)]
    c.d.polygon([(a * S, b * S) for a, b in pts], fill=col)

def _rows(c, x0, x1, y0, y1, labels, descs, icons=None, numbers=True, hl=None, boxed=False, dotted=True):
    """右側の説明の列：番号・見出し・説明を行ごとに並べる（同心円・ピラミッド・区切った輪などで使う）。"""
    n = len(labels); g = 18 if n > 4 else 26
    rh = (y1 - y0 - g * (n - 1)) / n
    nr = min(30, rh * 0.28) if numbers else 0
    isz = min(56, rh * 0.45) if icons else 0
    tx = x0 + (2 * nr + 24 if numbers else 0) + (isz + 20 if icons else 0)
    aw = x1 - tx - 10
    if descs:
        lab, ll = _flg(c, labels, aw, rh * 0.5, 56, maxlines=1)
        ds, dl = _flg(c, descs, aw, rh - lab * 1.25 - 8, 46, maxlines=2)
    else:
        lab, ll = _flg(c, labels, aw, rh - 10, 60, maxlines=2)
    for i in range(n):
        ry = y0 + i * (rh + g); ym = ry + rh / 2
        strong = _hit(i, hl)
        if boxed:
            c.block(x0 - 20, ry, x1 + 10, ry + rh, SOFT if not strong else TINT, radius=12)
        if numbers:
            c.d.ellipse([(x0 + 4) * S, (ym - nr) * S, (x0 + 4 + 2 * nr) * S, (ym + nr) * S], fill=ACCENT if strong else INK)
            _dtext(c.d, ((x0 + 4 + nr) * S, ym * S), f'{i + 1:02d}', _font(max(22, nr * 0.85), True), WHITE, 'mm')
        if icons:
            c.icon(icons[i], x0 + (2 * nr + 24 if numbers else 0) + isz / 2, ym, isz, ACCENT)
        if descs:
            hgt = len(ll[i]) * lab * 1.25 + len(dl[i]) * ds * 1.3
            yy = ym - hgt / 2
            _ml(c, tx, yy + lab * 0.6, ll[i], lab, fill=ACCENT if strong else INK, anchor='lm', lh=1.25)
            _ml(c, tx, yy + len(ll[i]) * lab * 1.25 + (len(dl[i]) * ds * 1.3) / 2, dl[i], ds, fill=SUB, anchor='lm', bold=False)
        else:
            _ml(c, tx, ym, ll[i], lab, fill=ACCENT if strong else INK, anchor='lm', lh=1.25)
        if dotted and not boxed and i < n - 1:
            yl = ry + rh + g / 2
            for xx in range(int(x0), int(x1), 26):
                c.d.line([(xx * S, yl * S), (min(xx + 12, x1) * S, yl * S)], fill=RING, width=3 * S)
    return [y0 + i * (rh + g) + rh / 2 for i in range(n)]

def _check_n(name, xs, lo, hi):
    if not lo <= len(xs) <= hi:
        raise ZukaiError(f'{name}は{lo}〜{hi}個にしてください。')

def _check_same(name, xs, ref):
    if xs is not None and len(xs) != len(ref):
        raise ZukaiError(f'{name}の数が項目の数と合っていません。')


# ---- 循環C：三角（3つが互いに影響する） ----
def _cycle_c(title, nodes, center, path, subs, icons):
    if len(nodes) != 3: raise ZukaiError('循環の構図Cは3項目だけです（三角形）。4項目以上は構図A・B・Dにしてください。')
    c = Canvas(); T = c.title(title) + 30; B = H - 40
    ic = 80 if icons else 0
    lab, ll = _flg(c, nodes, 520 - ic, 140, 60, maxlines=1)
    pw = max(460, min(600, max(c.tw(l, lab) for ls in ll for l in ls) + 110 + ic)); ph = len(max(ll, key=len)) * lab * 1.25 + 46
    ss, sl = (_flg(c, subs, pw + 60, 120, 46, maxlines=2) if subs else (0, [[] for _ in nodes]))
    subh = max((len(s) * ss * 1.3 for s in sl), default=0) + (18 if subs else 0)
    y1 = T + ph / 2; y2 = B - subh - ph / 2
    dx = (W - 120 - pw) / 2
    pos = [(W / 2, y1), (W / 2 - dx, y2), (W / 2 + dx, y2)]
    for i, (x, y) in enumerate(pos):
        c.block(x - pw / 2, y - ph / 2, x + pw / 2, y + ph / 2, ACCENT, radius=ph / 2)
        if icons:
            c.icon(icons[i], x - pw / 2 + 30 + min(54, ph * 0.5) / 2, y, min(54, ph * 0.5), WHITE)
        _ml(c, x + ic / 2, y, ll[i], lab, fill=WHITE, lh=1.25)
        if subs:
            _ml(c, x, y + ph / 2 + 12 + len(sl[i]) * ss * 1.3 / 2, sl[i], ss, fill=SUB, bold=False)
    segs = [((W / 2 - pw / 2 - 14, y1), (W / 2 - dx + 60, y2 - ph / 2 - 16)),
            ((W / 2 + pw / 2 + 14, y1), (W / 2 + dx - 60, y2 - ph / 2 - 16)),
            ((W / 2 - dx + pw / 2 + 16, y2), (W / 2 + dx - pw / 2 - 16, y2))]
    for (a, b) in segs:
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        a2 = (a[0] + math.cos(ang) * 30, a[1] + math.sin(ang) * 30); b2 = (b[0] - math.cos(ang) * 30, b[1] - math.sin(ang) * 30)
        c.d.line([(a2[0] * S, a2[1] * S), (b2[0] * S, b2[1] * S)], fill=RING, width=12 * S)
        _arrowhead(c, b[0] - math.cos(ang) * 14, b[1] - math.sin(ang) * 14, ang, 30, ACCENT)
        _arrowhead(c, a[0] + math.cos(ang) * 14, a[1] + math.sin(ang) * 14, ang + math.pi, 30, ACCENT)
        c.lines.append([a2, b2])
    # 中央の言葉：三角の内側に収める
    top_c = y1 + ph / 2 + (len(sl[0]) * ss * 1.3 + 30 if subs else 30); bot_c = y2 - ph / 2 - 40
    ymid = (top_c + bot_c) / 2
    t = (ymid - segs[0][0][1]) / (segs[0][1][1] - segs[0][0][1]); xl = segs[0][0][0] + (segs[0][1][0] - segs[0][0][0]) * t
    cs, cl = _flg(c, [''.join(center)] if len(center) == 1 else ['\n'.join(center)], (W / 2 - xl) * 2 - 120, bot_c - top_c, 80, maxlines=3)
    _ml(c, W / 2, ymid, cl[0], cs, fill=ACCENT, lh=1.3)
    return c.save(path)


# ---- 循環D：区切った輪（左に輪、右に説明） ----
def _cycle_d(title, nodes, center, path, subs, icons):
    c = Canvas(); T = c.title(title) + 30; B = H - 40
    n = len(nodes)
    R = (B - T) / 2; cx = 60 + R + 10; cy = (T + B) / 2; r0 = R * 0.46
    for i in range(n):
        a0 = -90 + 360 * i / n; a1 = -90 + 360 * (i + 1) / n
        c.d.pieslice([(cx - R) * S, (cy - R) * S, (cx + R) * S, (cy + R) * S], a0, a1, fill=_shade([0, .28, .5][i % 3] if not (n % 3 == 1 and i == n - 1) else .14))
    for i in range(n):
        a = math.radians(-90 + 360 * i / n)
        c.d.line([(cx * S, cy * S), ((cx + (R + 2) * math.cos(a)) * S, (cy + (R + 2) * math.sin(a)) * S)], fill=BG, width=10 * S)
    c.d.ellipse([(cx - r0) * S, (cy - r0) * S, (cx + r0) * S, (cy + r0) * S], fill=BG)
    c.d.ellipse([(cx - r0 + 14) * S, (cy - r0 + 14) * S, (cx + r0 - 14) * S, (cy + r0 - 14) * S], fill=INK)
    cs, cl = _flg(c, ['\n'.join(center)], (r0 - 14) * 1.5, (r0 - 14) * 1.4, 66, maxlines=3)
    _ml(c, cx, cy, cl[0], cs, fill=WHITE)
    for i in range(n):
        a = math.radians(-90 + 360 * (i + 0.5) / n); rm = (R + r0) / 2
        x, y = cx + rm * math.cos(a), cy + rm * math.sin(a)
        t = [0, .28, .5][i % 3] if not (n % 3 == 1 and i == n - 1) else .14
        c.text(x, y, f'{i + 1:02d}', 52, fill=WHITE if t < .3 else INK)
    _rows(c, cx + R + 90, W - 60, T + 10, B - 10, nodes, subs, icons=icons)
    return c.save(path)


# ---- 比較表C：列ごとのカード（料金表のような形） ----
def _table_c(title, cols, rows, cells, path, highlight):
    c = Canvas(); top = c.title(title) + 44
    k = len(cols); m = len(rows)
    left, right, bottom = 50, W - 50, H - 50
    rsz, rl = _flg(c, rows, 250, 200, 52, maxlines=2)
    rw = max(c.tw(l, rsz) for ls in rl for l in ls) + 40
    g = 30; cw = (right - left - rw - g * k) / k
    nl = any('\n' in s for s in cols)
    hh = 160 if nl else 110  # 改行入りの見出しは2行が余裕をもって入る高さの帯にする
    rh = (bottom - top - hh - 20) / m
    if m == 1:  # 1行だけのときは縦に間延びさせず、カードを詰めて上下の中央に置く
        rh0 = rh; rh = min(rh, 360); top += (rh0 - rh) / 2; bottom -= (rh0 - rh) / 2
    hs, hl = _flg(c, cols, cw - 40, hh - (50 if nl else 20), 60, maxlines=2, lh=1.15)
    cs, cl = _flg(c, [x for row in cells for x in row], cw - 44, rh - 14, 58, maxlines=2)
    for j, col in enumerate(cols):
        x0 = left + rw + g / 2 + j * (cw + g); strong = (_hit(j, highlight))
        ext = 16 if strong else 0
        c.block(x0, top - ext, x0 + cw, bottom + ext, SOFT if strong else WHITE, radius=18, outline=ACCENT if strong else TINT, width=6 if strong else 3)
        c.block(x0 + 12, top + 12 - ext, x0 + cw - 12, top + hh - ext, ACCENT if strong else INK, radius=12)
        _ml(c, x0 + cw / 2, top + hh / 2 + 6 - ext, hl[j], hs, fill=WHITE, lh=1.15)
        for i in range(m):
            ym = top + hh + 10 + rh * (i + .5)
            _ml(c, x0 + cw / 2, ym, cl[i * k + j], cs)
            if i < m - 1:
                yl = top + hh + 10 + rh * (i + 1)
                c.d.line([((x0 + 30) * S, yl * S), ((x0 + cw - 30) * S, yl * S)], fill=TINT, width=3 * S)
    for i in range(m):
        ym = top + hh + 10 + rh * (i + .5)
        _ml(c, left + 4, ym, rl[i], rsz, fill=ACCENT, anchor='lm', lh=1.2)
    return c.save(path)


# ---- 手順C：矢羽根の帯（上に矢羽根、下に説明） ----
def _steps_c(title, items, path, descs, highlight, icons):
    c = Canvas(); top = c.title(title) + 44; bottom = H - 46
    n = len(items); notch = 46; cw = (W - 120) / n; hh = 170
    hs, hl = _flg(c, items, cw - notch * 2 - 30, hh - 30, 60, maxlines=2, lh=1.2)
    isz = 100 if icons else 0; ns = 56
    y0 = top + hh + 26
    if descs:
        avail = bottom - y0 - 60 - ns * 1.4 - (isz + 24 if icons else 0)
        ds, dl = _flg(c, ['\n'.join(d) for d in descs], cw - 70, avail, 52, maxlines=4, lh=1.4)
    for i in range(n):
        x0 = 60 + i * cw; x1 = x0 + cw - 8; strong = (_hit(i, highlight)); xc = (x0 + x1) / 2
        col = ACCENT if strong else INK
        pts = [(x0, top), (x1 - notch, top), (x1, top + hh / 2), (x1 - notch, top + hh), (x0, top + hh)]
        if i > 0:
            pts.append((x0 + notch, top + hh / 2))
        c.d.polygon([(a * S, b * S) for a, b in pts], fill=col)
        c.rects.append((x0 + notch, top, x1 - notch, top + hh))
        _ml(c, xc + (notch / 2 if i > 0 else 0) - notch / 2, top + hh / 2, hl[i], hs, fill=WHITE, lh=1.2)
        c.block(x0 + 6, y0, x1 - 6, bottom, TINT if strong else SOFT, radius=14)
        hgt = ns * 1.4 + (isz + 24 if icons else 0) + (len(dl[i]) * ds * 1.4 if descs else 0)
        yy = y0 + max(30, (bottom - y0 - hgt) / 2)
        c.text(xc, yy + ns * 0.6, f'{i + 1:02d}', ns, fill=ACCENT)
        yy += ns * 1.4
        if icons:
            c.icon(icons[i], xc, yy + isz / 2, isz, ACCENT)
            yy += isz + 24
        if descs:
            _ml(c, xc, yy + len(dl[i]) * ds * 1.4 / 2, dl[i], ds, bold=False, lh=1.4)
    return c.save(path)


# ---- 手順D：タイムライン（線の上に見出し、下に説明） ----
def _steps_d(title, items, path, descs, highlight, icons):
    c = Canvas(); top = c.title(title) + 40; bottom = H - 40
    n = len(items); cw = (W - 120) / n
    ly = top + (bottom - top) * (0.5 if descs else 0.62)
    isz = 96 if icons else 0
    hs, hl = _flg(c, items, cw - 40, ly - top - 50 - 84 - (isz + 20 if icons else 0), 62, maxlines=2, lh=1.2)
    if descs:
        ds, dl = _flg(c, ['\n'.join(d) for d in descs], cw - 40, bottom - ly - 70, 50, maxlines=4, lh=1.4)
    c.d.line([(60 * S, ly * S), ((W - 60) * S, ly * S)], fill=RING, width=10 * S)
    _arrowhead(c, W - 50, ly, 0, 30, RING)
    for i in range(n):
        xc = 60 + cw * (i + .5); strong = (_hit(i, highlight))
        r = 30 if strong else 22
        if strong:
            c.d.ellipse([(xc - r - 12) * S, (ly - r - 12) * S, (xc + r + 12) * S, (ly + r + 12) * S], fill=TINT)
        c.d.ellipse([(xc - r) * S, (ly - r) * S, (xc + r) * S, (ly + r) * S], fill=ACCENT if strong else INK)
        c.text(xc, ly - 50 - len(hl[i]) * hs * 1.2 - 44, f'{i + 1:02d}', 48, fill=ACCENT)
        _ml(c, xc, ly - 50 - len(hl[i]) * hs * 1.2 / 2, hl[i], hs, fill=ACCENT if strong else INK, lh=1.2)
        if icons:
            c.icon(icons[i], xc, ly - 50 - len(hl[i]) * hs * 1.2 - 84 - isz / 2 - 10, isz, ACCENT)
        if descs:
            _ml(c, xc, ly + 50 + len(dl[i]) * ds * 1.4 / 2, dl[i], ds, bold=False, lh=1.4)
    return c.save(path)


# ---- 手順E：縦の番号リスト ----
def _steps_e(title, items, path, descs, highlight, icons):
    c = Canvas(); top = c.title(title) + 34; bottom = H - 40
    n = len(items); g = 22 if n > 3 else 30
    rh = (bottom - top - g * (n - 1)) / n
    d = min(rh * 0.72, 120)
    x0 = 60; tx = x0 + d + 50 + (rh * 0.5 + 30 if icons else 0)
    if descs:
        hs, hl = _flg(c, items, 700, rh - 20, 64, maxlines=1)
        hw = max(c.tw(l, hs) for ls in hl for l in ls)
        ds, dl = _flg(c, ['\n'.join(x) for x in descs], W - 80 - (tx + hw + 60), rh - 20, 50, maxlines=2)
    else:
        hs, hl = _flg(c, items, W - 80 - tx, rh - 20, 72, maxlines=2)
    for i in range(n):
        y0 = top + i * (rh + g); ym = y0 + rh / 2; strong = (_hit(i, highlight))
        c.block(x0, y0, W - 60, y0 + rh, TINT if strong else SOFT, radius=16)
        c.d.ellipse([(x0 + 24) * S, (ym - d / 2) * S, (x0 + 24 + d) * S, (ym + d / 2) * S], fill=ACCENT if strong else INK)
        c.text(x0 + 24 + d / 2, ym, f'{i + 1:02d}', max(MIN_TEXT, d * 0.42), fill=WHITE)
        if icons:
            c.icon(icons[i], x0 + d + 50 + rh * 0.25, ym, rh * 0.5, ACCENT)
        _ml(c, tx, ym, hl[i], hs, fill=ACCENT if strong else INK, anchor='lm', lh=1.2)
        if descs:
            dx = tx + hw + 60
            c.d.line([((dx - 30) * S, (y0 + 24) * S), ((dx - 30) * S, (y0 + rh - 24) * S)], fill=RING, width=4 * S)
            _ml(c, dx, ym, dl[i], ds, bold=False, anchor='lm')
    return c.save(path)


# ---- 新しい型 ----
def pyramid(title, levels, path, descs=None, highlight=None, layout=None):
    """ピラミッド：levels（上から3〜5段）。右に段ごとの見出しと説明（descs）を並べる。highlight＝目立たせる段（0から。複数なら [0, 2]）。"""
    _check_n('ピラミッドの段', levels, 3, 5); _check_same('descs', descs, levels); _nonempty(title, levels, descs or [])
    lay = _lay('pyramid', layout)
    if lay != 'A':
        return globals()['_pyramid_' + lay](title, levels, path, descs, highlight)
    c = Canvas(); T = c.title(title) + 34; B = H - 40
    n = len(levels); PW = 760; x0 = 70; g = 12
    sh = (B - T - g * (n - 1)) / n
    for i in range(n):
        ya = T + i * (sh + g); yb = ya + sh
        wa = PW * (ya - T) / (B - T); wb = PW * (yb - T) / (B - T)
        cx = x0 + PW / 2
        col = ACCENT if _hit(i, highlight) else _shade(0.1 + 0.55 * i / (n - 1)) if highlight is None else _shade(0.45 + 0.2 * i / (n - 1))
        c.d.polygon([((cx - wa / 2) * S, ya * S), ((cx + wa / 2) * S, ya * S), ((cx + wb / 2) * S, yb * S), ((cx - wb / 2) * S, yb * S)], fill=col)
        lum = sum(col) / 3
        c.text(cx, ya + sh * 0.62 if i == 0 else (ya + yb) / 2, f'{i + 1:02d}', 52 if i else 46, fill=_on(col))
    ys = _rows(c, x0 + PW + 110, W - 60, T, B, levels, descs, numbers=False, hl=highlight)
    for i, y in enumerate(ys):
        ya = T + i * (sh + g); yb = ya + sh; wm = PW * (((ya + yb) / 2) - T) / (B - T)
        xs = x0 + PW / 2 + wm / 2 + 16
        for xx in range(int(xs), int(x0 + PW + 90), 18):
            c.d.line([(xx * S, ((ya + yb) / 2) * S), ((xx + 8) * S, ((ya + yb) / 2) * S)], fill=SUB, width=3 * S)
        if abs((ya + yb) / 2 - y) > 2:
            c.d.line([((x0 + PW + 90) * S, ((ya + yb) / 2) * S), ((x0 + PW + 100) * S, y * S)], fill=SUB, width=3 * S)
    return c.save(path)

def funnel(title, stages, path, descs=None, highlight=None, layout=None):
    """ファネル（じょうご）：stages（上から3〜5段、上ほど広い）。右に説明（descs）。"""
    _check_n('ファネルの段', stages, 3, 5); _check_same('descs', descs, stages); _nonempty(title, stages, descs or [])
    lay = _lay('funnel', layout)
    if lay != 'A':
        return globals()['_funnel_' + lay](title, stages, path, descs, highlight)
    c = Canvas(); T = c.title(title) + 34; B = H - 40
    n = len(stages); FW = 860; x0 = 60; g = 14; bw = FW * 0.46
    sh = (B - T - g * (n - 1)) / n; cx = x0 + FW / 2
    wid = lambda y: FW - (FW - bw) * (y - T) / (B - T)
    ls_ = []
    for i in range(n):
        ya = T + i * (sh + g); yb = ya + sh
        ls_.append(wid(yb) - 70)
    fs = None
    for hard in (0, 1, 2):
        for size in range(60, MIN_TEXT - 1, -1):
            out = [_wrapn(c, s, ls_[i], size, 1 if sh < size * 2.7 else 2, hard) for i, s in enumerate(stages)]
            if all(o is not None for o in out) and all(len(o) * size * 1.2 < sh - 16 for o in out):
                fs, fl = size, out; break
        if fs is not None:
            break
    if fs is None:
        raise ZukaiError('ファネルの段の文言が長すぎて入りません（下の段ほど狭くなります）。短くしてください。')
    for i in range(n):
        ya = T + i * (sh + g); yb = ya + sh; strong = (_hit(i, highlight))
        col = ACCENT if strong else _shade(0.08 + 0.57 * i / (n - 1)) if highlight is None else _shade(0.5)  # 上（左）から下（右）へ濃→淡のグラデーション
        c.d.polygon([((cx - wid(ya) / 2) * S, ya * S), ((cx + wid(ya) / 2) * S, ya * S), ((cx + wid(yb) / 2) * S, yb * S), ((cx - wid(yb) / 2) * S, yb * S)], fill=col)
        _ml(c, cx, (ya + yb) / 2, fl[i], fs, fill=_on(col), lh=1.2)
    if descs:
        ys = _rows(c, x0 + FW + 80, W - 60, T, B, descs, None, numbers=False, hl=highlight)
    return c.save(path)

def matrix(title, x_axis, y_axis, quads, path, highlight=None, descs=None, layout=None):
    """マトリクス（2軸の4象限）：x_axis＝（左の端, 右の端）、y_axis＝（下の端, 上の端）。quads＝[左上, 右上, 左下, 右下]。highlight＝目立たせる象限（0〜3。複数なら [0, 3]）。"""
    if len(x_axis) != 2 or len(y_axis) != 2: raise ZukaiError('x_axisとy_axisは（端, 端）の2つにしてください。')
    if len(quads) != 4: raise ZukaiError('quadsは4つ（左上, 右上, 左下, 右下）にしてください。')
    _check_same('descs', descs, quads); _nonempty(title, x_axis, y_axis, quads, descs or [])
    lay = _lay('matrix', layout)
    if lay != 'A':
        return globals()['_matrix_' + lay](title, x_axis, y_axis, quads, path, highlight, descs)
    c = Canvas(); T = c.title(title) + 34; B = H - 40
    ys_, yl = _flg(c, list(y_axis), 250, 130, 48, maxlines=2)
    gx0 = 60 + max(c.tw(l, ys_) for ls in yl for l in ls) + 70; gx1 = W - 60
    gy0 = T + 10; gy1 = B - 80
    xs_, xl = _flg(c, list(x_axis), (gx1 - gx0) / 2 - 40, 70, 48, maxlines=1)
    g = 18; qw = (gx1 - gx0 - g) / 2; qh = (gy1 - gy0 - g) / 2
    if descs:
        qs, ql = _flg(c, quads, qw - 80, qh * 0.42, 66, maxlines=1)
        ds, dl = _flg(c, descs, qw - 80, qh * 0.42, 48, maxlines=2)
    else:
        qs, ql = _flg(c, quads, qw - 80, qh - 60, 70, maxlines=2)
    for k in range(4):
        x0 = gx0 + (k % 2) * (qw + g); y0 = gy0 + (k // 2) * (qh + g); strong = (_hit(k, highlight))
        c.block(x0, y0, x0 + qw, y0 + qh, ACCENT if strong else (SOFT if highlight is not None else TINT if k in (1, 2) else SOFT), radius=16)
        if descs:
            hgt = len(ql[k]) * qs * 1.2 + 20 + len(dl[k]) * ds * 1.3
            yy = y0 + qh / 2 - hgt / 2
            _ml(c, x0 + qw / 2, yy + qs * 0.6, ql[k], qs, fill=WHITE if strong else INK, lh=1.2)
            _ml(c, x0 + qw / 2, yy + len(ql[k]) * qs * 1.2 + 20 + len(dl[k]) * ds * 1.3 / 2, dl[k], ds, fill=WHITE if strong else SUB, bold=False)
        else:
            _ml(c, x0 + qw / 2, y0 + qh / 2, ql[k], qs, fill=WHITE if strong else INK, lh=1.2)
    ax = gx0 - 34
    c.d.line([(ax * S, (gy1 + 4) * S), (ax * S, (gy0 + 24) * S)], fill=INK, width=6 * S); _arrowhead(c, ax, gy0 + 10, -math.pi / 2, 24, INK)
    ay = gy1 + 34
    c.d.line([((gx0 - 4) * S, ay * S), ((gx1 - 24) * S, ay * S)], fill=INK, width=6 * S); _arrowhead(c, gx1 - 10, ay, 0, 24, INK)
    _ml(c, ax - 26, gy0 + 20 + len(yl[1]) * ys_ * 1.3 / 2, yl[1], ys_, fill=ACCENT, anchor='rm')
    _ml(c, ax - 26, gy1 - len(yl[0]) * ys_ * 1.3 / 2, yl[0], ys_, fill=ACCENT, anchor='rm')
    c.text(gx0 + 10, ay + 22 + xs_ * 0.5, xl[0][0], xs_, fill=ACCENT, anchor='lm')
    c.text(gx1 - 40, ay + 22 + xs_ * 0.5, xl[1][0], xs_, fill=ACCENT, anchor='rm')
    return c.save(path)

def venn(title, left, right, both, path, ldesc=None, rdesc=None, bdesc=None, layout=None):
    """ベン図（2つの円の重なり）：left・right＝それぞれの円の名前、both＝重なりの名前。ldesc・rdesc・bdesc＝それぞれの短い説明（なくてもよい）。"""
    _nonempty(title, left, right, both, ldesc, rdesc, bdesc)  # 説明は省略（None）してよい
    for v in (ldesc, rdesc, bdesc):
        if v is not None and not str(v).strip(): raise ZukaiError('空の説明があります。')
    lay = _lay('venn', layout)
    if lay != 'A':
        return globals()['_venn_' + lay](title, left, right, both, path, ldesc, rdesc, bdesc)
    c = Canvas(); T = c.title(title) + 26; B = H - 30
    R = (B - T) / 2; cy = (T + B) / 2; d = R * 0.6
    cl_, cr_ = W / 2 - d, W / 2 + d
    big = Image.new('L', c.im.size, 0); dl_ = ImageDraw.Draw(big)
    m1 = Image.new('L', c.im.size, 0); ImageDraw.Draw(m1).ellipse([(cl_ - R) * S, (cy - R) * S, (cl_ + R) * S, (cy + R) * S], fill=255)
    m2 = Image.new('L', c.im.size, 0); ImageDraw.Draw(m2).ellipse([(cr_ - R) * S, (cy - R) * S, (cr_ + R) * S, (cy + R) * S], fill=255)
    from PIL import ImageChops
    both_m = ImageChops.multiply(m1, m2)
    c.im.paste(_shade(0.72), mask=m1); c.im.paste(_shade(0.5), mask=m2); c.im.paste(ACCENT, mask=both_m)
    c.d = ImageDraw.Draw(c.im)
    sw = 2 * d - 90; ow = 2 * (R - d) - 50
    lab = lambda s, w, big_: _flg(c, [s], w, 150, big_, maxlines=2, lh=1.2)
    def side(x, name, desc, w, col, sub):
        ns, nl = lab(name, w, 64)
        if desc:
            dsz, dlines = _flg(c, [desc], w, 200, 48, maxlines=3)
            hgt = len(nl[0]) * ns * 1.2 + 24 + len(dlines[0]) * dsz * 1.3
            yy = cy - hgt / 2
            _ml(c, x, yy + len(nl[0]) * ns * 1.2 / 2, nl[0], ns, fill=col, lh=1.2)
            _ml(c, x, yy + len(nl[0]) * ns * 1.2 + 24 + len(dlines[0]) * dsz * 1.3 / 2, dlines[0], dsz, fill=sub, bold=False)
        else:
            _ml(c, x, cy, nl[0], ns, fill=col, lh=1.2)
    side(cl_ - R + d, left, ldesc, sw, _on(_shade(0.72)), _on(_shade(0.72)))
    side(cr_ + R - d, right, rdesc, sw, _on(_shade(0.5)), _on(_shade(0.5)))
    k0 = len(c.boxes)
    side(W / 2, both, bdesc, ow, WHITE, WHITE)
    for (x0, y0, x1, y1, s) in c.boxes[k0:]:  # 重なりの文字が、重なりの面からはみ出していないか
        for px, py in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
            if both_m.getpixel((int(min(max(px, 0), W - 1) * S), int(min(max(py, 0), H - 1) * S))) == 0:
                raise ZukaiError(f'ベン図の重なりの文言が長すぎて入りません：{s}\n→短くしてください。')
    return c.save(path)

def rings(title, rings_, path, descs=None, highlight=None, layout=None):
    """同心円：rings_（内側から外側へ2〜4個）。右に、内側から順に見出しと説明を並べる。"""
    _check_n('同心円の輪', rings_, 2, 4); _check_same('descs', descs, rings_); _nonempty(title, rings_, descs or [])
    lay = _lay('rings', layout)
    if lay != 'A':
        return globals()['_rings_' + lay](title, rings_, path, descs, highlight)
    c = Canvas(); T = c.title(title) + 26; B = H - 30
    n = len(rings_); R = (B - T) / 2; cx = 60 + R + 20; cy = (T + B) / 2
    radii = [R * (k + 1) / n for k in range(n)]
    for k in range(n - 1, -1, -1):
        col = ACCENT if _hit(k, highlight) else _shade(0.12 + 0.6 * k / (n - 1)) if highlight is None else _shade(0.55 + 0.12 * k / (n - 1))
        c.d.ellipse([(cx - radii[k]) * S, (cy - radii[k]) * S, (cx + radii[k]) * S, (cy + radii[k]) * S], fill=col, outline=BG, width=8 * S)
    for k in range(n):
        rm = radii[0] * 0 if k == 0 else (radii[k] + radii[k - 1]) / 2
        y = cy - rm
        col = ACCENT if _hit(k, highlight) else _shade(0.12 + 0.6 * k / (n - 1)) if highlight is None else _shade(0.55 + 0.12 * k / (n - 1))
        c.text(cx, y, f'{k + 1:02d}', 48, fill=_on(col))
    ys = _rows(c, cx + R + 100, W - 60, T + 10, B - 10, rings_, descs, hl=highlight)
    for k, y in enumerate(ys):
        rm = 0 if k == 0 else (radii[k] + radii[k - 1]) / 2
        ang = math.asin(max(-0.95, min(0.95, (y - cy) / max(rm, 1)))) if rm else 0
        px = cx + (rm * math.cos(ang) if rm else 0) + (radii[0] * 0.55 if k == 0 else 0); py = cy + (rm * math.sin(ang) if rm else 0)
        c.d.ellipse([(px - 9) * S, (py - 9) * S, (px + 9) * S, (py + 9) * S], fill=INK)
        c.d.line([(px * S, py * S), ((cx + R + 30) * S, y * S), ((cx + R + 80) * S, y * S)], fill=INK, width=3 * S)
    return c.save(path)

def radial(title, center, items, path, highlight=None, layout=None):
    """中心と周り：center（中心の言葉、1〜3行）の周りにitems（3〜8個）を置き、中心と線でつなぐ。"""
    if isinstance(center, str): center = [center]
    _check_n('周りの項目', items, 3, 8); _nonempty(title, center, items)
    lay = _lay('radial', layout)
    if lay != 'A':
        return globals()['_radial_' + lay](title, center, items, path, highlight)
    c = Canvas(); T = c.title(title) + 30; B = H - 30
    n = len(items); cx, cy = W / 2, (T + B) / 2
    lab, ll = _flg(c, items, 400 if n > 6 else 460, 120, 56, maxlines=2, lh=1.2)
    pw = max(c.tw(l, lab) for ls in ll for l in ls) + 70; ph = max(len(x) for x in ll) * lab * 1.2 + 40
    ry = (B - T - ph) / 2; rx = (W - 80 - pw) / 2
    cs, cl = _flg(c, ['\n'.join(center)], 360, 300, 70, maxlines=3)
    cr = max(max(c.tw(l, cs) for l in cl[0]) / 2 + 50, len(cl[0]) * cs * 1.3 / 2 + 46, 130)
    pos = []
    for i in range(n):
        a = math.radians(-90 + 360 * i / n)
        pos.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    for (x, y) in pos:
        c.d.line([(cx * S, cy * S), (x * S, y * S)], fill=RING, width=8 * S)
        ang = math.atan2(y - cy, x - cx)
        c.d.ellipse([(cx + (cr + 20) * math.cos(ang) - 10) * S, (cy + (cr + 20) * math.sin(ang) - 10) * S, (cx + (cr + 20) * math.cos(ang) + 10) * S, (cy + (cr + 20) * math.sin(ang) + 10) * S], fill=ACCENT)
    c.d.ellipse([(cx - cr) * S, (cy - cr) * S, (cx + cr) * S, (cy + cr) * S], fill=INK)
    c.rects.append((cx - cr * .7, cy - cr * .7, cx + cr * .7, cy + cr * .7))
    _ml(c, cx, cy, cl[0], cs, fill=WHITE)
    for i, (x, y) in enumerate(pos):
        strong = (_hit(i, highlight))
        c.block(x - pw / 2, y - ph / 2, x + pw / 2, y + ph / 2, ACCENT if strong else TINT, radius=ph / 2)
        _ml(c, x, y, ll[i], lab, fill=WHITE if strong else INK, lh=1.2)
    return c.save(path)

def iceberg(title, above, below, path, labels=None, layout=None):
    """氷山：above（水面の上＝見えているもの、1〜3個）とbelow（水面の下＝隠れているもの、2〜6個）。labels＝（上の名前, 下の名前）を左に添える（なくてもよい）。"""
    _check_n('水面の上の項目', above, 1, 3); _check_n('水面の下の項目', below, 2, 6); _nonempty(title, above, below, labels or [])
    if labels is not None and len(labels) != 2: raise ZukaiError('labelsは（上の名前, 下の名前）の2つにしてください。')
    lay = _lay('iceberg', layout)
    if lay != 'A':
        return globals()['_iceberg_' + lay](title, above, below, path, labels)
    c = Canvas(); T = c.title(title) + 20; B = H - 26
    cx = W / 2 + (90 if labels else 0); wy = T + (B - T) * 0.36
    c.d.rectangle([0, wy * S, W * S, H * S], fill=SOFT)
    c.d.line([(0, wy * S), (W * S, wy * S)], fill=RING, width=6 * S)
    tip = [(cx - 330, wy), (cx - 120, T + 16), (cx + 60, T + 60), (cx + 140, T + 30), (cx + 330, wy)]
    c.d.polygon([(a * S, b * S) for a, b in tip], fill=WHITE, outline=INK, width=5 * S)
    body = [(cx - 330, wy), (cx + 330, wy), (cx + 640, wy + (B - wy) * 0.5), (cx + 420, B), (cx - 450, B), (cx - 660, wy + (B - wy) * 0.45)]
    c.d.polygon([(a * S, b * S) for a, b in body], fill=ACCENT)
    asz, al = _flg(c, above, 420, (wy - T - 120) / len(above), 58, maxlines=1)
    for k, ls in enumerate(al):
        _ml(c, cx, wy - 40 - (len(al) - 1 - k) * asz * 1.35 - asz * 0.3, ls, asz)
    nb = len(below); per = 2 if nb <= 4 else 3; rows_ = (nb + per - 1) // per
    gx0, gx1 = cx - 420, cx + 420; gy0, gy1 = wy + 50, B - 50
    cw = (gx1 - gx0 - 20 * (per - 1)) / per; ch = (gy1 - gy0 - 20 * (rows_ - 1)) / rows_
    bsz, bl = _flg(c, below, cw - 40, ch - 24, 54, maxlines=2, lh=1.2)
    for k in range(nb):
        r_, q = divmod(k, per)
        cnt = per if r_ < rows_ - 1 else nb - per * (rows_ - 1)
        off = (per - cnt) * (cw + 20) / 2
        x0 = gx0 + off + q * (cw + 20); y0 = gy0 + r_ * (ch + 20)
        c.block(x0, y0, x0 + cw, y0 + ch, WHITE, radius=14)
        _ml(c, x0 + cw / 2, y0 + ch / 2, bl[k], bsz, lh=1.2)
    if labels:
        lsz, ll = _flg(c, list(labels), 250, 140, 50, maxlines=2, lh=1.2)
        _ml(c, 70, (T + wy) / 2, ll[0], lsz, fill=ACCENT, anchor='lm', lh=1.2)
        _ml(c, 70, (wy + B) / 2, ll[1], lsz, fill=ACCENT, anchor='lm', lh=1.2)
    return c.save(path)

def keylist(title, items, path, highlight=None, layout=None):
    """要点の一覧：items＝[('頭の言葉', '中身'), ...]（2〜6行）。左に大きな色の頭の言葉（頭文字や短い語）、右に中身。"""
    _check_n('一覧の行', items, 2, 8)
    if any(not isinstance(x, (list, tuple)) or len(x) != 2 for x in items): raise ZukaiError('itemsは（頭の言葉, 中身）の組にしてください。')
    _nonempty(title, [x[0] for x in items], [x[1] for x in items])
    lay = _lay('keylist', layout)
    if lay != 'A':
        return globals()['_keylist_' + lay](title, items, path, highlight)
    c = Canvas(); T = c.title(title) + 24; B = H - 30
    n = len(items); rh = (B - T) / n
    hs, hl = _flg(c, [x[0] for x in items], 420, rh - 16, 96, maxlines=1)
    hw = max(c.tw(l, hs) for ls in hl for l in ls)
    bs, bl = _flg(c, [x[1] for x in items], W - 60 - (80 + hw + 70), rh - 16, 58, maxlines=2)
    for i in range(n):
        y0 = T + i * rh; ym = y0 + rh / 2; strong = (_hit(i, highlight))
        if strong:
            c.block(50, y0 + 6, W - 50, y0 + rh - 6, TINT, radius=12)
        c.text(80, ym, hl[i][0], hs, fill=ACCENT, anchor='lm')
        _ml(c, 80 + hw + 70, ym, bl[i], bs, anchor='lm')
        if i < n - 1:
            yl = y0 + rh
            for xx in range(60, W - 60, 24):
                c.d.line([(xx * S, yl * S), ((xx + 11) * S, yl * S)], fill=SUB, width=3 * S)
    return c.save(path)

def compare(title, left_label, left_items, right_label, right_items, path, layout=None):
    """前後・二つの比較：左（before・今まで）と右（after・これから）を同じ大きさの面に置き、間を太い矢印でつなぐ。各1〜4行。右を目立たせる。"""
    _check_n('左の項目', left_items, 1, 4); _check_n('右の項目', right_items, 1, 4)
    _nonempty(title, left_label, right_label, left_items, right_items)
    lay = _lay('compare', layout)
    if lay != 'A':
        return globals()['_compare_' + lay](title, left_label, left_items, right_label, right_items, path)
    c = Canvas(); T = c.title(title) + 34; B = H - 40
    ag = 150; pw = (W - 120 - ag) / 2
    hh = 110
    ls, lls = _flg(c, [left_label, right_label], pw - 60, hh - 20, 64, maxlines=1)
    isz, il = _flg(c, list(left_items) + list(right_items), pw - 120, (B - T - hh - 60) / max(len(left_items), len(right_items)) - 10, 58, maxlines=2, lh=1.25)
    for side, (lab, items) in enumerate([(lls[0], left_items), (lls[1], right_items)]):
        x0 = 60 + side * (pw + ag); strong = side == 1
        c.block(x0, T, x0 + pw, B, SOFT if not strong else WHITE, radius=18, outline=ACCENT if strong else TINT, width=6 if strong else 3)
        c.block(x0 + 14, T + 14, x0 + pw - 14, T + hh, ACCENT if strong else SUB, radius=12)
        c.text(x0 + pw / 2, T + 14 + (hh - 14) / 2, lab[0], ls, fill=WHITE)
        lines = il[:len(left_items)] if side == 0 else il[len(left_items):]
        avail = B - (T + hh) - 40; each = avail / len(items)
        for k, l in enumerate(lines):
            ym = T + hh + 20 + each * (k + .5)
            c.d.ellipse([(x0 + 50) * S, (ym - 10) * S, (x0 + 70) * S, (ym + 10) * S], fill=ACCENT if strong else SUB)
            _ml(c, x0 + 94, ym, l, isz, fill=INK, anchor='lm', lh=1.25)
    c.fat_arrow(60 + pw + 22, (T + B) / 2, 60 + pw + ag - 22, (T + B) / 2, shaft=40, head=92, hl=56)
    return c.save(path)


# ---- 構図B・C（型ごとに構図が1つだと見た目が毎回同じになるため。引数は構図Aと同じ） ----
def _pyramid_B(title, levels, path, descs, highlight):
    """ピラミッドB：中央に大きなピラミッド。段の中に見出し（と説明）を書く。"""
    c = Canvas(); T = c.title(title) + 30; B = H - 36
    n = len(levels); PW = 1500; cx = W / 2 - (160 if descs else 0); g = 10  # 説明があるときは右に引き出す場所を空ける
    sh = (B - T - g * (n - 1)) / n
    for i in range(n):
        ya = T + i * (sh + g); yb = ya + sh
        wa = PW * max(0.12, (ya - T) / (B - T)); wb = PW * (yb - T) / (B - T)
        col = ACCENT if _hit(i, highlight) else _shade(0.1 + 0.55 * i / (n - 1)) if highlight is None else _shade(0.45 + 0.2 * i / (n - 1))
        c.d.polygon([((cx - wa / 2) * S, ya * S), ((cx + wa / 2) * S, ya * S), ((cx + wb / 2) * S, yb * S), ((cx - wb / 2) * S, yb * S)], fill=col)
        fill = _on(col)
        inner = wa + (wb - wa) * 0.3 - 70
        ym = (ya + yb) / 2
        try:   # 段の中に名前（と説明）を入れる。上の細い段で入らなければ、入らない分を段の右に引き出す
            ls, ll = _flg(c, [levels[i]], inner, sh * (0.45 if descs else 0.8), 60, maxlines=2, lh=1.15)
            name_in = True
        except ZukaiError:
            name_in = False
        desc_in = False
        if name_in and descs:
            try:
                ds, dl = _flg(c, [descs[i]], inner, sh * 0.4, 44, maxlines=3); desc_in = True
            except ZukaiError:
                ls, ll = _flg(c, [levels[i]], inner, sh * 0.8, 60, maxlines=2, lh=1.15)
        wat = lambda y: wa + (wb - wa) * max(0, y - ya) / sh   # 高さyでの段の幅
        fits = lambda lines, size, y_top: max(c.tw(l, size) for l in lines) <= wat(y_top) - 50
        if name_in and desc_in:
            lh_ = len(ll[0]) * ls * 1.15; hgt = lh_ + 10 + len(dl[0]) * ds * 1.3; yy = ym - hgt / 2
            if not (fits(ll[0], ls, yy) and fits(dl[0], ds, yy + lh_ + 10)):
                desc_in = False
                ls, ll = _flg(c, [levels[i]], inner, sh * 0.8, 60, maxlines=2, lh=1.15)
        if name_in and not fits(ll[0], ls, ym - len(ll[0]) * ls * 1.15 / 2):
            name_in = False
        if name_in and desc_in:
            _ml(c, cx, yy + lh_ / 2, ll[0], ls, fill=fill, lh=1.15)
            _ml(c, cx, yy + lh_ + 10 + len(dl[0]) * ds * 1.3 / 2, dl[0], ds, fill=fill, bold=False)
            continue
        if name_in:
            _ml(c, cx, ym, ll[0], ls, fill=fill, lh=1.15)
        if not name_in or descs:
            xs = cx + (wa + wb) / 4 + 20; xd = (xs + 40) if not name_in else max(xs + 60, cx + PW / 2 * 0.62); ow = W - 60 - (xd + 20)
            c.d.line([(xs * S, ym * S), (xd * S, ym * S)], fill=RING, width=4 * S)
            if not name_in:
                ls, ll = _flg(c, [levels[i]], ow, sh * (0.35 if descs else 0.8), 52, maxlines=1 if descs else 2, lh=1.15)
            hn = 0 if name_in else len(ll[0]) * ls * 1.15
            ds, dl = (_flg(c, [descs[i]], ow, sh - 10 - hn - (8 if hn else 0), 44, maxlines=3) if descs else (0, [[]]))
            hd = len(dl[0]) * ds * 1.3 if descs else 0
            yy = ym - (hn + (8 if hn and hd else 0) + hd) / 2
            if not name_in:
                _ml(c, xd + 20, yy + hn / 2, ll[0], ls, fill=INK, anchor='lm', lh=1.15)
            if descs:
                _ml(c, xd + 20, yy + hn + (8 if hn else 0) + hd / 2, dl[0], ds, fill=SUB, anchor='lm', bold=False)
    return c.save(path)

def _pyramid_C(title, levels, path, descs, highlight):
    """ピラミッドC：横棒の階段。上ほど短い棒に見出し、棒の右に説明。"""
    c = Canvas(); T = c.title(title) + 30; B = H - 36
    n = len(levels); rh = (B - T) / n; x0 = 70
    for i in range(n):
        y0 = T + i * rh; bw = (W - 140) * (0.42 + 0.58 * i / (n - 1))
        below = descs and W - 70 - (x0 + bw + 40) < 420   # 説明を棒の下に置く行
        bh = rh * (0.48 if below else 0.7); ya = y0 + ((rh - bh) * 0.3 if below else (rh - bh) / 2)
        col = ACCENT if _hit(i, highlight) else _shade(0.1 + 0.55 * i / (n - 1)) if highlight is None else _shade(0.45 + 0.2 * i / (n - 1))
        c.block(x0, ya, x0 + bw, ya + bh, col, radius=14)
        fill = _on(col)
        c.text(x0 + 34, ya + bh / 2, f'{i + 1:02d}', max(MIN_TEXT, min(44, bh * 0.4)), fill=fill, anchor='lm')
        lw = bw - 130 - (0 if not descs else 0)
        ls, ll = _flg(c, [levels[i]], lw, bh - 14, 58, maxlines=2, lh=1.15)
        _ml(c, x0 + 110, ya + bh / 2, ll[0], ls, fill=fill, anchor='lm', lh=1.15)
        if descs and W - 70 - (x0 + bw + 40) >= 420:
            ds, dl = _flg(c, [descs[i]], W - 70 - (x0 + bw + 40), bh, 44, maxlines=2)
            _ml(c, x0 + bw + 40, ya + bh / 2, dl[0], ds, fill=SUB, anchor='lm', bold=False)
        elif descs:
            gap = y0 + rh - (ya + bh) - 6   # 棒の下から行の終わりまで
            ds, dl = _flg(c, [descs[i]], bw - 130, gap, 44, maxlines=2, lh=1.1)
            _ml(c, x0 + 110, ya + bh + 4 + gap / 2, dl[0], ds, fill=SUB, anchor='lm', bold=False, lh=1.1)
    return c.save(path)

def _funnel_B(title, stages, path, descs, highlight):
    """ファネルB：横向き（左が広く右が狭い）。段の中に見出し、下に説明。"""
    c = Canvas(); T = c.title(title) + 30; B = H - 36
    n = len(stages); x0, x1 = 70, W - 70; fh = (B - T) * (0.56 if descs else 0.9); cy = T + fh / 2; g = 12
    sw = (x1 - x0 - g * (n - 1)) / n
    hgt = lambda x: fh - fh * 0.5 * (x - x0) / (x1 - x0)
    for i in range(n):
        xa = x0 + i * (sw + g); xb = xa + sw; strong = (_hit(i, highlight))
        col = ACCENT if strong else _shade(0.08 + 0.57 * i / (n - 1)) if highlight is None else _shade(0.5)  # 上（左）から下（右）へ濃→淡のグラデーション
        c.d.polygon([(xa * S, (cy - hgt(xa) / 2) * S), (xb * S, (cy - hgt(xb) / 2) * S), (xb * S, (cy + hgt(xb) / 2) * S), (xa * S, (cy + hgt(xa) / 2) * S)], fill=col)
        ls, ll = _flg(c, [stages[i]], sw - 50, hgt(xb) - 30, 58, maxlines=2, lh=1.2)
        _ml(c, (xa + xb) / 2, cy, ll[0], ls, fill=_on(col), lh=1.2)
        if descs:
            ds, dl = _flg(c, [descs[i]], sw - 30, B - (T + fh) - 40, 46, maxlines=3)
            _ml(c, (xa + xb) / 2, T + fh + 30 + len(dl[0]) * ds * 1.3 / 2, dl[0], ds, fill=SUB, bold=False)
    return c.save(path)

def _funnel_C(title, stages, path, descs, highlight):
    """ファネルC：中央に幅がせばまる段のカード。カードの中に見出しと説明。"""
    c = Canvas(); T = c.title(title) + 30; B = H - 36
    n = len(stages); g = 14; sh = (B - T - g * (n - 1)) / n; cx = W / 2
    for i in range(n):
        ya = T + i * (sh + g); wd = (W - 140) * (1 - 0.5 * i / max(1, n - 1)); strong = (_hit(i, highlight))
        col = ACCENT if strong else _shade(0.1 + 0.55 * i / max(1, n - 1)) if highlight is None else SOFT  # 上から下へ濃→淡
        c.block(cx - wd / 2, ya, cx + wd / 2, ya + sh, col, radius=16, outline=ACCENT if strong else RING, width=4)
        fill = WHITE if strong else _on(col)
        c.text(cx - wd / 2 + 30, ya + sh / 2, f'{i + 1:02d}', min(46, sh * 0.35), fill=fill, anchor='lm')
        inner = wd - 140
        if descs:
            ls, ll = _flg(c, [stages[i]], inner, sh * 0.45, 58, maxlines=1); ds, dl = _flg(c, [descs[i]], inner, sh * 0.45, 44, maxlines=3)
            h2 = ls * 1.2 + 8 + len(dl[0]) * ds * 1.3; yy = ya + sh / 2 - h2 / 2
            _ml(c, cx + 40, yy + ls * 0.6, ll[0], ls, fill=fill); _ml(c, cx + 40, yy + ls * 1.2 + 8 + len(dl[0]) * ds * 1.3 / 2, dl[0], ds, fill=fill, bold=False)
        else:
            ls, ll = _flg(c, [stages[i]], inner, sh - 20, 60, maxlines=2, lh=1.2); _ml(c, cx + 40, ya + sh / 2, ll[0], ls, fill=fill, lh=1.2)
    return c.save(path)

def _matrix_B(title, x_axis, y_axis, quads, path, highlight, descs):
    """マトリクスB：矢印の代わりに、上と左の帯に軸の言葉を置く表の形。"""
    c = Canvas(); T = c.title(title) + 30; B = H - 36
    lw, th = 230, 90; gx0, gy0 = 60 + lw + 16, T + th + 16; gx1, gy1 = W - 60, B; g = 16
    qw = (gx1 - gx0 - g) / 2; qh = (gy1 - gy0 - g) / 2
    xs_, xl = _flg(c, list(x_axis), qw - 40, th - 20, 52, maxlines=1)
    ys_, yl = _flg(c, list(y_axis), lw - 30, qh - 30, 48, maxlines=3, lh=1.2)
    for k in range(2):
        c.block(gx0 + k * (qw + g), T, gx0 + k * (qw + g) + qw, T + th, INK, radius=10); c.text(gx0 + k * (qw + g) + qw / 2, T + th / 2, xl[k][0], xs_, fill=WHITE)
        c.block(60, gy0 + k * (qh + g), 60 + lw, gy0 + k * (qh + g) + qh, INK, radius=10); _ml(c, 60 + lw / 2, gy0 + k * (qh + g) + qh / 2, yl[1 - k][0:], ys_, fill=WHITE, lh=1.2)
    if descs:
        qs, ql = _flg(c, quads, qw - 80, qh * 0.42, 66, maxlines=1); ds, dl = _flg(c, descs, qw - 80, qh * 0.42, 48, maxlines=2)
    else:
        qs, ql = _flg(c, quads, qw - 80, qh - 60, 70, maxlines=2)
    for k in range(4):
        x0 = gx0 + (k % 2) * (qw + g); y0 = gy0 + (k // 2) * (qh + g); strong = (_hit(k, highlight))
        c.block(x0, y0, x0 + qw, y0 + qh, ACCENT if strong else WHITE, radius=12, outline=None if strong else RING, width=3)
        if descs:
            h2 = len(ql[k]) * qs * 1.2 + 20 + len(dl[k]) * ds * 1.3; yy = y0 + qh / 2 - h2 / 2
            _ml(c, x0 + qw / 2, yy + qs * 0.6, ql[k], qs, fill=WHITE if strong else INK, lh=1.2)
            _ml(c, x0 + qw / 2, yy + len(ql[k]) * qs * 1.2 + 20 + len(dl[k]) * ds * 1.3 / 2, dl[k], ds, fill=WHITE if strong else SUB, bold=False)
        else:
            _ml(c, x0 + qw / 2, y0 + qh / 2, ql[k], qs, fill=WHITE if strong else INK, lh=1.2)
    return c.save(path)

def _matrix_C(title, x_axis, y_axis, quads, path, highlight, descs):
    """マトリクスC：十字の軸だけを引き、4つの角に言葉を置く（面を描かない）。"""
    c = Canvas(); T = c.title(title) + 30; B = H - 36
    cx, cy = W / 2, (T + B) / 2 + 10; L, R, U, D = 256, W - 256, T + 40, B - 40  # 横軸の端の言葉が矢印の先に重ならないよう、軸を内側に寄せる（2026-11-07）
    c.d.line([(L * S, cy * S), (R * S, cy * S)], fill=INK, width=6 * S); _arrowhead(c, R, cy, 0, 26, INK); _arrowhead(c, L, cy, math.pi, 26, INK)
    c.d.line([(cx * S, D * S), (cx * S, U * S)], fill=INK, width=6 * S); _arrowhead(c, cx, U, -math.pi / 2, 26, INK); _arrowhead(c, cx, D, math.pi / 2, 26, INK)
    xs_, xl = _flg(c, list(x_axis), L - 40 - 30, 160, 44, maxlines=3, lh=1.15); ys_, yl = _flg(c, list(y_axis), 300, 60, 44, maxlines=1)  # 横軸の端は、矢印の先（26）の外から左右の余白に収まる幅で測る
    _ml(c, L - 40, cy, xl[0], xs_, fill=ACCENT, anchor='rm', lh=1.15); _ml(c, R + 40, cy, xl[1], xs_, fill=ACCENT, anchor='lm', lh=1.15)
    c.text(cx + 20, U - 6, yl[1][0], ys_, fill=ACCENT, anchor='lm'); c.text(cx + 20, D + 6, yl[0][0], ys_, fill=ACCENT, anchor='lm')
    qw, qh = (R - L) / 2 - 120, (D - U) / 2 - 90
    if descs:
        qs, ql = _flg(c, quads, qw, qh * 0.42, 66, maxlines=1); ds, dl = _flg(c, descs, qw, qh * 0.4, 46, maxlines=2)
    else:
        qs, ql = _flg(c, quads, qw, qh - 20, 72, maxlines=2)
    for k in range(4):
        px = cx - (R - L) / 4 if k % 2 == 0 else cx + (R - L) / 4; py = cy - (D - U) / 4 - 10 if k < 2 else cy + (D - U) / 4 + 10; strong = (_hit(k, highlight))
        if strong:
            c.block(px - qw / 2 - 30, py - qh / 2 - 10, px + qw / 2 + 30, py + qh / 2 + 10, TINT, radius=18)
        if descs:
            h2 = len(ql[k]) * qs * 1.2 + 14 + len(dl[k]) * ds * 1.3; yy = py - h2 / 2
            _ml(c, px, yy + qs * 0.6, ql[k], qs, fill=ACCENT if strong else INK, lh=1.2); _ml(c, px, yy + len(ql[k]) * qs * 1.2 + 14 + len(dl[k]) * ds * 1.3 / 2, dl[k], ds, fill=SUB, bold=False)
        else:
            _ml(c, px, py, ql[k], qs, fill=ACCENT if strong else INK, lh=1.2)
    return c.save(path)

def _venn_B(title, left, right, both, path, ldesc, rdesc, bdesc):
    """ベン図B：左右の面が中央で重なる帯の形（丸でなく四角）。"""
    c = Canvas(); T = c.title(title) + 30; B = H - 36
    ov = 420; pw = (W - 120 + ov) / 2; x0 = 60; xr = W - 60 - pw
    c.d.rounded_rectangle([x0 * S, T * S, (x0 + pw) * S, B * S], radius=24 * S, fill=_shade(0.72))
    c.d.rounded_rectangle([xr * S, T * S, (W - 60) * S, B * S], radius=24 * S, fill=_shade(0.5))
    c.d.rounded_rectangle([xr * S, T * S, (x0 + pw) * S, B * S], radius=24 * S, fill=ACCENT)
    def side(x, name, desc, w, col, sub):
        ns, nl = _flg(c, [name], w, 150, 64, maxlines=2, lh=1.2)
        if desc:
            dsz, dlines = _flg(c, [desc], w, 220, 48, maxlines=3)
            h2 = len(nl[0]) * ns * 1.2 + 24 + len(dlines[0]) * dsz * 1.3; yy = (T + B) / 2 - h2 / 2
            _ml(c, x, yy + len(nl[0]) * ns * 1.2 / 2, nl[0], ns, fill=col, lh=1.2); _ml(c, x, yy + len(nl[0]) * ns * 1.2 + 24 + len(dlines[0]) * dsz * 1.3 / 2, dlines[0], dsz, fill=sub, bold=False)
        else:
            _ml(c, x, (T + B) / 2, nl[0], ns, fill=col, lh=1.2)
    side(x0 + (pw - ov) / 2, left, ldesc, pw - ov - 60, _on(_shade(0.72)), _on(_shade(0.72))); side(W - 60 - (pw - ov) / 2, right, rdesc, pw - ov - 60, _on(_shade(0.5)), _on(_shade(0.5))); side(W / 2, both, bdesc, ov - 60, WHITE, WHITE)
    return c.save(path)

def _rings_B(title, rings_, path, descs, highlight):
    """同心円B：角の丸い四角を入れ子にし、それぞれの上に見出しを置く。右に説明。"""
    c = Canvas(); T = c.title(title) + 26; B = H - 30
    n = len(rings_); R = (B - T) / 2; cx = 60 + R + 20; cy = (T + B) / 2
    for k in range(n - 1, -1, -1):
        r = R * (k + 1) / n
        col = ACCENT if _hit(k, highlight) else _shade(0.12 + 0.6 * k / (n - 1)) if highlight is None else _shade(0.55 + 0.12 * k / (n - 1))
        c.block(cx - r, cy - r, cx + r, cy + r, col, radius=28 * (k + 1) / n + 10)
        c.text(cx - r + 24, cy - r + 36, f'{k + 1:02d}', 44, fill=_on(col), anchor='lm')
    _rows(c, cx + R + 100, W - 60, T + 10, B - 10, rings_, descs, hl=highlight)
    return c.save(path)

def _radial_B(title, center, items, path, highlight):
    """中心と周りB：左の中心から右の項目の列へ線が広がる（扇の形）。"""
    c = Canvas(); T = c.title(title) + 30; B = H - 30
    n = len(items); cx, cy = 60 + 190, (T + B) / 2
    cs, cl = _flg(c, ['\n'.join(center)], 300, 260, 64, maxlines=3)
    cr = max(max(c.tw(l, cs) for l in cl[0]) / 2 + 44, len(cl[0]) * cs * 1.3 / 2 + 40, 120)
    g = 14; ph = (B - T - g * (n - 1)) / n; px0 = cx + cr + 260; pw = W - 60 - px0
    lab, ll = _flg(c, items, pw - 70, ph - 20, 56, maxlines=2, lh=1.2)
    for i in range(n):
        y = T + i * (ph + g) + ph / 2; strong = (_hit(i, highlight))
        c.d.line([(cx * S, cy * S), (px0 * S, y * S)], fill=RING, width=8 * S)
        c.block(px0, y - ph / 2, W - 60, y + ph / 2, ACCENT if strong else TINT, radius=min(ph / 2, 40))
        _ml(c, px0 + pw / 2, y, ll[i], lab, fill=WHITE if strong else INK, lh=1.2)
    c.d.ellipse([(cx - cr) * S, (cy - cr) * S, (cx + cr) * S, (cy + cr) * S], fill=INK); c.rects.append((cx - cr * .7, cy - cr * .7, cx + cr * .7, cy + cr * .7))
    _ml(c, cx, cy, cl[0], cs, fill=WHITE)
    return c.save(path)

def _radial_C(title, center, items, path, highlight):
    """中心と周りC：上の中心から下の項目へ枝分かれ（木の形）。"""
    c = Canvas(); T = c.title(title) + 30; B = H - 30
    n = len(items); cx = W / 2
    cs, cl = _flg(c, ['\n'.join(center)], 700, 230, 64, maxlines=3)  # 中心は1〜3行（ほかの構図と同じ上限）
    bh = len(cl[0]) * cs * 1.3 + 40; bw = max(c.tw(l, cs) for l in cl[0]) + 120
    c.block(cx - bw / 2, T, cx + bw / 2, T + bh, INK, radius=16); _ml(c, cx, T + bh / 2, cl[0], cs, fill=WHITE)
    g = 20; pw = (W - 120 - g * (n - 1)) / n; ph = min(220, (B - (T + bh + 120)))
    py = B - ph; ym = T + bh + (py - (T + bh)) / 2
    lab, ll = _flg(c, items, pw - 40, ph - 24, 54, maxlines=3, lh=1.2)
    c.d.line([(cx * S, (T + bh) * S), (cx * S, ym * S)], fill=RING, width=8 * S)
    c.d.line([((60 + pw / 2) * S, ym * S), ((W - 60 - pw / 2) * S, ym * S)], fill=RING, width=8 * S)
    for i in range(n):
        x = 60 + i * (pw + g) + pw / 2; strong = (_hit(i, highlight))
        c.d.line([(x * S, ym * S), (x * S, py * S)], fill=RING, width=8 * S)
        c.block(x - pw / 2, py, x + pw / 2, B, ACCENT if strong else TINT, radius=18); _ml(c, x, py + ph / 2, ll[i], lab, fill=WHITE if strong else INK, lh=1.2)
    return c.save(path)

def _iceberg_B(title, above, below, path, labels):
    """氷山B：画面いっぱいの水面線。上に見えているもの、下は深くなるほど濃い水の帯に隠れているものを段で並べる。"""
    c = Canvas(); T = c.title(title) + 24; B = H - 30
    lx = 60 + (280 if labels else 0); wy = T + (B - T) * 0.3
    nb = len(below); bh = (B - wy) / nb
    for k in range(nb):   # 深さの帯（下ほど濃い）
        col = _mix(ACCENT, (0, 0, 0), 0.1 + 0.5 * k / max(1, nb - 1))
        c.d.rectangle([60 * S, (wy + k * bh) * S, (W - 60) * S, (wy + (k + 1) * bh) * S], fill=col)
    c.d.line([(60 * S, wy * S), ((W - 60) * S, wy * S)], fill=INK, width=8 * S)   # 水面線
    for xx in range(70, W - 60, 46):   # 波
        c.d.arc([xx * S, (wy - 10) * S, (xx + 30) * S, (wy + 10) * S], 180, 360, fill=INK, width=4 * S)
    na = len(above); aw = (W - 60 - lx - 20 * (na - 1)) / na
    asz, al = _flg(c, above, aw - 60, wy - T - 60, 56, maxlines=2, lh=1.2)
    for k, ls in enumerate(al):   # 見えているもの：水面の上の白い山形
        x0 = lx + k * (aw + 20); cx = x0 + aw / 2; h = wy - T - 20
        c.d.polygon([((x0 + 20) * S, (wy - 2) * S), ((cx - aw * 0.18) * S, (wy - h) * S), ((cx + aw * 0.1) * S, (wy - h * 0.75) * S), ((x0 + aw - 20) * S, (wy - 2) * S)], fill=WHITE, outline=INK, width=4 * S)
        _ml(c, cx, wy - h * 0.38, ls, asz, fill=_on(CARD), lh=1.2)
    bsz, bl = _flg(c, below, W - 60 - lx - 120, bh - 24, 54, maxlines=1)
    for k, ls in enumerate(bl):   # 隠れているもの：帯ごとに1つ（深さの番号つき）
        ym = wy + (k + .5) * bh
        nr = min(34, bh * 0.3)
        c.d.ellipse([(lx + 30) * S, (ym - nr) * S, (lx + 30 + 2 * nr) * S, (ym + nr) * S], fill=_mix(ACCENT, (255, 255, 255), 0.7))
        c.text(lx + 30 + nr, ym, f'{k + 1:02d}', MIN_TEXT, fill=_mix(ACCENT, (0, 0, 0), 0.6))
        _ml(c, lx + 30 + 2 * nr + 30, ym, ls, bsz, fill=WHITE, anchor='lm')
    if labels:
        lsz, ll = _flg(c, list(labels), 250, 120, 48, maxlines=2, lh=1.2)
        _ml(c, 70, (T + wy) / 2, ll[0], lsz, fill=ACCENT, anchor='lm', lh=1.2); _ml(c, 70, (wy + B) / 2, ll[1], lsz, fill=WHITE, anchor='lm', lh=1.2)
    return c.save(path)

def _keylist_B(title, items, path, highlight):
    """一覧B：2列のカード。頭の言葉を大きく、下に中身。"""
    c = Canvas(); T = c.title(title) + 24; B = H - 30
    n = len(items); per = 2; rows_ = (n + per - 1) // per; g = 18
    cw = (W - 120 - g) / 2; ch = (B - T - g * (rows_ - 1)) / rows_
    hs, hl = _flg(c, [x[0] for x in items], 300, ch - 30, 84, maxlines=1)
    hw = max(c.tw(l, hs) for ls in hl for l in ls)
    bs, bl = _flg(c, [x[1] for x in items], cw - hw - 90, ch - 30, 54, maxlines=3)
    for i in range(n):
        r_, q = divmod(i, per); x0 = 60 + q * (cw + g); y0 = T + r_ * (ch + g); strong = (_hit(i, highlight))
        c.block(x0, y0, x0 + cw, y0 + ch, TINT if strong else WHITE, radius=16, outline=None if strong else RING, width=3)
        c.text(x0 + 34, y0 + ch / 2, hl[i][0], hs, fill=ACCENT, anchor='lm'); _ml(c, x0 + 34 + hw + 40, y0 + ch / 2, bl[i], bs, anchor='lm')
    return c.save(path)

def _keylist_C(title, items, path, highlight):
    """一覧C：横に並べたカード。上の帯に頭の言葉、下に中身。"""
    c = Canvas(); T = c.title(title) + 24; B = H - 30
    n = len(items); g = 18; cw = (W - 120 - g * (n - 1)) / n; hh = 120
    hs, hl = _flg(c, [x[0] for x in items], cw - 40, hh - 20, 72, maxlines=2, lh=1.1)
    bs, bl = _flg(c, [x[1] for x in items], cw - 44, B - T - hh - 50, 52, maxlines=max(5, int((B - T - hh - 50) / (MIN_TEXT * 1.3))))  # 細いカードでも高さの分だけ行を使う
    # カードの高さは中身に合わせ、並び全体を上下の真ん中に置く（短い中身で下が大きく空かないように。2026-11-07）
    need = hh + 60 + max(len(x) for x in bl) * bs * 1.3 + 60
    ch = min(B - T, max(need, (B - T) * 0.6)); T = T + (B - T - ch) / 2; B = T + ch
    for i in range(n):
        x0 = 60 + i * (cw + g); strong = (_hit(i, highlight))
        c.block(x0, T, x0 + cw, B, WHITE, radius=16, outline=ACCENT if strong else RING, width=5 if strong else 3)
        c.block(x0 + 10, T + 10, x0 + cw - 10, T + hh, ACCENT if strong else INK, radius=12); _ml(c, x0 + cw / 2, T + 10 + (hh - 10) / 2, hl[i], hs, fill=WHITE, lh=1.1)
        _ml(c, x0 + cw / 2, T + hh + (B - T - hh) / 2, bl[i], bs, lh=1.3)
    return c.save(path)

def _compare_B(title, left_label, left_items, right_label, right_items, path):
    """前後B：上（前）と下（後）に並べ、間を下向きの矢印でつなぐ。"""
    c = Canvas(); T = c.title(title) + 30; B = H - 36
    ag = 110; ph = (B - T - ag) / 2; lw = 300
    ls, lls = _flg(c, [left_label, right_label], lw - 40, ph - 40, 60, maxlines=2, lh=1.2)
    for side, (lab, items) in enumerate([(lls[0], left_items), (lls[1], right_items)]):
        y0 = T + side * (ph + ag); strong = side == 1
        c.block(60, y0, W - 60, y0 + ph, SOFT if not strong else WHITE, radius=18, outline=ACCENT if strong else TINT, width=6 if strong else 3)
        c.block(74, y0 + 14, 74 + lw, y0 + ph - 14, ACCENT if strong else SUB, radius=12); _ml(c, 74 + lw / 2, y0 + ph / 2, lab, ls, fill=WHITE, lh=1.2)
        n = len(items); iw = (W - 60 - (74 + lw + 30) - 16 * (n - 1)) / n
        isz, il = _flg(c, list(items), iw - 30, ph - 40, 54, maxlines=3, lh=1.25)
        for k, l in enumerate(il):
            x = 74 + lw + 30 + k * (iw + 16) + iw / 2; _ml(c, x, y0 + ph / 2, l, isz, fill=INK, lh=1.25)
    c.fat_arrow(W / 2, T + ph + 16, W / 2, T + ph + ag - 16, shaft=40, head=92, hl=50)
    return c.save(path)

def _compare_C(title, left_label, left_items, right_label, right_items, path):
    """前後C：行ごとに左（前）→右（後）を矢印で対にした表。"""
    c = Canvas(); T = c.title(title) + 30; B = H - 36
    n = max(len(left_items), len(right_items)); hh = 100; ag = 140; cw = (W - 120 - ag) / 2
    ls, lls = _flg(c, [left_label, right_label], cw - 40, hh - 20, 56, maxlines=1)
    c.block(60, T, 60 + cw, T + hh, SUB, radius=12); c.text(60 + cw / 2, T + hh / 2, lls[0][0], ls, fill=WHITE)
    c.block(60 + cw + ag, T, W - 60, T + hh, ACCENT, radius=12); c.text(60 + cw + ag + cw / 2, T + hh / 2, lls[1][0], ls, fill=WHITE)
    g = 14; rh = (B - (T + hh + g) - g * (n - 1)) / n
    isz, il = _flg(c, list(left_items) + list(right_items), cw - 60, rh - 24, 54, maxlines=2, lh=1.25)
    for k in range(n):
        y0 = T + hh + g + k * (rh + g); ym = y0 + rh / 2
        if k < len(left_items):
            c.block(60, y0, 60 + cw, y0 + rh, SOFT, radius=12); _ml(c, 60 + cw / 2, ym, il[k], isz, fill=INK, lh=1.25)
        if k < len(right_items):
            c.block(60 + cw + ag, y0, W - 60, y0 + rh, WHITE, radius=12, outline=ACCENT, width=4); _ml(c, 60 + cw + ag + cw / 2, ym, il[len(left_items) + k], isz, fill=INK, lh=1.25)
        c.fat_arrow(60 + cw + 18, ym, 60 + cw + ag - 18, ym, shaft=18, head=46, hl=30)
    return c.save(path)


# アイコン（線で描く。r＝半径、w＝線の太さ）
def _i_moon(d, x, y, r, c, w):
    d.arc([x - r * .8, y - r * .8, x + r * .8, y + r * .8], 60, 300, fill=c, width=w)
    d.arc([x - r * .2, y - r * .9, x + r * 1.2, y + r * .5], 115, 215, fill=c, width=w)
def _i_sun(d, x, y, r, c, w):
    d.ellipse([x - r * .42, y - r * .42, x + r * .42, y + r * .42], outline=c, width=w)
    for k in range(8):
        a = math.pi * k / 4
        d.line([(x + r * .65 * math.cos(a), y + r * .65 * math.sin(a)), (x + r * .92 * math.cos(a), y + r * .92 * math.sin(a))], fill=c, width=w)
def _i_phone(d, x, y, r, c, w):
    d.rounded_rectangle([x - r * .5, y - r * .9, x + r * .5, y + r * .9], radius=r * .18, outline=c, width=w)
    d.ellipse([x - w * .7, y + r * .62 - w * .7, x + w * .7, y + r * .62 + w * .7], fill=c)
def _i_smile(d, x, y, r, c, w):
    d.ellipse([x - r * .88, y - r * .88, x + r * .88, y + r * .88], outline=c, width=w)
    for sx in (-1, 1):
        d.ellipse([x + sx * r * .32 - w * .8, y - r * .25 - w * .8, x + sx * r * .32 + w * .8, y - r * .25 + w * .8], fill=c)
    d.arc([x - r * .45, y - r * .3, x + r * .45, y + r * .5], 20, 160, fill=c, width=w)
def _i_sad(d, x, y, r, c, w):
    d.ellipse([x - r * .88, y - r * .88, x + r * .88, y + r * .88], outline=c, width=w)
    for sx in (-1, 1):
        d.ellipse([x + sx * r * .32 - w * .8, y - r * .25 - w * .8, x + sx * r * .32 + w * .8, y - r * .25 + w * .8], fill=c)
    d.arc([x - r * .42, y + r * .2, x + r * .42, y + r * .8], 200, 340, fill=c, width=w)
def _i_lock(d, x, y, r, c, w):
    d.rounded_rectangle([x - r * .65, y - r * .1, x + r * .65, y + r * .85], radius=r * .15, outline=c, width=w)
    d.arc([x - r * .4, y - r * .8, x + r * .4, y + r * .1], 180, 360, fill=c, width=w)
    d.line([(x - r * .4, y - r * .35), (x - r * .4, y - r * .1)], fill=c, width=w)
    d.line([(x + r * .4, y - r * .35), (x + r * .4, y - r * .1)], fill=c, width=w)
    d.ellipse([x - w, y + r * .3 - w, x + w, y + r * .3 + w], fill=c)
def _i_heart(d, x, y, r, c, w):
    pts = [(x + r * .9 * 16 * math.sin(t) ** 3 / 17, y - r * .9 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17 + r * .1) for t in [k * math.pi / 30 for k in range(61)]]
    d.line(pts, fill=c, width=w, joint='curve')
def _i_home(d, x, y, r, c, w):
    d.line([(x - r * .9, y - r * .05), (x, y - r * .85), (x + r * .9, y - r * .05)], fill=c, width=w, joint='curve')
    d.line([(x - r * .62, y - r * .25), (x - r * .62, y + r * .85), (x + r * .62, y + r * .85), (x + r * .62, y - r * .25)], fill=c, width=w, joint='curve')
    d.line([(x - r * .2, y + r * .85), (x - r * .2, y + r * .3), (x + r * .2, y + r * .3), (x + r * .2, y + r * .85)], fill=c, width=w)
def _i_calendar(d, x, y, r, c, w):
    d.rounded_rectangle([x - r * .85, y - r * .65, x + r * .85, y + r * .85], radius=r * .12, outline=c, width=w)
    d.line([(x - r * .85, y - r * .25), (x + r * .85, y - r * .25)], fill=c, width=w)
    for sx in (-1, 1):
        d.line([(x + sx * r * .42, y - r * .9), (x + sx * r * .42, y - r * .45)], fill=c, width=w)
    d.rectangle([x - r * .5, y + r * .1, x - r * .15, y + r * .45], fill=c)
def _i_clock(d, x, y, r, c, w):
    d.ellipse([x - r * .88, y - r * .88, x + r * .88, y + r * .88], outline=c, width=w)
    d.line([(x, y - r * .55), (x, y), (x + r * .4, y + r * .25)], fill=c, width=w, joint='curve')
def _i_message(d, x, y, r, c, w):
    d.rounded_rectangle([x - r * .9, y - r * .75, x + r * .9, y + r * .45], radius=r * .25, outline=c, width=w)
    d.line([(x - r * .45, y + r * .45), (x - r * .55, y + r * .9), (x - r * .05, y + r * .45)], fill=c, width=w, joint='curve')
    for k in (-1, 0, 1):
        d.ellipse([x + k * r * .4 - w * .8, y - r * .15 - w * .8, x + k * r * .4 + w * .8, y - r * .15 + w * .8], fill=c)
def _i_check(d, x, y, r, c, w):
    d.ellipse([x - r * .88, y - r * .88, x + r * .88, y + r * .88], outline=c, width=w)
    d.line([(x - r * .42, y), (x - r * .1, y + r * .32), (x + r * .45, y - r * .3)], fill=c, width=w, joint='curve')
def _i_cross(d, x, y, r, c, w):
    d.ellipse([x - r * .88, y - r * .88, x + r * .88, y + r * .88], outline=c, width=w)
    d.line([(x - r * .35, y - r * .35), (x + r * .35, y + r * .35)], fill=c, width=w)
    d.line([(x + r * .35, y - r * .35), (x - r * .35, y + r * .35)], fill=c, width=w)
def _i_search(d, x, y, r, c, w):
    d.ellipse([x - r * .75, y - r * .75, x + r * .25, y + r * .25], outline=c, width=w)
    d.line([(x + r * .15, y + r * .15), (x + r * .85, y + r * .85)], fill=c, width=int(w * 1.3))
def _i_user(d, x, y, r, c, w):
    d.ellipse([x - r * .38, y - r * .85, x + r * .38, y - r * .1], outline=c, width=w)
    d.arc([x - r * .75, y + r * .05, x + r * .75, y + r * 1.4], 180, 360, fill=c, width=w)
def _i_question(d, x, y, r, c, w):
    d.ellipse([x - r * .88, y - r * .88, x + r * .88, y + r * .88], outline=c, width=w)
    d.arc([x - r * .32, y - r * .55, x + r * .32, y + r * .05], 200, 400, fill=c, width=w)
    d.line([(x, y + r * .05), (x, y + r * .22)], fill=c, width=w)
    d.ellipse([x - w * .8, y + r * .45 - w * .8, x + w * .8, y + r * .45 + w * .8], fill=c)
def _i_star(d, x, y, r, c, w):
    pts = [(x + (r * .9 if k % 2 == 0 else r * .4) * math.cos(-math.pi / 2 + k * math.pi / 5), y + (r * .9 if k % 2 == 0 else r * .4) * math.sin(-math.pi / 2 + k * math.pi / 5)) for k in range(11)]
    d.line(pts, fill=c, width=w, joint='curve')
def _i_up(d, x, y, r, c, w):
    d.line([(x - r * .85, y + r * .5), (x - r * .25, y - r * .1), (x + r * .1, y + r * .25), (x + r * .8, y - r * .5)], fill=c, width=w, joint='curve')
    d.line([(x + r * .35, y - r * .5), (x + r * .8, y - r * .5), (x + r * .8, y - r * .05)], fill=c, width=w, joint='curve')

_ICON_DRAW = {'moon': _i_moon, 'sun': _i_sun, 'phone': _i_phone, 'smile': _i_smile, 'sad': _i_sad, 'lock': _i_lock,
              'heart': _i_heart, 'home': _i_home, 'calendar': _i_calendar, 'clock': _i_clock, 'message': _i_message,
              'check': _i_check, 'cross': _i_cross, 'search': _i_search, 'user': _i_user, 'question': _i_question,
              'star': _i_star, 'up': _i_up}

def _pymupdf_version():
    for m in ['pymupdf', 'fitz']:
        try:
            return __import__(m).VersionBind
        except Exception:
            pass
    return 'なし'

# ---- 依頼文の小さな間違いを直して描く・文言が入らないときの逃げ道 ----
# 本編が書いた依頼文に、描くのに困らない小さな間違いがあっても止めない。直した所は一行で知らせる。
# ・引数名の言い間違い（desc→descs など）を正しい名前にする。・数字の文言は文字にする。
# ・書体にない絵文字・記号（💕 など）は外す（文字は外さない。書体にない文字はエラーのまま）。
# ・知らないアイコン名やアイコンの数の違い→アイコンなしで描く。・範囲外のhighlight・focus→目立たせない。
# ・知らない構図→その型の標準の構図。・説明が3行以上→2行目以降を全角の空白でつないで2行にする。
# ・保存先のフォルダがなければ作る。・同じファイル名を2回使ったら、2枚目は名前を変えて保存する。
# 文言が長くて入らないときは、止めずに次の順で描き直す：①同じ型の、文字がもっと入る別の構図（構図を選べる型だけ）
# ②文字の最小の大きさを40、36と一段ずつ下げる。それでも入らないときだけ、最初のエラーを出す。
# 項目の数の誤り・空の文言などは描き直さず、そのままエラーにする。
_LAYOUT_FIRST = ('steps', 'table', 'cycle', 'branch')  # この4つは、文字を小さくする前に別の構図を試す（もとからの順）
_RESCUE_ORDER = {'steps': 'ECDAB', 'table': 'CAB', 'cycle': 'DBAC', 'branch': 'BA', 'pyramid': 'ABC', 'funnel': 'ABC',
                 'matrix': 'ABC', 'venn': 'AB', 'rings': 'AB', 'radial': 'ABC', 'iceberg': 'AB', 'keylist': 'ABC', 'compare': 'ABC'}  # 入らないときは同じ型の別の構図で描く（止まるより構図が変わるほうがよい）
_LEN_WORDS = ('長すぎ', '入りません', '折れ', '短く', '小さく', 'はみ出', '重な')
_ALIASES = {'desc': 'descs', 'description': 'descs', 'descriptions': 'descs', 'sub': 'subs', 'subtitle': 'subs',
            'subtitles': 'subs', 'icon': 'icons', 'highlights': 'highlight', 'hl': 'highlight', 'lay': 'layout',
            'label': 'labels', 'ldescs': 'ldesc', 'rdescs': 'rdesc', 'bdescs': 'bdesc', 'filename': 'path', 'file': 'path'}
_NUMERIC = {'highlight', 'focus', 'layout', 'path'}
_COUNT_KEYS = ('items', 'nodes', 'levels', 'stages', 'rings_', 'branches', 'cols', 'quads')
_LIST_KEYS = ('items', 'nodes', 'cols', 'rows', 'levels', 'stages', 'rings_', 'quads', 'left_items', 'right_items', 'above', 'below', 'branches', 'cells', 'descs', 'subs', 'icons')
_MAX_CHARS = 40  # 1つの文言がこれより長ければ、描き直しを試さずにすぐ知らせる（どの型の上限より十分に長い）

def _bad(msg):
    return ZukaiError(msg + '\n→本編のチャットで依頼文を直してもらってください。')

def _texts(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, (list, tuple)):
        for v in x:
            yield from _texts(v)

def _is_len_err(e):
    return any(w in str(e) for w in _LEN_WORDS)

_DRAWABLE = {}

def _drawable(ch):
    _fonts()
    key = (_FONT_GEN, ch)
    if key not in _DRAWABLE:
        try:
            _check_glyphs(ch)
            _DRAWABLE[key] = True
        except ZukaiError:
            _DRAWABLE[key] = False
    return _DRAWABLE[key]

# 書体に無いことが多い、意味のある記号・絵文字の置きかえ先（左から順に、描ける最初の字を使う）
_SYM_ALT = {'⚠': '！!', '🚫': '×x', '❌': '×x', '✖': '×x', '❎': '×x', '⛔': '×x', '⭕': '○o', '✅': '✓○', '☑': '✓○', '✔': '✓○',
            '📈': '↑', '📉': '↓', '⬆': '↑', '⬇': '↓', '⬅': '←', '➡': '→', '↗': '↑', '↘': '↓', '❗': '！!', '❕': '！!',
            '❓': '？?', '❔': '？?', '‼': '！!', '⁉': '？?', '💯': '○', '🆗': 'OK', '🆕': 'NEW', '🔴': '●', '🔵': '●', '⚪': '○', '⚫': '●'}
_INVISIBLE = re.compile('[\u00ad\u034f\u061c\u115f\u1160\u17b4\u17b5\u180b-\u180f\u200b-\u200f\u202a-\u202e\u2060-\u206f\u3164\ufe00-\ufe0f\ufeff\uffa0\U000e0000-\U000e0fff]')

_DECO = set('❤♡♥💕💖💗💓💞💘💝💟💛💙💚💜🧡🤍🖤✨⭐🌟💫☆★🌸🌷🌹🌺🌻🌼💐🍀🌿🎉🎊🎵🎶👍👏🙌👋🙏💪☺😊😄😆😉😍🥰😳😢😭🥺😅😂🤔💭💬🔥🌈☀🌙')

def _is_deco(ch):
    """外してよい飾りの絵文字（ハート・きらきら・星・花・顔など、決めたものだけ）。🚫・🛑・📈・🈲・⚠のような意味のある記号は外さない。"""
    o = ord(ch)
    return ch in _DECO or 0xFE00 <= o <= 0xFE0F or o in (0x200D, 0x20E3) or 0x1F3FB <= o <= 0x1F3FF

def _clean(x, notes):
    if isinstance(x, bool):
        raise _bad('文言のところに True・False が入っています。')
    if x is None:
        return x
    if isinstance(x, (int, float)):
        return str(x)
    if isinstance(x, str):
        # 半角カナ・分かれた濁点（カ＋゛）は書体に無いことがあるので、全角・1字にそろえる（ほかの記号は変えない）
        import unicodedata
        orig = x
        y = re.sub(r'\s*\n\s*(?=[\u3099\u309a\uff9e\uff9f])', '', x)   # 文字と濁点の間の改行は外す（1字にまとめられるように）
        y = re.sub(r'[\uff61-\uff9f]+', lambda m: unicodedata.normalize('NFKC', m.group()), y)
        y = unicodedata.normalize('NFC', y)
        out = []
        for ch in y:   # それでも書体に無い字は、互換の字（全角英数など）に置きかえられるなら置きかえる
            if not ch.isspace() and not _is_deco(ch) and unicodedata.normalize('NFKC', ch) != ch and not _drawable(ch):
                alt = unicodedata.normalize('NFKC', ch)
                if alt.strip() and all(_drawable(a) for a in alt if not a.isspace()):
                    ch = alt
            out.append(ch)
        x = ''.join(out)
        # 目に見えない字（ゼロ幅スペース・字形の選択子など）は描く字が無いので外す。タブなどは空白に
        x = _INVISIBLE.sub('', x)
        x = re.sub('[\u0000-\u0009\u000b-\u001f\u007f-\u009f]', ' ', x)
        drop = [ch for ch in dict.fromkeys(x) if not ch.isspace() and _is_deco(ch) and not _drawable(ch)]
        if drop:
            notes.append('書体にない記号（' + ''.join(drop) + '）を外しました')
            x = ''.join(ch for ch in x if ch not in drop).strip() or x
        # それでも書体に無い字：意味の近い記号に置きかえ、無ければその字だけ外す（止まるより、記号が変わるほうがよい）
        bad = [ch for ch in dict.fromkeys(x) if not ch.isspace() and not _drawable(ch)]
        if bad:
            rep = {}
            for ch in bad:
                alt = next((a for a in _SYM_ALT.get(ch, '') if _drawable(a)), '')
                if ch in ('🆗', '🆕') and all(_drawable(a) for a in _SYM_ALT[ch]):
                    alt = _SYM_ALT[ch]
                rep[ch] = alt
            x = ''.join(rep.get(ch, ch) for ch in x)
            moved = ''.join(ch for ch in bad if rep[ch]); gone = ''.join(ch for ch in bad if not rep[ch])
            if moved:
                notes.append('書体にない記号（' + moved + '）を近い記号に置きかえました')
            if gone:
                notes.append('書体にない字（' + gone + '）を外しました')
        if not x.strip() and orig.strip():
            x = '・'   # 見えない字・描けない字だけの文言は、外すと空になるので「・」にする（空のまま止めない）
            notes.append('描ける字が無い文言を「・」にしました')
        return x
    if isinstance(x, (list, tuple)):
        return type(x)(_clean(v, notes) for v in x)
    return x

def _with_rescue(fn, kind=None):
    import inspect
    sig = inspect.signature(fn)
    params = sig.parameters
    def run(*args, **kwargs):
        global MIN_TEXT, _ALLOW_SPLIT
        notes = []
        for k in list(kwargs):
            if k not in params and _ALIASES.get(k) in params and _ALIASES[k] not in kwargs:
                kwargs[_ALIASES[k]] = kwargs.pop(k); notes.append(f'引数「{k}」を「{_ALIASES.get(k)}」として読みました')
        bad = [k for k in kwargs if k not in params]
        if bad:
            raise ZukaiError(f'{fn.__name__}に「' + '」「'.join(bad) + '」という引数はありません。使える引数：' + '、'.join(params) + '\n→本編のチャットで依頼文を直してもらってください。')
        try:
            ba = sig.bind(*args, **kwargs)
        except TypeError as e:
            raise ZukaiError(f'{fn.__name__}の書き方が違います（{e}）。\n→本編のチャットで依頼文を直してもらってください。')
        ba.apply_defaults()
        A = ba.arguments
        for k in list(A):
            if k not in _NUMERIC:
                A[k] = _clean(A[k], notes)
        for k in ('icons', 'descs', 'subs'):
            if k in A and isinstance(A[k], (list, tuple)) and len(A[k]) == 0:
                A[k] = None  # 空のリストは「なし」と同じに扱う
        total = 0
        def walk(v, where, top):
            nonlocal total
            if isinstance(v, dict) or isinstance(v, set):
                raise _bad(f'{where} の書き方が違います（{{ }} ではなく、文字か [\'…\'] のリストで書きます）。')
            if isinstance(v, (list, tuple)):
                if not v:
                    raise _bad(f'{where} が空です。中身を入れてください。')
                if len(v) > 20:
                    raise _bad(f'{where} の項目が多すぎます（20個まで）。')
                for i, x in enumerate(v):
                    walk(x, f'{where}[{i}]', False)
            elif isinstance(v, str):
                total += len(v)
            elif v is None:
                if not top and not where.startswith(('descs', 'subs')):
                    raise _bad(f'{where} に None が入っています。')
            else:
                raise _bad(f'{where} に文字ではないもの（{type(v).__name__}）が入っています。')
        for k, v in A.items():
            if k not in _NUMERIC:
                walk(v, k, True)
        if total > 1200:
            raise _bad('文言の量が多すぎて1枚の図に入りません（全部で1,200字まで）。図を2枚に分けてください。')
        if not isinstance(A.get('title'), str):
            raise _bad('見出し（title）は文字で書いてください。')
        for k in _LIST_KEYS:
            if isinstance(A.get(k), str):
                raise _bad(f'「{k}」は [\'…\', \'…\'] のようにリストで書いてください（文字列のままだと1字ずつに分かれます）。')
        if isinstance(A.get('cells'), (list, tuple)) and any(not isinstance(r, (list, tuple)) for r in A['cells']):
            raise _bad('「cells」は行ごとのリスト [[\'…\', \'…\'], [\'…\', \'…\']] で書いてください。')
        if 'center' in A:
            cen = [A['center']] if isinstance(A['center'], str) else A['center']
            if not isinstance(cen, (list, tuple)) or not cen or len(cen) > 3:
                raise _bad('中心の文言（center）は1〜3行のリストで書いてください。')
        if isinstance(A.get('branches'), (list, tuple)):
            for b in A['branches']:
                if not isinstance(b, (list, tuple)) or len(b) != 2 or not isinstance(b[1], (list, tuple)):
                    raise _bad('分岐（branches）は（答え, [次の一手, …]）の組で書いてください。')
                if any(isinstance(v, (list, tuple)) and len(v) != 2 for v in b[1]):
                    raise _bad('分岐の（小見出し, 中身）は2つの組で書いてください。')
        if fn.__name__ == 'steps' and isinstance(A.get('descs'), (list, tuple)):
            for d in A['descs']:
                if any(v is None for v in (d if isinstance(d, (list, tuple)) else [d])):
                    raise _bad('説明（descs）に None が入っています。説明のない手順は、descsごと書かないでください。')
        long = [s for s in _texts([v for k, v in A.items() if k not in _NUMERIC]) if len(s.replace('\n', '')) > _MAX_CHARS]
        if long:
            raise _bad('文言が長すぎます（1つの文言は' + str(_MAX_CHARS) + '字まで）：' + long[0][:20] + '…')
        if 'icons' in A and A['icons'] is not None:
            ref = next((A[k] for k in ('items', 'nodes') if k in A), None)
            if not isinstance(A['icons'], (list, tuple)) or any(str(i) not in _ICON_DRAW for i in A['icons']) or (ref is not None and len(A['icons']) != len(ref)):
                A['icons'] = None; notes.append('アイコンの名前か数が合わないため、アイコンなしで描きました')
        if 'descs' in A and fn.__name__ == 'steps' and isinstance(A['descs'], (list, tuple)):
            fixed = []
            for d in A['descs']:
                if isinstance(d, (list, tuple)) and len(d) > 2:
                    d = [d[0], '　'.join(str(v) for v in d[1:])]; notes.append('3行以上の説明を2行にまとめました')
                fixed.append(d)
            if isinstance(A.get('items'), (list, tuple)) and len(A['items']) >= 7 and any(isinstance(d, (list, tuple)) and len(d) == 2 for d in fixed):
                fixed = [['　'.join(str(v) for v in d)] if isinstance(d, (list, tuple)) else d for d in fixed]
                notes.append('手順が7個以上なので、説明を1行にまとめました')
            A['descs'] = fixed
        ref = next((A[k] for k in _COUNT_KEYS if k in A and isinstance(A[k], (list, tuple))), None)
        for k in ('highlight', 'focus'):
            if k in A and A[k] is not None:
                v = A[k]
                ok = lambda x: not isinstance(x, bool) and isinstance(x, int) and x >= 0 and (ref is None or x < len(ref))
                if k == 'highlight' and isinstance(v, (list, tuple, set)):
                    good = sorted({x for x in v if ok(x)})
                    if len(good) < len(v):
                        notes.append('highlightに範囲外の番号があったため、その番号は目立たせずに描きました')
                    if ref is not None and len(ref) > 1 and len(good) >= len(ref):
                        good = []; notes.append('全部を目立たせると差がなくなるため、目立たせずに描きました')
                    A[k] = tuple(good) if len(good) > 1 else (good[0] if good else None)
                elif not ok(v):
                    A[k] = None; notes.append(f'{k}の番号が範囲外のため、目立たせずに描きました')
        if fn.__name__ in ('pyramid', 'funnel', 'rings'):
            A['highlight'] = None  # 段・層の図は、上（内）から下（外）へのグラデーションで描く（1段だけ色を変えると順の流れが崩れる）
        h = A.get('highlight')
        radial_n = None   # 中心と周りで、色の位置をこちらで決めたときの項目数（構図を変えたら位置も決め直す）
        if fn.__name__ == 'radial' and isinstance(h, int) and not isinstance(h, bool) and ref is not None and len(ref) >= 3:
            # 周りの項目は対等なので、1か所だけなら左右で対になる2つに色をつける（円の配置なら5つで二と五）
            n = len(ref)
            try:
                circle = _lay('radial', A.get('layout')) == 'A'
            except ZukaiError:
                circle = True
            if circle:
                k = int(n / 4 + 0.5); A['highlight'] = (k, n - k)
            else:
                k = 1 if n >= 5 else 0; A['highlight'] = (k, n - 1 - k)
            radial_n = n
            notes.append('周りの項目は左右で対になる2つに色をつけました')
            h = A['highlight']
        if fn.__name__ not in ('table', 'matrix') and isinstance(h, int) and not isinstance(h, bool) and ref is not None and len(ref) >= 3:
            # 3つ以上の図で1か所だけだと「最初の1つだけ色が違う図」に見えるので、行き着く先（最後）にも色をつけて規則を持たせる
            A['highlight'] = (0, len(ref) - 1) if h == len(ref) - 1 else (h, len(ref) - 1)
            notes.append('目立たせる所が1か所だけだったので、最後の項目にも色をつけました')
        if kind and A.get('layout') is not None and str(A['layout']).strip().upper() not in _LAYS[kind]:
            notes.append(f'構図「{A["layout"]}」はないため、標準の構図で描きました'); A['layout'] = None
        path = os.path.normpath(str(A.get('path') or '図.png'))
        if os.path.splitext(path)[1] != '.png':
            if os.path.splitext(path)[1].lower() != '.png':
                notes.append('保存の形式をPNGにしました')
            path = os.path.splitext(path)[0] + '.png'
        d = os.path.dirname(path)
        if d:
            os.makedirs(d, exist_ok=True)
        key = lambda p: os.path.normcase(os.path.realpath(p)).lower()
        if key(path) in _DONE:
            stem, ext = os.path.splitext(path); k = 2
            while key(f'{stem}_{k}{ext}') in _DONE:
                k += 1
            notes.append(f'同じファイル名「{os.path.basename(path)}」が2回あったため、{os.path.basename(stem)}_{k}{ext}で保存しました')
            path = f'{stem}_{k}{ext}'
        A['path'] = path
        base = MIN_TEXT
        if kind:
            cur = _lay(kind, A.get('layout'))
            lays = [cur] + [x for x in _RESCUE_ORDER[kind] if x != cur and x in _LAYS[kind]]
        else:
            lays = [None]
        first = None
        t0 = time.time()
        # 改行（\n）入りの文言が、その位置で折ると入らないときの最後の手段：改行をはずして自動で折り返す。
        # 改行なしの文言は上限表どおりなら全構図で描けるので、改行が原因で止まらないようにする（止まるより、折り方がずれるほうがよい）。
        nl_keys = [k for k in A if k not in _NUMERIC and any('\n' in t for t in _texts(A[k]))]
        def _unnl(x):
            if isinstance(x, str):  # 英数字どうしの間は空白に、それ以外（日本語）は詰める
                return re.sub(r'(?<=[A-Za-z0-9])\n(?=[A-Za-z0-9])', ' ', x.replace('\r', '')).replace('\n', '')
            if isinstance(x, tuple):
                return tuple(_unnl(v) for v in x)
            if isinstance(x, list):
                return [_unnl(v) for v in x]
            return x
        mts = [m for m in (base, 40, 36) if m <= base]
        # 先に、選んだ構図のままカタカナ語・英数字の途中で折らずに、文字を小さくして試す（構図が変わると前のnoteを避けた抽選が崩れ、カタカナ語の途中で折ると読みにくいため）。入らなければ、もとの順で試す。
        nosplit = [(m, lays[0], False) for m in mts]
        if kind in _LAYOUT_FIRST:   # 表・循環・分岐・手順：同じ大きさのまま別の構図 → 文字を小さく（もとの順）
            plan = [(m, l, True) for m in mts for l in lays]
        else:                       # ほかの型：同じ構図で文字を小さく → それでも入らなければ別の構図（構図はできるだけ変えない）
            plan = [(m, l, True) for l in lays for m in mts]
        plan = nosplit + plan
        try:
            for strip in ((False, True) if nl_keys else (False,)):
                tried = False
                if strip:
                    t0 = time.time()  # 改行をはずす段は、時間を数え直す（前の段で使い切っていても、必ず1回は試す）
                    for k in nl_keys:
                        A[k] = _unnl(A[k])
                for mt, lay, split in plan:
                    if first is not None and (tried or not strip) and time.time() - t0 > (12 if strip else 15):
                        if not strip and nl_keys:
                            break  # 改行をはずす描き直しに進む
                        raise first  # 描き直しは時間を区切る（コード実行の時間切れで何も出ないのを防ぐ）
                    MIN_TEXT = mt
                    _ALLOW_SPLIT = split
                    if kind:
                        A['layout'] = lay
                    if radial_n:   # 円（A）と列・木（B・C）で、左右の対になる位置が違う
                        k = int(radial_n / 4 + 0.5) if lay == 'A' else (1 if radial_n >= 5 else 0)
                        A['highlight'] = (k, radial_n - k) if lay == 'A' else (k, radial_n - 1 - k)
                    tried = True
                    try:
                        try:
                            out = fn(*ba.args, **ba.kwargs)
                        except (TypeError, IndexError, ValueError, KeyError) as e:
                            raise _bad(f'依頼文の形が違います（{type(e).__name__}: {e}）。')
                    except ZukaiError as e:
                        if first is None and not _is_len_err(e):
                            raise
                        first = first or e
                        continue
                    if strip:
                        notes.append('改行の位置では文言が入らないため、改行をはずして折り返しました')
                    if (kind and lay != lays[0]) or mt != base:
                        notes.append('文言が長いため、' + (f'構図を{lay}に変えて' if kind and lay != lays[0] else '') + ('文字を少し小さくして' if mt != base else '') + '描きました')
                    _DONE.add(key(path))
                    if notes:
                        print(f'（{os.path.basename(str(out))}：' + '。'.join(dict.fromkeys(notes)) + '）')
                    return out
            raise first
        finally:
            MIN_TEXT = base
            _ALLOW_SPLIT = True
    run.__name__ = fn.__name__; run.__doc__ = fn.__doc__; run.__wrapped__ = fn
    return run

for _n, _k in [('cycle', 'cycle'), ('table', 'table'), ('branch', 'branch'), ('steps', 'steps'),
               ('pyramid', 'pyramid'), ('funnel', 'funnel'), ('matrix', 'matrix'), ('venn', 'venn'), ('rings', 'rings'),
               ('radial', 'radial'), ('iceberg', 'iceberg'), ('keylist', 'keylist'), ('compare', 'compare')]:
    globals()[_n] = _with_rescue(globals()[_n], _k)

def selftest(folder='.', keep=False):
    """環境の確認：書体・Pillowの版と、すべての型・構図の描画と書き出しをまとめて試し、結果を文字で返す。keep=Trueなら図を _selftest_連番.png として残す。"""
    import PIL
    lines = ['zukai.py 版：' + VERSION, 'Pillow：' + PIL.__version__, 'PyMuPDF：' + _pymupdf_version()]
    try:
        fb, fr = _fonts()
        lines += [font_report()]
        for bold in (True, False):
            _check_glyphs('見通し 決めた覚え 先の楽しみ 聞く 約束 見直す あと5分 「」', bold)
    except ZukaiError as e:
        return '\n'.join(lines + ['書体：なし', str(e)])
    n4 = ['項目一', '項目二', '項目三', '項目四']
    tests = []
    for lay in _LAYS['cycle']:
        k = 3 if lay == 'C' else 4
        tests.append((f'循環{lay}', lambda p, lay=lay, k=k: cycle('確認', n4[:k], ['中心'], p, subs=['説明'] * k, icons=['moon', 'sun', 'home', 'heart'][:k], layout=lay)))
    for lay in _LAYS['table']:
        tests.append((f'比較表{lay}', lambda p, lay=lay: table('確認', ['列一', '列二', '列三'], ['行一', '行二'], [['中身'] * 3, ['中身'] * 3], p, highlight=2, layout=lay)))
    for lay in _LAYS['branch']:
        tests.append((f'分岐{lay}', lambda p, lay=lay: branch('確認', '起点', [('答え一', [('小見出し', '中身')]), ('答え二', ['一行目', '二行目'])], p, focus=0, layout=lay)))
    for lay in _LAYS['steps']:
        tests.append((f'手順{lay}', lambda p, lay=lay: steps('確認', ['手順一', '手順二', '手順三'], p, descs=['説明'] * 3, icons=['search', 'sun', 'message'], highlight=2, layout=lay)))
    tests += [
    ]
    for lay in 'ABC':
        tests += [
            (f'ピラミッド{lay}', lambda p, lay=lay: pyramid('確認', ['上', '中', '下'], p, descs=['説明'] * 3, layout=lay)),
            (f'ファネル{lay}', lambda p, lay=lay: funnel('確認', ['広い', '中', '狭い'], p, descs=['説明'] * 3, layout=lay)),
            (f'マトリクス{lay}', lambda p, lay=lay: matrix('確認', ('左', '右'), ('下', '上'), ['左上', '右上', '左下', '右下'], p, highlight=1, layout=lay)),
            *([(f'ベン図{lay}', lambda p, lay=lay: venn('確認', '左', '右', '重なり', p, ldesc='説明', rdesc='説明', bdesc='説明', layout=lay)),
               (f'同心円{lay}', lambda p, lay=lay: rings('確認', ['内', '中', '外'], p, descs=['説明'] * 3, layout=lay))] if lay in 'AB' else []),
            (f'中心と周り{lay}', lambda p, lay=lay: radial('確認', ['中心'], ['一', '二', '三', '四', '五'], p, layout=lay)),
            *([(f'氷山{lay}', lambda p, lay=lay: iceberg('確認', ['見える'], ['隠れ一', '隠れ二', '隠れ三'], p, labels=('上', '下'), layout=lay))] if lay in 'AB' else []),
            (f'一覧{lay}', lambda p, lay=lay: keylist('確認', [('一', '中身'), ('二', '中身')], p, layout=lay)),
            (f'前後{lay}', lambda p, lay=lay: compare('確認', '前', ['一', '二'], '後', ['一', '二'], p, layout=lay)),
        ]
    ok = True
    global SHOW
    keep_show, SHOW = SHOW, False  # 確認用の図は表示しない
    for i, (name, f) in enumerate(tests):
        path = os.path.join(folder, f'_selftest_{i:02d}.png' if keep else '_selftest.png')
        _DONE.clear()  # 確認用に同じファイル名を使い回すので、名前の付け替えをしない
        try:
            f(path)
            im = Image.open(path)
            good = im.size == (1920, 1080)
            if not good:
                lines.append(f'{name}：大きさが違う {im.size}')
            ok = ok and good
            if not keep:
                os.remove(path)
        except Exception as e:
            ok = False
            lines.append(f'{name}：失敗 {type(e).__name__}: {e}')
    SHOW = keep_show
    lines.append(f'確かめた図：{len(tests)}種類')
    lines.append('結果：' + ('すべてOK' if ok else '問題あり'))
    return '\n'.join(lines)

if __name__ == '__main__':
    print(selftest())
```
