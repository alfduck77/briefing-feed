# briefing-feed

Private podcast feed for the Daily News Brief. Subscribe in a podcast app by URL:
https://raw.githubusercontent.com/alfduck77/briefing-feed/main/feed.xml

Each day an MP3 goes in `episodes/` (named YYYY-MM-DD.mp3, with an optional YYYY-MM-DD.txt summary), then `python3 tools/build_feed.py` rebuilds `feed.xml`. Only the newest 14 episodes are kept.
