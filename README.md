# Edufun Kids | Nursery-rhyme video toolkit

A production workflow for original children's learning and rhyme videos: **CloneVoice → Artistly → VideoExpress**, with Canva as the assembly fallback. This is the Edufun Kids fork of the [upstream nursery-rhyme workflow](https://github.com/ai-playbooks/nursery_rhyme_music_video). It borrows the documentary toolkit's readiness, preview and export checks, not its visual style.

## Prompt to use with any AI

> Use my [Edufun Kids repository](https://github.com/sajerestan1/edufun-kids-nursery-rhyme-workflow) to start a new nursery-rhyme video. Read AGENTS.md first, then EDUFUN_SYSTEM_PROMPT.md and the workflow files it points to. Ask for the learning goal, format and length only if I haven't supplied them. Work on one stage at a time. Show me the scene-by-scene plan, scratch preview and credit estimate before using any credits. Do not start the full animation batch until I approve the pilot. If you can't open these files, tell me which ones to attach instead of guessing.

## What happens before you spend credits

1. **Plan:** lock the topic, 16:9 or 9:16, runtime and title. Make a beat sheet with an original lyric cue, action and visual reference for every scene. Show the timed storyboard, a short scratch proof of the hardest section, and the proposed credit limits.
2. **Pilot after GO:** generate one original song, one planned storyboard batch, and just one preview clip. Verify the actual song, images, scene order, character consistency and lyric sync. Show the pilot.
3. **Full batch after GO FULL:** finish only the remaining mapped animations without repeating the pilot. Save the editable project, sync once against the locked song, and verify that the final MP4 plays. If VideoExpress assembly fails, use the same clips and exact song in Canva.

Read the full [production workflow](EDUFUN_WORKFLOW.md) and [readiness checklist](READINESS.md). Log actual progress privately in one folder per episode; never commit paid assets, provider URLs, private job IDs or credentials. A queued export is not a finished video. YouTube publishing is separate.

## Free local rehearsal (does not use your apps)

The checker requires Python 3.10+ and FFmpeg/FFprobe on PATH. The optional demo uses Pillow and FFmpeg with libx264 and AAC. On Windows, use `py -3` if `python` is unavailable.

~~~sh
python -m pip install -r requirements-demo.txt
python -m unittest discover -s scripts -p "test_*.py" -v
python scripts/demo.py --ratio 16:9 --out work/demo-landscape
python scripts/demo.py --ratio 9:16 --out work/demo-vertical
python scripts/edufun_check.py plan work/demo-landscape/episode.json
python scripts/edufun_check.py resume work/demo-landscape/episode.json work/demo-landscape/run-state.json
python scripts/edufun_check.py export work/demo-landscape/episode.json work/demo-landscape/Edufun-Local-Workflow-Test.mp4 --song work/demo-landscape/Original-Scratch-Music.wav
~~~

Use new or empty demo output folders; the demo will not overwrite a run. Each 12-second demo uses three original local animations and a scratch instrumental. It produces a timed contact sheet and a playable, decoded MP4. It does **not** sign in, call CloneVoice, Artistly, VideoExpress or Canva, validate live website controls, or spend credits. The checker validates timing, orientation, checkpoint consistency and file health; watch the visuals and listen to the song separately to judge creative quality.

## Start files

- [AGENTS.md](AGENTS.md): the entry point for a fresh chat.
- [EDUFUN_SYSTEM_PROMPT.md](EDUFUN_SYSTEM_PROMPT.md): how to run a production.
- [EDUFUN_WORKFLOW.md](EDUFUN_WORKFLOW.md), [READINESS.md](READINESS.md), and [EDUFUN_WORKFLOW.json](EDUFUN_WORKFLOW.json): workflow, approval boundaries, and settings.
- [Episode template](templates/episode.json) and [private run-state template](templates/run-state.json): copy into your own local episode folder. The root `WORKFLOW_STATE.json`, `WORKFLOW_STATE.example.json`, and `prompt_book.json` are legacy/reference files; do not use them as live storage.
- [PROMPT_GUIDE.md](PROMPT_GUIDE.md): upstream design reference for keeping mouth motion from accidentally lip-syncing the song. `SYSTEM_PROMPT.md` and `WORKFLOW.json` are upstream reference only; they do not override Edufun's workflow.

## After approval of the finished video

After the user approves the finished, verified cut, follow the [release package gate](RELEASE_PACKAGE.md): one separately composed cover per approved export ratio, plus the video title, description and relevant tags. A production/pilot approval or export queue does not count. Nothing is posted as part of this step.
