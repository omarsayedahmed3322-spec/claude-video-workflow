"""PostToolUse hook on mcp__ccd_session__start_session: remind Claude to put the executor session on Opus 5.5 high.

Rule (Omar, 4 Dec 2026, TALK-TO-ME.md): execution of any video, for any client or company, always runs on
Opus 5.5 at effort high, whatever the parent session's own effort is. Fable only plans, reviews and mentors.
The desktop app opens a started session at the parent's effort (often medium) even when high was asked,
so the check has to happen after every start. This hook only adds a reminder to the context; it changes nothing.
Installed in ~/.claude/settings.json (hooks.PostToolUse, matcher mcp__ccd_session__start_session).
"""
import json
import sys

MSG = (
    "قاعدة عمر (VIDEO-SESSIONS.md): سيشن التنفيذ لأي فيديو لازم يبقى Opus 5.5 على effort high، مهما كان effort الجلسة دي. "
    "لو السيشن ده منفّذ فيديو واتفتح فعلًا: اعمل get_session عليه دلوقتي، ولو الموديل مش claude-opus-5-5 اعمل "
    "set_session_model، ولو الـ effort مش high اعمل set_session_effort high. التعديل بيمشي من الدور الجاي بس، فالدور الشغال "
    "بيفضل على القديم: ابعت SendMessage «نفّذ ده وكمّل من مكانك» وبعدها stop_session فورًا، واتأكد بـ get_session إنه high وشغال. "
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
