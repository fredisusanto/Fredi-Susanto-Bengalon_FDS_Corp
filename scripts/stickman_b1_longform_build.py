#!/usr/bin/env python3
"""Build a long-form B1 stickman project from narration + word timings.

Free/local only. Designed for D:\\[01] WORKSPACE_AI\\opencode workspace.
Lessons encoded: unique layer ids, continuous prop motion, short single-line captions,
ambience end within range, duration field.
"""
import argparse, json, subprocess
from pathlib import Path

SKILL = Path(r"D:\[01] WORKSPACE_AI\opencode\skills\directing-stickman-videos")
LIB = SKILL / "assets" / "b-audio-library"
PROPS = [
    ("idea-bulb", "@b1/idea-bulb-crayon.png"),
    ("calendar", "@b1/calendar-crayon.png"),
    ("open-source", "@b1/open-source-crayon.png"),
    ("youtube", "@b1/youtube-crayon.png"),
    ("camera", "@b1/camera-handdrawn.png"),
    ("clapper", "@b1/clapper-crayon.png"),
    ("idea-note", "@b1/idea-note-crayon.png"),
    ("script-page", "@b1/script-page-crayon.png"),
]
POSES = [(1,0),(0,2),(2,1),(0,1),(1,2),(2,0)]
SFX_FILES = [
    LIB/"audio"/"rubberduck-water-40"/"bubble_02.ogg",
    LIB/"audio"/"kenney-interface"/"click_001.ogg",
    LIB/"audio"/"kenney-interface"/"glass_001.ogg",
]

def wav_duration(wav):
    r = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(wav)], capture_output=True,text=True)
    return float(r.stdout.strip())

def make_captions(words, lead, total, max_words=6, max_dur=4.0, max_chars=38):
    caps, cur = [], []
    def flush(cur):
        if not cur: return
        text = " ".join(x["word"] for x in cur).strip().upper()
        s = round(cur[0]["start"] + lead, 3)
        e = round(cur[-1]["end"] + lead, 3)
        if len(text) <= max_chars:
            caps.append({"start":s,"end":e,"text":text})
        else:
            mid = max(1, len(cur)//2)
            for part in (cur[:mid], cur[mid:]):
                t = " ".join(x["word"] for x in part).strip().upper()
                ss = round(part[0]["start"] + lead, 3)
                ee = round(part[-1]["end"] + lead, 3)
                if len(t) > max_chars:
                    ws=t.split(); m2=len(ws)//2
                    t=(" ".join(ws[:m2]), " ".join(ws[m2:]))
                    ms=ss+(ee-ss)*0.5
                    caps.append({"start":ss,"end":round(ms-0.02,3),"text":t[0]})
                    caps.append({"start":round(ms+0.02,3),"end":ee,"text":t[1]})
                else:
                    caps.append({"start":ss,"end":ee,"text":t})
    for i,w in enumerate(words):
        cur.append(w)
        text=" ".join(x["word"] for x in cur).strip()
        dur=cur[-1]["end"]-cur[0]["start"]
        end_sent=text.rstrip().endswith(('.', '!', '?', ':'))
        if end_sent or len(cur)>=max_words or dur>=max_dur or i==len(words)-1:
            flush(cur); cur=[]
    clean=[]
    for c in caps:
        c["start"]=max(0, min(c["start"], total-0.1))
        c["end"]=max(c["start"]+0.2, min(c["end"], total-0.05))
        c["text"]=c["text"].replace("\n"," ").strip()
        if c["text"] and c["end"]>c["start"]+0.15 and len(c["text"])<=max_chars:
            clean.append(c)
    return clean

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--words", required=True, help="words.json with {words:[{start,end,word}]}")
    ap.add_argument("--wav", required=True)
    ap.add_argument("--shot-dur", type=float, default=30.0)
    ap.add_argument("--lead", type=float, default=0.15)
    ap.add_argument("--tail", type=float, default=0.35)
    args = ap.parse_args()
    proj = Path(args.project)
    words = json.loads(Path(args.words).read_text(encoding="utf-8"))["words"]
    vd = wav_duration(args.wav)
    total = round(vd + args.lead + args.tail, 6)
    captions = make_captions(words, args.lead, total)

    bounds=[0.0]; t=0.0
    while t + args.shot_dur < total - 2:
        t += args.shot_dur; bounds.append(round(t,3))
    bounds.append(total)

    shots=[]
    for i in range(len(bounds)-1):
        s0,s1=bounds[i],bounds[i+1]; dur=s1-s0
        in_caps=[c for c in captions if c["start"]>=s0-0.5 and c["start"]<s1]
        heading=(in_caps[0]["text"] if in_caps else "SEJARAH").split()
        heading=" ".join(heading[:4]).strip(".,!?:;")
        p_old,p_new=POSES[i%len(POSES)]
        prop_id, prop_path=PROPS[i%len(PROPS)]
        switch=round(dur*0.45,2)
        shots.append({"start":s0,"end":s1,"layers":[
            {"type":"text","text":heading,"x":70,"y":80,"size":48,"bold":True},
            {"type":"pose","pose":p_old,"x":740,"y":30,"w":430,"to":switch},
            {"type":"pose","pose":p_new,"x":740,"y":30,"w":430,"from":switch},
            {"type":"image","id":f"{prop_id}-s{i}","path":prop_path,"x":120,"y":300,"w":190,
             "motion":{"role":"prop","reason":"Visual prop mendukung narasi."},
             "keys":[{"t":0,"x":120,"y":320,"alpha":0},{"t":min(1.5,dur*0.3),"x":220,"y":290,"alpha":1},{"t":round(dur-0.2,3),"x":228,"y":284,"alpha":1}]}
        ]})

    sfx=[]
    for i in range(int(total//25)):
        tt=5+i*25
        if tt < total-1:
            sfx.append({"time":round(tt,2),"kind":"file","path":str(SFX_FILES[i%len(SFX_FILES)]),"gain":0.025})

    project={
        "version":1,"style":"B1","width":1280,"height":720,"fps":30,
        "duration": total,
        "voice":{"path":"narration.wav","lead":args.lead,"tail":args.tail},
        "captions":captions,"shots":shots,
        "ambience":[{"path":str(LIB/"audio"/"rubberduck-general-100-2"/"sfx100v2_loop_ambient_02.ogg"),"start":0,"end":round(total-0.01,3),"gain":0.015,"loop":True}],
        "sfx":sfx,
        "music":{"path":str(LIB/"audio"/"music"/"bgm-carefree.mp3"),"gain":0.04},
        "reference_review":{"author_id":"OpenCode agent (automated author; not an independent human reviewer)","capability":{"mode":"sample_target","environment":"OpenCode on Windows; edge-tts id-ID-ArdiNeural; local code-drawn B1 assets; no paid services","limitations":[]}}
    }
    (proj/"project.json").write_text(json.dumps(project,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"shots":len(shots),"captions":len(captions),"duration":total}, indent=2))

if __name__ == "__main__":
    main()