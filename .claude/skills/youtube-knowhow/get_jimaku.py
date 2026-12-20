"""YouTubeを検索して、動画の日本語字幕（自動字幕を含む）を文字にして保存する。

使い方：python3 get_jimaku.py 作業中/［案件名］/YouTube字幕 "検索語" [本数（既定3）] [1年以内|問わない（既定1年以内）]
  1年以内：AI・ビジネス系と投資・資産形成。公開から1年以内の動画だけを、再生数の多い順に取る
  問わない：ほかのジャンル。公開時期を問わず、字幕の長い（話している中身の多い）順に取る

保存するもの：
  ［保存先］/［動画ID］.txt   1行目に題名、続けてチャンネル・公開日・検索語、空行のあとに字幕の全文
  ［保存先］/一覧.json         取れた動画の題名・チャンネル・公開日・検索語・ファイル名（同じ動画は2回取らない）

出すもの（JSON）：{"saved": [...], "skipped": 数, "error": 文字列 or なし}
yt-dlp が無ければ "error": "yt-dlpがない" を出して止まる（SKILL.mdの手順1）。
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

MAX_AGE_DAYS = 365      # AI・ビジネス系と投資・資産形成は古い動画のやり方・制度が今は使えないことが多い。公開日が取れない動画も入れない
SEARCH_RESULTS = 15     # 検索で見る候補の数
MIN_SEC, MAX_SEC = 180, 5400
MIN_CHARS = 500         # これより短い字幕は中身が薄いので使わない


def ytdlp():
    if shutil.which("yt-dlp"):
        return ["yt-dlp"]
    if subprocess.run([sys.executable, "-m", "yt_dlp", "--version"], capture_output=True).returncode == 0:
        return [sys.executable, "-m", "yt_dlp"]
    return None


def search(cmd, query):
    """検索の結果。yt-dlpが失敗・時間切れならNone（0件とは分ける）。"""
    try:
        out = subprocess.run(cmd + ["--extractor-args", "youtube:lang=ja", "--flat-playlist", "--print",
                                    "%(id)s\t%(view_count)s\t%(duration)s\t%(channel)s\t%(title)s",
                                    f"ytsearch{SEARCH_RESULTS}:{query}"],
                             capture_output=True, text=True, timeout=180)
    except subprocess.TimeoutExpired:
        return None
    if out.returncode != 0 and not out.stdout.strip():
        return None
    num = lambda s: int(float(s)) if s not in ("NA", "None", "") else 0  # noqa: E731
    videos = []
    for line in out.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) >= 5:
            vid, views, duration, channel, title = parts[:5]
            videos.append({"id": vid, "views": num(views), "duration": num(duration), "channel": channel, "title": title})
    return videos


def vtt_to_text(raw):
    out = []
    for line in raw.split("\n"):
        if not line or "-->" in line or line.startswith(("WEBVTT", "Kind:", "Language:")) or re.fullmatch(r"\d+", line):
            continue
        line = re.sub(r"<[^>]+>|\[[^\]]*\]", "", line).strip()  # タグと［音楽］などの効果音の表記
        if line and (not out or out[-1] != line):
            out.append(line)
    return "".join(out)


def transcript(cmd, vid):
    """日本語字幕と公開日。字幕が無ければNone。"""
    with tempfile.TemporaryDirectory(prefix="yt-sub-") as temp:
        try:
            subprocess.run(cmd + ["--extractor-args", "youtube:lang=ja", "--skip-download", "--write-auto-subs", "--write-subs",
                                  "--write-info-json", "--sub-langs", "ja,ja-orig", "--sub-format", "vtt",
                                  "-o", f"{temp}/%(id)s.%(ext)s", "--", vid],
                           capture_output=True, text=True, timeout=300)
        except subprocess.TimeoutExpired:  # この動画だけ飛ばして次の候補へ
            return None
        subs = sorted(Path(temp).glob("*.vtt"))
        if not subs:
            return None
        info = next(Path(temp).glob("*.info.json"), None)
        d = (json.loads(info.read_text(encoding='utf-8')) if info else {}).get("upload_date") or ""
        return {"text": vtt_to_text(subs[0].read_text(errors="ignore")),
                "published": f"{d[:4]}-{d[4:6]}-{d[6:]}" if len(d) == 8 else ""}


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    folder, query = Path(sys.argv[1]), sys.argv[2]
    want = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    recent = (sys.argv[4] if len(sys.argv) > 4 else "1年以内") != "問わない"
    cmd = ytdlp()
    if not cmd:
        print(json.dumps({"saved": [], "skipped": 0, "error": "yt-dlpがない"}, ensure_ascii=False))
        return
    folder.mkdir(parents=True, exist_ok=True)
    index_path = folder / "一覧.json"
    index = json.loads(index_path.read_text(encoding='utf-8')) if index_path.exists() else []
    have = {v["file"].removesuffix(".txt") for v in index}
    cutoff = (date.today() - timedelta(days=MAX_AGE_DAYS)).isoformat()
    found = search(cmd, query)
    if found is None:
        print(json.dumps({"saved": [], "skipped": 0, "error": "検索に失敗した"}, ensure_ascii=False))
        return
    cands = [v for v in found if v["id"] not in have and MIN_SEC <= v["duration"] <= MAX_SEC]
    saved, skipped, got = [], 0, []
    for v in sorted(cands, key=lambda v: -v["views"]):
        if len(got) >= (want if recent else want * 3):  # 時期を問わないときは、長さで比べる候補を多めに取る
            break
        tr = transcript(cmd, v["id"])
        if not tr or len(tr["text"]) < MIN_CHARS or (recent and (not tr["published"] or tr["published"] < cutoff)):
            skipped += 1
            continue
        got.append((v, tr))
    if not recent:  # 時期を問わないジャンルは、話している中身の多い順に選ぶ
        got.sort(key=lambda g: -len(g[1]["text"]))
    for v, tr in got[:want]:
        name = f"{v['id']}.txt"
        (folder / name).write_text(f"# {v['title']}\n\n- チャンネル：{v['channel']}\n- 公開日：{tr['published']}\n"
                                   f"- 検索語：{query}\n\n{tr['text']}\n", encoding="utf-8")
        row = {"title": v["title"], "channel": v["channel"], "published": tr["published"], "query": query, "file": name}
        index.append(row)
        saved.append(row)
    index_path.write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"saved": saved, "skipped": skipped}, ensure_ascii=False))


if __name__ == "__main__":
    main()
