"""update_metrics.py — Audit and safely populate empty version counts in METRICS.csv.

Never overwrites filled cells and never guesses unknown values.
Default mode is read-only (--dry-run); pass --write to fill empty `versions_to_approval`
cells by counting real versioned MP4 files inside each reel's exports folder (on Omar's PC).

Usage:
    python -I -X utf8 Kit_01_General_Video_Rules/tools/update_metrics.py
    python -I -X utf8 Kit_01_General_Video_Rules/tools/update_metrics.py --write
"""
import argparse
import csv
import glob
import os
import re
import statistics
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CLIENTS_ROOT = r"D:\Montage-02\Clients"
VER_RE = re.compile(r"[_\-\s]v(\d+)", re.I)
# agents\claude-code.md (23 Dec 2026): reels run from a card of success criteria carry this tag in notes.
METHOD_TAG = "method:criteria"
METHOD_TARGET = 8
FAMILIES = (("talking", "متكلم"), ("montage", "مونتاج"), ("motion", "موشن"), ("ai-film", "فيلم AI"))


def versions(row):
    try:
        return float(row.get("versions_to_approval") or "")
    except ValueError:
        return None


def family(row):
    kind = (row.get("type") or "").lower()
    return next((name for key, name in FAMILIES if key in kind), kind or "من غير نوع")


def method_report(rows):
    """Versions to approval per reel family, criteria-card reels against all the others. Says when Omar should see it."""
    done = [r for r in rows if (r.get("status") or "").strip() in ("approved", "delivered")]
    new = [r for r in done if METHOD_TAG in (r.get("notes") or "")]
    counted = [r for r in new if versions(r) is not None]
    print(f"طريقة المعايير: {len(counted)} من {METHOD_TARGET} ريلز متسجّلة بعدد النسخ")
    for r in new:
        if versions(r) is None:
            print(f"  ناقص عدد النسخ: {r['client']} {r['reel']} ({r['date']})")
    if len(counted) < METHOD_TARGET:
        return
    print("وصلنا للعدد: اعرض المقارنة دي على عمر واسأله يكمّل بالطريقة ولا لأ (الوسيط لعدد النسخ لحد الاعتماد)")
    for name in sorted({family(r) for r in counted}):
        after = [versions(r) for r in counted if family(r) == name]
        before = [versions(r) for r in done if r not in new and family(r) == name and versions(r) is not None]
        old = f"{statistics.median(before):g} ({len(before)} ريل)" if before else "مفيش أرقام"
        print(f"  {name}: قبل {old} · بعد {statistics.median(after):g} ({len(after)} ريل)")


def infer_versions(source_rel):
    """Find highest version number (vN) among MP4 renders in the reel's exports folder."""
    if not source_rel:
        return None
    first = source_rel.split(";")[0].strip()
    reel_dir = os.path.dirname(os.path.join(CLIENTS_ROOT, first.replace("/", os.sep)))
    if not os.path.isdir(reel_dir):
        return None
    vers = set()
    for p in glob.glob(os.path.join(reel_dir, "**", "*.mp4"), recursive=True):
        m = VER_RE.search(os.path.basename(p))
        if m:
            vers.add(int(m.group(1)))
    return max(vers) if vers else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=os.path.join(ROOT, "METRICS.csv"))
    ap.add_argument("--write", action="store_true", help="Fill empty versions_to_approval cells on delivered/approved reels")
    args = ap.parse_args()

    if not os.path.isfile(args.csv):
        sys.exit(f"not found: {args.csv}")

    with open(args.csv, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fields = reader.fieldnames
        rows = list(reader)

    missing_type = sum(1 for r in rows if not (r.get("type") or "").strip())
    missing_class = sum(1 for r in rows if not (r.get("class") or "").strip())
    missing_vers = sum(1 for r in rows if not (r.get("versions_to_approval") or "").strip())
    stale_inprog = [f"{r['client']} {r['reel']} ({r['date']})" for r in rows if (r.get("status") or "").strip() == "in-progress"]

    updates = []
    for r in rows:
        if not (r.get("versions_to_approval") or "").strip() and (r.get("status") or "").strip() in ("approved", "delivered"):
            v = infer_versions(r.get("source", ""))
            if v is not None:
                updates.append((r, str(v)))

    print(f"إجمالي الريلز في METRICS.csv: {len(rows)}")
    print(f"خانات فاضية: type={missing_type} · class={missing_class} · versions_to_approval={missing_vers}")
    print(f"ريلز لسه حالتها in-progress: {len(stale_inprog)}")
    print(f"ريلز ينفع يتملالها عدد النسخ تلقائيًا من فولدرات الجهاز: {len(updates)}")

    method_report(rows)

    if args.write and updates:
        for r, v in updates:
            r["versions_to_approval"] = v
        with open(args.csv, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)
        print(f"تم تحديث {len(updates)} صف في {args.csv}")
    elif updates:
        for r, v in updates[:10]:
            print(f"  مرشّح: {r['client']} {r['reel']} -> v{v}")
        print("شغّل بالأمر --write لتسجيلهم في الملف.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
