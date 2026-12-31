"""light_match.py - reads the sun of a tracked clip from a real shadow in it: direction, height, strength, colour and shadow darkness. No guessing by eye.

    python -X utf8 light_match.py CLIP.mp4 W/cam.json W/light.json --pair 60:410,1500:430,440:735,1285 [--pair ...] --lit 60:640,1480 --shade 60:600,1300 [--albedo .4]

--pair  = frame:foot:top:tip in pixels of the clip. foot = where a standing thing (person, pole, bin) touches the floor, top = its highest point, tip = where the shadow of that point falls on the floor. Two or three frames, the answers are averaged
--lit / --shade = the same floor material in the sun and in the shadow, close to each other. Not wet, not a joint
--albedo = how light the floor is: asphalt .1, concrete and tiles .3-.4, white marble .7
It also prints how tall the standing thing comes out: a man of 1.75 m that reads 1.49 means track_camera.py needs --height x 1.75/1.49.
Then in the scene:  match_light(W / 'light.json')  instead of place_light() + sun().  Cloudy or night clip with no clear shadow: this does not apply, stay with place_light()."""
import argparse, json, math, subprocess
import cv2, numpy as np

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('clip'); ap.add_argument('cam'); ap.add_argument('out')
ap.add_argument('--pair', action='append', required=True); ap.add_argument('--lit', required=True); ap.add_argument('--shade', required=True); ap.add_argument('--albedo', type=float, default=.4); a = ap.parse_args(); d = json.load(open(a.cam, encoding='utf8'))


def ray(f, p):
    l = d['frames'][f]; w, x, y, z = l[3:]; R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])
    return np.array(l[:3]), R @ np.array([(p[0] - d['w'] / 2) / d['focal_px'], (d['h'] / 2 - p[1]) / d['focal_px'], -1])


def floor(f, p):
    o, v = ray(f, p); return o - v * o[2] / v[2]


xy = lambda t: tuple(float(v) for v in t.split(',')); S = []
for t in a.pair:
    f, foot, top, tip = t.split(':'); f = int(f); F, T = floor(f, xy(foot)), floor(f, xy(tip)); o, v = ray(f, xy(top)); h = (o + v * ((F - o)[:2] @ v[:2]) / (v[:2] @ v[:2]))[2]; s = np.array([F[0] - T[0], F[1] - T[1], h]); s /= np.linalg.norm(s); S.append(s)
    print(f'frame {f}: {h:.2f} m tall, sun from {math.degrees(math.atan2(s[0], s[1])) % 360:.0f} deg, {math.degrees(math.asin(s[2])):.0f} deg high')
s = np.mean(S, 0); s /= np.linalg.norm(s); off = max(math.degrees(math.acos(min(1, float(s @ q)))) for q in S)


def patch(t):
    f, p = t.split(':'); x, y = map(int, xy(p)); r = max(6, d['w'] // 90)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', a.clip, '-vf', f"fps={d['fps']:g},select=eq(n\\,{f})", '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True, check=True).stdout
    c = np.median(cv2.imdecode(np.frombuffer(raw, np.uint8), 1)[y - r:y + r, x - r:x + r, ::-1].reshape(-1, 3), 0) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


lit, shade = patch(a.lit), patch(a.shade); sun = lit - shade
if (sun <= 0).any():
    raise SystemExit('--lit is not brighter than --shade')
base = a.albedo * sun / sun.mean(); sky = shade / base; power = float(sun.mean() * math.pi / (a.albedo * s[2]))                                      # the camera balances its white to the sun, so sun = white and what is left of the shadow colour = sky
json.dump({'dir': s.tolist(), 'side': math.degrees(math.atan2(s[0], s[1])) % 360, 'up': math.degrees(math.asin(s[2])), 'sun': power, 'sky': sky.tolist(), 'floor': base.tolist(), 'shadow': (shade / lit).tolist()}, open(a.out, 'w'))
print(f'sun {math.degrees(math.atan2(s[0], s[1])) % 360:.0f} deg, {math.degrees(math.asin(s[2])):.0f} high (pairs agree within {off:.0f} deg{", check the points" if off > 12 else ""}), strength {power:.2f}, shadow keeps {100 * (shade / lit).mean():.0f}% of the light -> {a.out}')
