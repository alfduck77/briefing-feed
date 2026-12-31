# Daily scheduled task (copy)

This is a copy of the instructions for the Claude scheduled task **Daily news briefing and
podcast episode**, which runs daily at 4:28 a.m. Central in the listener's Daily News Brief
project. The live version is on claude.ai (Scheduled, then the task, then Edit). If you
change one, change the other. Copied December 6, 2026; sports score-check rule added December 14, 2026; markets rule added December 19, 2026.

Not stored here: the project's own instructions and memory files (MEMORY.md,
briefing-delivery.md), which set the briefing's sections, sources and style.

---

Daily run, 4:28 a.m. Central. Produce today's daily news briefing for the listener and publish it as a podcast episode. Use today's date in America/Chicago as YYYY-MM-DD.

1. Read project memory first (MEMORY.md, briefing-delivery.md) for delivery preferences and research tips. The audio steps in podcast-audio.md are retired as of December 6, 2026; this prompt replaces them. Do not install Kokoro, download voice models, or make audio in this session. GitHub Actions makes the audio.

2. Write the briefing exactly per the project instructions (five sections, 2,500 to 3,000 words, fresh web research for every section, verified numbers, clickable source links, no em dashes, broadcast style). Keep each story under a ### heading with its source links on the lines below it, so the podcast show notes can list them. Save it as /mnt/project-files/briefings/YYYY-MM-DD-briefing.md.

   Markets section (the listener's choice, Dec 18, 2026): cover only the S&P 500 and the Nasdaq Composite. Do not mention the Dow or the Russell 2000 anywhere, in tables or in the narration. Do not give closing index levels or point changes (no "rose 80 points to 6,974.08"); give only percentage changes for the day, week to date, month to date and year to date. You may use closing levels behind the scenes to calculate those percentages, but do not print or say them. For Treasury yields, report the 10-year only; do not mention the 2-year. VIX, WTI, Brent, gold and bitcoin stay as before. Before saving, reread the markets section and remove any Dow, Russell 2000, index level or 2-year mention.

   Sports game stories (Chiefs and Royals): build each game story from one official scoring summary or play-by-play (ESPN or the CBS Sports gametracker). Every score in the story must match that summary, and the scoring plays must add up to the final score. When sources conflict, go with the official box score, and say so in the story if it matters. Before saving, reread each sports game story against that summary and confirm every score and sequence ("took the lead," "answered," "trailing by," "on the final play"). Drop any claim the summary does not support instead of guessing. This extra check is for sports game stories only; do not re-verify every number in every section.

3. Publish to the GitHub repo alfduck77/briefing-feed (branch main):
   - Clone it. Copy the briefing to episodes/YYYY-MM-DD.md and put the briefing's opening overview paragraph in episodes/YYYY-MM-DD.txt.
   - Every episode needs a unique name. If episodes/YYYY-MM-DD.md already exists, use YYYY-MM-DD-v2 for both files instead of replacing anything.
   - Never add MP3s or any other audio files to the repo, and do not edit feed.xml or anything in tools/ or .github/.
   - Commit and push to main (retry network errors up to 4 times). The push starts the "Publish Daily News Brief" workflow, which records the audio in the am_michael voice and publishes it to https://alfduck77.github.io/briefing-feed/feed.xml.

4. Confirm: about 10 minutes after the push, fetch https://alfduck77.github.io/briefing-feed/feed.xml and check that it lists guid briefing-YYYY-MM-DD (or the -v2 name). If not, check again every 5 minutes, up to 35 minutes after the push. If it still isn't there, look at the latest run at https://github.com/alfduck77/briefing-feed/actions if you can and note what failed.

5. Deliver: post in the project with the briefing .md file attached and a short plain-language summary of the top stories (no long execution report), and say the episode is in Pocket Casts. Do not use Claude Docs.

If anything fails, retry with alternatives per the project instructions. If the briefing still cannot be completed, post a factual diagnostic. If the briefing is done but the episode didn't publish, still deliver the briefing and say plainly that the audio didn't publish and why. the listener is not a programmer; keep messages plain.
