# briefing-feed

Podcast feed for the Daily News Brief. Subscribe in a podcast app by URL:
https://alfduck77.github.io/briefing-feed/feed.xml

`feed.xml` in this repository is the old address, kept only as a forwarding notice to the
new one. It is not updated and can be deleted once nobody uses the old address.

The feed is unlisted (kept out of podcast directories), but the repository is public, so
anyone with the link can listen.

## How an episode is made

1. A daily Claude scheduled task writes the briefing and commits it as
   `episodes/YYYY-MM-DD.md` (the full text with source links), plus
   `episodes/YYYY-MM-DD.txt` (the opening overview, used as the episode summary).
2. That push starts the **Publish Daily News Brief** workflow in GitHub Actions. It
   turns the briefing into a listening script (`tools/make_script.py`), reads it with the
   Kokoro `am_michael` voice (`tools/speak.py`), and deploys `feed.xml` plus the newest 14
   MP3s to GitHub Pages (`tools/publish.py`).
3. MP3s live only on the Pages site. They are never committed, so the repository stays small.

Optional files with the same name as an episode:

- `.title` overrides the episode title.
- `.corrections` adds a "Correction:" note to the show notes on the next run. Each
  paragraph is one correction. The audio is not changed.

To re-record an episode, commit it under a new name such as `YYYY-MM-DD-v2.md`. A
published episode is never re-rendered, so podcast apps never see a changed file.

Each new recording is checked before publishing: if its length is outside 60 to 150 percent
of what the script's word count implies, the episode is held and the run fails visibly.
The scheduled task's instructions are copied in `docs/scheduled-task.md`; open items are in
`TODO.md`.

## Voice and pronunciation

- Voice speed stays at 1.0. Never slow it or stretch the audio to hit a length; listeners
  set their own playback speed.
- Voice model and packages are pinned in `tools/requirements.txt`. The model files are
  cached between runs, so they are downloaded only when the cache is empty.
- `tools/pronunciation.json` holds exact pronunciations (phonemes) for names. Entries
  came from GeminiPod and were approved there with a different voice.
- To hear the current voice and pronunciations: Actions, then **Publish Daily News Brief**,
  then **Run workflow** with "Only render a short pronunciation sample" checked. The MP3
  appears under the run's Artifacts.
- `python3 tools/test_make_script.py` runs the offline speech-rule tests.

## Setup (one time)

Settings, then Pages, then under Build and deployment set Source to **GitHub Actions**.
