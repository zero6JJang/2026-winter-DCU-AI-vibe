"""Sort files in a downloads folder into subfolders by extension.

Default is a dry run (prints the plan only). Pass --apply to actually move files.

    python organize.py                      # dry run on ./sample_downloads
    python organize.py path/to/folder       # dry run on another folder
    python organize.py --apply              # actually move

Never overwrites: a name clash becomes 'name (1).ext'.
Every run is appended to organize.log next to this script.
"""
import argparse
import shutil
from datetime import datetime
from pathlib import Path

LOG_FILE = Path(__file__).with_name("organize.log")

# Edit these rules: destination folder -> list of extensions (lowercase, no dot).
RULES = {
    "이미지": ["jpg", "jpeg", "png", "gif", "bmp", "webp", "svg", "heic"],
    "문서": ["pdf", "doc", "docx", "hwp", "hwpx", "txt", "md", "ppt", "pptx", "xls", "xlsx", "csv"],
    "압축파일": ["zip", "rar", "7z", "tar", "gz"],
    "설치파일": ["exe", "msi", "dmg", "pkg"],
    "음악": ["mp3", "wav", "flac", "m4a"],
    "동영상": ["mp4", "mov", "avi", "mkv"],
    "코드": ["py", "js", "ts", "html", "css", "json", "java", "c", "cpp"],
}
OTHER = "기타"

EXT_TO_DIR = {ext: folder for folder, exts in RULES.items() for ext in exts}


def plan(root: Path):
    """Return (src, dest) pairs for every top-level file in root."""
    moves = []
    for f in sorted(root.iterdir()):
        if not f.is_file():
            continue
        folder = EXT_TO_DIR.get(f.suffix.lower().lstrip("."), OTHER)
        moves.append((f, root / folder / f.name))
    return moves


def unique(dest: Path) -> Path:
    """Avoid overwriting: name.ext -> name (1).ext, name (2).ext, ..."""
    n = 1
    candidate = dest
    while candidate.exists():
        candidate = dest.with_name(f"{dest.stem} ({n}){dest.suffix}")
        n += 1
    return candidate


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder", nargs="?", default="sample_downloads")
    p.add_argument("--apply", action="store_true", help="actually move files (default: dry run)")
    args = p.parse_args()

    root = Path(args.folder)
    if not root.is_dir():
        raise SystemExit(f"Folder not found: {root}")

    moves = plan(root)
    if not moves:
        print("Nothing to organize.")
        return

    mode = "APPLY" if args.apply else "DRY RUN"
    print(f"[{mode}]" + ("" if args.apply else " nothing will be moved"))
    with open(LOG_FILE, "a", encoding="utf-8") as log:
        log.write(f"\n=== {datetime.now():%Y-%m-%d %H:%M:%S} {mode} {root.resolve()}\n")
        for src, dest in moves:
            final = unique(dest)
            if args.apply:
                final.parent.mkdir(exist_ok=True)
                shutil.move(str(src), str(final))
            note = "  (renamed: name already taken)" if final != dest else ""
            line = f"{src.name}  ->  {final.relative_to(root)}{note}"
            print("  " + line)
            log.write(line + "\n")
        log.write(f"{len(moves)} file(s)\n")
    print(f"{len(moves)} file(s)" + ("" if args.apply else ". Run again with --apply to move them."))
    print(f"Log: {LOG_FILE}")


if __name__ == "__main__":
    main()
