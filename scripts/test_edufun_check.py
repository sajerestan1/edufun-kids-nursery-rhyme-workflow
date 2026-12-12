from copy import deepcopy
from fractions import Fraction
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace

import edufun_check as c


def plan():
    return {
        "schema_version":1,"mode":"production","episode_id":"test","title":"Three Pads",
        "learning_goal":"Count lily pads","character_reference":"A yellow duck",
        "duration_ms":8000,"aspect_ratio":"16:9","width":1920,"height":1080,"fps":24,
        "pilot_scene_id":"s02",
        "scenes":[{"id":"s01","start_ms":0,"end_ms":4000,"cue":"One", "action":"Show one pad","visual_reference":"Sketch 1"},
                  {"id":"s02","start_ms":4000,"end_ms":8000,"cue":"Two","action":"Add a pad","visual_reference":"Sketch 2"}]
    }


def job(kind, state="completed", scene=None, jid=None):
    return {"kind":kind,"scene_id":scene,"status":state,
            "job_id": jid if jid is not None else f"{kind}-{scene}",
            "evidence":"verified fixture"}


def state(jobs=(), pilot="owner:pilot", full=None):
    return {"schema_version":1,"episode_id":"test","approvals":{"pilot":pilot,"full":full},
            "jobs":list(jobs)}


class PlanningTests(unittest.TestCase):
    def test_valid_plan(self):
        self.assertEqual(c.plan_check(plan()), ["s01","s02"])

    def test_gap_overlap_and_wrong_end(self):
        for start in [3999,4001]:
            x=plan()
            x["scenes"][1]["start_ms"]=start
            with self.subTest(start=start), self.assertRaisesRegex(c.CheckError,"gap, overlap"):
                c.plan_check(x)
        x=plan()
        x["duration_ms"]=9000
        with self.assertRaisesRegex(c.CheckError,"Last scene"):
            c.plan_check(x)

    def test_duplicate_scene_and_missing_cue(self):
        x=plan()
        x["scenes"][1]["id"]="s01"
        with self.assertRaisesRegex(c.CheckError,"duplicate"):
            c.plan_check(x)
        x=plan()
        x["scenes"][0]["cue"]=" "
        with self.assertRaisesRegex(c.CheckError,"missing cue"):
            c.plan_check(x)

    def test_mixed_orientation(self):
        x=plan()
        x["aspect_ratio"]="9:16"
        with self.assertRaisesRegex(c.CheckError,"not 9:16"):
            c.plan_check(x)

    def test_pilot_must_exist(self):
        x=plan()
        x["pilot_scene_id"]="s99"
        with self.assertRaisesRegex(c.CheckError,"pilot_scene_id"):
            c.plan_check(x)


class ResumeTests(unittest.TestCase):
    def test_no_spend_without_pilot_approval(self):
        self.assertIn("WAIT:",c.checkpoint_check(plan(),state(pilot=None)))
        with self.assertRaisesRegex(c.CheckError,"before pilot approval"):
            c.checkpoint_check(plan(),state([job("song")],pilot=None))

    def test_submitted_song_is_not_generated_again(self):
        status=c.checkpoint_check(plan(),state([job("song","submitted")]))
        self.assertIn("monitor existing song",status)
        self.assertIn("do not resubmit",status)

    def test_ambiguous_submission_holds_and_no_duplicate(self):
        jobs=[job("song","ambiguous")]
        self.assertIn("reconcile song",c.checkpoint_check(plan(),state(jobs)))
        with self.assertRaisesRegex(c.CheckError,"Duplicate job record"):
            c.checkpoint_check(plan(),state(jobs*2))

    def test_done_job_has_evidence_and_id(self):
        x=job("song")
        del x["evidence"]
        with self.assertRaisesRegex(c.CheckError,"record what proves"):
            c.checkpoint_check(plan(),state([x]))

    def test_confirmed_failure_requests_budget_review(self):
        self.assertIn("retry budget",c.checkpoint_check(plan(),state([job("song","failed")])))

    def test_waits_after_pilot_and_blocks_extra_clips(self):
        jobs=[job("song"),job("storyboard"),job("clip",scene="s02")]
        self.assertIn("GO FULL",c.checkpoint_check(plan(),state(jobs)))
        with self.assertRaisesRegex(c.CheckError,"selected pilot clip"):
            c.checkpoint_check(plan(),state(jobs+[job("clip",scene="s01")]))
        self.assertIn("clip s01 is missing",c.checkpoint_check(plan(),state(jobs,full="owner:full")))

    def test_full_approval_and_export_have_prerequisites(self):
        jobs=[job("song"),job("storyboard")]
        with self.assertRaisesRegex(c.CheckError,"after the pilot"):
            c.checkpoint_check(plan(),state(jobs,full="owner:full"))
        jobs.append(job("clip",scene="s02"))
        with self.assertRaisesRegex(c.CheckError,"requires every clip"):
            c.checkpoint_check(plan(),state(jobs+[job("export")],full="owner:full"))

    def test_complete_queue_is_still_only_file_check(self):
        jobs=[job("song"),job("storyboard"),job("clip",scene="s02"),job("clip",scene="s01"),job("export")]
        self.assertIn("CHECK FILE:",c.checkpoint_check(plan(),state(jobs,full="owner:full")))
        changed=state(jobs,full="owner:full")
        changed["episode_id"]="wrong"
        with self.assertRaisesRegex(c.CheckError,"another episode"):
            c.checkpoint_check(plan(),changed)


class ExportTests(unittest.TestCase):
    def samples(self):
        source={"streams":[{"codec_type":"audio","duration":"8.000"}],"format":{"duration":"8.000"}}
        video={"codec_type":"video","codec_name":"h264","duration":"8.000","start_time":"0","width":1920,
               "height":1080,"avg_frame_rate":"24/1","sample_aspect_ratio":"1:1"}
        audio={"codec_type":"audio","codec_name":"aac","duration":"8.000","start_time":"0"}
        final={"streams":[video,audio],"format":{"format_name":"mov,mp4,m4a","duration":"8.000"}}
        return source,final

    def test_reads_both_streams_and_decodes(self):
        source,final=self.samples()
        with patch.object(c,"probe",side_effect=[source,final]), patch.object(c,"invoke",return_value=SimpleNamespace(stderr="")) as run:
            self.assertIn("full decode passed",c.export_check(plan(),"video.mp4","music.wav"))
            self.assertIn("-xerror",run.call_args.args[0])

    def test_rejects_audio_drift_and_missing_audio(self):
        source,final=self.samples()
        final["streams"][1]["duration"]="7.7"
        with patch.object(c,"probe",side_effect=[source,final]), self.assertRaisesRegex(c.CheckError,"endpoints"):
            c.export_check(plan(),"video.mp4","music.wav")
        final["streams"].pop()
        with patch.object(c,"probe",side_effect=[source,final]), self.assertRaisesRegex(c.CheckError,"video and one audio"):
            c.export_check(plan(),"video.mp4","music.wav")

    def test_blocks_wrong_song_duration_and_black_gap(self):
        source,final=self.samples()
        bad=deepcopy(source)
        bad["streams"][0]["duration"]="7.9"
        with patch.object(c,"probe",side_effect=[bad,final]), self.assertRaisesRegex(c.CheckError,"Locked song duration"):
            c.export_check(plan(),"video.mp4","music.wav")
        with patch.object(c,"probe",side_effect=[source,final]), patch.object(c,"invoke",return_value=SimpleNamespace(stderr="black_start:2.0 black_end:2.6")), self.assertRaisesRegex(c.CheckError,"black stretch"):
            c.export_check(plan(),"video.mp4","music.wav")

    def test_non_numeric_duration_and_empty_media(self):
        for value in ("N/A", "0/0", None):
            with self.assertRaises(c.CheckError):
                c.number(value,"duration")
        self.assertEqual(c.number("24/1","fps"),Fraction(24))
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"empty.mp4"
            p.touch()
            with self.assertRaisesRegex(c.CheckError,"empty media"):
                c.probe(p)


if __name__ == "__main__":
    unittest.main()

