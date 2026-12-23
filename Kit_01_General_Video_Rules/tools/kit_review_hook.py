"""Shared review hooks. SessionEnd saves state only. Stop requests a missing summary once.
State holds counters, paths and decisions, never prompts or assistant text.
Legacy .done files remain readable. A request is never proof of completion.
"""
import argparse, json, os, re, sys, time
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[2]
STATE = Path.home()/".claude"/"state"/"kit_review"
REGISTRY = STATE/"sessions.jsonl"
NAMES = {"claude":"Claude Code", "codex":"Codex", "agy":"Antigravity"}
END = re.compile(r"(?:خلصنا|خلاص كده|كده تمام|تمام كده|كفاي[هة] كده|هنقفل|اقفل الجلس[هة]|نقفل|سلام|شكرا|تسلم|يعطيك العافي[هة]|متشكر|الله ينور|سلمت|سلمته|اتسلم|تم التسليم|\bdone\b|\bthanks\b|\bbye\b|wrap ?up)",re.I)
REQUEST = re.compile(r"حد[ّ]?ث الكيتس|راجع الكيتس|مراجع[هة] الكيتس|حدث الورك ?فلو|اعمل المراجع[هة]|راجع الجلس[هة]|update the kits",re.I)
# In a long message only a request said to the agent counts ("راجع الجلسة"), not one inside a longer word while Omar
# explains the rule ("معناه اني عايزك تراجع الجلسه", 23 Dec 2026).
DIRECT = re.compile(r"(?<!\w)[وف]?(?:"+REQUEST.pattern+")",re.I)
LONG = 80
# Claude Code writes its compaction summary as a user message, after Omar's own last one.
COMPACT = "This session is being continued from a previous conversation"
MORE = re.compile(r"(?:بس|لكن|دلوقتي|بعدها|عايز|محتاج|ممكن|كمل|اعمل|عد[ّ]?ل|شوف|لسه|افتح|ابعت|نفذ|متراجعش|بلاش|ماتعملش|مش|وبعدين|وبعد|ارفع|هات|استنى|then|but|please)\b|[?؟]",re.I)
SUMMARY = re.compile(r"(?m)^[\s#*✓\-]*مراجعة الجلسة[ \t*：:\-]*\r?\n\s*\S")
WRITE = re.compile(r"\b(?:apply_patch|Set-Content|Add-Content|Out-File|WriteAllText|writeFile|write_text|write_bytes|Copy-Item|Move-Item|ae_render\.ps1|aerender)\b",re.I)
SID = re.compile(r"[a-zA-Z0-9_-]{1,150}")
CLIENT = re.compile(r"""[dD]:[\\/]Montage-02[\\/]Clients[\\/][^\r\n"'<>|]+""",re.I)

def user_text(text):
    text=str(text or "")
    m=re.search(r"<USER_REQUEST>(.*?)</USER_REQUEST>",text,re.S)
    if m:text=m[1]
    return text.split("## My request:")[-1].strip()

def intent(text):
    text=re.sub("[\u064b-\u065f\u0640]","",user_text(text))
    if re.search(r"متراجعش|بلاش مراجعة|من غير مراجعة|متحدثش|ماتراجعش",text): return ""
    if (REQUEST if len(text)<LONG else DIRECT).search(text): return "explicit"
    if len(text)<40 and END.search(text) and not MORE.search(text): return "close"
    return ""

def content(m):
    c=m.get("content")
    if isinstance(c,list):
        return "\n".join(str(x.get("text","")) for x in c if isinstance(x,dict) and x.get("type") in ("text","input_text","output_text"))
    return c if isinstance(c,str) else ""

def reel(text):
    for match in reversed(CLIENT.findall(text)):
        p=Path(match.strip().rstrip(" .،"))
        for f in (p,*p.parents):
            if len(f.parts)<4:break
            if (f/"PROJECT_STATE.md").is_file() or (f/"work"/"PROJECT_STATE.md").is_file():
                return str(f)
    return ""

def inspect(path,agent):
    edits=calls=0
    last=reply=project=""
    with open(path,encoding="utf-8-sig",errors="replace") as f:
        for line in f:
            # Avoid decoding large tool outputs, images, reasoning or token logs.
            head=line[:512]
            if agent=="codex" and ('"response_item"' not in head or 'tool_call_output' in head or '"reasoning"' in head):continue
            if agent=="agy" and not ('"USER_INPUT"' in head or '"PLANNER_RESPONSE"' in head):continue
            try:d=json.loads(line)
            except ValueError:continue
            if not isinstance(d,dict):continue
            kind=d.get('type'); tools=[];u=''
            if agent=="codex":
                m=d.get("payload") or {}
                if m.get("type") in ("custom_tool_call","function_call"):tools=[m]
                elif m.get("type")=="message":
                    if m.get("role")=="user":u=content(m)
                    elif m.get("role")=="assistant" and m.get("phase") in (None,"final_answer","final"):reply=content(m)
            elif agent=="agy":
                if kind=="USER_INPUT":u=content(d)
                elif kind=="PLANNER_RESPONSE":
                    tools=d.get("tool_calls") or d.get("toolCalls") or []
                    if content(d):reply=content(d)
            else:
                m=d.get("message") or {}
                if kind=="user" and not d.get("isMeta") and not d.get("isCompactSummary"):u=content(m)
                if u.startswith(COMPACT):u=""
                if kind=="assistant":
                    if content(m):reply=content(m)
                    if isinstance(m.get("content"),list):
                        tools=[v for v in m["content"] if isinstance(v,dict) and v.get("type")=="tool_use"]
            if u and not u.lstrip().startswith(("<system-","<task-","<local-command","<command-","<environment_context>","# AGENTS.md")):
                last=user_text(u);reply=""
                if "montage-02" in last.lower():project=reel(last) or project
            for tool in tools:
                if not isinstance(tool,dict):continue
                name=tool.get("name") or tool.get("toolName") or ""
                if not name:continue
                if agent!="claude" or name in ("Bash","PowerShell"):calls+=1
                if name in ("Edit","Write","MultiEdit","NotebookEdit","apply_patch","write_to_file","replace_file_content","multi_replace_file_content","edit_file","write_file") or (
                    name in ("exec","exec_command","shell_command","shell","run_command","Bash","PowerShell") and WRITE.search(str(tool.get("input") or tool.get("arguments") or tool.get("args") or ""))):
                    edits+=1
    return (edits,calls),last,reply,project

def read(p):
    try:return json.loads(p.read_text(encoding="utf8"))
    except (OSError,ValueError):return {}

def write(p,obj):
    p.parent.mkdir(exist_ok=True,parents=True)
    tmp=p.with_suffix(".tmp-"+str(os.getpid()))
    tmp.write_text(json.dumps(obj,ensure_ascii=False),encoding="utf8")
    os.replace(tmp,p)

def register(rec):
    STATE.mkdir(exist_ok=True,parents=True)
    with REGISTRY.open("a",encoding="utf8") as f:f.write(json.dumps(rec,ensure_ascii=False)+"\n")

def done(sid,state):
    if 'reviewed' in state:return tuple(state['reviewed'])
    try:
        a,b=(STATE/(sid+".done")).read_text().split()
        return int(a),int(b)
    except (OSError,ValueError):return 0,0

def work(now,prev):
    return now[0]-prev[0]>=3 or now[1]-prev[1]>=12

def output(agent,msg,stop=False):
    if stop:
        obj={"decision":"continue" if agent=="agy" else "block","reason":msg}
    elif agent=="agy":obj={"injectSteps":[{"systemMessage":{"systemMessage":msg}}]}
    elif agent=="codex":obj={"hookSpecificOutput":{"hookEventName":"SessionStart","additionalContext":msg}}
    else:print(msg);return
    print(json.dumps(obj))

def previous(rec):
    started=time.monotonic()
    cwd=rec['cwd']
    if not cwd:return
    entries={}
    if REGISTRY.exists():
        for row in REGISTRY.read_text(encoding='utf8',errors='replace').splitlines():
            try:e=json.loads(row)
            except ValueError:continue
            if e.get("sid") and e.get("agent") in NAMES:entries[(e["agent"],e["sid"])]=e
    if rec["agent"]=="claude" and rec["transcript"]:
        for f in Path(rec["transcript"]).parent.glob("*.jsonl"):
            entries.setdefault(("claude",f.stem),dict(cwd=cwd,transcript=str(f),t=f.stat().st_mtime))
    for (ag,sid),e in sorted(entries.items(),key=lambda x:x[1].get("t",0),reverse=True):
        if sid==rec["sid"] or not SID.fullmatch(sid) or not e.get("cwd"):continue
        if os.path.normcase(os.path.abspath(e["cwd"]))!=os.path.normcase(os.path.abspath(cwd)):continue
        st=read(STATE/(ag+"-"+sid+".json"))
        if st.get("status")=="reviewed":break
        if st.get("status") not in ("pending","requested"):
            transcript=Path(e.get("transcript") or "")
            if not transcript.is_file():continue
            if st.get("status")=="idle" and st.get("t",0)>=int(transcript.stat().st_mtime):continue
            # Don't rescan an entire project history at startup.
            if time.monotonic()-started>3:break
            counts,_,reply,project=inspect(transcript,ag)
            if project and os.path.normcase(project)!=os.path.normcase(cwd):continue
            if SUMMARY.search(reply):break
            if not work(counts,done(sid,st)):continue
        output(rec["agent"],"في شغل من %s في نفس الفولدر من غير مراجعة مؤكدة (%s). راجعها وقفّلها أول حاجة (مراجعة + حفظ + تنضيف) لو الجلسة خلصت، ونبّه عمر في سطر. متعيدش اللي اتراجع."%(NAMES[ag],sid))
        break

def run(args,d):
    ag=args.agent
    if d.get("agent_id") or d.get("isSidechain"):return
    sid=d.get("conversationId") or d.get("session_id") or d.get("thread_id") or ""
    if not SID.fullmatch(sid) or (d.get('rootConversationId') or sid)!=sid:return
    file=STATE/(ag+"-"+sid+".json")
    st=read(file)
    path=d.get('transcriptPath') or d.get('transcript_path') or st.get("transcript","")
    cwd=d.get('cwd') or next((x for x in d.get('workspacePaths') or [] if x),"") or st.get('cwd','')
    now=int(time.time())
    rec=dict(sid=sid,agent=ag,cwd=cwd,transcript=path,t=now)
    if args.prompt:
        # Store only the decision, never the full user prompt.
        write(STATE/(ag+"-"+sid+".prompt"),dict(intent=intent(d.get("prompt")),turn=d.get("turn_id"),t=now))
        return
    if args.session_start:
        rec["cwd"]=reel(user_text(d.get("lastUserInput"))) or st.get("cwd") or cwd
        register(rec);previous(rec);return
    if ag=="agy" and d.get("fullyIdle") is False:return
    interrupted=ag=="agy" and d.get("terminationReason") not in (None,"NO_TOOL_CALL","TERMINAL_STEP_TYPE")
    if not path or not Path(path).is_file():
        if not args.session_end or not st:
            write(file,dict(st,**rec,diagnostic="no_transcript"))
        return
    counts,user,reply,project=inspect(path,ag)
    if project:rec["cwd"]=project
    elif st.get("cwd") and not user:rec["cwd"]=st["cwd"]
    if not st or rec["cwd"]!=st.get("cwd") or path!=st.get("transcript"):register(rec)
    prev=done(sid,st)
    if any(n<p for n,p in zip(counts,prev)):prev=(0,0)
    if ag=="codex":
        prompt=read(STATE/(ag+"-"+sid+".prompt"))
        request=intent(user)
        if prompt and ((d.get("turn_id") and prompt.get("turn")==d["turn_id"]) or (not user and now-prompt["t"]<3600)):
            request=prompt["intent"]
    else:request=intent(d.get("lastUserInput") or user)
    reply=d.get("last_assistant_message") or reply
    active=d.get("stop_hook_active") or d.get("continuationActive")
    new=work(counts,prev)
    pending=st.get('status') in ('requested','pending')
    state=dict(rec,counts=counts,reviewed=prev,status="pending" if new or pending else ("reviewed" if any(prev) else "idle"))
    if SUMMARY.search(reply) and (request or active or pending or new):
        state.update(status="reviewed",reviewed=counts)
    elif pending and st.get("status")=="requested" and counts==tuple(st.get("counts",())):
        state.update(status="requested")
    elif not args.session_end and not interrupted and not active and request and (new or pending or request=="explicit"):
        state.update(status="requested")
        write(file,state)
        output(ag, "راجع الجلسة دلوقتي مرة واحدة حسب قسم 7 من "+str(ROOT/"START-HERE.md")+
          ". ابدأ بسطر «مراجعة الجلسة» لوحده وتحته نتيجة فعلية لحد ٥ سطور. راجع تصحيحات عمر والأخطاء وحالة المشروع والعميل والسكيلز والقياسات. راجع مساحة الريل ومؤقتاته حسب 01 قسم E بعد التسليم. نفّذ التنضيف التلقائي للريل، واحفظ التعديلات في مكانها واعمل commit ورفع للريبو الخاص من غير سؤال (النسخة العامة بتترفع لوحدها كل يوم 8 بالليل). لو مفيش جديد وضح ده. متعدش الجلسة مرتين. المعرّف "+sid,True)
        return
    write(file,state)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--agent",choices=NAMES,default="claude")
    for flag in ("session-start","session-end","prompt","status"):p.add_argument("--"+flag,action="store_true")
    args=p.parse_args()
    if args.status:
        for ag in NAMES:
            states=[read(f) for f in STATE.glob(ag+"-*.json")]
            print(NAMES[ag],len(states),dict(Counter(s.get("diagnostic") or s.get("status") for s in states)))
        return
    try:run(args,json.load(sys.stdin))
    except Exception as exc:
        print("kit_review_hook: "+type(exc).__name__,file=sys.stderr)
        return 1

if __name__=="__main__":sys.exit(main())
