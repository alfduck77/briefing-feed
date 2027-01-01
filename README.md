# briefing-feed

The Daily News Brief: a researched morning news briefing, published as a podcast. Subscribe in a
podcast app by URL:
https://alfduck77.github.io/briefing-feed/feed.xml

The feed is unlisted (kept out of podcast directories), but the repository is public, so anyone with
the link can listen.

## Where everything lives

Rules shared by every podcast are in [podcast-toolkit](https://github.com/alfduck77/podcast-toolkit).
Everything particular to this show lives here, each rule in exactly one file. To change a rule,
change it in that one file and nowhere else.

| File | What it controls |
| --- | --- |
| [BRIEFING.md](BRIEFING.md) | What the briefing covers and how it reads: sections and order, lengths, sources, markets rules, sports score checks, style, failure handling. |
| [RUN.md](RUN.md) | The morning production steps, written so any AI assistant can follow them. |
| [notes/](notes/) | Research notes kept by the morning run: sources that work, recent stories, closing numbers. Facts only, never rules. |
| `tools/publish.py` | Audio and feed settings: the voice (`VOICE`), how many episodes the feed keeps (`KEEP`), title and description. |
| `tools/pronunciation.json` | Exact pronunciations for names and words. This is a backup copy. Each recording downloads the shared list from podcast-toolkit, and uses this copy only if that list can't be reached or has an error. Make changes in podcast-toolkit. |
| `tools/make_script.py` | How written text becomes spoken text (numbers, money, acronyms). |
| `episodes/` | Every episode's script (`.md`) and summary (`.txt`), kept permanently. |

Outside this repository, an AI assistant's scheduled task starts the run each morning. Its schedule
sets the time, and it only says to follow RUN.md. Nothing else about the show is stored there.

## How an episode is made

1. The morning run writes the briefing and commits `episodes/YYYY-MM-DD.md` (the full text with
   source links) and `episodes/YYYY-MM-DD.txt` (the opening overview, used as the episode summary).
2. That push starts the **Publish Daily News Brief** workflow in GitHub Actions. It turns the
   briefing into a listening script (`tools/make_script.py`), reads it with the Kokoro voice set in
   `tools/publish.py` (`tools/speak.py`), and deploys `feed.xml` plus the newest MP3s to GitHub Pages
   (`tools/publish.py`). The feed keeps the newest 8 episodes. Older audio drops off, but every
   script stays in `episodes/`.
3. MP3s live only on the Pages site. They are never committed, so the repository stays small.

Optional files with the same name as an episode:

- `.title` overrides the episode title.
- `.corrections` adds a "Correction:" note to the show notes on the next run. Each paragraph is one
  correction. The audio is not changed.

To re-record an episode, commit it under a new name such as `YYYY-MM-DD-v2.md`. A published episode
is never re-rendered, so podcast apps never see a changed file.

Each new recording is checked before publishing. If its length is outside 60 to 150 percent of what
the script's word count implies, the episode is held and the run fails visibly.

`feed.xml` at the top of this repository is the old feed address, kept only as a forwarding notice.
It is not updated and can be deleted once nobody uses the old address. Open items are in `TODO.md`.

## Voice and pronunciation

- The voice is set in one place: `VOICE` in `tools/publish.py`.
- Voice speed stays at 1.0. Never slow the voice or stretch the audio to hit a length; listeners set
  their own playback speed.
- The packages are pinned in `tools/requirements.txt` and `tools/constraints.txt`, and the voice model in
  `tools/model.sha256`. The model files are cached
  between runs, so they are downloaded only when the cache is empty.
- `tools/pronunciation.json` holds exact pronunciations (misaki phonemes, whole words, any
  capitalization). Acronyms read as letters are listed in `tools/make_script.py`.
- To hear the current voice and pronunciations, go to Actions, then **Publish Daily News Brief**, then
  **Run workflow** with "Only render a short pronunciation sample" checked. The MP3 appears under the
  run's Artifacts. Nothing is published.
- `python3 tools/test_make_script.py` runs the offline speech-rule tests.

## Setup (one time)

Go to Settings, then Pages, and under Build and deployment set Source to **GitHub Actions**.
