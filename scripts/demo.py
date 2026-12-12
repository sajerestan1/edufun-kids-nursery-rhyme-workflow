#!/usr/bin/env python3
"""Build a tiny original, offline rehearsal. Never uses apps, accounts or credits."""
import argparse
import json
import math
import struct
import subprocess
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from edufun_check import checkpoint_check, export_check, plan_check

FPS = 24
SCENE_SECONDS = 4
SAMPLE_RATE = 48000
CUES = ["One lily pad", "Two lily pads", "Three lily pads"]


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def ff(*args, **kwargs):
    return subprocess.run(["ffmpeg","-v","error","-nostdin",*map(str,args)], check=True, **kwargs)


def song(path):
    notes = [262,330,392,330,294,349,440,349,330,392,523,392]
    frames = bytearray()
    for i in range(3 * SCENE_SECONDS * SAMPLE_RATE):
        beat = i * 2 / SAMPLE_RATE
        t = i / SAMPLE_RATE
        progress = (beat % 1) / 2
        f = notes[int(beat) % len(notes)]
        env = min(1.0, progress / .018) * math.exp(-7 * progress)
        pluck = env * math.sin(math.tau * f * progress)
        chord = .2 * math.sin(math.tau * (f / 2) * progress) * env
        end_fade = min(1.0, (12 - t) / .12)
        frames += struct.pack("<h", int((pluck + chord) * 9500 * end_fade))
    with wave.open(str(path),"wb") as w:
        w.setparams((1,2,SAMPLE_RATE,0,"NONE","not compressed"))
        w.writeframes(frames)


def font(size):
    try:
        return ImageFont.truetype("DejaVuSans-Bold.ttf", size)
    except OSError:
        try:
            return ImageFont.load_default(size=size)
        except TypeError:
            return ImageFont.load_default()


def picture(w,h,scene,frame):
    im = Image.new("RGB",(w,h),"#a1e5f7")
    d = ImageDraw.Draw(im)
    s = min(w,h)/360
    t = frame/FPS
    d.rectangle((0,int(.42*h),w,h),fill="#286e79")
    d.ellipse((w*.77,h*.15,w*.89,h*.15+42*s),fill="#fff2b0")
    for j in range(9):
        x = w * ((.13+.147*j + .014*math.sin(1.8*t+j)) % 1)
        y = (.53+.044*j)*h
        d.arc((x-18*s,y,x+18*s,y+6*s),0,180,fill="#58b4b6",width=2)
    d.text((w/2,.095*h),"COUNT AT THE POND",font=font(round(20*s)),fill="#153b43",anchor="mm")
    d.text((w/2,.167*h),"EDUFUN KIDS  /  LOCAL REHEARSAL",font=font(round(11*s)),fill="#23434c",anchor="mm")
    for j in range(scene + 1):
        x=(.50 + (j-(scene/2))* .22)*w
        y=(.76-.02*(j%2))*h
        d.ellipse((x-22*s,y-9*s,x+22*s,y+9*s),fill="#a9d967",outline="#194b57",width=2)
        d.polygon([(x,y),(x+18*s,y-6*s),(x+22*s,y-1*s)],fill="#286e79")
        d.ellipse((x-6*s,y-12*s,x+6*s,y-3*s),fill="#fbadbb")
    # Same character shape and palette throughout; small bobs and blinks on the beat.
    x=w*(.46+.085*math.sin(math.pi*t/3.5)+.028*scene)
    y=.525*h + 5*s*math.sin(math.tau*t*2)
    d.ellipse((x-43*s,y-15*s,x+29*s,y+22*s),fill="#ffdb72",outline="#a96038",width=2)
    d.ellipse((x-28*s,y-7*s,x+6*s,y+11*s),fill="#efa649")
    d.ellipse((x+7*s,y-42*s,x+45*s,y-4*s),fill="#ffdb72",outline="#a96038",width=2)
    d.polygon([(x+42*s,y-25*s),(x+60*s,y-20*s),(x+42*s,y-16*s)],fill="#f08256")
    d.ellipse((x+31*s,y-33*s,x+36*s,y-28*s),fill="#253943")
    d.text((w/2,.90*h),CUES[scene].upper(),font=font(round(25*s)),fill="#fff0bf",anchor="mm",
           stroke_width=1,stroke_fill="#143746")
    return im


def render_scene(directory,w,h,n):
    dest = directory/f"scene-{n+1:02}.mp4"
    enc = ["ffmpeg","-v","error","-nostdin","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}",
           "-r",str(FPS),"-i","pipe:0","-an","-vf","setsar=1","-c:v","libx264","-threads","1",
           "-preset","veryfast","-crf","20","-pix_fmt","yuv420p",str(dest)]
    with subprocess.Popen(enc,stdin=subprocess.PIPE) as p:
        try:
            for frame in range(SCENE_SECONDS*FPS):
                p.stdin.write(picture(w,h,n,frame).tobytes())
        finally:
            p.stdin.close()
        if p.wait() != 0:
            raise RuntimeError(f"Could not render {dest.name}")
    return dest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",required=True,type=Path,help="new or empty folder")
    parser.add_argument("--ratio",choices=("16:9","9:16"),default="16:9")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()):
        parser.error("--out must be empty; the demo will not overwrite a run")
    w,h = ((640,360) if args.ratio == "16:9" else (360,640))
    scenes = [{"id":f"s{i+1:02}","start_ms":4000*i,"end_ms":4000*(i+1),"cue":cue,
               "action":f"Show {i+1} lily pad(s) while the same duck bobs on the beat.",
               "visual_reference":f"original rehearsal storyboard card {i+1}"} for i,cue in enumerate(CUES)]
    plan = {"schema_version":1,"mode":"local-demo","episode_id":"pond-demo","title":"Count at the Pond",
            "learning_goal":"Count from one to three","character_reference":"Original warm-yellow duck drawing",
            "duration_ms":12000,"aspect_ratio":args.ratio,"width":w,"height":h,"fps":FPS,
            "pilot_scene_id":"s03","scenes":scenes}
    plan_check(plan)
    write_json(out/"episode.json",plan)
    sheet = Image.new("RGB",(600,440 if args.ratio=="9:16" else 245),"#f3fcff")
    d = ImageDraw.Draw(sheet)
    d.text((300,24),"COUNT AT THE POND  /  LOCAL TEST",font=font(19),fill="#173c43",anchor="mm")
    for n in range(3):
        still=picture(w,h,n,41)
        still.thumbnail((178,345 if args.ratio=="9:16" else 138),Image.Resampling.LANCZOS)
        x=15+n*195
        sheet.paste(still,(x+(177-still.width)//2,56))
        d.text((x+89,69+still.height),f"{n*4:02}–{(n+1)*4:02}s  |  {CUES[n]}",font=font(12),
               fill="#22464a",anchor="mt")
    sheet.save(out/"storyboard.png")
    scratch = out/"Original-Scratch-Music.wav"
    song(scratch)
    clips = [render_scene(out,w,h,i) for i in range(3)]
    listing=out/"scene-order.txt"
    listing.write_text("\n".join(f"file '{p.name}'" for p in clips)+"\n",encoding="utf-8")
    full=out/"Edufun-Local-Workflow-Test.mp4"
    ff("-f","concat","-safe","1","-i",listing,"-i",scratch,"-map","0:v:0","-map","1:a:0",
       "-c:v","copy","-c:a","aac","-b:a","96k","-movflags","+faststart",full)
    jobs=[{"kind":"song","scene_id":None,"status":"completed","job_id":"local-tune","evidence":scratch.name},
          {"kind":"storyboard","scene_id":None,"status":"completed","job_id":"local-sheet","evidence":"storyboard.png"}]
    jobs += [{"kind":"clip","scene_id":scene["id"],"status":"completed","job_id":clip.name,
              "evidence":"original local test animation"} for scene,clip in zip(scenes,clips)]
    jobs.append({"kind":"export","scene_id":None,"status":"completed","job_id":"local-export","evidence":full.name})
    state={"schema_version":1,"episode_id":plan["episode_id"],"approvals":{"pilot":None,"full":None},"jobs":jobs}
    write_json(out/"run-state.json",state)
    print(checkpoint_check(plan,state))
    print(export_check(plan,full,scratch))


if __name__ == "__main__":
    main()

