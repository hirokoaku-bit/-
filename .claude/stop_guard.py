"""Claude Codeで、回答を終える直前に動く仕掛け（.claude/settings.json の Stop）。
本文・セールスレターの工程で、最後の検査（run_text_checks）が通る前に回答を終えようとしたときだけ、続けさせる。
止めるのは、次の全部に当たるときだけ。1つでも外れたら、何もせずに通す。読めない・壊れている・想定外の形も、全部通す。
動くたびに、作業フォルダの stop_guard.log に、時刻・戻したか通したか・通した理由を1行足す。印がないときは、キットの根と、作業中の案件のフォルダ（このチャットの記録に名前の出るもの）に足す。
1. 作業フォルダに open_work.json があり、開いていて、「聞く」の印がない（印は note_check.py が付け、最後の検査が通ったら「閉じた」と書く。消さない）。
2. このチャットの記録に、その open_work.json の合言葉がある（このチャットが、その工程の検査を動かしている）。
3. 検査が最後に動いてから6時間以内。過ぎていれば「閉じた」と書いて通す。
4. 購入者の最後の発言が、進める合図（番号か、進めて・続けて・お願いします・はい・OK・ください と、その組み合わせ。助詞・句読点は許す。空白と記号を除いて12字まで）。
5. 前に戻してから検査が1回以上動いている。1つの工程で戻すのは6回まで。
"""
import json, os, re, sys, time

LIMIT_HOURS = 6
MAX_BACK = 6
BACK_TEXT = '本文の最後の検査がまだ通っていない。画面に進み具合を書かず、このまま道具で続きを直す'
MARK = 'open_work.json'
LOG = 'stop_guard.log'
GO_WORDS = r'(?:[0-9]+|進めて|すすめて|続けて|つづけて|お願いします|おねがいします|はい|OK|ください|下さい)'
GO = re.compile(r'(?:' + GO_WORDS + r'|[でをにはもとねよ])+')
FEEDBACK = ('Stop hook feedback', BACK_TEXT)


def _texts(content):
    if isinstance(content, str):
        return [content]
    if isinstance(content, list):
        if any(isinstance(c, dict) and c.get('type') == 'tool_result' for c in content):
            return None
        return [c.get('text', '') for c in content if isinstance(c, dict) and c.get('type') == 'text']
    return None


def last_words(lines):
    # 購入者の最後の発言（道具の結果・仕掛けが戻した文・内部の知らせは除く）。
    for line in reversed(lines):
        try:
            e = json.loads(line)
        except Exception:
            continue
        if not isinstance(e, dict) or e.get('type') != 'user' or e.get('isMeta'):
            continue
        msg = e.get('message') or {}
        texts = _texts(msg.get('content'))
        if not texts:
            continue
        text = '\n'.join(texts).strip()
        if not text or any(f in text for f in FEEDBACK) or text.startswith('<'):
            continue
        return text
    return None


def is_go(text):
    import unicodedata
    t = re.sub(r'[\s。、，．,.！？!?「」『』（）()・…〜~\-]', '', unicodedata.normalize('NFKC', text or ''))
    t = re.sub(r'(?i)ok', 'OK', t)
    return 0 < len(t) <= 12 and bool(GO.fullmatch(t)) and bool(re.search(GO_WORDS, t))


def marks(root):
    out = []
    root = os.path.abspath(root)
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if not x.startswith('.') and x != 'node_modules']
        if d[len(root):].count(os.sep) >= 5:
            dirs[:] = []
        if MARK in files:
            out.append(os.path.join(d, MARK))
    return out


def note(folder, did, why=''):
    # 動くたびに、作業フォルダの stop_guard.log に1行足す（時刻・戻したか通したか・通した理由）。
    try:
        with open(os.path.join(folder, LOG), 'a', encoding='utf-8') as f:
            f.write(time.strftime('%Y-%m-%d %H:%M:%S') + '\t' + did + ('\t' + why if why else '') + '\n')
    except Exception:
        pass


def save(p, w):
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(w, f, ensure_ascii=False)


def main():
    data = json.loads(sys.stdin.read() or '{}')
    root = os.environ.get('CLAUDE_PROJECT_DIR') or data.get('cwd') or os.getcwd()
    path = data.get('transcript_path')
    found = []
    for p in marks(root):
        try:
            with open(p, encoding='utf-8') as f:
                w = json.load(f)
        except Exception:
            continue
        if isinstance(w, dict) and w.get('合言葉'):
            found.append((float(w.get('進んだ') or 0), p, w))
    record = ''
    if path and os.path.exists(path):
        with open(path, encoding='utf-8', errors='ignore') as f:
            record = f.read()
    if not found:
        note(root, '通した', '印なし')
        # 作業中の案件のフォルダ（このチャットの記録に名前の出るもののうち、いちばん新しく書き換わったもの）にも同じ行を足す。note_check.py の body_step が、フックのある所かをこの行で見る（2026-11-30 設計_途中で止めない 7.1）。案件のフォルダがまだないときは何もしない
        box = os.path.join(os.path.abspath(root), '作業中')
        try:
            cases = [os.path.join(box, x) for x in os.listdir(box) if os.path.isdir(os.path.join(box, x)) and not x.startswith('.')]
        except Exception:
            cases = []
        import unicodedata
        rec = unicodedata.normalize('NFC', record)
        names = lambda c: (unicodedata.normalize('NFC', os.path.basename(c)), json.dumps(unicodedata.normalize('NFC', os.path.basename(c)))[1:-1])   # 記録の書き方（そのまま／\\u の形）のどちらでも
        cases = [c for c in cases if any(x in rec for x in names(c))]
        if cases:
            note(max(cases, key=os.path.getmtime), '通した', '印なし')
        return
    mine = [x for x in found if x[2]['合言葉'] in record]
    if not mine:
        _, p, w = max(found, key=lambda x: x[0])
        note(os.path.dirname(p), '通した', '閉じている' if w.get('状態') == '閉じた' else '合言葉が記録にない')
        return
    _, p, w = max(mine, key=lambda x: x[0])
    folder = os.path.dirname(p)
    if w.get('状態') == '閉じた':
        note(folder, '通した', '閉じている')
        return
    if time.time() - float(w.get('進んだ') or 0) > LIMIT_HOURS * 3600:
        w.update({'状態': '閉じた', '閉じた': time.time()})
        save(p, w)
        note(folder, '通した', '期限')
        return
    if w.get('聞く'):
        note(folder, '通した', '聞くの印')
        return
    if not is_go(last_words(record.splitlines())):
        note(folder, '通した', '最後の発言が合図でない')
        return
    back = int(w.get('戻した回数') or 0)
    if back >= MAX_BACK or w.get('戻した時の進み') == w.get('進み'):
        note(folder, '通した', '上限')
        return
    w['戻した回数'] = back + 1
    w['戻した時の進み'] = w.get('進み')
    save(p, w)
    note(folder, '戻した', f'{back + 1}回目')
    sys.stdout.write(json.dumps({'decision': 'block', 'reason': BACK_TEXT}, ensure_ascii=False))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
