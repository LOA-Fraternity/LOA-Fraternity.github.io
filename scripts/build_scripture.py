#!/usr/bin/env python3
"""Build docs/data/scripture.json: 366 verses (index 0 = Jan 1) from the Douay-Rheims Bible.
Usage: python3 scripts/build_scripture.py [path/to/pg1581.txt]
Source: Project Gutenberg ebook 1581, https://www.gutenberg.org/cache/epub/1581/pg1581.txt
(downloaded automatically if no file is given). References use the book's own names and
numbering (Psalms follow the Vulgate count, so Psalm 22 is the "Lord is my shepherd" psalm).
To swap a verse: change its line in REFS below, then run this script again."""
import sys, re, json, pathlib, urllib.request

OUT = pathlib.Path(__file__).resolve().parent.parent / "docs/data/scripture.json"
URL = "https://www.gutenberg.org/cache/epub/1581/pg1581.txt"

REFS = """
Isaias 9:6 | Psalms 22:4 | Proverbs 3:5-6 | John 3:16 | Philippians 4:13 | Jeremias 29:11 | Romans 8:28 | Matthew 11:28-29
Isaias 41:10 | Josue 1:9 | Psalms 117:24 | Proverbs 16:3 | Matthew 6:33 | Romans 12:2 | Psalms 118:105 | Galatians 5:22-23
Hebrews 11:1 | 1 Corinthians 13:4-7 | 1 Corinthians 13:13 | Ephesians 2:8-9 | Philippians 4:6-7 | Colossians 3:23 | James 1:2-3 | Isaias 40:31
Proverbs 18:10 | Matthew 5:14-16 | Matthew 7:7-8 | Luke 6:31 | John 14:6 | John 15:12-13 | Psalms 33:9 | Psalms 36:4-5
Proverbs 22:6 | Wisdom 3:1-3 | Ecclesiasticus 6:14-16 | Tobias 4:16 | Matthew 22:37-39 | Mark 12:30-31 | Psalms 45:2-3 | Psalms 120:1-2
Isaias 43:1-2 | Micheas 6:8 | Romans 5:3-5 | 2 Corinthians 12:9 | Psalms 15:8 | Psalms 26:4 | Psalms 26:14 | Psalms 27:7
Psalms 30:25 | Psalms 32:22 | Psalms 33:2-3 | Psalms 33:19 | Psalms 36:23-24 | Psalms 39:2-3 | Psalms 41:2-3 | Psalms 45:11
Psalms 50:12 | Psalms 54:23 | Psalms 61:2 | Psalms 83:11 | Psalms 84:11 | Psalms 90:11 | Psalms 102:2 | Psalms 102:13
Psalms 117:1 | Psalms 118:165 | Psalms 120:7-8 | Psalms 121:1 | Psalms 123:8 | Psalms 125:5 | Psalms 126:1 | Psalms 138:9-10
Psalms 144:18 | Psalms 17:2-3 | Psalms 18:2 | Psalms 3:6 | Psalms 4:9 | Psalms 8:2 | Psalms 1:2-3 | Psalms 111:1
Proverbs 1:7 | Proverbs 2:6 | Proverbs 3:3-4 | Proverbs 3:27 | Proverbs 4:23 | Proverbs 9:10 | Proverbs 10:12 | Proverbs 11:2
Proverbs 11:25 | Proverbs 12:25 | Proverbs 13:20 | Proverbs 14:29 | Proverbs 15:1 | Proverbs 15:22 | Proverbs 16:9 | Proverbs 16:18
Proverbs 17:17 | Proverbs 18:24 | Proverbs 19:21 | Proverbs 22:1 | Proverbs 24:16 | Proverbs 27:17 | Proverbs 28:13 | Proverbs 31:25-26
Proverbs 31:30 | Proverbs 12:1 | Wisdom 3:9 | Wisdom 6:13 | Wisdom 7:7-8 | Wisdom 9:10 | Wisdom 11:24-25 | Ecclesiasticus 1:1
Ecclesiasticus 2:1-2 | Ecclesiasticus 2:6 | Ecclesiasticus 3:19-20 | Ecclesiasticus 6:5 | Ecclesiasticus 7:36 | Ecclesiasticus 11:21 | Ecclesiasticus 28:2 | Ecclesiasticus 31:28
Ecclesiasticus 37:17-18 | Ecclesiasticus 2:18 | Ecclesiasticus 4:12 | Ecclesiasticus 9:14-15 | Isaias 1:18 | Isaias 6:8 | Isaias 11:2 | Isaias 30:15
Isaias 30:21 | Isaias 40:8 | Isaias 40:29 | Isaias 41:13 | Isaias 43:18-19 | Isaias 49:15 | Isaias 53:5 | Isaias 54:10
Isaias 55:8-9 | Isaias 55:11 | Isaias 58:10 | Isaias 60:1 | Isaias 61:1 | Isaias 12:2 | Isaias 25:8 | Jeremias 17:7-8
Jeremias 31:3 | Jeremias 33:3 | Daniel 12:3 | Joel 2:13 | Habacuc 3:19 | Sophonias 3:17 | Ecclesiastes 3:1 | Ecclesiastes 3:11
Ecclesiastes 4:9-10 | Ecclesiastes 9:10 | Ecclesiastes 12:13 | Canticle of Canticles 8:6 | Job 19:25 | Job 1:21 | Tobias 4:6 | Tobias 12:8
Tobias 3:2 | Tobias 8:7 | Genesis 1:27 | Genesis 1:31 | Genesis 2:18 | Genesis 12:2 | Genesis 28:15 | Genesis 50:20
Exodus 14:14 | Exodus 15:2 | Exodus 33:14 | Deuteronomy 6:5-7 | Deuteronomy 31:6 | Deuteronomy 30:19 | Josue 24:15 | Ruth 1:16
1 Kings 16:7 | 2 Paralipomenon 7:14 | 1 Paralipomenon 16:34 | Matthew 1:23 | Matthew 4:4 | Matthew 4:19 | Matthew 5:3 | Matthew 5:4
Matthew 5:5 | Matthew 5:6 | Matthew 5:7 | Matthew 5:8 | Matthew 5:9 | Matthew 5:44-45 | Matthew 6:19-21 | Matthew 6:25-26
Matthew 6:34 | Matthew 7:12 | Matthew 7:24-25 | Matthew 9:37-38 | Matthew 10:8 | Matthew 16:24 | Matthew 17:19-20 | Matthew 18:20
Matthew 19:26 | Matthew 20:26-28 | Matthew 25:21 | Matthew 25:40 | Matthew 28:19-20 | Matthew 21:22 | Mark 9:22-23 | Mark 10:27
Mark 10:45 | Mark 11:24 | Mark 16:15 | Mark 8:36 | Mark 12:17 | Luke 1:37 | Luke 1:46-47 | Luke 2:10-11
Luke 6:36 | Luke 6:38 | Luke 10:2 | Luke 10:27 | Luke 11:9-10 | Luke 12:15 | Luke 12:34 | Luke 12:48
Luke 14:11 | Luke 15:7 | Luke 16:10 | Luke 18:1 | Luke 19:10 | Luke 22:32 | Luke 24:29 | Luke 24:32
Luke 1:45 | Luke 10:41-42 | John 1:1-3 | John 1:5 | John 1:14 | John 6:35 | John 8:12
John 8:32 | John 10:10 | John 10:11 | John 11:25-26 | John 13:34-35 | John 14:1-2 | John 14:27 | John 15:5
John 15:9 | John 15:16 | John 16:33 | John 17:21 | John 20:29 | John 21:15 | John 12:24 | John 4:24
John 3:30 | John 14:15 | John 15:13 | Acts 1:8 | Acts 2:42 | Acts 4:32 | Acts 17:28 | Acts 20:35
Acts 5:29 | Acts 2:38 | Romans 1:16 | Romans 5:1-2 | Romans 5:8 | Romans 6:23 | Romans 8:18 | Romans 8:31
Romans 8:38-39 | Romans 10:9 | Romans 12:9-10 | Romans 12:12 | Romans 12:15 | Romans 12:21 | Romans 13:8 | Romans 15:13
Romans 14:19 | Romans 8:14 | 1 Corinthians 1:25 | 1 Corinthians 2:9 | 1 Corinthians 9:24 | 1 Corinthians 10:13 | 1 Corinthians 10:31 | 1 Corinthians 12:12
1 Corinthians 15:58 | 1 Corinthians 16:13-14 | 2 Corinthians 4:16-17 | 2 Corinthians 5:17 | 2 Corinthians 9:7 | 2 Corinthians 1:3-4 | 2 Corinthians 3:17 | 2 Corinthians 13:11
Galatians 2:20 | Galatians 6:2 | Galatians 6:9 | Galatians 5:13 | Ephesians 3:20 | Ephesians 4:2-3 | Ephesians 4:32 | Ephesians 5:1-2
Ephesians 6:10-11 | Ephesians 6:7 | Philippians 1:6 | Philippians 2:3-4 | Philippians 2:14-15 | Philippians 3:13-14 | Philippians 4:8 | Philippians 4:4
Philippians 4:19 | Colossians 3:12-14 | Colossians 3:17 | Colossians 4:6 | Colossians 1:17 | 1 Thessalonians 5:16-18 | 1 Thessalonians 5:11 | 1 Thessalonians 5:21
2 Thessalonians 3:13 | 1 Timothy 4:12 | 1 Timothy 6:12 | 1 Timothy 6:6 | 2 Timothy 1:7 | 2 Timothy 4:7 | 2 Timothy 2:15 | 2 Timothy 3:16-17
Titus 2:7 | Hebrews 4:12 | Hebrews 10:24-25 | Hebrews 11:6 | Hebrews 12:1 | Hebrews 12:2 | Hebrews 13:1-2 | Hebrews 13:8
Hebrews 13:16 | Hebrews 6:19 | James 1:5 | James 1:12 | James 1:22 | James 1:19 | James 2:17 | James 4:8
James 4:10 | James 5:16 | 1 Peter 2:9 | 1 Peter 3:15 | 1 Peter 4:8 | 1 Peter 5:7 | 1 Peter 4:10 | 2 Peter 3:9
1 John 3:18 | 1 John 4:7-8 | 1 John 4:18 | 1 John 4:19 | 1 John 5:14 | Apocalypse 3:20 | Apocalypse 21:4 | Jude 1:21
Matthew 5:13 | Luke 2:52 | Colossians 2:6-7 | Isaias 40:1 | John 13:14-15 | Mark 6:31 | Psalms 118:11
"""

def load(path):
    if path: return pathlib.Path(path).read_text(encoding="utf-8")
    return urllib.request.urlopen(URL, timeout=60).read().decode("utf-8")

def chapters(text):
    text = text.replace("\r\n", "\n")
    out, cur, name = {}, None, None
    for line in text.split("\n"):
        m = re.match(r"^(.+) Chapter (\d+)$", line)
        if m and not line.startswith(" "):
            cur = (m.group(1), int(m.group(2))); out[cur] = []; continue
        if cur: out[cur].append(line)
    return out

def verses(lines):
    v, cur = {}, None
    for line in lines:
        m = re.match(r"^(\d+):(\d+)\. ?(.*)$", line)
        if m: cur = int(m.group(2)); v[cur] = m.group(3).strip(); continue
        if not line.strip(): cur = None; continue
        if cur is not None: v[cur] += " " + line.strip()
    return v

def main():
    text = load(sys.argv[1] if len(sys.argv) > 1 else None)
    ch = {k: verses(l) for k, l in chapters(text).items()}
    refs = [r.strip().rstrip("?") for r in re.split(r"\||\n", REFS) if r.strip()]
    assert len(refs) == len(set(refs)), "duplicate reference: " + str([r for r in refs if refs.count(r) > 1])
    out = []
    for r in refs:
        m = re.match(r"^(.+) (\d+):(\d+)(?:-(\d+))?$", r)
        book, c, a, b = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4) or m.group(3))
        v = ch[(book, c)]
        body = " ".join(v[i] for i in range(a, b + 1))
        shown = ("Psalm " if book == "Psalms" else book + " ") + f"{c}:{a}" + (f"-{b}" if b != a else "")
        out.append({"ref": shown, "text": re.sub(r"\s+", " ", body).strip()})
    assert len(out) == 366, f"need 366 verses, have {len(out)}"
    assert all(o["text"] for o in out), "an entry has empty text"
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("wrote", len(out), "verses to", OUT)
main()
