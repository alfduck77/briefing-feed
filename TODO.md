# Punch list

## Open

- [ ] Listen for pronunciation problems in the current voice. The names in
      `tools/pronunciation.json` were first approved with a different voice.

## Options to consider

- [ ] **Daily watchdog.** One permanent scheduled check, around 6:15 a.m. Central, that confirms
      the day's episode is in the feed and alerts the listener if it isn't. It covers the case
      where the morning run never starts at all, which the run's own check can't catch.

## Later, optional

- [ ] Delete the old forwarding `feed.xml` once no podcast app uses the old address.

## Done

- [x] December 6: MP3s removed from the repository and its history. Episodes are served from GitHub
      Pages, the voice is am_michael, and the model is pinned and cached. Recordings outside 60 to
      150 percent of the expected length are held.
- [x] December 7: first episode on the new process published.
- [x] December 19: every rule moved into this repository (BRIEFING.md, RUN.md, notes/). The outdated
      copy of the scheduled task was removed, the voice is set in one place, the feed keeps 8
      episodes, and the scripts from November 29 to December 6 were added to `episodes/`.
