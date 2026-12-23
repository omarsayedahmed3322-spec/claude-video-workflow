#!/bin/bash
# One Neon call with the client's taste always in front. Takes 2 to 5 minutes on high: run it with run_in_background.
# usage: bash neon.sh [--dry] <work-folder> <name> [image ...]
#   work-folder holds role.md (who Neon is), taste.md (client taste + scale) and <name>.md (this round's task)
#   result: <work-folder>/<name>_neon.md
DRY=; [ "$1" = "--dry" ] && { DRY=1; shift; }
W=$1; N=$2; shift 2 || { sed -n 2,5p "$0"; exit 2; }
ROOT=${CLAUDE_WORKFLOW:-D:/AI/Omar-Workflow-Unified}; T="$ROOT/Kit_01_General_Video_Rules/tools/free_llm.py"
A=(); for f in "$@"; do [ -s "$f" ] || { echo "missing image: $f"; exit 2; }; A+=(--file "$(cygpath -am "$f")"); done
cd "$W" || exit 2
for f in role.md taste.md "$N.md"; do [ -s "$f" ] || { echo "missing $W/$f (Neon never judges without the taste file)"; exit 2; }; done
for f in role.md taste.md "$N.md"; do cat "$f"; echo; done > "_$N.full.md"
if grep -nEi '[a-z0-9._%+-]+@[a-z0-9-]+\.[a-z]{2,}|api[_-]?key|password|كلمة السر' "_$N.full.md"; then echo "stop: an e-mail, key or password is inside the prompt, remove it first"; exit 3; fi
echo "prompt $(wc -c < "_$N.full.md") bytes, ${#A[@]} image arguments"; [ -n "$DRY" ] && exit 0
rm -f "${N}_neon.md"
timeout 540 python -I "$T" ask --agent explicit --provider agy --model gemini-4-neon-high --prompt-file "_$N.full.md" "${A[@]}" --out "${N}_neon.md" > "$N.log" 2>&1; R=$?
[ $R = 0 ] && [ -s "${N}_neon.md" ] && { echo "done: $W/${N}_neon.md"; exit 0; }
echo "Neon did not answer (exit $R). Tell Omar, never write that Neon reviewed."; tail -n 5 "$N.log"; exit 1
