"""Rename photos to '촬영날짜_순번' (e.g. 20261217_001.jpg).

The shooting date comes from the photo's EXIF data when present,
otherwise from the file's modified time. Default is a dry run.

    py rename_photos.py                         # preview, sample_downloads/이미지
    py rename_photos.py path/to/folder          # preview another folder
    py rename_photos.py --apply                 # actually rename

Never overwrites. Every run is appended to rename_photos.log next to this script.
"""
import argparse
import re
from datetime import datetime
from pathlib import Path

LOG_FILE = Path(__file__).with_name("rename_photos.log")

PHOTO_EXTS = {".jpg", ".jpeg", ".png", ".heic", ".webp", ".gif", ".bmp"}
EXIF_DATE = re.compile(rb"(\d{4}):(\d{2}):(\d{2}) (\d{2}):(\d{2}):(\d{2})")


def taken_at(f: Path):
    """Return (datetime, source). Reads the first EXIF-style date in the header, no Pillow needed."""
    with open(f, "rb") as fh:
        m = EXIF_DATE.search(fh.read(128 * 1024))
    if m:
        try:
            return datetime(*map(int, m.groups())), "EXIF"
        except ValueError:
            pass
    return datetime.fromtimestamp(f.stat().st_mtime), "modified time"


def plan(folder: Path):
    photos = [f for f in folder.iterdir() if f.is_file() and f.suffix.lower() in PHOTO_EXTS]
    dated = sorted(((*taken_at(f), f) for f in photos), key=lambda t: (t[0], t[2].name))
    moves, counters = [], {}
    for dt, source, f in dated:
        day = dt.strftime("%Y%m%d")
        counters[day] = counters.get(day, 0) + 1
        new = f.with_name(f"{day}_{counters[day]:03d}{f.suffix.lower()}")
        moves.append((f, new, source))
    return moves


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder", nargs="?", default="sample_downloads/이미지")
    p.add_argument("--apply", action="store_true", help="actually rename (default: dry run)")
    args = p.parse_args()

    folder = Path(args.folder)
    if not folder.is_dir():
        raise SystemExit(f"Folder not found: {folder}")

    moves = [m for m in plan(folder) if m[0].name != m[1].name]
    if not moves:
        print("Nothing to rename.")
        return

    mode = "APPLY" if args.apply else "DRY RUN"
    print(f"[{mode}]" + ("" if args.apply else " nothing will be renamed"))
    with open(LOG_FILE, "a", encoding="utf-8") as log:
        log.write(f"\n=== {datetime.now():%Y-%m-%d %H:%M:%S} {mode} {folder.resolve()}\n")
        if args.apply:
            # Two steps so one new name never collides with another file's old name.
            temps = [(src.rename(src.with_name(f".tmp_{i}_{src.name}")), new) for i, (src, new, _) in enumerate(moves)]
            for tmp, new in temps:
                if new.exists():
                    msg = f"Refusing to overwrite {new.name}; {tmp.name} left as is."
                    log.write("STOPPED: " + msg + "\n")
                    raise SystemExit(msg)
                tmp.rename(new)
        for src, new, source in moves:
            line = f"{src.name}  ->  {new.name}   (date from {source})"
            print("  " + line)
            log.write(line + "\n")
        log.write(f"{len(moves)} file(s)\n")
    print(f"{len(moves)} file(s)" + ("" if args.apply else ". Run again with --apply to rename."))
    print(f"Log: {LOG_FILE}")


if __name__ == "__main__":
    main()
