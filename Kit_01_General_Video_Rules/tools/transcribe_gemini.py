"""Transcribe a meeting / voice note / interview with Gemini Transcribe (speakers + word timestamps).

  python -I transcribe_gemini.py MEETING.mp3                      # paid key (GEMINI_PAID_API_KEY)
  python -I transcribe_gemini.py MEETING.mp3 --allow-free-media   # free key: only when Omar asks (Google may train on it)
  python -I transcribe_gemini.py a.ogg --out-dir D:\\x --no-diarization --model gemini-3.5-transcribe

Writes next to the file (or --out-dir):
  <name>_transcript.txt         one line per segment: [MM:SS] متكلم N: text
  <name>_transcript_words.json  raw response (speakerLabel + startOffset/endOffset per word)
Then prints coverage: first/last word vs file duration and silent-looking gaps > 15 s (check them with volumedetect).

Facts (AG2 meeting 2, 11 Dec 2026): the transcribe models IGNORE a text prompt (no timestamps/speakers from
instructions). Speakers and word times come only from generationConfig.audioTranscriptionConfig
{diarization, wordTimestamp}. 25.8 min Lebanese meeting: 25 s, 2,567 words, 2 speakers, 38.7k audio tokens.
"""
import argparse, collections, json, mimetypes, os, subprocess, sys, time
import requests

WF = os.environ.get("CLAUDE_WORKFLOW") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
ENV_PATH = os.environ.get("FREE_LLM_ENV") or os.path.join(os.path.dirname(WF), "keys", "free-llm.env")
B = "https://generativelanguage.googleapis.com"


def load_env():
    env = {}
    for line in open(ENV_PATH, encoding="utf-8"):
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"')
    return env


def duration(path):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                             capture_output=True, text=True).stdout.strip()
        return float(out)
    except Exception:
        return None


def upload(path, key, mime):
    size = os.path.getsize(path)
    r = requests.post(f"{B}/upload/v1beta/files?key={key}", json={"file": {"display_name": os.path.basename(path)[:40]}},
                      headers={"X-Goog-Upload-Protocol": "resumable", "X-Goog-Upload-Command": "start",
                               "X-Goog-Upload-Header-Content-Length": str(size), "X-Goog-Upload-Header-Content-Type": mime})
    r.raise_for_status()
    with open(path, "rb") as fh:
        r = requests.post(r.headers["X-Goog-Upload-URL"], data=fh,
                          headers={"X-Goog-Upload-Offset": "0", "X-Goog-Upload-Command": "upload, finalize"})
    r.raise_for_status()
    f = r.json()["file"]
    while f.get("state") == "PROCESSING":
        time.sleep(5)
        f = requests.get(f"{B}/v1beta/{f['name']}?key={key}").json()
    if f.get("state") != "ACTIVE":
        sys.exit("upload failed: %s" % f)
    return f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--model", default="gemini-transcribe-1")
    ap.add_argument("--out-dir")
    ap.add_argument("--no-diarization", action="store_true")
    ap.add_argument("--allow-free-media", action="store_true", help="use the FREE key (Google may train on the audio)")
    a = ap.parse_args()

    env = load_env()
    key = env.get("GEMINI_PAID_API_KEY")
    if not key:
        if not a.allow_free_media:
            sys.exit("GEMINI_PAID_API_KEY is empty in %s. Free key needs --allow-free-media (only when Omar asks)." % ENV_PATH)
        key = env.get("GEMINI_API_KEY") or sys.exit("no GEMINI_API_KEY either")
        print("using FREE key", flush=True)

    path = os.path.abspath(a.file)
    mime = mimetypes.guess_type(path)[0] or "audio/mpeg"
    if path.lower().endswith(".ogg"):
        mime = "audio/ogg"
    stem = os.path.splitext(os.path.basename(path))[0]
    out_dir = a.out_dir or os.path.dirname(path)
    os.makedirs(out_dir, exist_ok=True)

    f = upload(path, key, mime)
    cfg = {"wordTimestamp": True}
    if not a.no_diarization:
        cfg["diarization"] = True
    body = {"contents": [{"parts": [{"file_data": {"mime_type": mime, "file_uri": f["uri"]}}]}],
            "generationConfig": {"audioTranscriptionConfig": cfg}}
    t = time.time()
    try:
        for attempt, wait in enumerate([0, 15, 45, 90]):
            time.sleep(wait)
            r = requests.post(f"{B}/v1beta/models/{a.model}:generateContent?key={key}", json=body, timeout=1800)
            if r.status_code not in (429, 500, 503):
                break
            print("HTTP %s, retrying" % r.status_code, flush=True)
        if r.status_code != 200:
            sys.exit("HTTP %s %s" % (r.status_code, r.text[:1500]))
        d = r.json()
    finally:
        requests.delete(f"{B}/v1beta/{f['name']}?key={key}")

    jpath = os.path.join(out_dir, stem + "_transcript_words.json")
    json.dump(d, open(jpath, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    sec = lambda s: float(str(s).rstrip("s"))
    mmss = lambda x: "%02d:%02d" % (int(x) // 60, int(x) % 60)
    lines, words, spk = [], [], collections.Counter()
    for p in d["candidates"][0]["content"]["parts"]:
        at = p.get("audioTranscription") or {"text": p.get("text", "")}
        w = at.get("words", [])
        start = mmss(sec(w[0]["startOffset"])) if w else "--:--"
        label = at.get("speakerLabel", "")
        spk[label] += len(w)
        words += [(sec(x["startOffset"]), sec(x["endOffset"])) for x in w]
        who = (" " + label.replace("spk:", "متكلم ")) if label else ""
        lines.append(f"[{start}]{who}: {at.get('text', '').strip()}")
    tpath = os.path.join(out_dir, stem + "_transcript.txt")
    open(tpath, "w", encoding="utf-8").write("\n".join(lines) + "\n")

    dur = duration(path)
    print("model %s | %.1f s | segments %d | words %d | speakers %s" % (a.model, time.time() - t, len(lines), len(words), dict(spk)))
    print("usage", d.get("usageMetadata", {}).get("promptTokenCount"), "in /", d.get("usageMetadata", {}).get("candidatesTokenCount"), "out")
    if words:
        print("coverage: first word %.1f s, last word %.1f s, file %s s" % (words[0][0], words[-1][1], round(dur, 1) if dur else "?"))
        gaps = [(words[i - 1][1], words[i][0]) for i in range(1, len(words)) if words[i][0] - words[i - 1][1] > 15]
        print("gaps > 15 s (check loudness):", [(mmss(s), round(e - s)) for s, e in gaps] or "none")
    print(tpath)
    print(jpath)


if __name__ == "__main__":
    main()
