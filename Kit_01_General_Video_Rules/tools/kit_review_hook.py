"""Kit review hooks for the Claude-Workflow kits.

Stop mode (default, hooks.Stop): at the END of a session, ask Claude to evolve the kits with everything it learned,
in one pass and one commit.
SessionStart mode (`--session-start`, hooks.SessionStart, matcher startup): if the previous session in the same project
folder did real work and was never reviewed, print one line (plain stdout goes into Claude's context).

Wired in ~\\.claude\\settings.json by install.ps1. Reads the hook JSON on stdin.
Edits land in <Claude-Workflow> itself (the PC copy); .githooks\\post-commit then syncs skills and pushes.
<Claude-Workflow> = env CLAUDE_WORKFLOW, else the folder two levels above this file.
- Omar (CLA R1, 2026-11-10): «التحديث يكون آخر كل جلسة، مش ع الفاضي وع المليان، وكذلك الـ commit». A Stop hook fires after
  every turn and can't see the session ending, so it only fires when Omar's last message closes the session (CLOSE_WORDS,
  short messages only) or asks for the review itself (REVIEW_WORDS, any length), and only if real work happened since the
  last review.
- Plan phase 2 (2026-11-11): closing words count only in a short message (< SHORT_MSG chars), so «شكرا، دلوقتي اعمل كذا»
  doesn't trigger it. Omar chose: the 5-line Arabic summary is shown BEFORE the commit and waits for his OK.
- Never loops: skips when stop_hook_active is true. The per-session marker stores the tool counts at the last review.

Three agents (Omar, 14 Dec 2026: the same hooks in Claude Code, Codex and Antigravity): `--agent claude|codex|agy`
(default claude). Each agent's stdin and output shapes are mapped here, the rules stay one:
- codex (~\\.codex\\hooks.json, learn.chatgpt.com/docs/hooks): same snake_case input as Claude; the Stop hook has no
  user text, so `--prompt` (UserPromptSubmit) keeps Omar's last message in STATE\\last_prompt\\<session>.txt.
  Transcript = rollout JSONL (tool calls = custom_tool_call / function_call items).
- agy (~\\.gemini\\config\\hooks.json, antigravity.google/docs/hooks.md): camelCase input (conversationId,
  transcriptPath, lastUserInput, continuationActive); Stop continues with {"decision":"continue"}, SessionStart speaks
  through injectSteps. Transcript = brain\\<id>\\.system_generated\\logs\\transcript.jsonl.
- Every SessionStart registers (agent, session, cwd, transcript) in STATE\\sessions.jsonl, so the "previous session was
  never reviewed" line looks at the last session in the same folder whatever tool ran it.
"""
import glob, json, os, re, sys, time

ROOT = os.environ.get("CLAUDE_WORKFLOW") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
MIN_EDITS, MIN_BASH = 3, 12
SHORT_MSG = 40
STATE = os.path.join(os.path.expanduser("~"), ".claude", "state")
MARKS = os.path.join(STATE, "kit_review")
REGISTRY = os.path.join(MARKS, "sessions.jsonl")
PROMPTS = os.path.join(STATE, "last_prompt")
AGENT = sys.argv[sys.argv.index("--agent") + 1] if "--agent" in sys.argv[:-1] else "claude"
AGENT_NAME = {"claude": "Claude Code", "codex": "Codex", "agy": "Antigravity"}
# closing phrases (Egyptian Arabic + English): only in a short last message
CLOSE_WORDS = re.compile(
    r"(خلصنا|خلاص كده|كده تمام|تمام كده|كفاية كده|هنقفل|اقفل الجلسة|نقفل|سلام|شكرا|شكراً|تسلم|يعطيك العافية|"
    r"\bdone\b|\bthanks\b|\bbye\b|wrap ?up)", re.I)
# explicit review requests: any length
REVIEW_WORDS = re.compile(
    r"(حدّ?ث الكيتس|راجع الكيتس|مراجعة الكيتس|حدّ?ث الورك ?فلو|اعمل المراجعة|update the kits)", re.I)


def last_user_text(path):
    """Text of the last message Omar typed (tool results and system notices don't count)."""
    last = ""
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if '"type":"user"' not in line and '"type": "user"' not in line:
                continue
            try:
                m = json.loads(line).get("message", {})
            except Exception:
                continue
            c = m.get("content")
            if isinstance(c, str):
                txt = c
            elif isinstance(c, list):
                txt = " ".join(p.get("text", "") for p in c if isinstance(p, dict) and p.get("type") == "text")
            else:
                txt = ""
            txt = txt.strip()
            if txt and not txt.startswith("<"):          # skip <task-notification>, <system-reminder>, hook echoes
                last = txt
    return last


def wants_review(txt):
    if REVIEW_WORDS.search(txt):
        return True
    return len(txt) < SHORT_MSG and bool(CLOSE_WORDS.search(txt))


AGY_EDIT = re.compile(r'"(?:name|toolName)"\s*:\s*"(?:write_to_file|replace_file_content|multi_replace_file_content|edit_file)"')
AGY_TOOL = re.compile(r'"(?:name|toolName)"\s*:\s*"[a-z_]+"')
CODEX_EDIT = re.compile(r"apply_patch|Set-Content|Out-File|WriteAllText|writeFile")


def count_tools(path, agent="claude"):
    """Counts only (never loads the transcript into context): (edits, shells).
    codex / agy: shells = every tool call (their shells and file tools are not told apart the same way)."""
    edits = shells = 0
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            if agent == "codex":
                if '"type":"custom_tool_call"' in line or '"type":"function_call"' in line:
                    shells += 1
                    edits += 1 if CODEX_EDIT.search(line) else 0
            elif agent == "agy":
                if '"PLANNER_RESPONSE"' in line:
                    edits += len(AGY_EDIT.findall(line))
                    shells += len(AGY_TOOL.findall(line))
            else:
                if '"tool_use"' not in line:
                    continue
                edits += line.count('"name":"Write"') + line.count('"name":"Edit"')
                shells += line.count('"name":"Bash"') + line.count('"name":"PowerShell"')
    return edits, shells


def norm(d):
    """One shape for the three agents: session id, transcript, cwd, last user text (when the input carries it)."""
    if AGENT == "agy":
        txt = re.sub(r"</?USER_REQUEST>", "", d.get("lastUserInput") or "").strip()
        return d.get("conversationId") or "unknown", d.get("transcriptPath") or "", d.get("cwd") or "", txt
    return d.get("session_id") or "", d.get("transcript_path") or "", d.get("cwd") or "", None


def register(sid, path, cwd):
    if not sid or not path:
        return
    os.makedirs(MARKS, exist_ok=True)
    with open(REGISTRY, "a", encoding="utf-8") as f:
        f.write(json.dumps({"agent": AGENT, "sid": sid, "cwd": cwd, "transcript": path, "t": int(time.time())},
                           ensure_ascii=False) + "\n")


def same_folder(a, b):
    return a and b and os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))


def say(text, event):
    """Context line for SessionStart in each agent's own shape."""
    if AGENT == "agy":
        print(json.dumps({"injectSteps": [{"systemMessage": {"systemMessage": text}}]}, ensure_ascii=True))
    elif AGENT == "codex":
        print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}}, ensure_ascii=True))
    else:
        print(text)


def read_mark(sid):
    mark = os.path.join(MARKS, sid + ".done")
    if os.path.exists(mark):
        try:
            e, s = (int(x) for x in open(mark).read().split())
            return e, s
        except Exception:
            pass
    return 0, 0


def unreviewed(edits, shells, last_e, last_s):
    return edits - last_e >= MIN_EDITS or shells - last_s >= MIN_BASH


def session_start(d):
    source = d.get("source", "startup")
    if source not in ("startup", "clear") and AGENT != "agy":
        return
    sid, cur, cwd, _ = norm(d)
    register(sid, cur, cwd)
    # Candidates: (mtime, agent, sid, transcript). Claude: the other transcripts of this project folder.
    cands = []
    folder = os.path.dirname(cur) if (AGENT == "claude" and cur) else ""
    if folder and os.path.isdir(folder):
        cur_id = sid or os.path.splitext(os.path.basename(cur))[0]
        for p in glob.glob(os.path.join(folder, "*.jsonl")):
            s = os.path.splitext(os.path.basename(p))[0]
            if s != cur_id:
                cands.append((os.path.getmtime(p), "claude", s, p))
    # Every agent: the sessions the registry saw in the same working folder (any tool).
    if cwd and os.path.exists(REGISTRY):
        try:
            for line in open(REGISTRY, encoding="utf-8"):
                try:
                    e = json.loads(line)
                except Exception:
                    continue
                if e.get("sid") != sid and same_folder(e.get("cwd"), cwd) and os.path.exists(e.get("transcript", "")):
                    cands.append((os.path.getmtime(e["transcript"]), e["agent"], e["sid"], e["transcript"]))
        except Exception:
            pass
    if not cands:
        return
    _, agent, psid, prev = max(cands)
    try:
        edits, shells = count_tools(prev, agent)
    except Exception:
        return
    if unreviewed(edits, shells, *read_mark(psid)):
        say("مراجعة الكيتس: الجلسة اللي فاتت في نفس الفولدر (%s) اتقفلت من غير مراجعة (%d تعديل ملف، %d أمر). "
            "الترانسكريبت: %s . قول لعمر في سطر واسأله يراجعها ولا لأ، ومتقراش الترانسكريبت كله."
            % (AGENT_NAME.get(agent, agent), edits, shells, prev), "SessionStart")


def save_prompt(d):
    """codex UserPromptSubmit: keep Omar's last message for the Stop hook (Codex's Stop input has no user text)."""
    sid, prompt = d.get("session_id") or "", d.get("prompt") or ""
    if sid and prompt:
        os.makedirs(PROMPTS, exist_ok=True)
        with open(os.path.join(PROMPTS, sid + ".txt"), "w", encoding="utf-8") as f:
            f.write(prompt)


def last_text(d, path, txt):
    if AGENT == "claude":
        return last_user_text(path)
    if AGENT == "agy":
        return txt or ""
    p = os.path.join(PROMPTS, (d.get("session_id") or "") + ".txt")
    return open(p, encoding="utf-8").read().strip() if os.path.exists(p) else ""


def stop(d):
    if d.get("stop_hook_active") or d.get("continuationActive"):
        return
    if AGENT == "agy" and d.get("terminationReason") not in (None, "NO_TOOL_CALL"):
        return
    sid, path, _, txt = norm(d)
    try:
        if not wants_review(last_text(d, path, txt)):
            return
    except Exception:
        return
    sid = sid or "unknown"
    last_e, last_s = read_mark(sid)
    try:
        edits, shells = count_tools(path, AGENT)
    except Exception:
        return
    if not unreviewed(edits, shells, last_e, last_s):
        return
    os.makedirs(MARKS, exist_ok=True)
    open(os.path.join(MARKS, sid + ".done"), "w").write("%d %d" % (edits, shells))
    reason = (
        "مراجعة آخر الجلسة: الجلسة بتقفل، فراجع كل اللي اتعلمته فيها مرة واحدة، وعدّي على القايمة دي بند بند "
        "(الأماكن وسلّم الترقية وشكل القاعدة في {R}\\START-HERE.md قسم 7، واقرا القسم قبل ما تعدّل):\n"
        "سلّم الترقية: ملاحظة على نسخة شغالة = PROJECT_STATE.md بتاع الريل بس. بعد اعتماد الريل، اللي ثبت يتنقل لملف العميل في Kit_04. "
        "تدخل Kit_01 في حالتين بس: حقيقة تقنية (خطأ أداة وحله)، أو ذوق اتكرر عند عميلين أو عمر قال صريح «دي في كل الريلز».\n"
        "شكل القاعدة: سطرين بالكتير: إيه + الرقم + النوع ([تقني] أو [ذوق عمر] أو [عميل]) + الريل والتاريخ. الحكاية وكلام العميل مكانهم CHANGELOG.md.\n"
        "1) تصحيحات وتفضيلات المستخدم: القاعدة في مكانها الواحد حسب السلّم (Kit_01 من 01 لـ 05، أو {R}\\TALK-TO-ME.md للكلام العام، أو {R}\\VIDEO-SESSIONS.md لجلسات الفيديو والمنتور).\n"
        "2) أخطاء وقعت فيها وحلها (سكريبت، رندر، أداة، أمر علّق): قسم الـ gotchas في الملف المناسب (غالبًا Kit_01\\04_ae_mcp_playbook.md).\n"
        "3) ترتيب الشغل والخطوات، أو طريقة أحسن لحاجة: Kit_01\\01_workflow.md.\n"
        "4) السكيلز: أي سكيل استخدمتها أو اتعلمت حاجة تخصها (free-llm-delegate، reel-sound-design، logo-on-object، style-...): عدّل SKILL.md "
        "أو references جواها في Kit_01_General_Video_Rules\\skills\\. ولو تكنيك جديد اتكرر واتعتمد، اقترح سكيل جديدة.\n"
        "5) العميل: لو الشغل ريل لعميل، أي ملاحظة أو قرار ستايل يخصه (ترانزيشنز، صوت، كادر، ألوان، فوتيج، شكل النسخة المعتمدة) "
        "يروح لـ Kit_04_Clients\\<الكود> - <الاسم>.md. اقراه كله، وشيل أو صلّح أي كلام فيه بقى قديم أو بيعارض الجديد "
        "(CLA R1: الملف فضل يقول «ووش مع كل ترانزيشن» بعد ما عمر رفضه).\n"
        "6) الريل نفسه: PROJECT_STATE.md (وHANDOFF.md لو موجود) بالحالة وآخر نسخة، عشان أي اكونت يكمّل.\n"
        "7) مسارات أو أدوات جديدة على الجهاز: THIS-PC.md.\n"
        "8) لو الجلسة كانت شغل في ريل: حدّث صف الريل في {R}\\METRICS.csv (أو ضيف صف لو مش موجود) وتأكد إن خانات `type` و`class` و`versions_to_approval` و`status` مش فاضية، "
        "وزوّد `sessions` بـ 1 واكتب الكريدت لكل خدمة (تقدر تستخدم `tools\\update_metrics.py` لعد النسخ من فولدر الريل). الرقم اللي مش متأكد منه سيبه فاضي، متخمّنش. "
        "الأعمدة في أول سطر في الملف، وشكل الكريدت (magnific:320;higgsfield:45) في START-HERE.md قسم 7.\n"
        "القواعد: لو في قاعدة قديمة أضعف استبدلها، ولو مكررة ادمجها، ولو جديدة حطها في مكانها المنطقي مش في آخر الملف، "
        "ومتكتبش نفس القاعدة في مكانين. عدّل في {R} نفسه على الجهاز (مش worktree ولا clone تاني)، على فرع master.\n"
        "قبل الحفظ (قرار عمر 11 نوفمبر 2026): اعرض على عمر ملخص عربي 5 سطور بالتعديلات (إيه اتغير وفين)، واستنى موافقته. "
        "متعملش commit قبل ما يوافق.\n"
        "بعد موافقته: سطر واحد في CHANGELOG.md للجلسة كلها (واكتب فيه الأداة: {A})، وcommit واحد؛ هوك الـ commit بينسخ السكيلز "
        "وملفات القواعد للتلات أدوات لوحده لو اتغيرت، وبيرفع على GitHub. لو بند مالوش جديد عدّيه، ولو مفيش جديد خالص قول كده في سطر واحد بس."
    ).replace("{R}", ROOT).replace("{A}", AGENT_NAME.get(AGENT, AGENT))
    decision = "continue" if AGENT == "agy" else "block"
    print(json.dumps({"decision": decision, "reason": reason}, ensure_ascii=True))


def main():
    try:
        d = json.load(sys.stdin)
    except Exception:
        return
    if "--session-start" in sys.argv:
        session_start(d)
    elif "--prompt" in sys.argv:
        save_prompt(d)
    else:
        stop(d)

main()
