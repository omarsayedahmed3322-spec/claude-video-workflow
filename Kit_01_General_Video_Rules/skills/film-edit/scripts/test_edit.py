#!/usr/bin/env python3
"""Self-contained checks for scripts/edit.py. Prints ALL PASS only if every check passes."""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDIT = os.path.join(ROOT, "scripts", "edit.py")
FAILS = []


def run(cmd):
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def gen_clips(tmp):
    def lavfi(args):
        p = run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"] + args)
        if p.returncode != 0:
            sys.stderr.write(p.stderr.decode("utf-8", "replace"))
            sys.exit(1)

    lavfi(["-f", "lavfi", "-i", "testsrc2=size=320x240:rate=24:duration=6",
           "-f", "lavfi", "-i", "sine=frequency=440:duration=6",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
           os.path.join(tmp, "clip_a.mp4")])
    lavfi(["-f", "lavfi", "-i", "testsrc2=size=320x240:rate=24:duration=5",
           "-c:v", "libx264", "-pix_fmt", "yuv420p",
           os.path.join(tmp, "clip_s.mp4")])
    lavfi(["-f", "lavfi", "-i", "testsrc2=size=400x300:rate=24:duration=4",
           "-f", "lavfi", "-i", "sine=frequency=660:duration=4",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
           os.path.join(tmp, "clip_w.mp4")])
    lavfi(["-f", "lavfi", "-i", "sine=frequency=220:duration=12",
           "-c:a", "aac", os.path.join(tmp, "music.m4a")])
    lavfi(["-f", "lavfi", "-i", "sine=frequency=880:duration=0.6",
           "-c:a", "aac", os.path.join(tmp, "sfx.m4a")])


def write_json(tmp, edit):
    path = os.path.join(tmp, "edit.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(edit, fh)
    return path


def render(tmp, edit, out="out.mp4", check=False):
    cmd = [sys.executable, EDIT, write_json(tmp, edit), os.path.join(tmp, out)]
    if check:
        cmd.append("--check")
    return run(cmd)


def probe_dur(path):
    p = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", path])
    return float(p.stdout.decode().strip())


def probe_stream_dur(path, sel):
    p = run(["ffprobe", "-v", "error", "-select_streams", sel,
             "-show_entries", "stream=duration", "-of", "default=nw=1:nk=1", path])
    return float(p.stdout.decode().strip().splitlines()[0])


def probe_dims(path):
    p = run(["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=width,height", "-of", "csv=p=0", path])
    return p.stdout.decode().strip()


def probe_has_audio(path):
    p = run(["ffprobe", "-v", "error", "-select_streams", "a",
             "-show_entries", "stream=index", "-of", "csv=p=0", path])
    return bool(p.stdout.decode().strip())


def fail(msg):
    FAILS.append(msg)
    print("FAIL: " + msg)


def expect_len(tmp, out, expected, label):
    got = probe_dur(os.path.join(tmp, out))
    if abs(got - expected) > 0.15:
        fail("%s: length %.3f, expected %.3f" % (label, got, expected))


def main():
    with tempfile.TemporaryDirectory() as tmp:
        gen_clips(tmp)

        # 1. plain two-clip cut (one clip with audio, one silent)
        edit = {"fps": 24, "size": [320, 240],
                "clips": [{"file": "clip_a.mp4", "in": 0, "out": 2},
                          {"file": "clip_s.mp4", "in": 1, "out": 3}]}
        p = render(tmp, edit)
        if p.returncode != 0:
            fail("plain cut: exit %d: %s" % (p.returncode, p.stderr.decode()[:400]))
        else:
            expect_len(tmp, "out.mp4", 4.0, "plain cut")
            if not probe_has_audio(os.path.join(tmp, "out.mp4")):
                fail("plain cut: no audio stream (silent clip should add silence)")
        p = render(tmp, edit, check=True)
        if p.returncode != 0 or "expected length" not in p.stdout.decode():
            fail("--check: exit %d: %s" % (p.returncode, p.stderr.decode()[:400]))

        # 2. 0.5 ramp: [0,2] at 1x (2 s) + [2,4] at 0.5x (4 s) = 6 s
        edit = {"fps": 24, "size": [320, 240],
                "clips": [{"file": "clip_a.mp4", "in": 0, "out": 4,
                           "speed": [[0, 1.0], [2.0, 0.5]]}]}
        p = render(tmp, edit)
        if p.returncode != 0:
            fail("ramp: exit %d: %s" % (p.returncode, p.stderr.decode()[:400]))
        else:
            expect_len(tmp, "out.mp4", 6.0, "ramp")

        # 3. music + sfx on top of a cut
        edit = {"fps": 24, "size": [320, 240],
                "music": {"file": "music.m4a", "gain_db": -12},
                "clips": [{"file": "clip_a.mp4", "in": 1, "out": 4}],
                "sfx": [{"file": "sfx.m4a", "at": 1.0, "gain_db": -6}]}
        p = render(tmp, edit)
        if p.returncode != 0:
            fail("music+sfx: exit %d: %s" % (p.returncode, p.stderr.decode()[:400]))
        else:
            expect_len(tmp, "out.mp4", 3.0, "music+sfx")
            if not probe_has_audio(os.path.join(tmp, "out.mp4")):
                fail("music+sfx: no audio stream")

        # 4. different input aspect ratio into another output size
        edit = {"fps": 24, "size": [320, 180],
                "clips": [{"file": "clip_w.mp4", "in": 0, "out": 2}]}
        p = render(tmp, edit)
        if p.returncode != 0:
            fail("aspect: exit %d: %s" % (p.returncode, p.stderr.decode()[:400]))
        else:
            expect_len(tmp, "out.mp4", 2.0, "aspect")
            if probe_dims(os.path.join(tmp, "out.mp4")) != "320,180":
                fail("aspect: dims %s, expected 320,180" % probe_dims(os.path.join(tmp, "out.mp4")))

        # 5. every error path exits 1
        bad = [
            ("missing file", {"fps": 24, "size": [320, 240],
                              "clips": [{"file": "nope.mp4", "in": 0, "out": 2}]}),
            ("out <= in", {"fps": 24, "size": [320, 240],
                           "clips": [{"file": "clip_a.mp4", "in": 2, "out": 1}]}),
            ("out after end", {"fps": 24, "size": [320, 240],
                               "clips": [{"file": "clip_s.mp4", "in": 0, "out": 99}]}),
            ("bad speed", {"fps": 24, "size": [320, 240],
                           "clips": [{"file": "clip_a.mp4", "in": 0, "out": 2,
                                      "speed": [[0, 5.0]]}]}),
            ("unknown key", {"fps": 24, "size": [320, 240],
                             "clips": [{"file": "clip_a.mp4", "in": 0, "out": 2,
                                        "foo": 1}]}),
            ("unknown top key", {"fps": 24, "size": [320, 240], "zzz": 1,
                                 "clips": [{"file": "clip_a.mp4", "in": 0, "out": 2}]}),
            ("bad speed factor low", {"fps": 24, "size": [320, 240],
                                      "clips": [{"file": "clip_a.mp4", "in": 0, "out": 2,
                                                 "speed": [[0, 0.1]]}]}),
        ]
        for i, (label, edit) in enumerate(bad):
            p = render(tmp, edit, out="bad_%d.mp4" % i, check=True)
            if p.returncode != 1 or not p.stderr.decode().strip():
                fail("error '%s': exit %d, stderr %r" % (label, p.returncode, p.stderr.decode()[:200]))

        # 6. 12 clips, 3 speed segments each: sound stays glued to the picture
        edit = {"fps": 24, "size": [320, 240],
                "clips": [{"file": "clip_a.mp4", "in": 0, "out": 6,
                           "speed": [[0, 1.0], [2, 0.4], [4, 3]]} for _ in range(12)]}
        p = render(tmp, edit, out="sync.mp4")
        if p.returncode != 0:
            fail("speed sync: exit %d: %s" % (p.returncode, p.stderr.decode()[:400]))
        else:
            vd = probe_stream_dur(os.path.join(tmp, "sync.mp4"), "v:0")
            ad = probe_stream_dur(os.path.join(tmp, "sync.mp4"), "a:0")
            if abs(vd - ad) >= 0.1:
                fail("speed sync: video %.3f s vs audio %.3f s" % (vd, ad))

        # 7. .cube LUT inside a folder with a space, colon and apostrophe
        lut_dir = os.path.join(tmp, "a:b 'c")
        os.makedirs(lut_dir)
        with open(os.path.join(lut_dir, "lut.cube"), "w", encoding="utf-8") as fh:
            fh.write('TITLE "t"\nLUT_3D_SIZE 2\n'
                     + "".join("%.1f %.1f %.1f\n" % (r, g, b)
                               for b in (0.0, 1.0) for g in (0.0, 1.0) for r in (0.0, 1.0)))
        edit = {"fps": 24, "size": [320, 240], "lut": "a:b 'c/lut.cube",
                "clips": [{"file": "clip_a.mp4", "in": 0, "out": 1}]}
        p = render(tmp, edit, out="lut.mp4")
        if p.returncode != 0:
            fail("lut escape: exit %d: %s" % (p.returncode, p.stderr.decode()[:400]))
        else:
            expect_len(tmp, "lut.mp4", 1.0, "lut escape")

    if FAILS:
        print("%d check(s) failed" % len(FAILS))
        sys.exit(1)
    print("ALL PASS")


if __name__ == "__main__":
    main()
