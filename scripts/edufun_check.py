#!/usr/bin/env python3
"""Offline checks for an Edufun episode. No network or generation calls."""
import argparse
import json
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


class CheckError(ValueError):
    """The input is incomplete, inconsistent or not safe to advance."""


def need(condition, message):
    if not condition:
        raise CheckError(message)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def obj(value, location):
    need(isinstance(value, dict), f"{location} must be an object")
    return value


def positive(value):
    return type(value) is int and value > 0


def read_json(path):
    try:
        # Windows editors may save a UTF-8 BOM.
        return obj(json.loads(Path(path).read_text(encoding="utf-8-sig")), str(path))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise CheckError(f"Cannot read {path}: {exc}") from exc


def plan_check(plan):
    need(type(plan.get("schema_version")) is int and plan["schema_version"] == 1,
         "Use episode schema_version 1.")
    need(plan.get("mode") in ("production", "local-demo"), "Set mode to production or local-demo.")
    for key in ("episode_id", "title", "learning_goal", "character_reference"):
        need(nonempty(plan.get(key)), f"Missing plan field: {key}")
    duration = plan.get("duration_ms")
    need(positive(duration), "duration_ms must be a positive whole number.")
    width, height, fps = (plan.get(k) for k in ("width", "height", "fps"))
    need(positive(width) and positive(height) and width % 2 == height % 2 == 0,
         "Width and height must be positive and even.")
    need(type(fps) is int and fps in (24, 25, 30, 60), "Use fps 24, 25, 30 or 60.")
    ratio = plan.get("aspect_ratio")
    if ratio == "16:9":
        need(width * 9 == height * 16, "Frame dimensions are not 16:9.")
    elif ratio == "9:16":
        need(width * 16 == height * 9, "Frame dimensions are not 9:16.")
    else:
        raise CheckError("aspect_ratio must be 16:9 or 9:16.")

    scenes = plan.get("scenes")
    need(isinstance(scenes, list) and scenes, "The scene list is empty.")
    ids = set()
    end = 0
    for ix, raw in enumerate(scenes, 1):
        scene = obj(raw, f"Scene {ix}")
        sid = scene.get("id")
        need(nonempty(sid) and sid not in ids, f"Scene {ix} has a missing or duplicate ID.")
        start, stop = scene.get("start_ms"), scene.get("end_ms")
        need(type(start) is int and type(stop) is int and start == end and stop > start,
             f"{sid} must start at {end} ms and have a positive duration (gap, overlap or wrong order).")
        for key in ("cue", "action", "visual_reference"):
            need(nonempty(scene.get(key)), f"{sid} is missing {key}.")
        ids.add(sid)
        end = stop
    need(end == duration, f"Last scene ends at {end} ms; expected {duration} ms.")
    selected = plan.get("pilot_scene_id")
    need(nonempty(selected) and selected in ids, "pilot_scene_id must match one planned scene.")
    return [s["id"] for s in scenes]


NON_CLIP = ("song", "storyboard", "export")
PROGRESS = ("submitting", "submitted", "processing", "completed", "failed", "ambiguous")


def checkpoint_check(plan, state):
    scenes = plan_check(plan)
    need(type(state.get("schema_version")) is int and state["schema_version"] == 1,
         "Use checkpoint schema_version 1.")
    need(state.get("episode_id") == plan["episode_id"], "Checkpoint belongs to another episode.")
    approvals = obj(state.get("approvals"), "approvals")
    pilot_ok, full_ok = approvals.get("pilot"), approvals.get("full")
    for value in (pilot_ok, full_ok):
        need(value is None or nonempty(value), "Record an approval reference or leave it null.")
    need(not full_ok or bool(pilot_ok), "Full approval cannot replace pilot approval.")
    jobs = state.get("jobs")
    need(isinstance(jobs, list), "jobs must be a list.")
    production = plan["mode"] == "production"
    if production:
        need(not jobs or bool(pilot_ok), "No production job may exist before pilot approval.")
    ledger = {}
    external_ids = set()
    for ix, raw in enumerate(jobs, 1):
        job = obj(raw, f"Job {ix}")
        kind, sid, status = (job.get(k) for k in ("kind","scene_id","status"))
        need(kind in (*NON_CLIP, "clip"), f"Job {ix}: unknown job kind.")
        need((kind == "clip" and sid in scenes) or (kind in NON_CLIP and sid is None),
             f"Job {ix}: wrong scene binding.")
        need(status in PROGRESS, f"Job {ix}: unknown job status.")
        key = (kind, sid)
        need(key not in ledger, f"Duplicate job record for {kind} {sid or ''}; reconcile it, do not resubmit.")
        jid = job.get("job_id")
        if status in ("submitted","processing","completed"):
            need(nonempty(jid), f"Job {ix}: accepted/complete work needs a visible job ID or stable app reference.")
        if jid is not None:
            need(nonempty(jid) and (kind,jid) not in external_ids,
                 f"Job {ix}: invalid or reused app job ID.")
            external_ids.add((kind,jid))
        if status in ("completed","failed"):
            need(nonempty(job.get("evidence")), f"Job {ix}: record what proves {status}.")
        ledger[key] = status

    def complete(key):
        return ledger.get(key) == "completed"

    song = ("song", None)
    storyboard = ("storyboard", None)
    pilot = ("clip", plan["pilot_scene_id"])
    export = ("export", None)
    need(storyboard not in ledger or complete(song), "Storyboard requires a verified song.")
    clips = [("clip", sid) for sid in scenes]
    need(not any(k in ledger for k in clips) or complete(storyboard), "Animation requires a verified storyboard.")
    if production:
        need(not full_ok or complete(pilot), "Full approval is only valid after the pilot is verified.")
        need(bool(full_ok) or not any(k in ledger for k in clips if k != pilot),
             "Only the selected pilot clip is allowed before GO FULL.")
    need(export not in ledger or (all(complete(k) for k in clips) and (not production or bool(full_ok))),
         "Export requires every clip and production approval.")

    cue_order = [song, storyboard, pilot, *(k for k in clips if k != pilot), export]
    for key in cue_order:
        if ledger.get(key) in ("submitting", "ambiguous"):
            return f"HOLD: reconcile {job_label(key)} in the app; do not generate it again."
    for key in cue_order:
        if ledger.get(key) == "failed":
            return f"HOLD: review confirmed failure for {job_label(key)} and the approved retry budget."
    if production and not pilot_ok:
        return "WAIT: show the no-credit preflight and ask for scoped GO."
    for key in cue_order:
        if complete(key):
            continue
        if key not in (song, storyboard, pilot) and production and not full_ok:
            return "WAIT: review the actual pilot and ask for GO FULL."
        if ledger.get(key) in ("submitted", "processing"):
            return f"RESUME: monitor existing {job_label(key)}; do not resubmit."
        return f"NEXT: {job_label(key)} is missing; check live project history before any new submission."
    return "CHECK FILE: export job is completed; verify the actual MP4 and inspect playback before delivery."


def job_label(key):
    return key[0] + (" " + key[1] if key[1] else "")


def invoke(argv):
    try:
        p = subprocess.run(argv, capture_output=True, text=True, encoding="utf-8", errors="replace")
    except OSError as exc:
        raise CheckError(f"Cannot run {argv[0]}: {exc}") from exc
    need(p.returncode == 0, f"{argv[0]} failed: {p.stderr.strip()[-900:]}")
    return p


def probe(path):
    path = Path(path).resolve()
    need(path.is_file() and path.stat().st_size > 0, f"Missing or empty media: {path.name}")
    return json.loads(invoke(["ffprobe","-v","error","-show_streams","-show_format",
                              "-of","json",str(path)]).stdout)


def number(value, description):
    try:
        return Fraction(str(value))
    except (ValueError, ZeroDivisionError) as exc:
        raise CheckError(f"Missing/invalid {description}.") from exc


def export_check(plan, path, source_song):
    scenes = plan_check(plan)
    path = Path(path).resolve()
    target = Fraction(plan["duration_ms"],1000)
    slack = Fraction(1,plan["fps"]) + Fraction(1,1000)
    source = probe(source_song)
    music = [s for s in source["streams"] if s.get("codec_type") == "audio"]
    need(len(music) == 1, "The locked source song needs exactly one audio stream.")
    source_duration = number(music[0].get("duration") or source["format"].get("duration"),
                             "locked source song duration")
    need(abs(source_duration - target) <= slack,
         "Locked song duration does not match the scene plan; update the plan before exporting.")
    report = probe(path)
    f = report["format"]
    need(path.suffix.lower() == ".mp4" and "mp4" in f.get("format_name","").split(","),
         "Deliver an actual MP4 container.")
    video = [s for s in report["streams"] if s.get("codec_type") == "video"]
    audio = [s for s in report["streams"] if s.get("codec_type") == "audio"]
    need(len(video) == len(audio) == 1, "Expected exactly one video and one audio stream.")
    v, a = video[0], audio[0]
    need(v.get("codec_name") == "h264" and a.get("codec_name") == "aac", "Expected H.264 video and AAC audio.")
    need((v.get("width"), v.get("height")) == (plan["width"],plan["height"]), "Export resolution is wrong.")
    need(v.get("sample_aspect_ratio") in (None,"N/A","0:1","1:1"), "Export doesn't use square pixels.")
    need(all(s.get("rotation",0) == 0 for s in v.get("side_data_list",[])),
         "Use actual orientation, not a rotated display tag.")
    need(number(v.get("avg_frame_rate"),"frame rate") == plan["fps"], "Export frame rate is wrong.")
    vd, ad = (number(s.get("duration"), "stream duration") for s in (v,a))
    need(all(abs(number(s.get("start_time"),"stream start")) <= slack for s in (v,a)),
         "Video and music must start at zero (within one frame).")
    need(all(abs(x-target) <= slack for x in (vd,ad)) and abs(vd-ad) <= slack,
         "Picture and audio endpoints differ from the planned runtime by more than one frame.")
    need(abs(number(f.get("duration"),"container duration")-target) <= slack,
         "MP4 runtime differs from the planned audio length.")
    decode = invoke(["ffmpeg","-hide_banner","-nostdin","-nostats","-xerror","-i",str(path),
                     "-map","0:v:0","-map","0:a:0",
                     "-vf","blackdetect=d=0.12:pix_th=0.10:pic_th=0.98",
                     "-f","null","-"])
    need(not re.search(r"\bblack_start:",decode.stderr), "Export contains a near-black stretch of at least 0.12 s; inspect for a gap.")
    return (f"{plan['mode']} export: {v['width']}x{v['height']} at {plan['fps']} fps, "
            f"{float(vd):.3f}s picture and {float(ad):.3f}s audio; {len(scenes)} planned scenes; full decode passed. "
            "Editorial review of lyrics, character and visible scene order is still required.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("plan","resume","export"):
        cmd = sub.add_parser(name)
        cmd.add_argument("plan", type=Path)
        if name == "resume":
            cmd.add_argument("state", type=Path)
        if name == "export":
            cmd.add_argument("file", type=Path)
            cmd.add_argument("--song", type=Path, required=True, help="exact locked source audio")
    args = parser.parse_args()
    try:
        plan = read_json(args.plan)
        if args.command == "plan":
            count = len(plan_check(plan))
            print(f"{plan['mode']} plan: {count} contiguous scenes, {plan['duration_ms']/1000:.3f}s, {plan['aspect_ratio']}.")
        elif args.command == "resume":
            print(checkpoint_check(plan,read_json(args.state)))
        else:
            print(export_check(plan,args.file,args.song))
        return 0
    except (CheckError, json.JSONDecodeError) as exc:
        print(f"BLOCKED: {exc}",file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

