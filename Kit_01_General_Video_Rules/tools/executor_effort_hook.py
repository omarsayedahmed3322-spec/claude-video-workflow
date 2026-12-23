"""PostToolUse hook on mcp__ccd_session__start_session: remind Claude to put a video executor session on effort high.

Rule (Omar, 4 Dec 2026; model name dropped 23 Dec 2026): execution of any video runs at effort high, whatever the parent
session's own effort is. No model is named here: the executor keeps the model it opened with, or the one Omar asked for
(VIDEO-SESSIONS.md, roles are not tied to a model). A fixed name went stale and pulled Opus 5.6 sessions back to 5.5.
The desktop app opens a started session at the parent's effort (often medium) even when high was asked,
so the check has to happen after every start. This hook only adds a reminder to the context; it changes nothing.
Installed in ~/.claude/settings.json (hooks.PostToolUse, matcher mcp__ccd_session__start_session).
"""
import json
import sys

MSG = (
    "قاعدة عمر (VIDEO-SESSIONS.md): سيشن التنفيذ لأي فيديو على effort high، مهما كان effort الجلسة دي. الموديل سيبه زي ما "
    "اتفتح، إلا لو عمر سمّى موديل. لو السيشن ده منفّذ فيديو واتفتح فعلًا: اعمل get_session عليه، ولو الـ effort مش high اعمل "
    "set_session_effort high. التعديل بيمشي من الدور الجاي بس، فالدور الشغال بيفضل على القديم: ابعت SendMessage "
    "«نفّذ ده وكمّل من مكانك» وبعدها stop_session فورًا، واتأكد بـ get_session إنه high وشغال. "
    "لو السيشن مش تنفيذ فيديو (قراية، بحث) تجاهل السطر ده."
)


def main():
    try:
        sys.stdin.read()
    except Exception:
        pass
    sys.stdout.reconfigure(encoding="utf-8")
    json.dump({"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": MSG}}, sys.stdout, ensure_ascii=False)


if __name__ == "__main__":
    main()
