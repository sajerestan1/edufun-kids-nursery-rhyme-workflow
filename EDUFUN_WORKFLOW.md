# Edufun Kids production workflow

Use [EDUFUN_SYSTEM_PROMPT.md](EDUFUN_SYSTEM_PROMPT.md) in a fresh chat and [READINESS.md](READINESS.md) as the gate checklist. This workflow adapts the documentary toolkit's staged approvals and real visual proof for a children's music video. The upstream method is reference only.

| Gate | Work | Evidence to advance |
|---|---|---|
| A. Lock brief | Agree learning goal, target length, aspect ratio and title. For an open title, research current comparable YouTube results and propose five original titles. | Chosen brief and title; no generation implied. |
| B. No-credit readiness | Draft original lyrics, make provisional timecodes, character reference, complete contact sheet, and short local scratch proof. Check account/tool capabilities through supported interfaces if live access has been authorized. Estimate song, image and animation units and any published credit costs. | Real storyboard thumbnails and scratch preview, limits shown. User's scoped **GO** required for paid pilot. |
| C. Audio and images | Generate one song within scope, download and listen, record actual duration, and save that exact source. Create the planned Artistly Music Storyboard image batch using that audio; inspect every still for correct cue, character and orientation. | Verified locked song, contiguous updated scene ranges and matched image per scene. A material change requires approval before further spend. |
| D. Single paid pilot | Pick the hardest beat, animate its own source image, and check its matching music segment. Avoid accidental mouth-sync unless requested; use the [prompt guide](PROMPT_GUIDE.md) where applicable. | Playable real pilot proof, full storyboard, remaining clip count and limits shown. User's **GO FULL** required for remaining paid work. |
| E. Remaining clips | Generate one numbered clip per remaining scene, at the confirmed concurrency limit. Check IDs and files before reuse or retry. Preview each clip against its own audio cue. | One unique playable clip per mapped cue; keep the approved pilot rather than regenerating it. |
| F. Assembly and export | Assemble against the locked song from t=0. Use VideoExpress first; if its timeline fails, reuse the exact same downloaded clips/song in Canva. Align scene edits to cues and trim the last frame to the song. | Saved editable project, verified playable H.264/AAC MP4. Review start, all transitions and the end. |
| G. Hand back | Share the file and editable project link where the user can open them. | Export inspected; missing app permissions or pending rendering explicitly noted. No YouTube publication implied. |

## Planning and checkpoints

- Create one private folder `work/<episode-id>/`. Copy [episode.json](templates/episode.json) and [run-state.json](templates/run-state.json) there. Use the same episode ID and work folder on resume. The root upstream checkpoints are not runtime files.
- Keep one timecode list with integer milliseconds and one frame rate. Each scene has its unique ID, cue, visible action, and a reference to the real sketch or visual. Store actual Asset/VideoExpress IDs in private notes and match them to the episode's scene IDs. On a longer song, divide at meaningful lyric turns, not at arbitrary recurring intervals. No duplicate clip or blank frame as filler.
- Keep a separate private event log for attempts. Before any paid submit, save an intent (`submitting`); after the app answers, record the accepted job identifier or stable saved-record reference and its status. Update the record in place upon an observed state change. If a confirmation is uncertain, check job history and reconcile before retrying. An unknown job stays blocked; a confirmed failure can be retried only within the approved cap. Retain the prior failed attempt in the private event log.
- The checkpoint's approval strings identify the user's real approval message and the shown scope; they do not grant approval by themselves. A local demo has `mode: local-demo` and never authorizes or interacts with a paid app.
- If an editor app is blocked, report the smallest blocker, current state, and what can still be done. Do not work around browser security, payment or account permission.

## Verification and release

- `python scripts/edufun_check.py plan work/<id>/episode.json` checks unique scene IDs, contiguous timecodes, cues, and the planned canvas.
- `python scripts/edufun_check.py resume work/<id>/episode.json work/<id>/run-state.json` checks checkpoint consistency. It flags prior submissions, requires recorded approvals in production, and surfaces ambiguous or failed jobs. Reconcile with the app yourself; the tool never reads a website.
- `python scripts/edufun_check.py export work/<id>/episode.json work/<id>/final.mp4 --song work/<id>/locked-song.mp3` checks file existence, geometry, codec, frame rate, duration and stream start/end, and decodes the whole export. Near-black spans are flagged for review. The checker verifies timing against the source, not that the timeline uses the exact approved recording by ear; listen and verify the music and picture at the first note, each change, and the end.
- Report structural checks separately from actual scene/music review, and local rehearsal separately from live verification. A successful command, accepted render request, or saved project is not proof of finished media.

## After approval of the finished video

After the user approves the finished, verified cut, follow the [release package gate](RELEASE_PACKAGE.md): one separately composed cover per approved export ratio, plus the video title, description and relevant tags. A production/pilot approval or export queue does not count. Nothing is posted as part of this step. Use the approved EduFun characters, main learning theme, and visuals from this exact episode. Make the cover bright and welcoming, with accurate and age-appropriate words and images. Keep the title selected at intake unless the user approves a change.
