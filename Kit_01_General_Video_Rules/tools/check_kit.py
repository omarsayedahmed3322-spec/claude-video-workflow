"""check_kit.py — Unified health & integrity checker for Omar-Workflow-Unified.

Combines the best of Abdullah's check_system.py (relative links, index coverage, size budgets,
frontmatter checks, leak guards) with Omar's check_text.py (hidden control bytes & TAB-in-word)
and staged-diff bloat guard so commits never break on legacy lines.

Usage:
    python -I -X utf8 Kit_01_General_Video_Rules/tools/check_kit.py
    python -I -X utf8 Kit_01_General_Video_Rules/tools/check_kit.py --staged
"""
import argparse
import os
import re
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
KIT1 = os.path.join(ROOT, "Kit_01_General_Video_Rules")
SKILLS = os.path.join(KIT1, "skills")
TOOLS = os.path.join(KIT1, "tools")
LIB = os.path.join(ROOT, "Creative_Library")

LOOKUP = {"INDEX.md", "LICENSES.md", "SOURCES.md", "NEEDS.md", "FILES.md"}
BIG_OK = {"NEEDS.md", "FILES.md", "Visual-Direction/sentence-to-technique.md"}
LIB_DIRS = "Editorial|Visual-Direction|Premiere|After-Effects|MOGRT|Generation|Tools-and-Presets|Templates-and-Checklists|Specialized|Code-Built-Motion"
CTRL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]|\r(?!\n)")
TAB_IN_WORD = re.compile(r"[A-Za-z0-9_\u0600-\u06FF]\t[A-Za-z0-9_\u0600-\u06FF]")
SKIP_DIRS = {".git", "node_modules", "__pycache__", "SFX_Library", "_archive", "_optional_skills"}

FORBIDDEN_LEAKS = [
    (r"Gimco Media 3", "Abdullah machine path"),
    (r"\\Cluade\\", "Abdullah typo folder Cluade"),
    (r"Abdallah Mogrts", "Abdullah MOGRT branding"),
    (r"@abdallah\.film", "Abdullah handle"),
    (r"غير مرخص", "unlicensed plugin note"),
]

SIZE_LIMITS_KB = {
    "TALK-TO-ME.md": 8,
    "VIDEO-SESSIONS.md": 16,
    "Kit_01_General_Video_Rules/00_quick_rules.md": 10,
    "Kit_01_General_Video_Rules/01_workflow.md": 20,
    "Creative_Library/INDEX.md": 15,
}
LIB_FILE_LIMIT_KB = 35
SKILL_LIMIT_KB = 24
STAGED_NEW_LINE_LIMIT = 500


def md_files(base):
    if not os.path.isdir(base):
        return
    for d, dirs, fs in os.walk(base):
        dirs[:] = [x for x in sorted(dirs) if x not in SKIP_DIRS]
        for f in sorted(fs):
            if f.endswith(".md"):
                yield os.path.join(d, f)


def read_text(p):
    return open(p, encoding="utf-8", errors="replace").read()


def rel(p, base=ROOT):
    return os.path.relpath(p, base).replace(os.sep, "/")


def is_lookup(p):
    return os.path.dirname(p) == LIB and os.path.basename(p) in LOOKUP


def is_part(p):
    return os.path.exists(os.path.dirname(p) + ".md")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--staged", action="store_true", help="Also guard newly added staged lines against bloat")
    args = ap.parse_args()

    results = []

    def check(name, ok, detail=""):
        results.append(ok)
        tag = "PASS" if ok else "FAIL"
        print(f"{tag} {name}" + (f" — {detail}" if detail else ""))

    all_mds = list(md_files(ROOT))

    # 1) Hidden control chars & TAB inside words
    bad_ctrl, bad_tab = [], []
    for p in all_mds:
        t = read_text(p)
        m = CTRL.search(t)
        if m:
            ln = t[:m.start()].count("\n") + 1
            bad_ctrl.append(f"{rel(p)}:{ln}")
        for i, line in enumerate(t.splitlines(), 1):
            if TAB_IN_WORD.search(line):
                bad_tab.append(f"{rel(p)}:{i}")
    check("مفيش حروف تحكم مخفية في ملفات md", not bad_ctrl, "; ".join(bad_ctrl[:10]))
    check("مفيش TAB مكسور جوه كلمة في ملفات md", not bad_tab, "; ".join(bad_tab[:10]))

    # 2) Size budgets for core entry files, active skills, and Creative_Library
    over = []
    for rpath, lim in SIZE_LIMITS_KB.items():
        fp = os.path.join(ROOT, rpath.replace("/", os.sep))
        if os.path.isfile(fp):
            kb = os.path.getsize(fp) / 1024
            if kb > lim:
                over.append(f"{rpath} ({kb:.1f}KB > {lim}KB)")
    for d in sorted(os.listdir(SKILLS)):
        if d.startswith("_"):
            continue
        sk = os.path.join(SKILLS, d, "SKILL.md")
        if os.path.isfile(sk):
            kb = os.path.getsize(sk) / 1024
            if kb > SKILL_LIMIT_KB:
                over.append(f"skills/{d}/SKILL.md ({kb:.1f}KB > {SKILL_LIMIT_KB}KB)")
    if os.path.isdir(LIB):
        for p in md_files(LIB):
            rp = rel(p, LIB)
            if rp not in BIG_OK and rp != "INDEX.md":
                kb = os.path.getsize(p) / 1024
                if kb > LIB_FILE_LIMIT_KB:
                    over.append(f"Creative_Library/{rp} ({kb:.1f}KB > {LIB_FILE_LIMIT_KB}KB)")
    check("أحجام الملفات الأساسية والسكيلات والمكتبة تحت الحد", not over, "; ".join(over[:10]))

    # 3) Active skills YAML frontmatter matches folder name
    bad_fm = []
    for d in sorted(os.listdir(SKILLS)):
        if d.startswith("_"):
            continue
        sk = os.path.join(SKILLS, d, "SKILL.md")
        if not os.path.isfile(sk):
            bad_fm.append(f"{d}: missing SKILL.md")
            continue
        t = read_text(sk)
        m = re.match(r"---\r?\nname:\s*\"?([a-z0-9-]+)\"?\r?\ndescription:\s*(.+?)\r?\n---", t, re.S)
        if not m or m.group(1) != d:
            bad_fm.append(f"{d}: invalid frontmatter/name")
    check("كل سكيل نشطة ليها frontmatter سليم ومطابق لاسم الفولدر", not bad_fm, "; ".join(bad_fm))

    # 4) Creative_Library relative links
    bad_links, n_links = [], 0
    if os.path.isdir(LIB):
        for p in md_files(LIB):
            t = read_text(p)
            for m in re.finditer(r"\]\(([^)#:]+\.md)\)", t):
                n_links += 1
                target = os.path.normpath(os.path.join(os.path.dirname(p), m.group(1)))
                if not os.path.exists(target):
                    bad_links.append(f"{rel(p, LIB)} -> {m.group(1)}")
    check(f"روابط Creative_Library النسبية شغالة ({n_links} رابط)", not bad_links, "; ".join(bad_links[:10]))

    # 5) Creative_Library files indexed in FILES.md and split maps
    miss_idx = []
    if os.path.isdir(LIB):
        idx = read_text(os.path.join(LIB, "INDEX.md")) + read_text(os.path.join(LIB, "FILES.md"))
        for p in md_files(LIB):
            rp = rel(p, LIB)
            if not is_lookup(p) and not is_part(p) and rp not in idx:
                miss_idx.append(rp)
            elif is_part(p):
                parent_map = read_text(os.path.dirname(p) + ".md")
                part_ref = os.path.basename(os.path.dirname(p)) + "/" + os.path.basename(p)
                if part_ref not in parent_map:
                    miss_idx.append(rp + " (مش في خريطة أقسامه)")
    check("كل ملفات Creative_Library متفهرسة في FILES.md وخرايط الأقسام", not miss_idx, "; ".join(miss_idx[:10]))

    # 6) Referenced tools and skills in core Kit_01 files exist
    bad_refs, n_refs = [], 0
    core_docs = [
        os.path.join(ROOT, "START-HERE.md"),
        os.path.join(KIT1, "00_quick_rules.md"),
        os.path.join(KIT1, "01_workflow.md"),
        os.path.join(KIT1, "04_ae_mcp_playbook.md"),
    ]
    for doc in core_docs:
        if not os.path.isfile(doc):
            continue
        t = read_text(doc)
        for m in re.finditer(r"tools[\\/]([a-zA-Z0-9_.-]+\.(?:py|ps1|jsx))", t):
            n_refs += 1
            cand = os.path.join(TOOLS, m.group(1))
            if not os.path.exists(cand):
                bad_refs.append(f"{rel(doc)} -> tools/{m.group(1)}")
        for m in re.finditer(r"skills[\\/]([a-z0-9-]+)[\\/]SKILL\.md", t):
            n_refs += 1
            cand = os.path.join(SKILLS, m.group(1), "SKILL.md")
            if not os.path.exists(cand):
                bad_refs.append(f"{rel(doc)} -> skills/{m.group(1)}")
    check(f"الأدوات والسكيلات المذكورة في القواعد الأساسية موجودة ({n_refs} مرجع)", not bad_refs, "; ".join(sorted(set(bad_refs))[:10]))

    # 7) No Abdullah personal paths, branding, or unlicensed-plugin notes leaked
    leaks = []
    for p in all_mds:
        if rel(p) in ("WHAT-CHANGED.md", "PLUGINS-AND-LICENSES.md", "CHANGELOG.md"):
            continue
        t = read_text(p)
        for i, line in enumerate(t.splitlines(), 1):
            for rx, label in FORBIDDEN_LEAKS:
                if re.search(rx, line):
                    leaks.append(f"{rel(p)}:{i} ({label})")
    check("مفيش تسرب مسارات عبد الله أو براند قديم أو بلاجن غير مرخص", not leaks, "; ".join(leaks[:10]))

    # 8) No alert() recommended in jsx-editable-builds.md
    jsx_doc = os.path.join(LIB, "After-Effects", "jsx-editable-builds.md")
    bad_alert = False
    if os.path.isfile(jsx_doc):
        t = read_text(jsx_doc)
        bad_alert = "an `alert()` summary" in t
    check("مفيش توصية بـ alert() في وصفات الـ JSX", not bad_alert)

    # 9) Staged mode: warn/fail on newly added massive bullets (> STAGED_NEW_LINE_LIMIT chars) in Kit_01
    if args.staged:
        diff = subprocess.run(
            ["git", "-C", ROOT, "diff", "--cached", "-U0", "--", "Kit_01_General_Video_Rules/0*.md", "TALK-TO-ME.md", "START-HERE.md"],
            capture_output=True,
        ).stdout.decode("utf-8", "replace")
        cur_file = ""
        too_long = []
        for line in diff.splitlines():
            if line.startswith("+++ b/"):
                cur_file = line[6:]
            elif line.startswith("+") and not line.startswith("+++"):
                content = line[1:].strip()
                if re.match(r"^([-*]|\d+\.)\s+", content) and len(content) > STAGED_NEW_LINE_LIMIT:
                    too_long.append(f"{cur_file} ({len(content)} chars)")
        check(f"البنود الجديدة المضافة في القواعد تحت {STAGED_NEW_LINE_LIMIT} حرف", not too_long, "; ".join(too_long[:5]))

    passed = sum(results)
    print(f"\n{passed}/{len(results)} PASS")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
