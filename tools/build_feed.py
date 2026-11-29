"""Rebuild feed.xml from the MP3s in episodes/ (newest first). Keeps the newest KEEP episodes.
Files: episodes/YYYY-MM-DD[-suffix].mp3, optional same-name .txt (description) and .title (title override).
A new suffix gives a new episode ID, so podcast apps treat it as a fresh episode."""
import os, glob, datetime, subprocess, html
BASE = "https://raw.githubusercontent.com/alfduck77/briefing-feed/main"
KEEP = 14
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
files = sorted(glob.glob(os.path.join(here, "episodes", "*.mp3")), reverse=True)
for old in files[KEEP:]:
    os.remove(old)
items = []
for f in files[:KEEP]:
    stem = os.path.basename(f)[:-4]
    day = stem[:10]
    d = datetime.datetime.strptime(day, "%Y-%m-%d")
    pub = d.replace(hour=11).strftime("%a, %d %b %Y %H:%M:%S +0000")  # 5 a.m. Central
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                               capture_output=True, text=True).stdout.strip() or 0)
    title = f"Daily News Briefing: {d.strftime('%A, %B')} {d.day}, {d.year}"
    tfile = os.path.join(here, "episodes", stem + ".title")
    if os.path.exists(tfile):
        title = open(tfile, encoding="utf-8").read().strip()
    notes = os.path.join(here, "episodes", stem + ".txt")
    desc = open(notes, encoding="utf-8").read().strip() if os.path.exists(notes) else title
    url = f"{BASE}/episodes/{os.path.basename(f)}"
    items.append(f"""    <item>
      <title>{html.escape(title)}</title>
      <description>{html.escape(desc)}</description>
      <enclosure url="{url}" length="{os.path.getsize(f)}" type="audio/mpeg"/>
      <guid isPermaLink="false">briefing-{stem}</guid>
      <pubDate>{pub}</pubDate>
      <itunes:duration>{int(dur)}</itunes:duration>
    </item>""")
now = datetime.datetime.now(datetime.timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")
feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd">
  <channel>
    <title>Daily News Brief</title>
    <link>https://github.com/alfduck77/briefing-feed</link>
    <language>en-us</language>
    <description>A private daily news briefing: markets, higher education, AI, the Royals and the Chiefs.</description>
    <itunes:author>Daily News Brief</itunes:author>
    <itunes:image href="{BASE}/cover.jpg"/>
    <itunes:explicit>false</itunes:explicit>
    <itunes:block>Yes</itunes:block>
    <lastBuildDate>{now}</lastBuildDate>
{chr(10).join(items)}
  </channel>
</rss>
"""
open(os.path.join(here, "feed.xml"), "w", encoding="utf-8").write(feed)
print(f"feed.xml built with {len(items)} episode(s)")
