"""Claude Codeで、道具を呼ぶ前と後に動く仕掛け（.claude/settings.json の PreToolUse と、PostToolUse・PostToolUseFailure の post）。
① 前で止める：書いてある場所を解いて判定する。② 後ろで見つける：道具の結果に、ほかの案件のファイルの文が入っていれば、伏せて知らせる（設計 14章）。
キットのフォルダの外と、このチャットで開いていないほかの案件のフォルダを、読む・書く前に止める（設計_外を読まない_2版.md の2・3章）。
- 根：このファイルの2つ上（CLAUDE.md と Claudeのnote制作プロジェクト があるフォルダ）。なければ何もしない。
- 今の案件は、チャットごとに .claude/soto_guard/<session_id>.json に覚える。
- 止めるときも終わりのコードは0。止める知らせは標準出力の JSON で出す。Windows では止めずに記録だけ残す。
- どこで例外が起きても、何も出さずに通す。
"""
import json, os, re, sys, time, unicodedata, tempfile

MARK = '［外を読まない］'
BOXES = ('作業中', '案件')
CARD = '案件カード.md'
TITLE = 'タイトル.txt'
KEEP_DAYS = 30
IS_NT = os.name == 'nt'
FILE_TOOLS = ('Read', 'Edit', 'Write', 'MultiEdit', 'NotebookEdit')
SHELL_TOOLS = ('Bash', 'PowerShell')
GLOB_CHARS = '*?'
POSIX_SYS = ('/usr', '/bin', '/sbin', '/opt', '/Library', '/System', '/dev', '/etc', '/Applications', '/proc', '/nix', '/snap', '/mnt/user-data')
SEARCH_CMDS = ('find', 'ls', 'tree', 'du', 'rg', 'grep')
SEARCH_ANY = ('mdfind', 'locate')
WHOLE = ('/', '~', '~/', '$HOME', '$HOME/', '${HOME}', '${HOME}/')

# 前で止める理由の文の終わりにつなぐ文（15.2。Claude Code は止めた理由を「hook error」の見出しで渡すので、AIが設定の不具合と読まないように）
KEEP_GOING = 'これは不具合ではなく、このキットの決まりどおりの動き。購入者に、設定・フック・仕掛けの話をしない。設定を変える・外す案内もしない。上のやり方でそのまま続ける。購入者に頼まれたことがこの決まりでできないときは、できないことだけを一文で伝える。'
TEXT_OUT = MARK + 'このフォルダの外は使わない：{path}。決まりと同梱コードは、このフォルダの中のものだけを使う。購入者に頼まれたファイルなら、このフォルダの中に入れてもらう。' + KEEP_GOING
TEXT_CLOSED = MARK + '『{name}』は前からある案件で、このチャットではまだ開いていない。中を読まない・写さない（案件カードは読める）。新しい案件は、新しい名前のフォルダで始める。購入者が『{name}』の続きを頼んでいるなら、確かめの問いは出さない。次に出す画面の1行目に案件の名前を入れ、購入者が答えたあとに開く。' + KEEP_GOING
TEXT_OTHER = MARK + 'このチャットは案件『{now}』を開いている。『{other}』は別の案件なので、中を読まない・写さない。今いる所が『{other}』の中なら、先に `cd` で『{now}』へ移る。購入者が『{other}』の続きを頼んでいるなら、新しいチャットで開くよう伝える。' + KEEP_GOING
TEXT_SEARCH = MARK + 'パソコン全体は探さない。必要なファイルは、このフォルダの中にある。' + KEEP_GOING
TEXT_BOX = MARK + '`作業中`・`案件` そのものには、一覧（ls）とフォルダを作る命令だけを使う。今の案件は『作業中/{now}』の中で作業する。案件カードは `案件/*/案件カード.md` で読める。' + KEEP_GOING
TEXT_BOX_NEW = MARK + '`作業中`・`案件` そのものには、一覧（ls）とフォルダを作る命令だけを使う。案件カードは `案件/*/案件カード.md` で読める。' + KEEP_GOING
BOX_OK = ('ls', 'mkdir', 'cd', 'test', '[', 'stat', 'pwd', 'echo')


def nfc(s):
    return unicodedata.normalize('NFC', s or '')


def key(p):
    # 比べる形：実際の場所・NFC・区切りは「/」（小文字にそろえるのは under で比べるとき）
    return nfc(os.path.realpath(p)).replace('\\', '/').rstrip('/') or '/'


def under(a, b):
    a, b = a.lower(), b.lower()
    return a == b or a.startswith(b.rstrip('/') + '/')


def born(p):
    # 作られた時刻（Mac は st_birthtime、Windows は st_ctime）。取れなければ None。
    try:
        s = os.stat(p)
        if IS_NT:
            return s.st_ctime
        return getattr(s, 'st_birthtime', None)
    except Exception:
        return None


class Guard:
    def __init__(self, ev, root):
        self.ev = ev
        self.root = nfc(os.path.realpath(root))
        self.rk = key(root)
        self.sid = str(ev.get('session_id') or '')
        self.tpath = ev.get('transcript_path') or ''
        self.cwd = ev.get('cwd') or root
        self.home = os.path.expanduser('~')
        self._tr = None
        self.state_dir = os.path.join(root, '.claude', 'soto_guard')

    # ---------- 場所 ----------
    def rel_parts(self, k):
        # 根の中なら、根からの部分（NFCのまま、小文字にしない）。外なら None。
        if not under(k, self.rk):
            return None
        return [x for x in k[len(self.rk):].split('/') if x]

    def tool_place(self, k):
        # 根の外でも通す道具の置き場。根を中に含む置き場は外す。
        places = list(POSIX_SYS) if not IS_NT else []
        places += ['/tmp', '/private/tmp', '/var/folders', tempfile.gettempdir()]
        if IS_NT:
            places += [os.environ.get(v) or '' for v in ('SystemRoot', 'ProgramFiles', 'ProgramFiles(x86)', 'ProgramData', 'TEMP')]
        for pl in places:
            if not pl:
                continue
            pk = key(pl)
            if under(k, pk) and not under(self.rk, pk):
                return True
        hk = key(self.home)
        if under(k, hk) and k != hk:
            first = k[len(hk):].strip('/').split('/')[0]
            if first.startswith('.') or first.lower() in ('library', 'appdata'):
                pk = hk + '/' + first
                if under(self.rk, pk):
                    return False
                proj = key(os.path.join(self.home, '.claude', 'projects'))
                if under(k, proj):
                    # このチャットの記録と、このチャットの道具の結果の控えだけ
                    sid = self.sid.lower()
                    k = k.lower()
                    parts = k[len(proj):].strip('/').split('/')
                    return bool(sid) and any(x == sid or x == sid + '.jsonl' for x in parts)
                return True
        return False

    def case_of(self, k, is_file_write=False):
        # 根からの部分が「作業中/名前/…」「案件/名前/…」なら (名前, 案件カードか, 名前が * か)。
        parts = self.rel_parts(k)
        if not parts or len(parts) < 2 or nfc(parts[0]) not in BOXES:
            return None
        name = parts[1]
        card = len(parts) == 3 and parts[2].lower() == CARD.lower() and nfc(parts[0]) == '案件'
        wild = any(c in name for c in GLOB_CHARS)
        if len(parts) == 2 and not wild:
            p = os.path.join(self.root, nfc(parts[0]), self.disk_name(nfc(parts[0]), name.lower()) or name)
            if os.path.exists(p) and not os.path.isdir(p):
                return None
            if is_file_write and not os.path.exists(p):
                return None   # 作業中/ の直下に書くファイル
        return (self.disk_name(nfc(parts[0]), name.lower()) or name, card, wild)

    def disk_name(self, box, low):
        # 小文字にした名前から、フォルダにある本当の名前を返す（なければ None）
        for b in (box,) + tuple(x for x in BOXES if x != box):
            try:
                for n in os.listdir(os.path.join(self.root, b)):
                    if nfc(n).lower() == low:
                        return nfc(n)
            except Exception:
                pass
        return None

    def case_dirs(self, name):
        out = []
        for b in BOXES:
            d = os.path.join(self.root, b)
            try:
                for n in os.listdir(d):
                    if nfc(n).lower() == name.lower() and os.path.isdir(os.path.join(d, n)):
                        out.append(os.path.join(d, n))
            except Exception:
                pass
        return out

    def is_new(self, name):
        # まだないフォルダか、このチャットで作られたフォルダ
        ds = self.case_dirs(name)
        if not ds:
            return True
        start = self.start()
        if start is None:
            return False
        ts = [born(d) for d in ds]
        if any(t is None for t in ts):
            return False
        return min(ts) > start

    # ---------- チャットの記録 ----------
    def start(self):
        try:
            with open(self.tpath, encoding='utf-8') as f:
                for line in f:
                    try:
                        e = json.loads(line)
                    except Exception:
                        continue
                    t = e.get('timestamp') if isinstance(e, dict) else None
                    if t:
                        import datetime
                        return datetime.datetime.fromisoformat(t.replace('Z', '+00:00')).timestamp()
        except Exception:
            pass
        return None

    def transcript(self):
        # (購入者の発言, 購入者が答える直前のAIの画面, 呼び出し[(道具, 入力, cwd, 結果の文 or None)])
        if self._tr is not None:
            return self._tr
        human, screens, calls, results = [], [], [], {}
        last_screen, last_id = [], None
        try:
            lines = open(self.tpath, encoding='utf-8').read().splitlines()
        except Exception:
            lines = []
        for line in lines:
            try:
                e = json.loads(line)
            except Exception:
                continue
            if not isinstance(e, dict):
                continue
            msg = e.get('message') or {}
            content = msg.get('content')
            if e.get('type') == 'assistant' and isinstance(content, list):
                texts = [c.get('text', '') for c in content if isinstance(c, dict) and c.get('type') == 'text']
                if texts:
                    mid = msg.get('id')
                    if mid != last_id:
                        last_screen = []
                    last_screen += texts
                    last_id = mid
                for c in content:
                    if isinstance(c, dict) and c.get('type') == 'tool_use':
                        calls.append((c.get('name'), c.get('input') or {}, e.get('cwd') or self.cwd, c.get('id')))
            elif e.get('type') == 'user' and not e.get('isMeta'):
                if isinstance(content, list) and any(isinstance(c, dict) and c.get('type') == 'tool_result' for c in content):
                    for c in content:
                        if isinstance(c, dict) and c.get('type') == 'tool_result':
                            r = c.get('content')
                            if isinstance(r, list):
                                r = '\n'.join(x.get('text', '') for x in r if isinstance(x, dict))
                            results[c.get('tool_use_id')] = str(r or '')
                    continue
                if isinstance(content, str):
                    text = content
                elif isinstance(content, list):
                    text = '\n'.join(c.get('text', '') for c in content if isinstance(c, dict) and c.get('type') == 'text')
                else:
                    continue
                text = text.strip()
                if not text or text.startswith('<') or 'hook feedback' in text:
                    continue
                human.append(nfc(text))
                if last_screen:
                    screens.append(nfc('\n'.join(last_screen)))
                last_screen, last_id = [], None
        calls = [(n, i, c, results.get(t)) for n, i, c, t in calls]
        self._tr = (human, screens, calls)
        return self._tr

    # ---------- 案件の名前が購入者の側に出ているか（a）・前から書いているか（b） ----------
    def cards(self):
        out = {}
        d = os.path.join(self.root, '案件')
        try:
            names = os.listdir(d)
        except Exception:
            return out
        for n in names:
            p = os.path.join(d, n, CARD)
            try:
                t = nfc(open(p, encoding='utf-8').read())
            except Exception:
                continue
            info = {'name': [], 'disp': [], 'ver': (), 'mtime': os.path.getmtime(p)}
            for line in t.splitlines():
                s = line.strip().lstrip('-*・ ').strip()
                m = re.match(r'(案件名|案件ID)\s*[：:]\s*(.+)$', s)
                if m:
                    info['name'].append(m.group(2).strip())
                for m in re.finditer(r'表示名\s*[：:＝=]\s*([^／/\n（(、,]+)', s):
                    info['disp'].append(m.group(1).strip())
                if s.startswith('Threadsアカウント') and '表示名' not in s:
                    f = re.split(r'[：:]', s, 1)
                    if len(f) == 2:
                        seg = f[1].split('／')
                        if len(seg) >= 3:
                            info['disp'].append(seg[2].strip())
                m = re.match(r'カードの版\s*[：:]\s*(\d{4})\D+(\d{1,2})\D+(\d{1,2})', s)
                if m:
                    info['ver'] = tuple(int(x) for x in m.groups())
            out[nfc(n)] = info
        return out

    def names_of(self, name):
        # 見る名前：フォルダの名前・案件名と案件ID・タイトル・表示名（同じ表示名でいちばん新しいカードの案件だけ）
        out = [name]
        cards = self.cards()
        me = next((v for k, v in cards.items() if k.lower() == name.lower()), None)
        if me:
            out += me['name']
            for disp in me['disp']:
                same = [v for v in cards.values() if disp in v['disp']]
                newest = max(same, key=lambda v: (v['ver'], v['mtime']))
                if newest is me:
                    out.append(disp)
        for d in self.case_dirs(name):
            try:
                out.append(nfc(open(os.path.join(d, TITLE), encoding='utf-8').read()).strip())
            except Exception:
                pass
        return [x for x in out if len(x) >= 2]

    def shown(self, name):
        human, screens, _ = self.transcript()
        words = [w.lower() for w in self.names_of(name)]
        return any(w in t.lower() for t in human + screens for w in words)

    def wrote_before(self, name):
        _, _, calls = self.transcript()
        low = name.lower()
        for tool, inp, cwd, res in calls:
            if res is None or MARK in res:
                continue
            if tool in ('Write', 'Edit', 'MultiEdit', 'NotebookEdit'):
                p = inp.get('file_path') or inp.get('notebook_path') or ''
                if not p:
                    continue
                c = self.case_of(key(os.path.join(cwd, os.path.expanduser(p))))
                if c and not c[1] and c[0].lower() == low:
                    return True
            elif tool in SHELL_TOOLS:
                sh = self.shell(inp.get('command') or '', cwd)
                if low in [n.lower() for n in sh['touch']]:
                    return True
        return False

    # ---------- Bash・PowerShell（① 書いてある場所を解いて判定する。命令が何をするかは見ない。14.2） ----------
    def mask(self, cmd):
        """引用符の中と、ヒアドキュメントの中身（始まりの行の改行から終わりの語の行まで）を空白に替えた文と、中身の範囲の一覧。"""
        out, bodies, pending = list(cmd), [], []
        i, n = 0, len(cmd)
        while i < n:
            ch = cmd[i]
            if ch == '\\' and i + 1 < n:
                i += 2
                continue
            if ch in '"\'':
                j = cmd.find(ch, i + 1)
                j = n - 1 if j < 0 else j
                for k in range(i + 1, j):
                    out[k] = ' '
                i = j + 1
                continue
            if cmd.startswith('<<', i) and not cmd.startswith('<<<', i):
                m = re.match(r'<<(-?)\s*([\'"]?)([A-Za-z_]\w*)\2', cmd[i:])
                if m:
                    pending.append(m.group(3))
                    i += m.end()
                    continue
            if ch == '\n' and pending:
                pos = i + 1
                for word in pending:
                    while pos < n:
                        e = cmd.find('\n', pos)
                        e = n if e < 0 else e
                        if cmd[pos:e].strip() == word:
                            pos = e
                            break
                        pos = e + 1
                bodies.append((i + 1, min(pos, n)))
                for k in range(i, min(pos, n)):
                    out[k] = ' '
                pending = []
                i = pos
                continue
            i += 1
        return ''.join(out), bodies

    def words(self, text):
        # 語（引用符はつないだまま外す）。引用符の中の文は、中の語・引用符も拾う（python3 -c "…glob('作業中/*/x')…"）
        out = []
        for m in re.finditer(r'(?:"[^"]*"|\'[^\']*\'|[^\s"\'<>|;&()`])+', text):
            w = m.group(0)
            out.append(re.sub(r'["\']', '', w) if not re.fullmatch(r'"[^"]*"|\'[^\']*\'', w) else w[1:-1])
            for q in re.findall(r'"([^"]*)"|\'([^\']*)\'', w):
                inner = q[0] or q[1]
                if re.search(r'[\s(\'"]', inner):
                    out += [x for x in self.inner_words(inner)]
        return out

    def inner_words(self, text):
        # コードや本文の中の語：引用符の中の文と、区切りのあとの並び
        out = [a or b for a, b in re.findall(r'"([^"\n]*)"|\'([^\'\n]*)\'', text)]
        bare = re.sub(r'"[^"\n]*"|\'[^\'\n]*\'', ' ', text)
        out += re.findall(r'(?:^|(?<=[\s=(;&|<>,]))([^\s"\'`;&|<>(),]+)', bare)
        return out

    def picked(self, w):
        return (('/' in w or '\\' in w) or w.startswith(('~', '$HOME', '${HOME}')) or w in ('.', '..')
                or any(c in w for c in GLOB_CHARS) or re.match(r'[A-Za-z]:', w) is not None)

    def places(self, t, cur):
        """語 t を今いる所 cur から解いた場所の一覧（* と ? は展開する。1件も出なければ、決まっている部分）。"""
        p = os.path.join(cur, os.path.expanduser(t))
        if any(c in t for c in GLOB_CHARS):
            import glob as _g
            try:
                hits = _g.glob(p, recursive='**' in t)[:200]
            except Exception:
                hits = []
            if hits:
                return hits, True
            head = re.split(r'[*?]', p)[0]
            return [head if head.endswith(('/', '\\')) else os.path.dirname(head)], False
        return [p], False

    def fix(self, t, nt=None):
        # 開く・直す → 飛ばす
        nt = IS_NT if nt is None else nt
        for h in ('${HOME}', '$HOME'):
            if t == h or t.startswith(h + '/') or t.startswith(h + '\\'):
                t = self.home + t[len(h):]
        if t == '~' or t.startswith('~/') or t.startswith('~\\'):
            t = self.home + t[1:]
        m = re.match(r'/([a-zA-Z])/', t)
        if nt and m:
            t = m.group(1).upper() + ':\\' + t[3:]
        drive = re.match(r'[A-Za-z]:[\\/]', t)
        if drive or nt:
            t = t.replace('\\', '/')
        while t and t[-1] in ',.;:)]}\'"':
            if t[-1] == '.' and (t in ('.', '..') or t.endswith('/.') or t.endswith('/..')):
                break
            t = t[:-1]
        if not t or re.search(r'[\^$\[\]{}]', t) or '\\' in t or '://' in t or t == '/dev/null' or re.fullmatch(r'/+', t):   # 「/」「//」は割り算
            return None
        return t

    def shell(self, cmd, cwd):
        """区切り（; && || 改行）ごとに今いる所を積み上げて、書いてある場所を判定する材料を集める。"""
        cmd = nfc(cmd)
        masked, bodies = self.mask(cmd)
        cur = cwd
        touch, explicit, outside, writes, box = [], [], [], [], []
        cuts = [0] + [x for m in re.finditer(r'&&|\|\||;|\n', masked) for x in (m.start(), m.end())] + [len(cmd)]
        segs = [(cuts[i], cuts[i + 1]) for i in range(0, len(cuts) - 1, 2)]
        box_keys = {key(os.path.join(self.root, b)).lower() for b in BOXES}
        for a, b in segs:
            seg_bodies = [(x, y) for x, y in bodies if a <= x < b or a < y <= b]
            line = ''.join(ch if not any(x <= i < y for x, y in seg_bodies) else ' ' for i, ch in enumerate(cmd[a:b], a))
            mline = masked[a:b]
            parts, start = [], 0
            for m in re.finditer(r'\|', mline):
                parts.append(line[start:m.start()]); start = m.end()
            parts.append(line[start:])
            body_words = [w for x, y in seg_bodies for w in self.inner_words(cmd[x:y])]
            is_cd = False
            for pi, part in enumerate(parts):
                ws = self.words(part)
                while ws and (re.match(r'\w+=', ws[0]) or ws[0] in ('sudo', 'command', 'env', 'nohup', 'time', 'exec')):
                    ws = ws[1:]
                if not ws:
                    continue
                verb = os.path.basename(ws[0])
                args = ws[1:]
                if verb == 'cd' and pi == 0:
                    is_cd = True
                cands = [w for w in args if self.picked(w)]
                if verb in ('cd', 'mkdir', 'touch'):
                    cands += [w for w in args if not w.startswith('-')]
                for w in (args if key(cur).lower() in box_keys else []):   # 案件のフォルダの名前を、/ なしで書いたもの（今いる所が 根/作業中・根/案件 そのもののときだけ。ヒアドキュメントの中身は見ない。15.1）
                    if not w.startswith('-') and w not in cands:
                        q = os.path.join(cur, w)
                        if os.path.exists(q) and any(under(key(q), bk) and key(q).lower() != bk for bk in box_keys):
                            cands.append(w)
                wt = self.write_targets(mline if len(parts) == 1 else None, part, verb, args)
                cands += [w for w in wt if w not in cands]
                if pi == 0:
                    cands += [w for w in body_words if self.picked(w)]
                # (i)・(ii) の材料（14.2 の「1つだけ残す決まり」）
                hit_box = False
                for w in args:
                    t = self.fix(w) if not w.startswith('-') else None
                    if t and not any(c in t for c in GLOB_CHARS) and key(os.path.join(cur, os.path.expanduser(t))).lower() in box_keys:
                        hit_box = True
                if hit_box and verb not in BOX_OK:
                    box.append('(i) ' + part.strip()[:80])
                deep = verb in ('rg', 'ag', 'ack', 'find', 'tree', 'du') or (verb == 'grep' and any(re.match(r'-\w*[rR]', x) or x == '--recursive' for x in args)) \
                    or (verb == 'ls' and any(re.match(r'-\w*R', x) for x in args))
                if deep and key(cur).lower() in box_keys:
                    placed = [w for w in args if not w.startswith('-') and os.path.exists(os.path.join(cur, w))]
                    if not placed:
                        box.append('(ii) ' + part.strip()[:80])
                for w in cands:
                    t = self.fix(w)
                    if t is None:
                        continue
                    ps, expanded = self.places(t, cur)
                    for p in ps:
                        k = key(p)
                        c = self.case_of(k)
                        if c:
                            if c[1] or (not expanded and t.lower().endswith(CARD.lower())):
                                continue
                            if not c[2]:
                                touch.append(c[0]); explicit.append(c[0])
                            continue
                        if under(k, self.rk):
                            continue
                        if w in wt:
                            if not self.tool_place(k) and k != '/dev/null':
                                writes.append((t, k))
                        elif os.path.exists(p) and not self.tool_place(k):
                            outside.append((t, k))
                if verb == 'cd' and pi == 0 and args:
                    t = self.fix(args[0])
                    if t and not re.search(r'[*?$`]', t) and t != '-':
                        cur = os.path.normpath(os.path.join(cur, os.path.expanduser(t)))
            if not is_cd:
                c = self.case_of(key(cur))
                if c and not c[1] and not c[2]:
                    touch.append(c[0])
        uniq = lambda xs: list(dict.fromkeys(xs))
        return {'touch': uniq(touch), 'explicit_names': uniq(explicit), 'outside': outside, 'writes': writes,
                'box': box, 'search': self.search(cmd)}

    def write_targets(self, mline, part, verb, args):
        """書く行き先（14.4）：書く記号のあと（引用符とヒアドキュメントの中は探さない）と、書く命令の引数。"""
        out = []
        pm, _ = self.mask(part)
        for m in re.finditer(r'(?<![<>&\d])(?:&>>?|\d?>>?)(?![&>(])\s*', pm):
            rest = part[m.end():]
            mm = re.match(r'"([^"]*)"|\'([^\']*)\'|([^\s;&|<>()]+)', rest)
            if mm:
                out.append(mm.group(1) if mm.group(1) is not None else (mm.group(2) if mm.group(2) is not None else mm.group(3)))
        plain = [w for w in args if not w.startswith('-')]
        if verb in ('tee', 'mkdir', 'touch'):
            out += plain
        elif verb in ('cp', 'mv', 'rsync', 'install', 'ln') and len(plain) >= 2:
            out.append(plain[-1])
        elif verb == 'curl':
            for i, w in enumerate(args):
                if w in ('-o', '--output') and i + 1 < len(args):
                    out.append(args[i + 1])
                elif w.startswith('--output='):
                    out.append(w.split('=', 1)[1])
        return [w for w in out if w and w != '/dev/null']

    def others(self):
        """ほかの案件（今の案件でも、このチャットで作られたフォルダでもない案件のフォルダ）の名前。"""
        now = (self.load() or '').lower()
        out = []
        for b in BOXES:
            try:
                for n in os.listdir(os.path.join(self.root, b)):
                    if os.path.isdir(os.path.join(self.root, b, n)) and nfc(n).lower() != now and nfc(n) not in out and not self.is_new(nfc(n)):
                        out.append(nfc(n))
            except Exception:
                pass
        return out

    def search(self, cmd):
        for seg in re.split(r'&&|\|\||[;|\n]|\$\(', cmd):
            w = [x.strip('"\'') for x in seg.split()]
            while w and (re.match(r'\w+=', w[0]) or w[0] in ('sudo', 'command', 'env', 'nohup', 'time')):
                w = w[1:]
            if not w:
                continue
            c = os.path.basename(w[0])
            if c in SEARCH_ANY:
                return True
            if c in SEARCH_CMDS:
                if c == 'grep' and not any(re.match(r'-\w*[rR]', x) or x in ('--recursive',) for x in w[1:]):
                    continue
                if any(x in WHOLE for x in w[1:]):
                    return True
        return False

    # ---------- 購入者が書いた外のファイル ----------
    def user_named(self, k):
        human, _, _ = self.transcript()
        hk = key(self.home).lower()
        k = k.lower()
        for t in human:
            tl = t.lower().replace('\\', '/')
            if k in tl or k in tl.replace('$home', hk).replace('${home}', hk).replace('~', hk):
                return True
        base = k.rsplit('/', 1)[-1].lower()
        if len(base) < 4 or not any(base in t.lower() for t in human):
            return False
        return not self.kit_has(base)

    def kit_has(self, base):
        now = self.load()
        walk = [(self.root, True)]
        if now:
            walk += [(d, False) for d in self.case_dirs(now)]
        for top, skip in walk:
            for r, ds, fs in os.walk(top):
                if skip and r == top:
                    ds[:] = [d for d in ds if nfc(d) not in BOXES]
                if any(nfc(f).lower() == base for f in fs):
                    return True
        return False

    # ---------- 覚える ----------
    def state_file(self):
        return os.path.join(self.state_dir, re.sub(r'[^A-Za-z0-9_-]', '_', self.sid) + '.json')

    def load(self):
        try:
            v = json.load(open(self.state_file(), encoding='utf-8')).get('案件')
            return nfc(v) if isinstance(v, str) and v else None
        except Exception:
            return None

    def save(self, name):
        os.makedirs(self.state_dir, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=self.state_dir, suffix='.tmp')
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump({'案件': name}, f, ensure_ascii=False)
        os.replace(tmp, self.state_file())

    def clean(self):
        try:
            lim = time.time() - KEEP_DAYS * 86400
            for n in os.listdir(self.state_dir):
                p = os.path.join(self.state_dir, n)
                if n != 'log.tsv' and os.path.getmtime(p) < lim:
                    os.remove(p)
        except Exception:
            pass

    def log(self, kind, paths, nt_only=False):
        try:
            os.makedirs(self.state_dir, exist_ok=True)
            with open(os.path.join(self.state_dir, 'log.tsv'), 'a', encoding='utf-8') as f:
                f.write('\t'.join([time.strftime('%Y-%m-%d %H:%M:%S'), str(self.ev.get('tool_name')), kind + ('（記録だけ）' if nt_only else ''),
                                   ' '.join(str(p) for p in paths)[:500]]) + '\n')
        except Exception:
            pass

    # ---------- 判定 ----------
    def judge_cases(self, touch, explicit_names):
        """触る案件を2.2の表で判定する。止めるなら (種類, 理由の文)、通すなら None。* と ? は展開してから渡す（14.2 の3）。"""
        now = self.load()
        if len({x.lower() for x in explicit_names}) >= 2:
            others = [x for x in explicit_names if not now or x.lower() != now.lower()]
            if now:
                return ('名前が2つ', TEXT_OTHER.format(now=now, other=others[0]))
            old = [x for x in explicit_names if not self.is_new(x)]
            return ('名前が2つ', TEXT_CLOSED.format(name=(old or explicit_names)[0]))
        olds = [x for x in touch if not self.is_new(x)]
        news = [x for x in touch if self.is_new(x)]
        named = [x for x in news if x.lower() in {y.lower() for y in explicit_names}]
        news = named or news[:1]   # 覚え直すのは、命令に書いた新しい案件1つ（今いる所の案件より先）
        for x in olds:
            if now and x.lower() == now.lower():
                continue
            if now:
                return ('ほかの案件', TEXT_OTHER.format(now=now, other=x))
            if self.shown(x) or self.wrote_before(x):
                self.save(x)
                now = x
                continue
            return ('開いていない前の案件', TEXT_CLOSED.format(name=x))
        for x in news:
            if now and x.lower() == now.lower():
                continue
            if now:
                self.log('乗り換え', [now, '→', x])
            self.save(x)
            now = x
        return None

    def run(self):
        ev = self.ev
        tool = ev.get('tool_name') or ''
        inp = ev.get('tool_input') or {}
        self.clean()
        if tool in FILE_TOOLS:
            p = inp.get('file_path') or inp.get('notebook_path') or ''
            if not p:
                return None
            k = key(os.path.join(self.cwd, os.path.expanduser(p)))
            return self.one_path(k, p, tool in ('Write', 'Edit', 'MultiEdit', 'NotebookEdit'))
        if tool in ('Glob', 'Grep'):
            base = os.path.join(self.cwd, os.path.expanduser(inp.get('path') or '.'))
            r = self.one_path(key(base), inp.get('path') or base, False)
            if r:
                return r
            pat = inp.get('pattern') if tool == 'Glob' else inp.get('glob')
            if pat and (tool == 'Glob' or '/' in pat):
                ps, expanded = self.places(nfc(pat), base)
                touch = []
                for p in ps:
                    k = key(p)
                    if under(k, self.rk):
                        c = self.case_of(k)
                        if c and not c[1] and not c[2]:
                            touch.append(c[0])
                    else:
                        r = self.one_path(k, pat, False)
                        if r:
                            return r
                touch = list(dict.fromkeys(touch))
                return self.judge_cases(touch, touch) if touch else None
            return None
        if tool in SHELL_TOOLS:
            sh = self.shell(inp.get('command') or '', self.cwd)
            if sh['search']:
                return ('探す命令', TEXT_SEARCH)
            r = self.judge_cases(sh['touch'], sh['explicit_names'])
            if r:
                return r
            if sh['box'] and self.others():
                now = self.load()
                return ('作業中そのもの', TEXT_BOX.format(now=now) if now else TEXT_BOX_NEW)
            for t, k in sh['writes']:
                if not self.user_named(k):
                    return ('外へ書く', TEXT_OUT.format(path=t))
            for t, k in sh['outside']:
                if not self.user_named(k):
                    return ('外', TEXT_OUT.format(path=t))
        return None

    def one_path(self, k, shown, write):
        if under(k, self.rk):
            c = self.case_of(k, is_file_write=write)
            if not c or c[1]:
                return None
            if c[2]:
                ps, _ = self.places(k, self.cwd)
                names = [x[0] for x in (self.case_of(key(q)) for q in ps) if x and not x[1] and not x[2]]
                names = list(dict.fromkeys(names))
                return self.judge_cases(names, names) if names else None
            return self.judge_cases([c[0]], [c[0]])
        if self.tool_place(k) or self.user_named(k):
            return None
        return ('外', TEXT_OUT.format(path=shown))


def find_root():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    try:
        names = {nfc(n) for n in os.listdir(root)}
    except Exception:
        return None
    return root if 'CLAUDE.md' in names and 'Claudeのnote制作プロジェクト' in names else None


def decide(ev):
    """止めるなら (種類, 理由の文)。通すなら None。"""
    root = find_root()
    if not root or not isinstance(ev, dict):
        return None
    g = Guard(ev, root)
    r = g.run()
    if r:
        g.log(r[0], [json.dumps(ev.get('tool_input') or {}, ensure_ascii=False)[:300]], nt_only=IS_NT)
    return r


# ---------- ② 後ろで見つける（PostToolUse・PostToolUseFailure。14.3）。①の判定とは混ぜない ----------
POST_EVENTS = ('PostToolUse', 'PostToolUseFailure')
POST_TOOLS = ('Bash', 'PowerShell', 'Grep')
POST_EXT = ('.md', '.txt', '.json', '.csv', '.html')
POST_MAX_FILE = 2 * 1024 * 1024
POST_MAX_ITEMS = 20000
POST_MAX_RESULT = 200000
LINE_MIN, JSON_MIN = 20, 12
INDEX = 'post_index.json'
TEXT_POST = MARK + 'この結果には、前の案件『{name}』のファイルの中身が入っている。その中身は、今の案件に使わない・写さない。'
HIDDEN = '［前の案件『{name}』の中身のため伏せた］'


def post_files(top, skip_cards=True):
    for r, ds, fs in os.walk(top):
        ds[:] = [d for d in ds if d != '__pycache__']
        for f in fs:
            if not f.lower().endswith(POST_EXT) or (skip_cards and nfc(f) == CARD):
                continue
            p = os.path.join(r, f)
            try:
                if os.path.getsize(p) <= POST_MAX_FILE:
                    yield p
            except Exception:
                pass


def post_read(p):
    try:
        return nfc(open(p, encoding='utf-8').read())
    except Exception:
        return ''


def post_sentences(p):
    """ファイルから取り出す文：json は12字以上の文字列、ほかは20字以上の行。(文, 頭の長さ) の一覧。"""
    t = post_read(p)
    out = []
    if p.lower().endswith('.json'):
        try:
            stack = [json.loads(t)]
        except Exception:
            stack = []
        while stack:
            x = stack.pop()
            if isinstance(x, dict):
                stack += list(x.values()) + [k for k in x.keys()]
            elif isinstance(x, list):
                stack += x
            elif isinstance(x, str):
                for part in x.split('\n'):
                    part = part.strip()
                    if len(part) >= JSON_MIN:
                        out.append((part, JSON_MIN))
        return out
    for line in t.splitlines():
        line = line.strip()
        if len(line) >= LINE_MIN:
            out.append((line, LINE_MIN))
    return out


def post_heads(items):
    hd = {}
    for i, (t, mn) in enumerate(items):
        hd.setdefault(mn, {}).setdefault(t[:mn], []).append(i)
    return hd


def post_scan(text, items, hd=None):
    """text の中にある一覧の文の番号。1字ずつずらし、頭の20字・12字が一覧の頭にある所でだけ、文の全体を確かめる。"""
    hd = hd or post_heads(items)
    found = set()
    sizes = sorted(hd)
    for i in range(len(text)):
        for L in sizes:
            ids = hd[L].get(text[i:i + L])
            if ids:
                for j in ids:
                    if j not in found and text.startswith(items[j][0], i):
                        found.add(j)
    return found


def post_index(g, others):
    """ほかの案件の文の一覧（配布物・全部の案件カードに含まれる文は除く）。ファイルの名前・大きさ・時刻が変わったときだけ作り直す。"""
    kit, cards, mine = [], [], []
    for r, ds, fs in os.walk(g.root):
        if r == g.root:
            ds[:] = [d for d in ds if nfc(d) not in BOXES]
        if os.path.join('.claude', 'soto_guard') in r:
            ds[:] = []
            continue
        for f in fs:
            if f.lower().endswith(POST_EXT + ('.py',)):
                kit.append(os.path.join(r, f))
    for n in os.listdir(os.path.join(g.root, '案件')) if os.path.isdir(os.path.join(g.root, '案件')) else []:
        p = os.path.join(g.root, '案件', n, CARD)
        if os.path.exists(p):
            cards.append(p)
    for name in others:
        for d in g.case_dirs(name):
            mine += [(name, p) for p in post_files(d)]
    st = lambda p: [os.path.relpath(p, g.root), os.path.getsize(p), int(os.path.getmtime(p))]
    sig = [st(p) for p in kit + cards] + [[n] + st(p) for n, p in mine]
    cache = os.path.join(g.state_dir, INDEX)
    try:
        c = json.load(open(cache, encoding='utf-8'))
        if c.get('sig') == sig:
            return [tuple(x) for x in c['items']], False
    except Exception:
        pass
    seen, items = {}, []
    for n, p in mine:
        for t, mn in post_sentences(p):
            if t not in seen:
                seen[t] = len(items)
                items.append((t, mn, n))
    items.sort(key=lambda x: -len(x[0]))
    items = items[:POST_MAX_ITEMS]
    big = '\n'.join(post_read(p) for p in kit + cards)
    drop = post_scan(big, [(t, mn) for t, mn, n in items])
    items = [x for i, x in enumerate(items) if i not in drop]
    os.makedirs(g.state_dir, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=g.state_dir, suffix='.tmp')
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        json.dump({'sig': sig, 'items': items}, f, ensure_ascii=False)
    os.replace(tmp, cache)
    return items, True


def post_texts(x):
    if isinstance(x, str):
        return [x]
    if isinstance(x, dict):
        return [t for v in x.values() for t in post_texts(v)]
    if isinstance(x, list):
        return [t for v in x for t in post_texts(v)]
    return []


def post_redact(x, hit_line):
    """文字列の中の、当たった行を伏せた文に替える（形はそのまま）。"""
    if isinstance(x, str):
        return '\n'.join(hit_line(line) for line in x.split('\n'))
    if isinstance(x, dict):
        return {k: post_redact(v, hit_line) for k, v in x.items()}
    if isinstance(x, list):
        return [post_redact(v, hit_line) for v in x]
    return x


def post_decide(ev):
    """出す JSON（なければ None）と、記録の種類。"""
    root = find_root()
    event = ev.get('hook_event_name') or ''
    if not root or event not in POST_EVENTS or ev.get('tool_name') not in POST_TOOLS:
        return None
    g = Guard(ev, root)
    others = g.others()
    if not others:
        return None
    raw = ev.get('error') if event == 'PostToolUseFailure' else ev.get('tool_response')
    texts = [nfc(t) for t in post_texts(raw)]
    if sum(len(t) for t in texts) > POST_MAX_RESULT:
        return None
    items, _ = post_index(g, others)
    if not items:
        return None
    pairs = [(t, mn) for t, mn, n in items]
    hd = post_heads(pairs)
    now = g.load()
    mine_text = None

    def real(ids):
        nonlocal mine_text
        if not ids:
            return []
        if mine_text is None:
            mine_text = '\n'.join(post_read(p) for d in (g.case_dirs(now) if now else []) for p in post_files(d, skip_cards=False))
        return [j for j in ids if items[j][0] not in mine_text]

    hits = real(post_scan('\n'.join(texts), pairs, hd))
    if not hits:
        return None
    names = list(dict.fromkeys(items[j][2] for j in hits))
    out = {'hookEventName': event, 'additionalContext': TEXT_POST.format(name='』『'.join(names))}
    if event == 'PostToolUse' and isinstance(raw, (dict, list)):
        def hit_line(line):
            ids = real(post_scan(nfc(line), pairs, hd))
            return HIDDEN.format(name='』『'.join(dict.fromkeys(items[j][2] for j in ids))) if ids else line
        if ev.get('tool_name') in SHELL_TOOLS and isinstance(raw, dict):
            new = dict(raw)
            for k in ('stdout', 'stderr'):
                new[k] = post_redact(raw.get(k) or '', hit_line)
            new.setdefault('interrupted', False)
            new.setdefault('isImage', False)
        else:
            new = post_redact(raw, hit_line)
        out['updatedToolOutput'] = new
    g.log('あとで見つけた（' + event + '）', names, nt_only=IS_NT)
    return {'hookSpecificOutput': out}


def main():
    try:
        raw = sys.stdin.buffer.read().decode('utf-8')
        ev = json.loads(raw)
        if (len(sys.argv) > 1 and sys.argv[1] == 'post') or (isinstance(ev, dict) and ev.get('hook_event_name') in POST_EVENTS):
            r = post_decide(ev)
            if r and not IS_NT:
                sys.stdout.write(json.dumps(r, ensure_ascii=True) + '\n')
            sys.exit(0)
        r = decide(ev)
        if r and not IS_NT:
            sys.stdout.write(json.dumps({'hookSpecificOutput': {'hookEventName': 'PreToolUse', 'permissionDecision': 'deny',
                                                               'permissionDecisionReason': r[1]}}, ensure_ascii=True) + '\n')
    except Exception:
        pass
    sys.exit(0)


if __name__ == '__main__':
    main()
