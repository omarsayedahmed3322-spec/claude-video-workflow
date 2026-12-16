"""Manage one isolated batch of disposable render media. No recursive deletion.
new REEL -> a unique folder. Only write tmp-* files there, never project inputs.
status REEL -> preview. clean REEL --folder DIR --verified FINAL.mp4 --unlinked
The last flag confirms the editor checked dependencies and stopped all writers.
"""
import argparse
import json
import os
import re
import shutil
import stat
import uuid
from pathlib import Path

BATCH = re.compile(r"scratch-[0-9a-f]{32}")
MEDIA = {".mp4", ".mkv", ".mov", ".wav", ".aac", ".m4a", ".mp3", ".flac", ".webm",
         ".png", ".jpg", ".jpeg", ".webp", ".exr", ".avi", ".tif", ".tiff", ".raw"}

def require(condition, reason):
    if not condition:
        raise ValueError(reason)

def local(path):
    p = Path(os.path.abspath(path))
    require(p.resolve(strict=True) == p, f"Redirected path: {p}")
    for part in [p, *p.parents]:
        info = part.lstat()
        require(not (getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)
                and not stat.S_ISLNK(info.st_mode), f"Link refused: {part}")
    return p

def ordinary(p):
    info = p.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and
            not getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT,
            f"Not a private regular file: {p}")
    return info

def batch(work, folder):
    folder = local(folder)
    require(folder.parent == work and BATCH.fullmatch(folder.name), "Unknown batch")
    marker = folder / ".reel-scratch"
    ordinary(marker)
    require(marker.read_text(encoding="utf8") == str(folder), "Mismatched batch identity")
    files = {}
    for p in folder.iterdir():
        if p == marker:
            continue
        require(p.name.startswith("tmp-") and p.suffix.lower() in MEDIA, f"Unexpected item: {p}")
        st = ordinary(p)
        files[p] = (st.st_ino, st.st_size, st.st_mtime_ns)
    return files

def verify(reel, work, path):
    video = local(path)
    require(video.is_relative_to(reel) and not video.is_relative_to(work)
            and video.is_file() and video.suffix.lower() == ".mp4", "Expected final MP4 inside reel, outside work")
    report = local(video.with_suffix(".qc.json"))
    data = json.loads(report.read_text(encoding="utf-8-sig"))
    require(video.stat().st_size > 0 and report.stat().st_mtime_ns >= video.stat().st_mtime_ns
            and isinstance(data, dict) and data.get("verdict") in ("نجح", "تحذير")
            and data.get("checks") and all(c.get("status") != "سقط" for c in data["checks"])
            and Path(data["video"]) == video, "Missing, failed or stale QC")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("new", "status", "clean"))
    parser.add_argument("reel", type=Path)
    parser.add_argument("--verified", type=Path)
    parser.add_argument("--folder", type=Path)
    parser.add_argument("--unlinked", action="store_true")
    args = parser.parse_args()
    reel = local(args.reel)
    work = reel / "work"
    if work.exists():
        local(work)
    require(any((p/"PROJECT_STATE.md").is_file() for p in (reel, work)), "Missing reel state")
    if args.action == "new":
        work.mkdir(exist_ok=True)
        local(work)
        folder = work / ("scratch-" + uuid.uuid4().hex)
        folder.mkdir()
        (folder / ".reel-scratch").write_text(str(folder), encoding="utf8")
        print(folder)
    elif args.action == "status":
        print("free_bytes", shutil.disk_usage(reel).free)
        for folder in work.glob("scratch-*"):
            try:
                files = batch(work, folder)
                print(folder, "files", len(files), "bytes", sum(v[1] for v in files.values()))
            except (ValueError, OSError) as exc:
                print("SKIP", folder, exc)
    else:
        require(args.unlinked and args.folder and args.verified, "Confirm dependencies and specify batch and verified export")
        folder = local(args.folder)
        files = batch(work, folder)
        verify(reel, work, args.verified)
        require(files == batch(work, folder), "Batch changed")
        total = 0
        for p, identity in files.items():
            st = ordinary(p)
            require((st.st_ino, st.st_size, st.st_mtime_ns) == identity, f"Changed: {p}")
            p.unlink()
            total += st.st_size
        require(not batch(work, folder), "Batch still active")
        (folder / ".reel-scratch").unlink()
        folder.rmdir()
        print("removed_files", len(files), "removed_bytes", total)

if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError, AttributeError, RuntimeError) as exc:
        raise SystemExit("Stopped: " + str(exc))
