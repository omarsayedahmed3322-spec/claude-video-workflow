r"""Install the Claude-Workflow system on this PC for the Claude account(s) that use this Windows user.
Run from anywhere:   python install.py            (the repo root = the folder this file is in)
Dry test:            python install.py --claude-dir <temp folder> --archive <temp folder> --no-env --no-plugins
Show only:           python install.py --dry-run   (prints every step, writes nothing)

What it does (each step is idempotent: running it twice changes nothing the second time):
 1. Backs up <claude-dir>\settings.json and CLAUDE.md to <archive>\<date>\claude-config\ (never deletes anything).
 2. settings.json: sets env.CLAUDE_WORKFLOW = the repo root and merges workflow hooks (including review at Stop,
    SessionStart and SessionEnd). A hook whose command already runs the same script is updated in place, so an old
    path is replaced, not duplicated. Every other key in settings.json stays as it was.
 3. Syncs the Kit skills to all three hosts or a custom <claude-dir>\skills (Kit_01_General_Video_Rules\tools\sync_skills.ps1).
 4. CLAUDE.md: adds the line @<root>/TALK-TO-ME.md if no @...TALK-TO-ME.md line is there (creates the file if needed).
 5. Windows user env var CLAUDE_WORKFLOW (for After Effects and terminals outside Claude Code). --no-env skips it.
 6. git config core.hooksPath .githooks (auto-push + skill sync after each commit), if the root is a git clone.
 7. Plugins in Kit_01_General_Video_Rules\tools\claude_plugins.json: `claude plugin marketplace add` + `claude plugin
    install -s user`. With --claude-dir the CLI gets CLAUDE_CONFIG_DIR=<claude-dir>. --no-plugins skips it.
Formats checked against the Claude Code docs on 13 Nov 2026 (settings / hooks / memory / plugins pages).
"""
import argparse, datetime, json, os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(ROOT, "Kit_01_General_Video_Rules", "tools")
FWD = ROOT.replace("\\", "/")

# (event, matcher or None, script file, extra args, python flags, timeout) - same as Omar's PC on 13 Nov 2026
HOOKS = [
    # Second half of the matcher = a server named by a bare connector id (the desktop app names claude.ai connectors
    # that way). The ids themselves are per account: they are added by hand as " --id <id>=higgsfield" on the hook's
    # command (NEW-PC-SETUP.md), and merge_settings keeps them when it updates the hook.
    ("PreToolUse", "^mcp__(.*([Ee]leven[Ll]abs|[Mm]agnific|[Hh]iggsfield)|[0-9a-f]{8}-[0-9a-f]{4}-)", "credit_guard_hook.py", "", "-I -X utf8 ", 10),
    ("SessionEnd", None, "kit_review_hook.py", " --session-end", "-I -X utf8 ", 3),
    ("Stop", None, "kit_review_hook.py", "", "-I -X utf8 ", 20),
    ("SessionStart", "startup|resume|clear", "kit_review_hook.py", " --session-start", "-I -X utf8 ", 10),
    # Executor sessions for any video run at effort high, no fixed model: reminder after every start_session (Omar, 4 and 23 Dec 2026)
    ("PostToolUse", "^mcp__ccd_session__start_session$", "executor_effort_hook.py", "", "-I -X utf8 ", 10),
    # Every agent's rules file is generated from ALL-AGENTS.md + TALK-TO-ME.md + client CLAUDE.md (14 Dec 2026)
    ("SessionStart", "startup|resume|clear", "sync_agent_rules.py", " --quiet", "-I -X utf8 ", 20),
]
CREDIT_MATCHER = HOOKS[0][1]

# Codex and Antigravity get the same hooks (Omar, 14 Dec 2026: one track for Claude Code, Codex and Antigravity).
# (event, script, args) - the scripts map each agent's input/output shapes themselves (--agent codex|agy).
# Codex: learn.chatgpt.com/docs/hooks (no "ask" in PreToolUse: the credit hook asks through the chat + UserPromptSubmit).
# Antigravity: antigravity.google/docs/hooks.md (user hooks in ~\.gemini\config\hooks.json, MCP = call_mcp_tool).
AGENT_HOOKS = {
    "codex": [("SessionStart", "sync_agent_rules.py", " --quiet"),
              ("SessionStart", "kit_review_hook.py", " --agent codex --session-start"),
              ("UserPromptSubmit", "kit_review_hook.py", " --agent codex --prompt"),
              ("UserPromptSubmit", "credit_guard_hook.py", " --agent codex --prompt"),
              ("PreToolUse", "credit_guard_hook.py", " --agent codex{IDS}"),
              ("Stop", "kit_review_hook.py", " --agent codex"),
              ("SessionEnd", "kit_review_hook.py", " --agent codex --session-end")],
    "agy": [("SessionStart", "sync_agent_rules.py", " --inject-agy"),   # also hands agy the client file above its folder
            ("SessionStart", "kit_review_hook.py", " --agent agy --session-start"),
            ("Stop", "kit_review_hook.py", " --agent agy"),
            ("PreToolUse", "credit_guard_hook.py", " --agent agy{IDS}")],
}


def agent_hook_files(settings):
    """{path: json} for Codex and Antigravity, from AGENT_HOOKS. Connector ids come from the Claude credit hook."""
    ids = ""
    for g in settings.get("hooks", {}).get("PreToolUse", []):
        for h in g.get("hooks", []):
            if "credit_guard_hook.py" in h.get("command", ""):
                ids = "".join(" --id " + x for x in re.findall(r"--id\s+(\S+)", h["command"]))
    cmd = lambda script, args: 'python -I -X utf8 "%s/Kit_01_General_Video_Rules/tools/%s"%s' % (FWD, script, args.replace("{IDS}", ids))
    home, out = os.path.expanduser("~"), {}
    if os.path.isdir(os.path.join(home, ".codex")):
        ev = {}
        for event, script, args in AGENT_HOOKS["codex"]:
            matcher = {"SessionStart": "startup|resume|clear", "PreToolUse": CREDIT_MATCHER}.get(event)
            timeout = 3 if event == "SessionEnd" else 10 if event in ("UserPromptSubmit", "PreToolUse") else 20
            groups = ev.setdefault(event, [{"matcher": matcher, "hooks": []} if matcher else {"hooks": []}])
            groups[0]["hooks"].append({"type": "command", "command": cmd(script, args), "timeout": timeout})
        out[os.path.join(home, ".codex", "hooks.json")] = {
            "description": "Omar workflow hooks, same as Claude Code's (install.py AGENT_HOOKS; START-HERE.md section 7)", "hooks": ev}
    if os.path.isdir(os.path.join(home, ".gemini")):
        ev = {}
        for event, script, args in AGENT_HOOKS["agy"]:
            h = {"type": "command", "command": cmd(script, args), "timeout": 10 if event == "PreToolUse" else 20}
            if event in ("PreToolUse", "PostToolUse"):     # tool events: matcher groups
                ev.setdefault(event, [{"matcher": "call_mcp_tool|mcp_.*", "hooks": []}])[0]["hooks"].append(h)
            else:                                          # SessionStart / Stop: a flat list of handlers (agy refuses groups,
                ev.setdefault(event, []).append(h)         # cli.log 14 Dec 2026: "command hook must specify 'command'")
        out[os.path.join(home, ".gemini", "config", "hooks.json")] = {"omar-workflow": ev}
    return out


def codex_root_marker(dry):
    p = os.path.join(os.path.expanduser("~"), ".codex", "config.toml")
    if not os.path.exists(p):
        return
    s = open(p, encoding="utf-8").read()
    if "project_root_markers" in s:
        say("codex config.toml: project_root_markers already there")
        return
    say("codex config.toml: add project_root_markers = [\".git\", \".workflow-root\"]")
    if not dry:
        line = 'project_root_markers = [".git", ".workflow-root"]   # client folders have no .git (14 Dec 2026)\n'
        i = s.find("\n[")                    # a top-level key has to come before the first [table]
        s = line + s if i < 0 else s[:i + 1] + line + s[i + 1:]
        open(p, "w", encoding="utf-8", newline="\n").write(s)


def say(msg):
    print(msg, flush=True)


def backup(paths, archive, dry):
    dst = os.path.join(archive, datetime.date.today().isoformat(), "claude-config")
    for p in paths:
        if not os.path.exists(p):
            continue
        name = os.path.basename(p) + ".before-install-" + datetime.datetime.now().strftime("%H%M%S")
        say("backup: %s -> %s" % (p, os.path.join(dst, name)))
        if not dry:
            os.makedirs(dst, exist_ok=True)
            shutil.copy2(p, os.path.join(dst, name))
            with open(os.path.join(dst, "README.txt"), "a", encoding="utf-8") as f:
                f.write("%s came from %s (install.py, %s)\n" % (name, p, datetime.datetime.now().isoformat(" ", "seconds")))


def merge_agent_hooks(old, desired):
    """Preserve hooks belonging to other workflows, including mixed Codex groups."""
    from copy import deepcopy
    result = deepcopy(old or {})
    if "omar-workflow" in desired:
        result.update(desired)
        return result
    result.setdefault("description", desired["description"])
    events = result.setdefault("hooks", {})
    for name, groups in desired["hooks"].items():
        kept = []
        for group in events.get(name, []):
            handlers = [h for h in group.get("hooks", []) if not any(
                "/tools/" + script in h.get("command", "").replace(chr(92), "/")
                and "Kit_01_General_Video_Rules" in h.get("command", "")
                for script in ("kit_review_hook.py", "sync_agent_rules.py", "credit_guard_hook.py"))]
            if handlers:
                kept.append(dict(group, hooks=handlers))
        events[name] = kept + deepcopy(groups)
    return result


def merge_settings(s):
    s.setdefault("env", {})["CLAUDE_WORKFLOW"] = ROOT
    hooks = s.setdefault("hooks", {})
    for event, matcher, script, args, flags, timeout in HOOKS:
        cmd = 'python %s"%s/Kit_01_General_Video_Rules/tools/%s"%s' % (flags, FWD, script, args)
        want = {"type": "command", "command": cmd, "timeout": timeout}
        groups = hooks.setdefault(event, [])
        done = False
        for g in groups:
            # Found by its script, not by its matcher: a matcher that changed here is updated in place
            # instead of leaving the old hook next to a new one.
            for h in g.get("hooks", []):
                if script in h.get("command", "") and (("--session-start" in h["command"]) == ("--session-start" in args)):
                    ids = "".join(re.findall(r' --id \S+', h["command"]))   # this account's connector ids
                    h.update(dict(want, command=cmd + ids)); done = True
                    if matcher is not None:
                        g["matcher"] = matcher
        if not done:
            g = {"hooks": [want]}
            if matcher is not None:
                g = {"matcher": matcher, "hooks": [want]}
            groups.append(g)
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--claude-dir", default=os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(os.path.expanduser("~"), ".claude"))
    ap.add_argument("--archive", default=os.path.join(os.path.dirname(ROOT), "_Archive"))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-env", action="store_true")
    ap.add_argument("--no-plugins", action="store_true")
    a = ap.parse_args()
    cd, dry = os.path.abspath(a.claude_dir), a.dry_run
    settings_p, claude_md = os.path.join(cd, "settings.json"), os.path.join(cd, "CLAUDE.md")
    say("root: %s\nclaude dir: %s%s" % (ROOT, cd, "  (dry run: nothing is written)" if dry else ""))

    backup([settings_p, claude_md], a.archive, dry)

    s = json.load(open(settings_p, encoding="utf-8")) if os.path.exists(settings_p) else {}
    before = json.dumps(s, sort_keys=True)
    s = merge_settings(s)
    if json.dumps(s, sort_keys=True) == before:
        say("settings.json: already up to date")
    else:
        say("settings.json: env.CLAUDE_WORKFLOW + hooks written")
        if not dry:
            os.makedirs(cd, exist_ok=True)
            with open(settings_p, "w", encoding="utf-8", newline="\n") as f:
                json.dump(s, f, indent=2, ensure_ascii=False); f.write("\n")

    sync = os.path.join(TOOLS, "sync_skills.ps1")
    ps = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", sync, "-Dst", os.path.join(cd, "skills")]
    if a.claude_dir == ap.get_default("claude_dir"):
        ps = ps[:5] + [os.path.join(TOOLS, "sync_all_agents.ps1")]
    say("skills: " + " ".join('"%s"' % x if " " in x else x for x in ps))
    if not dry:
        r = subprocess.run(ps, capture_output=True, text=True)
        say("  %d skills synced%s" % (r.stdout.count("synced:"), "" if r.returncode == 0 else " - ERROR: " + r.stderr[-300:]))

    line = "@%s/TALK-TO-ME.md" % FWD.replace(" ", "\\ ")   # CLAUDE.md imports: a space is written as "\ " (memory docs)
    text = open(claude_md, encoding="utf-8").read() if os.path.exists(claude_md) else ""
    lines_md = text.splitlines()
    idx_talk = next((i for i, l in enumerate(lines_md) if l.strip().startswith("@") and l.strip().endswith("TALK-TO-ME.md")), None)
    if idx_talk is not None:
        if lines_md[idx_talk].strip() == line:
            say("CLAUDE.md: already points to " + line)
        else:
            say("CLAUDE.md: update %s -> %s" % (lines_md[idx_talk].strip(), line))
            if not dry:
                lines_md[idx_talk] = line
                with open(claude_md, "w", encoding="utf-8", newline="\n") as f:
                    f.write("\n".join(lines_md) + "\n")
    else:
        say("CLAUDE.md: add " + line)
        if not dry:
            with open(claude_md, "a", encoding="utf-8", newline="\n") as f:
                f.write(("\n" if text and not text.endswith("\n") else "") + "\n" + line + "\n")

    if a.claude_dir == ap.get_default("claude_dir"):       # real home only: a test --claude-dir must not touch the real agents
        for p, d in agent_hook_files(s).items():
            old = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None
            d = merge_agent_hooks(old, d)
            if old == d:
                say("hooks: already up to date in " + p)
                continue
            backup([p], a.archive, dry)
            say("hooks: write " + p)
            if not dry:
                with open(p, "w", encoding="utf-8", newline="\n") as f:
                    json.dump(d, f, indent=2, ensure_ascii=False); f.write("\n")
        codex_root_marker(dry)
        say("rules: sync_agent_rules.py")
        if not dry:
            r = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(TOOLS, "sync_agent_rules.py")], capture_output=True, text=True)
            say("  " + ((r.stdout + r.stderr).strip() or "already up to date"))

    if not a.no_env:
        say("user env var: CLAUDE_WORKFLOW=" + ROOT)
        if not dry:
            subprocess.run(["setx", "CLAUDE_WORKFLOW", ROOT], capture_output=True)

    for repo in (ROOT, os.path.join(ROOT, "Kit_04_Clients")):   # the system repo + the private clients repo if cloned here
        if os.path.isdir(os.path.join(repo, ".git")) and os.path.isdir(os.path.join(repo, ".githooks")):
            say("git: core.hooksPath .githooks in " + repo)
            if not dry:
                subprocess.run(["git", "-C", repo, "config", "core.hooksPath", ".githooks"])

    if not a.no_plugins:
        cfg = json.load(open(os.path.join(TOOLS, "claude_plugins.json"), encoding="utf-8"))
        env = dict(os.environ)
        if a.claude_dir != ap.get_default("claude_dir"):
            env["CLAUDE_CONFIG_DIR"] = cd
        claude = shutil.which("claude") or "claude"
        cmds = [[claude, "plugin", "marketplace", "add", src] for src in cfg["marketplaces"].values()]
        cmds += [[claude, "plugin", "install", p, "-s", "user"] for p in cfg["plugins"]]
        for c in cmds:
            say("plugins: " + " ".join(c[1:]))
            if not dry:
                r = subprocess.run(c, capture_output=True, text=True, env=env)
                out = (r.stdout + r.stderr).strip().splitlines()
                say("  " + (out[-1] if out else "ok"))

    if not os.path.isdir(os.path.join(ROOT, "Kit_04_Clients")):
        say("note: no Kit_04_Clients here (client files are a separate private repo). The system works without it.")
    say("done. Start fresh sessions and review Codex Settings > Hooks.")


if __name__ == "__main__":
    main()
