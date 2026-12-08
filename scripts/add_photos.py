#!/usr/bin/env python3
"""Add photos to the gallery.
Usage: python3 scripts/add_photos.py /path/to/folder_of_originals [--date YYYY-MM-DD]
- Strips EXIF/GPS, writes docs/assets/photos (max 1600 px) and docs/assets/thumbs (600 px).
- Appends to docs/data/photos.json. "album" is the month and year the photo was saved
  (change that one word to move a photo to another album, e.g. "From the archives").
  "label" starts empty; type a caption there if you want one.
- HEIC files are converted with macOS `sips` first."""
import sys, json, pathlib, subprocess, tempfile, datetime as dt
from PIL import Image, ImageOps

ROOT = pathlib.Path(__file__).resolve().parent.parent / "site"
PH, TH, DATA = ROOT/"assets/photos", ROOT/"assets/thumbs", ROOT/"data/photos.json"
EXT = {".jpg", ".jpeg", ".png", ".heic", ".heif"}

def photo_date(im, path, fallback):
    try:
        v = im.getexif().get_ifd(0x8769).get(0x9003) or im.getexif().get(0x0132)
        if v: return dt.datetime.strptime(str(v)[:10], "%Y:%m:%d").date()
    except Exception: pass
    if fallback: return dt.date.fromisoformat(fallback)
    return dt.date.fromtimestamp(path.stat().st_mtime)

def save(im, dest, side):
    im = im.copy(); im.thumbnail((side, side))
    clean = Image.new("RGB", im.size); clean.paste(im)   # fresh image carries no EXIF
    clean.save(dest, "JPEG", quality=82, optimize=True, progressive=True)

def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    folder = pathlib.Path(a[0]).expanduser()
    fb = a[a.index("--date")+1] if "--date" in a else None
    PH.mkdir(parents=True, exist_ok=True); TH.mkdir(parents=True, exist_ok=True)
    data = json.loads(DATA.read_text()) if DATA.exists() else []
    have = {p["file"] for p in data}
    added = 0
    tmp = pathlib.Path(tempfile.mkdtemp())
    for f in sorted(folder.iterdir()):
        if f.suffix.lower() not in EXT or f.name.startswith("."): continue
        src = f
        if f.suffix.lower() in (".heic", ".heif"):
            src = tmp / (f.stem + ".jpg")
            subprocess.run(["sips", "-s", "format", "jpeg", str(f), "--out", str(src)], check=True, capture_output=True)
        im = Image.open(src)
        d = photo_date(im, f, fb)
        im = ImageOps.exif_transpose(im).convert("RGB")
        n = 1
        while f"{d.isoformat()}_{n:02d}.jpg" in have or (PH/f"{d.isoformat()}_{n:02d}.jpg").exists(): n += 1
        name = f"{d.isoformat()}_{n:02d}.jpg"
        save(im, PH/name, 1600); save(im, TH/name, 600)
        w, h = Image.open(TH/name).size
        data.append({"file": name, "date": d.isoformat(), "album": d.strftime("%B %Y"), "label": "", "w": w, "h": h})
        have.add(name); added += 1; print("added", name)
    data.sort(key=lambda p: (p["date"], p["file"]), reverse=True)
    DATA.write_text(json.dumps(data, indent=1))
    print(f"{added} added, {len(data)} total")
main()
