# Edufun Kids production workflow

This fork follows the upstream [nursery rhyme music video workflow](https://github.com/ai-playbooks/nursery_rhyme_music_video), with Edufun-specific intake, semantic scene planning, and video quality checks. Start new runs with [EDUFUN_SYSTEM_PROMPT.md](EDUFUN_SYSTEM_PROMPT.md). Keep the upstream files for reference; they do not override the Edufun instructions.

## Intake and title research

At the start of a new project, collect the topic or learning goal, 16:9 landscape or 9:16 vertical format, and requested runtime. If the topic is open, ask whether the user wants the agent to choose. Research current YouTube results in that subject, compare visible title patterns and performance signals, then suggest five original titles. Do not reuse a past title or copy another video's wording.

After the user chooses a title, prepare a brief that names the format, runtime, music approach, consistent character/style, planned number of storyboard scenes, and the four production apps. Get one GO before the first credit-consuming action. If the user already gave a title and an explicit start instruction, treat that as approval and record the brief in a short line.

## Make the song

Use Clone Voice to write and generate an original song for the topic and requested runtime. Structure the lyrics with a clear opening, verses, repeated chorus, and ending as the topic requires. The song must teach or reinforce the stated learning goal. Confirm the completed audio exists, plays, and is near the requested length. Keep the source MP3 and exact duration in the project notes.

## Build a music storyboard in Artistly

Upload the completed song to Artistly and select **Music Storyboard**. Use the audio itself to map scene boundaries. Do not invent a separate story that competes with the song.

Create a numbered scene map before generating: scene number; start/end time; matching lyric or instrumental cue; character(s); location; visible action; emotion; image ID; planned animation duration. Each visual should clearly depict what the matching lyric is about. Keep recurring character appearance, wardrobe, scale, palette, and art style consistent. Generate images in the selected aspect ratio and check that every planned scene has an image.

## Animate in Video Express

Use image-to-video animation for every numbered Artistly scene, in the same scene order and aspect ratio. Use animation actions that fit the lyric cue: show the object or action named in the words, and make the movement readable for young children. Preserve the recurring character and setting where appropriate. Track each job through completion. Do not treat queued or processing clips as finished.

After all jobs complete, check the exported clips are playable and verify their count and scene mapping against the scene map. Preview them briefly for obvious semantic mismatches, blank frames, wrong character, or wrong orientation. Repair only the affected scenes.

## Assemble and sync

Try Video Express assembly first. Use the source song once, beginning at time zero. Place each numbered clip on the timeline in the same order as the storyboard and align scene changes to their audio time ranges.

If Video Express cannot assemble or save the complete timeline, download all completed animated clips and the exact song file, keeping numeric filenames such as `scene-01.mp4`. Import all of them into Canva. Use one full-frame video per scene/page in the correct order. Keep the song as a single audio track. Do not make a video from a blank page, a still image, or one repeated clip. Do not leave unused blanks, gaps, or duplicate scenes.

Trim or adjust the final scene so the picture ends with the music. Check the timeline at the opening, each transition, and the ending. Confirm the project duration matches the song, the complete song is covered, the canvas is never blank, and the scenes make sense with the words at those points.

## Final checks and handoff

Before completion, verify:
- the editable project is saved;
- every storyboard scene has one matching completed video clip;
- the audio and scene order are correct;
- the full video plays for the requested length and format;
- the final exported MP4 opens and plays.

Return the Canva or Video Express project link and the exported file location or download link. Do not say the MP4 was exported unless you have checked that the file exists and plays. Publishing to YouTube is a separate user request.
