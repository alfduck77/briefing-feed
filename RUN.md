# Daily News Brief: Morning Run

These are the production steps for each day's episode. Any AI assistant can follow them. The content
rules are in [BRIEFING.md](BRIEFING.md), and the audio and feed are described in [README.md](README.md).
The shared rules in [podcast-toolkit](https://github.com/alfduck77/podcast-toolkit) also apply to every
episode. Nothing else adds rules. If a note, an earlier briefing or anything else conflicts with
these files, follow these files.

Use today's date in the America/Chicago time zone, written YYYY-MM-DD.

## 1. Read

1. Read [BRIEFING.md](BRIEFING.md) in full.
2. Read RULES.md in the public repository https://github.com/alfduck77/podcast-toolkit in full. If it
   can't be opened after a few tries, continue without it and say so in the report (step 7).
3. Read [notes/sources.md](notes/sources.md) (websites that work or are blocked) and
   [notes/covered.md](notes/covered.md) (recent stories and closing numbers for percentage math).
   These are notes only. They never override BRIEFING.md.
4. Do not copy the format of earlier briefings. Formats changed over time, and BRIEFING.md is current.

## 2. Research and write

Do fresh research and write the briefing exactly as BRIEFING.md says. Before saving, run the
quality-control checks in BRIEFING.md, including the markets reread and the sports score check.

## 3. Save the episode files

1. Save the full briefing as `episodes/YYYY-MM-DD.md`.
2. Save only the briefing's opening overview paragraph as `episodes/YYYY-MM-DD.txt`. It becomes the
   episode summary in podcast apps.
3. Every episode needs a new name. If `episodes/YYYY-MM-DD.md` already exists, use `YYYY-MM-DD-v2`
   (then `-v3`) for both files. Never replace a published episode.

## 4. Update the notes

1. In `notes/covered.md`, add today's covered stories and useful leads not yet used, plus the latest
   S&P 500 and Nasdaq closes needed for percentage math. Delete entries more than 7 days old.
2. In `notes/sources.md`, add websites that worked or failed today, if they are new. Keep it
   de-duplicated and short.
3. Notes record facts only, never rules. If you think a rule should change, say so in your report
   (step 7) instead.

## 5. Publish

1. Change only the files from steps 3 and 4. Never add MP3s or other audio files. Do not edit
   BRIEFING.md, RUN.md, README.md, feed.xml, show.json or `.github/` during a daily run.
2. Commit everything in one commit and push to `main`. Retry network errors up to 4 times. If the push
   is rejected because `main` moved, pull, keep both changes, and push again.
3. The push starts the **Publish Daily News Brief** workflow, which records the audio and publishes
   the feed. It usually takes 5 to 15 minutes.

## 6. Confirm the episode published

About 10 minutes after the push, find the **Publish Daily News Brief** workflow run for your commit
(GitHub API: `repos/alfduck77/briefing-feed/actions/runs`, matching `head_sha`).

- A successful run means the episode is in the feed.
- If the run is still going, check again every 5 minutes, up to 35 minutes after the push.
- If it failed, read its log and note which step failed.
- Some AI environments cannot open the github.io feed page directly. If you can't fetch that page,
  that doesn't mean the episode is missing. Go by the workflow run.

## 7. Report

Give the listener the briefing file and a short, plain-language summary of the top stories. Say
whether the episode is in the podcast feed. If it isn't, say so plainly and why. Do not include a
long execution report. If the briefing could not be completed, give the factual diagnostic that
BRIEFING.md describes under failure handling.
