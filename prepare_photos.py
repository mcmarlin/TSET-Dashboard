#!/usr/bin/env python3
"""
prepare_photos.py - TSET-AHIF Project Plan Progress Dashboard
=============================================================

Turns your original construction photos into web-sized copies for the
"Construction Progress Images" tab, and writes data/photos.json.

You normally don't run this yourself: build_data.py runs it automatically.
To run it on its own (from this folder):
    python prepare_photos.py
    python prepare_photos.py "C:/path/to/your/photos/folder"

Where it looks for the ORIGINAL photos (first folder found wins):
    1. the folder you pass on the command line
    2. ./photos                      (a "photos" folder inside this dashboard folder)
    3. ../Photos                     (a "Photos" folder next to Data/ - recommended,
                                      because then the big originals can never be
                                      uploaded to GitHub by accident)
    4. ../../Photos                  (when run from inside Claude_Output)

Name each photo:   YYYY-MM-DD_Short-description.jpg
    2026-10-28_Foundation-1.jpeg   -> Oct 28, 2026 . "Foundation" . photo 1
    2026-12-09_Elevated_Slab.jpeg  -> Dec 9, 2026  . "Elevated Slab"
Underscores and hyphens become spaces. A number at the end (-1, -2 ...) sets
the order of photos taken the same day with the same description.
If a name has no date, the date the camera saved in the photo is used.

What it writes (these are what go on GitHub):
    assets/photos/full/<name>.jpg     about 2000 px on the long side (~0.3-0.8 MB)
    assets/photos/thumbs/<name>.jpg   about 640 px on the long side  (~50-90 KB)
    data/photos.json                  the list of photos, dates and descriptions

Location (GPS) and camera details are removed from the web copies.
Your original files are never changed.
"""

import json
import re
import sys
from collections import OrderedDict
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT_DIR = HERE / "assets" / "photos"
FULL_DIR = OUT_DIR / "full"
THUMB_DIR = OUT_DIR / "thumbs"
JSON_PATH = HERE / "data" / "photos.json"

FULL_PX = 2000      # long edge of the large (lightbox) copy
THUMB_PX = 640      # long edge of the thumbnail
FULL_QUALITY = 82
THUMB_QUALITY = 78

IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp", ".heic", ".heif"}
NAME_RE = re.compile(r"^(\d{4}-\d{1,2}-\d{1,2})[\s_\-]+(.+?)(?:[\s_\-]+(\d{1,3}))?$")


def find_source(arg=None):
    if arg:
        p = Path(arg).expanduser()
        if not p.is_dir():
            sys.exit(f"Photos folder not found: {p}")
        return p
    for p in (HERE / "photos", HERE.parent / "Photos", HERE.parent.parent / "Photos"):
        if p.is_dir():
            return p
    return None


def slug(stem):
    s = re.sub(r"[^A-Za-z0-9\-]+", "-", stem).strip("-").lower()
    return re.sub(r"-{2,}", "-", s) or "photo"


def nice_text(s):
    s = re.sub(r"[_\-]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s[:1].upper() + s[1:] if s else s


def exif_date(im):
    try:
        ex = im.getexif()
        raw = ex.get_ifd(0x8769).get(36867) or ex.get(306)   # DateTimeOriginal, else DateTime
        if raw:
            return datetime.strptime(str(raw)[:10], "%Y:%m:%d").date().isoformat()
    except Exception:
        pass
    return None


def parse_name(path, im, notes):
    stem = path.stem
    m = NAME_RE.match(stem)
    if m:
        try:
            d = datetime.strptime(m.group(1), "%Y-%m-%d").date().isoformat()
        except ValueError:
            d = None
            notes.append(f"{path.name}: \"{m.group(1)}\" isn't a real date - used the camera date instead.")
        desc = nice_text(m.group(2))
        seq = int(m.group(3)) if m.group(3) else 0
        if d:
            return d, desc, seq
        return exif_date(im) or datetime.fromtimestamp(path.stat().st_mtime).date().isoformat(), desc, seq
    d = exif_date(im)
    if not d:
        d = datetime.fromtimestamp(path.stat().st_mtime).date().isoformat()
        notes.append(f"{path.name}: no date in the file name or photo - used the file's saved date ({d}).")
    else:
        notes.append(f"{path.name}: no date at the start of the file name - used the camera date ({d}).")
    return d, nice_text(stem), 0


def save_resized(im, dest, long_edge, quality):
    from PIL import Image
    w, h = im.size
    scale = min(1.0, long_edge / max(w, h))
    out = im if scale >= 1 else im.resize((round(w * scale), round(h * scale)), Image.LANCZOS)
    dest.parent.mkdir(parents=True, exist_ok=True)
    # No exif= argument -> no GPS / camera data is written to the web copy.
    out.save(dest, "JPEG", quality=quality, optimize=True, progressive=True)
    return out.size


def run(source_arg=None, quiet=False):
    """Prepare photos. Returns the number of photos written, or None if skipped."""
    say = (lambda *a: None) if quiet else print
    try:
        from PIL import Image, ImageOps
    except ImportError:
        say("\nPhotos: skipped - the Pillow package isn't installed.")
        say("  Install it once with:  pip install -r requirements.txt")
        return None
    try:   # optional: lets Pillow open iPhone .heic photos if pillow-heif is installed
        from pillow_heif import register_heif_opener
        register_heif_opener()
    except Exception:
        pass

    src = find_source(source_arg)
    if src is None:
        say("\nPhotos: no photos folder found (looked for ./photos and ../Photos) - "
            "existing data/photos.json left as is.")
        return None

    files = sorted(p for p in src.iterdir() if p.is_file() and p.suffix.lower() in IMAGE_EXT)
    say(f"\nPhotos: reading {len(files)} file(s) from {src}")

    notes, photos, used = [], [], set()
    for p in files:
        try:
            with Image.open(p) as im0:
                im0.seek(0)                      # phone "MPO" files: use the main picture
                d, desc, seq = parse_name(p, im0, notes)
                name = slug(p.stem)
                while name in used:
                    name += "-x"
                used.add(name)
                full, thumb = FULL_DIR / f"{name}.jpg", THUMB_DIR / f"{name}.jpg"
                # Skip work if the web copies are already newer than the original.
                fresh = (full.exists() and thumb.exists()
                         and full.stat().st_mtime >= p.stat().st_mtime
                         and thumb.stat().st_mtime >= p.stat().st_mtime)
                if fresh:
                    with Image.open(full) as f:
                        fsize = f.size
                    with Image.open(thumb) as t:
                        tsize = t.size
                else:
                    im = ImageOps.exif_transpose(im0).convert("RGB")
                    fsize = save_resized(im, full, FULL_PX, FULL_QUALITY)
                    tsize = save_resized(im, thumb, THUMB_PX, THUMB_QUALITY)
        except Exception as e:
            notes.append(f"{p.name}: couldn't be read as an image ({e.__class__.__name__}) - skipped.")
            continue

        rec = OrderedDict()
        rec["id"] = name
        rec["date"] = d
        rec["description"] = desc
        rec["seq"] = seq
        rec["full"] = f"assets/photos/full/{name}.jpg"
        rec["thumb"] = f"assets/photos/thumbs/{name}.jpg"
        rec["w"], rec["h"] = fsize
        rec["tw"], rec["th"] = tsize
        rec["source_name"] = p.name
        photos.append(rec)

    photos.sort(key=lambda r: (r["date"], r["description"].lower(), r["seq"], r["source_name"].lower()))

    # Remove web copies whose original was deleted or renamed.
    keep = {f"{r['id']}.jpg" for r in photos}
    removed = 0
    for folder in (FULL_DIR, THUMB_DIR):
        if folder.is_dir():
            for f in folder.glob("*.jpg"):
                if f.name not in keep:
                    f.unlink()
                    removed += 1

    out = OrderedDict()
    out["generated_at"] = datetime.now().isoformat(timespec="minutes")
    out["count"] = len(photos)
    out["photos"] = photos
    out["issues"] = notes
    JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    JSON_PATH.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    total_mb = sum(f.stat().st_size for d_ in (FULL_DIR, THUMB_DIR) if d_.is_dir() for f in d_.glob("*.jpg")) / 1e6
    say(f"Wrote:   {JSON_PATH}")
    say(f"Photos: {len(photos)}  |  web copies in assets/photos/ total {total_mb:.1f} MB"
        + (f"  |  removed {removed} old copy(ies)" if removed else ""))
    if notes:
        say("Photo notes:")
        for n in notes:
            say("  - " + n)
    return len(photos)


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else None)
