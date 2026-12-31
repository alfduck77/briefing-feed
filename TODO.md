# Punch list

Open items from the December 6, 2026 move to GitHub Pages. Check this after the next
morning's episode and tick items off as they are confirmed.

## Waiting on the listener

- [ ] Listen for pronunciation problems in the am_michael voice (names in
      `tools/pronunciation.json` were approved with a different voice).

## Options to consider

- [ ] **Daily watchdog.** One permanent Claude scheduled task, around 6:15 a.m. Central, that
      checks the day's episode is in the feed and tells the listener if it isn't (and ideally fixes or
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
- [x] First episode on the new process (December 7): the 4:28 a.m. task pushed the briefing with
      no MP3, GitHub recorded 23.7 minutes in am_michael in under 5 minutes, passed the length
      check, and published it with 18 linked stories in the show notes.
- [x] Pre-rewrite backup deleted after the successful December 7 episode, as the listener approved.
