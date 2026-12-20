#!/usr/bin/env python3
"""Render a JSON edit file into a finished MP4 cut, no editor needed.

Usage:
    python3 edit.py EDIT_JSON OUT_MP4 [--check]

EDIT_JSON schema (relative paths resolve against the JSON file's folder):
{
  "fps": 24,
  "size": [1920, 1080],                 # output WxH; clips scale+pad, never stretch
  "lut": null,                          # optional .cube LUT path applied to final video
  "music": {"file": "", "gain_db": 0},  # empty file = no music; 1 s fade out at end
  "clips": [
    {"file": "", "in": 0.0, "out": 4.0,
     "speed": [[0, 1.0], [2.0, 0.5]],   # [second from clip in (source time), factor 0.25-4]
     "gain_db": 0},
    ...
  ],
  "sfx": [{"file": "", "at": 1.2, "gain_db": 0}]
}
--check validates the edit and prints the expected length without rendering.
"""
import json
import os
import subprocess
import sys

MIN_FACTOR = 0.25
MAX_FACTOR = 4.0
SAMPLE_RATE = 48000
EPS_DUR = 0.05          # slack for container duration rounding on inputs
EPS_OUT = 0.15          # allowed render length drift
TOP_KEYS = {"fps", "size", "lut", "music", "clips", "sfx"}
CLIP_KEYS = {"file", "in", "out", "speed", "gain_db"}
MUSIC_KEYS = {"file", "gain_db"}
SFX_KEYS = {"file", "at", "gain_db"}


def die(msg):
    sys.stderr.write(msg.strip() + "\n")
    sys.exit(1)


def run_cmd(cmd):
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def probe_duration(path):
    p = run_cmd(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                 "-of", "default=nw=1:nk=1", path])
    if p.returncode != 0:
        die("Error: cannot read the duration of %s." % path)
    try:
        return float(p.stdout.decode().strip().splitlines()[0])
    except (ValueError, IndexError):
        die("Error: cannot read the duration of %s." % path)


def probe_has_audio(path):
    p = run_cmd(["ffprobe", "-v", "error", "-select_streams", "a",
                 "-show_entries", "stream=index", "-of", "csv=p=0", path])
    return bool(p.stdout.decode().strip())


def fg_escape(path):
    """Escape a filesystem path for use inside a filtergraph option value.

    Two levels: backslash-escape backslash, colon and apostrophe for the
    option parser, then single-quote the whole thing for the filtergraph
    parser, which strips the quotes but keeps the backslashes and takes a
    literal apostrophe as '\\''.
    """
    v = path.replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
    return "'" + v.replace("'", "'\\''") + "'"


def is_num(v):
    return not isinstance(v, bool) and isinstance(v, (int, float))


def check_keys(d, allowed, what):
    for k in d:
        if k not in allowed:
            die("Error: unknown key '%s' in %s." % (k, what))


def resolve_path(base, path, what):
    if not isinstance(path, str) or not path:
        die("Error: %s is missing a file path." % what)
    full = path if os.path.isabs(path) else os.path.join(base, path)
    if not os.path.isfile(full):
        die("Error: file %s does not exist." % full)
    return full


def speed_segments(speed, dur, where):
    """Turn the speed point list into [(t0, t1, factor), ...] over the source."""
    if speed is None:
        return [(0.0, dur, 1.0)]
    if not isinstance(speed, list) or not speed:
        die("Error: bad speed in %s: speed must be a non-empty list of [second, factor] pairs." % where)
    pts = []
    for p in speed:
        if (not isinstance(p, list) or len(p) != 2
                or not is_num(p[0]) or not is_num(p[1])):
            die("Error: bad speed in %s: each point must be a [second, factor] pair of numbers." % where)
        t, f = float(p[0]), float(p[1])
        if f < MIN_FACTOR or f > MAX_FACTOR:
            die("Error: bad speed in %s: factor %.3g is outside %.2f to %.2f." % (where, f, MIN_FACTOR, MAX_FACTOR))
        if t < 0:
            die("Error: bad speed in %s: second %.3g is negative." % (where, t))
        pts.append((t, f))
    for i in range(1, len(pts)):
        if pts[i][0] <= pts[i - 1][0]:
            die("Error: bad speed in %s: points must have strictly increasing seconds." % where)
    if pts[0][0] >= dur or pts[-1][0] >= dur:
        die("Error: bad speed in %s: a point sits at or after the clip end (%.3f s)." % (where, dur))
    segs = []
    if pts[0][0] > 0:
        segs.append((0.0, pts[0][0], 1.0))
    for i, (t, f) in enumerate(pts):
        end = pts[i + 1][0] if i + 1 < len(pts) else dur
        if end > t:
            segs.append((t, end, f))
    return segs


def tempo_chain(factor):
    """Split a factor into chained atempo steps, each inside 0.5-2."""
    chain = []
    f = factor
    while f > 2.0 + 1e-9:
        chain.append(2.0)
        f /= 2.0
    while f < 0.5 - 1e-9:
        chain.append(0.5)
        f /= 0.5
    chain.append(round(f, 6))
    return chain


def validate(data, base):
    if not isinstance(data, dict):
        die("Error: the edit file must contain a JSON object.")
    check_keys(data, TOP_KEYS, "the edit file")

    fps = data.get("fps", 24)
    if not is_num(fps) or fps <= 0:
        die("Error: fps must be a positive number.")
    fps = float(fps)

    size = data.get("size", [1920, 1080])
    if (not isinstance(size, list) or len(size) != 2
            or not all(is_num(v) and v > 0 for v in size)):
        die("Error: size must be [width, height] positive numbers.")
    w, h = int(size[0]), int(size[1])
    if w % 2 or h % 2:
        die("Error: size width and height must be even numbers for yuv420p.")

    lut = data.get("lut")
    if lut:
        lut = resolve_path(base, lut, "lut")

    music = data.get("music") or {}
    if not isinstance(music, dict):
        die("Error: music must be an object.")
    check_keys(music, MUSIC_KEYS, "music")
    music_file = ""
    music_gain = 0.0
    if music.get("file"):
        music_file = resolve_path(base, music["file"], "music")
    if music:
        g = music.get("gain_db", 0)
        if not is_num(g):
            die("Error: music gain_db must be a number.")
        music_gain = float(g)

    clips = data.get("clips")
    if not isinstance(clips, list) or not clips:
        die("Error: the edit needs a non-empty clips list.")
    plan_clips = []
    total = 0.0
    for i, c in enumerate(clips):
        where = "clip %d" % i
        if not isinstance(c, dict):
            die("Error: %s must be an object." % where)
        check_keys(c, CLIP_KEYS, where)
        path = resolve_path(base, c.get("file"), where)
        t_in = c.get("in", 0.0)
        t_out = c.get("out")
        if not is_num(t_in) or t_in < 0:
            die("Error: %s: 'in' must be a number >= 0." % where)
        if not is_num(t_out):
            die("Error: %s: 'out' must be a number." % where)
        t_in, t_out = float(t_in), float(t_out)
        if t_out <= t_in:
            die("Error: %s: out (%.3f) must be greater than in (%.3f)." % (where, t_out, t_in))
        src_dur = probe_duration(path)
        if t_out > src_dur + EPS_DUR:
            die("Error: %s: out (%.3f) is after the clip end (%.3f)." % (where, t_out, src_dur))
        gain = c.get("gain_db", 0)
        if not is_num(gain):
            die("Error: %s: gain_db must be a number." % where)
        segs = speed_segments(c.get("speed"), t_out - t_in, where)
        for (t0, t1, f) in segs:
            total += (t1 - t0) / f
        plan_clips.append({
            "path": path,
            "in": t_in,
            "out": t_out,
            "gain_db": float(gain),
            "segs": segs,
            "audio": probe_has_audio(path),
        })

    sfx = data.get("sfx") or []
    if not isinstance(sfx, list):
        die("Error: sfx must be a list.")
    plan_sfx = []
    for i, s in enumerate(sfx):
        where = "sfx %d" % i
        if not isinstance(s, dict):
            die("Error: %s must be an object." % where)
        check_keys(s, SFX_KEYS, where)
        path = resolve_path(base, s.get("file"), where)
        at = s.get("at", 0.0)
        if not is_num(at) or at < 0:
            die("Error: %s: 'at' must be a number >= 0." % where)
        gain = s.get("gain_db", 0)
        if not is_num(gain):
            die("Error: %s: gain_db must be a number." % where)
        plan_sfx.append({"path": path, "at": float(at), "gain_db": float(gain)})

    return {
        "fps": fps, "w": w, "h": h, "lut": lut,
        "music_file": music_file, "music_gain": music_gain,
        "clips": plan_clips, "sfx": plan_sfx,
    }, total


def build_graph(plan, total):
    w, h, fps = plan["w"], plan["h"], plan["fps"]
    lines = []
    vlabels, alabels = [], []

    for ci, c in enumerate(plan["clips"]):
        for si, (t0, t1, f) in enumerate(c["segs"]):
            v, a = "v%d_%d" % (ci, si), "a%d_%d" % (ci, si)
            start, end = c["in"] + t0, c["in"] + t1
            out_dur = (t1 - t0) / f
            lines.append(
                "[%d:v]trim=start=%.6f:end=%.6f,setpts=(PTS-STARTPTS)/%.6f,"
                "scale=%d:%d:force_original_aspect_ratio=decrease,"
                "pad=%d:%d:(ow-iw)/2:(oh-ih)/2,setsar=1,"
                "fps=%.6f,format=yuv420p,settb=AVTB[%s]"
                % (ci, start, end, f, w, h, w, h, fps, v))
            if c["audio"]:
                tempo = "".join("atempo=%.6f," % t for t in tempo_chain(f))
                lines.append(
                    "[%d:a]atrim=start=%.6f:end=%.6f,asetpts=PTS-STARTPTS,"
                    "%svolume=%.6fdB,"
                    "aformat=sample_fmts=fltp:sample_rates=%d:channel_layouts=stereo,"
                    "apad,atrim=duration=%.6f,"
                    "asettb=AVTB[%s]"
                    % (ci, start, end, tempo, c["gain_db"], SAMPLE_RATE, out_dur, a))
            else:
                lines.append(
                    "anullsrc=r=%d:cl=stereo,"
                    "aformat=sample_fmts=fltp:sample_rates=%d:channel_layouts=stereo,"
                    "atrim=duration=%.6f,"
                    "asetpts=PTS-STARTPTS,asettb=AVTB[%s]" % (SAMPLE_RATE, SAMPLE_RATE, out_dur, a))
            vlabels.append("[%s]" % v)
            alabels.append("[%s]" % a)

    n = len(vlabels)
    lines.append("".join(v + a for v, a in zip(vlabels, alabels))
                 + "concat=n=%d:v=1:a=1[vc][ac]" % n)

    vsrc = "vc"
    if plan["lut"]:
        lines.append("[vc]lut3d=file=%s[vlut]" % fg_escape(plan["lut"]))
        vsrc = "vlut"

    asrc = "ac"
    mix = ["[ac]"]
    if plan["music_file"]:
        fade_start = max(0.0, total - 1.0)
        fade_dur = min(1.0, total)
        lines.append(
            "[mus_in]atrim=duration=%.6f,asetpts=PTS-STARTPTS,volume=%.6fdB,"
            "afade=t=out:st=%.6f:d=%.6f,"
            "aformat=sample_fmts=fltp:sample_rates=%d:channel_layouts=stereo[amus]"
            % (total, plan["music_gain"], fade_start, fade_dur, SAMPLE_RATE))
        mix.append("[amus]")
    for k, s in enumerate(plan["sfx"]):
        ms = int(round(s["at"] * 1000))
        lines.append(
            "[sfx_in%d]volume=%.6fdB,adelay=delays=%d:all=1,"
            "aformat=sample_fmts=fltp:sample_rates=%d:channel_layouts=stereo[sfx%d]"
            % (k, s["gain_db"], ms, SAMPLE_RATE, k))
        mix.append("[sfx%d]" % k)

    inputs = []
    for c in plan["clips"]:
        inputs.append(c["path"])
    for s in plan["sfx"]:
        inputs.append(s["path"])
    if plan["music_file"]:
        inputs.append(plan["music_file"])

    # Patch stream labels to real input indices: clips are 0..C-1, sfx follow,
    # music comes last. Rebuild the label lines with the right index now.
    music_idx = len(plan["clips"]) + len(plan["sfx"])
    patched = []
    for ln in lines:
        ln = ln.replace("[mus_in]", "[%d:a]" % music_idx)
        for k in range(len(plan["sfx"])):
            ln = ln.replace("[sfx_in%d]" % k, "[%d:a]" % (len(plan["clips"]) + k))
        patched.append(ln)
    lines = patched

    if len(mix) > 1:
        lines.append("".join(mix) + "amix=inputs=%d:duration=first:normalize=0[amx]" % len(mix))
        asrc = "amx"
    lines.append("[%s]alimiter=limit=0.95:level=false[aout]" % asrc)
    return ";".join(lines), inputs, vsrc


def main(argv):
    check = "--check" in argv
    pos = [a for a in argv if a != "--check"]
    if len(argv) != len(pos) + (1 if check else 0) or len(pos) != 2:
        die("Usage: python3 edit.py EDIT_JSON OUT_MP4 [--check]")
    json_path, out_path = pos[0], pos[1]
    if not os.path.isfile(json_path):
        die("Error: edit file %s does not exist." % json_path)
    try:
        with open(json_path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except OSError:
        die("Error: cannot read the edit file %s." % json_path)
    except ValueError:
        die("Error: the edit file %s is not valid JSON." % json_path)
    base = os.path.dirname(os.path.abspath(json_path))

    plan, total = validate(data, base)
    graph, inputs, vsrc = build_graph(plan, total)

    if check:
        print("OK: expected length %.3f seconds" % total)
        return

    cmd = ["ffmpeg", "-y", "-nostdin", "-hide_banner", "-loglevel", "error"]
    for path in inputs:
        cmd += ["-i", path]
    cmd += [
        "-filter_complex", graph,
        "-map", "[%s]" % vsrc, "-map", "[aout]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart",
        out_path,
    ]
    p = run_cmd(cmd)
    if p.returncode != 0:
        sys.stderr.write(p.stderr.decode("utf-8", "replace")[-2000:])
        die("Error: ffmpeg failed to render %s." % out_path)

    dur = probe_duration(out_path)
    segs = sum(len(c["segs"]) for c in plan["clips"])
    allowed = EPS_OUT + segs / plan["fps"]
    if abs(dur - total) > allowed:
        die("Error: rendered length %.3f s differs from the expected %.3f s by more than %.2f s."
            % (dur, total, allowed))
    mb = os.path.getsize(out_path) / (1024.0 * 1024.0)
    print("length %.2fs size %.1fMB path %s" % (dur, mb, os.path.abspath(out_path)))


if __name__ == "__main__":
    main(sys.argv[1:])
