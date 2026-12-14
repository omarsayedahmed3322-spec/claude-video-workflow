"""PreToolUse hook: ask Omar before any MCP tool that spends credits.

Installed in ~/.claude/settings.json by install.py (hooks.PreToolUse, matcher on any mcp__ server whose
name contains elevenlabs, magnific or higgsfield, or whose name is a connector id).
Read-only tools (balance, model lists, search, cost lookup) pass with no question.

Connector ids (2026-11-25): the desktop app names a claude.ai connector by its id, not its name
(`mcp__<connector id>__generate_video` is Higgsfield), so a name-only match let those tools spend with no question.
  - Known ids are passed on the hook's command line in settings.json, one per service:
        credit_guard_hook.py --id <connector id>=higgsfield --id <connector id>=magnific
    They belong to this account, so they live in settings.json (per machine), not in this file. THIS-PC.md lists them.
  - A connector id that was not passed (new PC, connector added again): the hook still asks when the tool name
    clearly generates media (GENERATE_WORDS), and says the connector is not registered.

Company rule (Omar, plan phase 1, 11 Nov 2026):
  - Magnific belongs to AG1: no extra warning when the session folder is under Clients\\AG1\\.
  - Higgsfield belongs to AG2: no extra warning when the session folder is under Clients\\AG2\\.
  - Outside both: still only ASK (never deny), because the session folder is not always the work folder.
Higgsfield is a claude.ai connector (01_workflow §D); it was not loaded in the 11 Nov 2026 session,
so its tool names were not seen: like Magnific, every tool asks unless its name is a lookup.
Browser generation (Flow, Higgsfield in Chrome) and free_llm.py image are NOT covered by this hook.

Three agents (Omar, 14 Dec 2026), `--agent claude|codex|agy` (default claude), same rules, each agent's own shapes:
- codex (~\.codex\hooks.json): same input as Claude, but PreToolUse has no "ask" (learn.chatgpt.com/docs/hooks).
  So "ask" = deny with a reason telling Codex to ask Omar in the chat; the tool name is kept as pending, and
  `--prompt` (UserPromptSubmit) turns it into a one-time approval if Omar's next message says yes (YES_WORDS, no NO_WORDS).
- agy (~\.gemini\config\hooks.json): toolCall {name, args}; an MCP call is name "call_mcp_tool" with args
  ServerName / ToolName, or "mcp_<server>_<tool>" for eager servers. Output {"decision": "ask"|"deny", "reason"}.
"""
import json
import os
import re
import sys

AGENT = sys.argv[sys.argv.index("--agent") + 1] if "--agent" in sys.argv[:-1] else "claude"
PENDING = os.path.join(os.path.expanduser("~"), ".claude", "state", "credit_guard")
YES_WORDS = re.compile(r"(موافق|وافقت|أيوه|ايوه|ايوا|اه|آه|تمام|ماشي|اوك|اوكي|نفّ?ذ|اعمل|\bok\b|\byes\b|go ahead)", re.I)
NO_WORDS = re.compile(r"(^|\s)(لا|لأ|لاء)(\s|$)|متعملش|ما تعملش|بلاش|استنى|\bno\b|\bstop\b", re.I)

# ElevenLabs: names read from the live MCP on 11 Nov 2026. Spend = the tools whose own
# description carries "COST WARNING". Everything else on elevenlabs is read-only.
ELEVENLABS_SPEND = {
    "add_knowledge_base_to_agent", "compose_music", "create_agent", "create_voice_from_preview",
    "isolate_audio", "make_outbound_call", "simulate_conversation", "speech_to_speech",
    "speech_to_text", "text_to_sound_effects", "text_to_speech", "text_to_voice",
    "upload_music_for_inpainting", "video_to_music", "voice_clone",
}
# Magnific / Higgsfield tool names are not visible (Magnific needs sign-in, Higgsfield has no MCP),
# so for them every tool asks unless its name is clearly a lookup.
# wait/show/read/view added 2026-11-23 (CLG R7): creations_wait only polls a running job, it was asking every 30 s.
# transactions/display/quote/estimate/explore/inspect/describe added 2026-11-25 from Higgsfield's live tool list.
READ_WORDS = re.compile(r"(^|_)(get|list|search|check|balance|credits?|cost|status|models?|account|usage|history|wait|show|read|view|metadata|simulate|lineage|notifications|profile|guides?|transactions|display|quote|estimate|explore|inspect|describe)(_|$)")
# A server named by a bare connector id that no --id names: ask only for tools that clearly generate media.
UUID_SERVER = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
GENERATE_WORDS = re.compile(r"(^|_)(generate|upscale|outpaint|reframe|animate|tts|compose|execute_preset|motion_control|voice_change|voice_clone|create_voice)(_|$)")

COMPANY = {
    "elevenlabs": ("ElevenLabs", None),
    "magnific": ("Magnific", "AG1"),
    "higgsfield": ("Higgsfield", "AG2"),
}
COMPANY_NAME = {"AG1": "AG1", "AG2": "AG2"}


def connector_ids(argv):
    """--id <connector id>=<service> pairs from the command line -> {id: service}. Bad pairs are ignored."""
    ids = {}
    for i, a in enumerate(argv):
        if a == "--id" and i + 1 < len(argv) and "=" in argv[i + 1]:
            cid, _, service = argv[i + 1].partition("=")
            if cid.strip() and service.strip().lower() in COMPANY:
                ids[cid.strip().lower()] = service.strip().lower()
    return ids


def tool_name(data):
    """mcp__<server>__<tool> for every agent (agy names MCP calls its own way)."""
    if AGENT != "agy":
        return data.get("tool_name", "")
    call = data.get("toolCall") or {}
    name, args = call.get("name", ""), call.get("args") or {}
    if name == "call_mcp_tool":
        return "mcp__%s__%s" % (args.get("ServerName", ""), args.get("ToolName", ""))
    m = re.match(r"mcp_([A-Za-z0-9-]+)_(.+)$", name)
    return "mcp__%s__%s" % (m.group(1), m.group(2)) if m else name


def emit(decision, reason, data, tool):
    """decision = ask | deny, in the calling agent's shape."""
    if AGENT == "agy":
        print(json.dumps({"decision": decision, "reason": reason}, ensure_ascii=False))
        return
    if AGENT == "codex" and decision == "ask":
        sid = data.get("session_id") or "unknown"
        p = os.path.join(PENDING, sid + ".json")
        state = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
        if state.get("approved") == tool:          # Omar said yes to this exact tool: let it through once
            state.pop("approved")
            json.dump(state, open(p, "w", encoding="utf-8"))
            return
        os.makedirs(PENDING, exist_ok=True)
        json.dump({"pending": tool}, open(p, "w", encoding="utf-8"))
        decision = "deny"
        reason += " (Codex مالوش سؤال موافقة في الهوك: اسأل عمر السؤال ده في الشات بسطر واحد ووقف. لو رده موافقة، جرّب نفس الأداة تاني وهتعدّي مرة واحدة.)"
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": decision,
                                             "permissionDecisionReason": reason}}, ensure_ascii=False))


def prompt(data):
    """codex UserPromptSubmit: Omar's answer to a pending credit question becomes a one-time approval."""
    sid = data.get("session_id") or "unknown"
    p = os.path.join(PENDING, sid + ".json")
    if not os.path.exists(p):
        return 0
    state = json.load(open(p, encoding="utf-8"))
    text = data.get("prompt") or ""
    if state.get("pending"):
        state = {"approved": state["pending"]} if (YES_WORDS.search(text) and not NO_WORDS.search(text)) else {}
        json.dump(state, open(p, "w", encoding="utf-8"))
    return 0


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    if "--prompt" in sys.argv:
        return prompt(data)
    tool = tool_name(data)
    m = re.match(r"mcp__(.+?)__(.+)$", tool)
    if not m:
        return 0
    # Server may be "magnific" (local MCP) or "claude_ai_Higgsfield" (claude.ai connector): match by substring.
    raw, name = m.group(1).lower(), m.group(2)
    server = next((k for k in COMPANY if k in raw), None)
    if not server:
        server = next((v for k, v in connector_ids(sys.argv).items() if k in raw), None)
    low = name.lower()
    if not server:
        # Unregistered connector id: only a tool that clearly generates media asks.
        if UUID_SERVER.match(raw) and GENERATE_WORDS.search(low) and not READ_WORDS.search(low):
            emit("ask", f"أداة شكلها بتولّد وممكن تصرف كريدت: `{name}` على كونيكتور رقمه `{raw[:8]}` ومش متسجل في هوك الكريدت. توافق؟", data, tool)
        return 0
    if server == "elevenlabs" and name in ELEVENLABS_SPEND and name != "text_to_speech":
        # Omar, 30 Nov 2026 (CLU R2): ElevenLabs is for text_to_speech ONLY. Deny the rest outright, no question
        # («اليفن لابس يستخدم تكست تو سبيتش فقط. ممنوع اي شئ غير ده. ولا تبعتلي ريكويست اصلا»).
        # Transcription = agy/Gemini (skill free-llm-delegate) + whisper for timing.
        emit("deny", f"ممنوع: ElevenLabs لـ text_to_speech بس (عمر، 30 نوفمبر 2026). `{name}` مرفوضة. التفريغ بـ agy/جيميناي (free-llm-delegate) والتوقيت بـ whisper.", data, tool)
        return 0
    if server == "elevenlabs":
        spend = name in ELEVENLABS_SPEND
    else:
        spend = not READ_WORDS.search(low)
    if not spend:
        return 0

    label, owner = COMPANY[server]
    cwd = (data.get("cwd") or "").replace("/", "\\").lower()
    reason = f"أداة بتصرف كريدت: `{name}` على اكونت {label}."
    if owner:
        inside = ("\\clients\\" + owner + "\\") in cwd + "\\"
        if inside:
            reason += f" الاكونت ده بتاع {COMPANY_NAME[owner]}، والجلسة في فولدر {COMPANY_NAME[owner]}."
        else:
            reason += f" تنبيه: الاكونت ده بتاع {COMPANY_NAME[owner]} بس، والجلسة مش في فولدر {COMPANY_NAME[owner]}."
    reason += " توافق؟"

    emit("ask", reason, data, tool)
    return 0


if __name__ == "__main__":
    sys.exit(main())
