#!/usr/bin/env python3
"""Build a free/local B1 stickman project with Indonesian edge-tts narration.

One command: text -> narration with word-aligned captions -> project.json.
No paid service, no API key; all output stays on drive D.
"""
import argparse
import base64
import json
import subprocess
from pathlib import Path

SKILL = Path(r"D:\[01] WORKSPACE_AI\opencode\skills\directing-stickman-videos")
LIB = SKILL / "assets" / "b-audio-library"
CC0 = LIB / "licenses" / "CC0-1.0-legalcode.html.txt"
SFX = [
    (LIB / "audio" / "rubberduck-water-40" / "bubble_02.ogg", 0.03,
     [str(CC0), str(LIB / "evidence" / "rubberduck-water-40" / "acquisition.json")]),
    (LIB / "audio" / "kenney-interface" / "click_001.ogg", 0.025,
     [str(CC0), str(LIB / "evidence" / "kenney-interface" / "original-license-1.txt")]),
    (LIB / "audio" / "kenney-impact" / "impactBell_heavy_004.ogg", 0.03,
     [str(CC0), str(LIB / "evidence" / "kenney-impact" / "original-license-1.txt")]),
]
MUSIC = LIB / "audio" / "music" / "bgm-carefree.mp3"
BED = LIB / "audio" / "rubberduck-general-100-2" / "sfx100v2_loop_ambient_02.ogg"


def run(cmd, cwd=None):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    if p.returncode != 0:
        raise SystemExit(f"FAILED: {' '.join(map(str, cmd))}\n{p.stdout}\n{p.stderr}")
    return p.stdout


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--project", type=Path, required=True)
    ap.add_argument("--text", required=True)
    ap.add_argument("--voice", default="id-ID-ArdiNeural")
    ap.add_argument("--rate", default="+5%")
    ap.add_argument("--venv-python", required=True)
    ap.add_argument("--ffmpeg", default="ffmpeg")
    ap.add_argument("--ffprobe", default="ffprobe")
    a = ap.parse_args()

    project = a.project.resolve()
    if project.exists() and any(project.iterdir()):
        raise SystemExit(f"Project dir must be empty: {project}")
    project.mkdir(parents=True, exist_ok=True)

    # 1. One edge-tts stream: audio bytes + exact word boundaries.
    sys_path = str(Path(a.venv_python).parent)
    code = r'''
import sys, json, base64
import edge_tts
text, voice, rate = sys.argv[1], sys.argv[2], sys.argv[3]
c = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
audio = bytearray()
words = []
for chunk in c.stream_sync():
    t = chunk.get("type")
    if t == "audio":
        audio.extend(chunk["data"])
    elif t == "WordBoundary":
        words.append({"start": chunk["offset"] / 1e7,
                      "end": (chunk["offset"] + chunk["duration"]) / 1e7,
                      "word": chunk["text"]})
open(sys.argv[4], "wb").write(audio)
json.dump({"words": words, "method": "edge-tts WordBoundary; human text review required"},
          open(sys.argv[5], "w", encoding="utf-8"), ensure_ascii=False, indent=2)
'''
    mp3 = project / "narration_src.mp3"
    words_file = project / "words.json"
    run([a.venv_python, "-c", code, a.text, a.voice, a.rate, str(mp3), str(words_file)])

    wav = project / "narration.wav"
    run([a.ffmpeg, "-y", "-v", "error", "-i", str(mp3), "-ar", "22050", "-ac", "1", str(wav)])
    voice_duration = float(run([a.ffprobe, "-v", "error", "-show_entries",
                                "format=duration", "-of", "default=nw=1:nk=1", str(wav)]).strip())
    lead, tail = 0.15, 0.35
    duration = round(voice_duration + lead + tail, 6)

    # 2. Runtime caption grouping from the real word timings.
    cues_file = project / "captions.json"
    run(["node", str(SKILL / "scripts" / "autopilot.mjs"), "captions",
         str(words_file), str(cues_file), "--lead", str(lead)], cwd=SKILL)
    cues = json.loads(cues_file.read_text(encoding="utf-8"))
    if len(cues) < 2:
        raise SystemExit("Need at least two caption cues for a three-shot cut")

    # 3. Shot boundaries at the semantic pauses between cues.
    b1 = round((cues[0]["end"] + cues[1]["start"]) / 2, 6)
    b2 = round((cues[1]["end"] + cues[2]["start"]) / 2, 6) if len(cues) > 2 else round((b1 + duration) / 2, 6)
    bounds = [0.0, b1, b2, duration]
    titles = [c["text"].upper() for c in cues[:3]]
    while len(titles) < 3:
        titles.append("")

    poses = [(1, 0), (0, 2), (2, 1)]
    props = [
        ("idea-bulb", "@b1/idea-bulb-crayon.png", 130, 320, 170, 600, 270,
         "Bola ide muncul dan bergerak ke arah tangan karakter."),
        ("calendar", "@b1/calendar-crayon.png", 540, 275, 190, 700, 300,
         "Kalender bergerak ke tangan karakter saat hitungan disebut."),
        ("open-source", "@b1/open-source-crayon.png", 140, 295, 195, 250, 295,
         "Tanda open source muncul saat narasi menyebut gratis."),
    ]
    shots = []
    for i in range(3):
        p_old, p_new = poses[i]
        prop_id, path, x0, y0, w, x1, y1, reason = props[i]
        layers = [
            {"type": "text", "text": titles[i], "x": 95, "y": 110,
             "size": 56 if i == 2 else 58, "bold": True},
            {"type": "pose", "pose": p_old, "x": 700 - 40 * i, "y": 35 - 10 * i,
             "w": 445 + 10 * i, "to": 0.8},
            {"type": "pose", "pose": p_new, "x": 700 - 40 * i, "y": 35 - 10 * i,
             "w": 445 + 10 * i, "from": 0.8},
            {"type": "image", "id": prop_id, "path": path, "x": x0, "y": y0, "w": w,
             "motion": {"role": "prop", "reason": reason},
             "keys": [{"t": 0, "x": x0, "y": y0, "alpha": 0},
                      {"t": 0.8, "x": x1, "y": y1, "alpha": 1}]},
        ]
        shots.append({"start": bounds[i], "end": bounds[i + 1], "layers": layers})

    project_json = {
        "version": 1, "style": "B1", "width": 1280, "height": 720, "fps": 30,
        "voice": {"path": "narration.wav", "lead": lead, "tail": tail},
        "captions": [{"start": c["start"], "end": c["end"], "text": c["text"]} for c in cues[:3]],
        "shots": shots,
        "ambience": [{"path": str(BED), "start": 0, "end": round(duration - 0.001, 6),
                      "gain": 0.02, "loop": True}],
        "sfx": [{"time": round(cues[i]["start"] + 0.05, 6), "kind": "file",
                 "path": str(SFX[i][0]), "gain": SFX[i][1]} for i in range(3)],
        "music": {"path": str(MUSIC), "gain": 0.05},
        "reference_review": {
            "author_id": "OpenCode agent (automated author; not an independent human reviewer)",
            "capability": {"mode": "sample_target",
                           "environment": f"OpenCode on Windows; edge-tts {a.voice} narration; local code-drawn B1 assets; no paid services",
                           "limitations": []},
        },
    }
    (project / "project.json").write_text(json.dumps(project_json, ensure_ascii=False, indent=2), encoding="utf-8")

    credits = f"""# Credits — {project.name}

- Narration: edge-tts with `{a.voice}` (Indonesian neural voice), rate {a.rate}; free Microsoft Edge TTS endpoint, no API key. Audio saved locally and converted to WAV.
- Word timings: edge-tts WordBoundary; captions grouped by `scripts/autopilot.mjs captions`.
- Art/style: `directing-stickman-videos` B1 (MIT), bundled original crayon assets.
- Music: "Carefree" by Kevin MacLeod (incompetech.com), CC BY 4.0, https://creativecommons.org/licenses/by/4.0/ — 5-second excerpt, looped, gain 0.05 under narration.
- SFX: bubble_02 by rubberduck (CC0), click_001 by Kenney (CC0), impactBell_heavy_004 by Kenney (CC0); gain per project.json, triggered at the spoken beats.
- Ambience: sfx100v2_loop_ambient_02 by rubberduck (CC0), looped, gain 0.02.

All generation, rendering and caches stay on drive D. No paid service used.
"""
    (project / "CREDITS.md").write_text(credits, encoding="utf-8")

    next_steps = f"""# Next steps

cd /d "{SKILL}"
node scripts\\autopilot.mjs validate "{project / 'project.json'}"
node scripts\\autopilot.mjs preview "{project / 'project.json'}"
# independent review of output\\preview-reference\\review-template.json -> reviews\\preview-review.json
node scripts\\autopilot.mjs approve "{project / 'project.json'}" --visual-review "<preview-review.json>" --note "..."
node scripts\\autopilot.mjs render "{project / 'project.json'}"
# independent review of output\\film-reference\\review-template.json -> reviews\\film-review.json
node scripts\\autopilot.mjs accept-visual "{project / 'project.json'}" --review "<film-review.json>"
"""
    (project / "NEXT.txt").write_text(next_steps, encoding="utf-8")

    print(json.dumps({"project": str(project), "voice_duration": voice_duration,
                      "duration": duration, "cues": cues, "sfx_files": [str(s[0]) for s in SFX]},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
