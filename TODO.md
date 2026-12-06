# Punch list

Open items from the December 6, 2026 move to GitHub Pages. Check this after the next
morning's episode and tick items off as they are confirmed.

## Check after the December 7 episode

- [ ] The 4:28 a.m. scheduled task pushed `episodes/2026-12-07.md` and `.txt` (and no MP3).
- [ ] That push started the "Publish Daily News Brief" workflow, and it succeeded.
- [ ] https://alfduck77.github.io/briefing-feed/feed.xml lists `briefing-2026-12-07`.
- [ ] The new episode uses the am_michael voice and its show notes list stories with source links.
- [ ] Note how long the recording step took.
- [ ] If all of the above passed, delete the pre-rewrite backup (`briefing-feed-backup.bundle`,
      kept in Claude's workspace, not on GitHub). Steven approved this in advance. If anything
      failed, keep it.

## Waiting on Steven

- [ ] Listen for pronunciation problems in the am_michael voice (names in
      `tools/pronunciation.json` were approved with a different voice).

## Options to consider

- [ ] **Daily watchdog.** One permanent Claude scheduled task, around 6:15 a.m. Central, that
      checks the day's episode is in the feed and tells Steven if it isn't (and ideally fixes or
      republishes it). Covers the case where the 4:28 a.m. task never runs at all, which the
      task's own self-check can't catch. One standing automation, not one per day. Suggested by
      ChatGPT's review, December 6.

## Later, optional

- [ ] Delete the old forwarding `feed.xml` once Pocket Casts no longer uses the old address.

## Done

- [x] MP3s removed from the repo and from its history (December 6).
- [x] Episodes served from GitHub Pages; Pocket Casts resubscribed to the new feed.
- [x] Scheduled task instructions updated for the new process.
- [x] Voice switched to am_michael; model pinned and cached.
- [x] Full-length rehearsal passed: 23 min 40 s of audio recorded in 11 minutes (December 6).
- [x] Fixed "$3.5" being read as five cents (December 6).
- [x] Recordings are held, not published, if their length is outside 60 to 150 percent of
      what the script's word count implies (150 words a minute).
- [x] Copy of the scheduled-task instructions saved in `docs/scheduled-task.md`.
