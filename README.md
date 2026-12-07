# Edufun Kids video workflow

This is Edufun Kids' fork of the [nursery rhyme music video workflow](https://github.com/ai-playbooks/nursery_rhyme_music_video), adapted for children's educational and rhyme videos.

## Start a project

Use [EDUFUN_SYSTEM_PROMPT.md](EDUFUN_SYSTEM_PROMPT.md) as the production prompt. The agent collects the topic, video format (16:9 or 9:16), and requested runtime, then researches YouTube and suggests five original title ideas. After you select one, it presents a short production brief and waits for one **GO** before using generation credits.

The workflow then:

1. Writes and generates the complete song in Clone Voice.
2. Uploads that exact song to Artistly's **Music Storyboard** and generates numbered scene images mapped to the lyrics and time ranges.
3. Animates every matching image in Video Express, checking clip completion and scene mapping.
4. Assembles and syncs the clips with the song in Video Express. If its timeline fails, downloads the animated clips and audio and assembles them in Canva.
5. Checks that the scenes match the lyrics, the timeline has no blank gaps or duplicates, and the final clip ends with the song. Saves the editable project and verifies the MP4 export.

## Project files

- [EDUFUN_SYSTEM_PROMPT.md](EDUFUN_SYSTEM_PROMPT.md): operating prompt for new runs.
- [EDUFUN_WORKFLOW.md](EDUFUN_WORKFLOW.md): production steps and quality checks.
- [EDUFUN_WORKFLOW.json](EDUFUN_WORKFLOW.json): machine-readable workflow settings.
- [PROMPT_GUIDE.md](PROMPT_GUIDE.md): upstream animation prompt reference.
- [SYSTEM_PROMPT.md](SYSTEM_PROMPT.md) and [WORKFLOW.json](WORKFLOW.json): original upstream files, kept for reference. Use the Edufun prompt and workflow when they differ.
- [WORKFLOW_STATE.json](WORKFLOW_STATE.json): clean checkpoint for the next run.

Do not publish to YouTube unless the user separately asks.