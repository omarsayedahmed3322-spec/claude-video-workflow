#!/usr/bin/env bash
# Install the AI film skills + the edit script into your Claude skills folder.
# Usage: bash install.sh [--official DIR]
#   --official DIR  also unpacks higgsfield-*.skill zips downloaded into DIR.
# Never overwrites: existing copies go to <skills>/../skills-backup/<name>.bak-<timestamp>.
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_BASE="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
SKILLS_DIR="$SKILLS_BASE"
BACKUP_DIR="${SKILLS_BASE}/../skills-backup"
TS="$(date +%Y%m%d-%H%M%S)"
OFFICIAL_DIR=""

while [ $# -gt 0 ]; do
  case "$1" in
    --official)
      [ $# -ge 2 ] || { echo "Error: --official needs a directory." >&2; exit 1; }
      OFFICIAL_DIR="$2"; shift 2 ;;
    *) echo "Error: unknown option $1." >&2; exit 1 ;;
  esac
done

echo "Skills dir: $SKILLS_DIR"
mkdir -p "$SKILLS_DIR" "$BACKUP_DIR"
INSTALLED=()

# 1. copy every folder in repo skills/
if [ -d "$REPO_DIR/skills" ]; then
  for src in "$REPO_DIR"/skills/*/; do
    [ -d "$src" ] || continue
    name="$(basename "$src")"
    if [ -e "$SKILLS_DIR/$name" ]; then
      mv "$SKILLS_DIR/$name" "$BACKUP_DIR/$name.bak-$TS"
      echo "backed up old $name -> $BACKUP_DIR/$name.bak-$TS"
    fi
    cp -R "${src%/}" "$SKILLS_DIR/$name"
    INSTALLED+=("skills/$name")
  done
fi

# 2. put the edit script in film-edit/scripts/
DEST="$SKILLS_DIR/film-edit/scripts/edit.py"
mkdir -p "$(dirname "$DEST")"
if [ -e "$DEST" ]; then
  cp "$DEST" "$BACKUP_DIR/film-edit-edit.py.bak-$TS"
  echo "backed up old edit.py -> $BACKUP_DIR/film-edit-edit.py.bak-$TS"
fi
cp "$REPO_DIR/scripts/edit.py" "$DEST"
INSTALLED+=("film-edit/scripts/edit.py")

# 3. --official DIR: safely unpack higgsfield-*.skill zips
if [ -n "$OFFICIAL_DIR" ]; then
  if [ ! -d "$OFFICIAL_DIR" ]; then
    echo "Error: --official directory $OFFICIAL_DIR does not exist." >&2
    exit 1
  fi
  shopt -s nullglob
  for zip in "$OFFICIAL_DIR"/higgsfield-*.skill; do
    base="$(basename "$zip" .skill)"
    target="$SKILLS_DIR/$base"
    if [ -e "$target" ]; then
      mv "$target" "$BACKUP_DIR/$base.bak-$TS"
      echo "backed up old $base -> $BACKUP_DIR/$base.bak-$TS"
    fi
    if ! python3 - "$zip" "$target" <<'PY'
import os, sys, zipfile
zip_path, target = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(zip_path) as z:
    for name in z.namelist():
        norm = name.replace("\\", "/")
        if norm.startswith("/") or ".." in norm.split("/"):
            sys.stderr.write("Error: refusing %s: unsafe archive path '%s'.\n" % (zip_path, name))
            sys.exit(2)
    # The official zips already hold one top folder named after the skill.
    top = os.path.basename(target) + "/"
    if all(n.startswith(top) for n in z.namelist()):
        target = os.path.dirname(target)
    os.makedirs(target, exist_ok=True)
    z.extractall(target)
PY
    then
      echo "Error: failed to unpack $zip safely." >&2
      exit 1
    fi
    INSTALLED+=("$base (unpacked from $(basename "$zip"))")
  done
fi

echo "Installed:"
i=0
while [ $i -lt ${#INSTALLED[@]} ]; do
  echo "  - ${INSTALLED[$i]}"
  i=$((i + 1))
done
echo "Done."
