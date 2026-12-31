"""Build the GitHub Pages site (feed.xml plus MP3s) for the Daily News Brief.

Runs in GitHub Actions. MP3s live only on the Pages site, never in git history.

For each of the newest KEEP episodes found in episodes/ (by .md briefing, .txt summary or
legacy .mp3), the MP3 comes from, in order:
  1. the live site, if that episode is already published (never re-rendered);
  2. a legacy MP3 still in the repo (used once, for the move to Pages);
  3. a fresh render of episodes/<stem>.md with make_script.py and speak.py.
Show notes are rebuilt every time from the repo, so a corrections file shows up on the
next run. To re-record an episode, publish it under a new name such as YYYY-MM-DD-v2.md.

Usage:
  python3 tools/publish.py --site-url URL --model-dir DIR [--out site]
  python3 tools/publish.py --sample out.mp3 --model-dir DIR      # pronunciation sample only
"""
import argparse
import datetime as dt
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import format_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).parent))
import make_script  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
EPISODES = ROOT / "episodes"
KEEP = 8                        # episodes kept in the feed; older audio drops off
VOICE = "am_michael"            # the podcast voice; the only place it is set
WORDS_PER_MINUTE = 150          # measured for this voice in the Dec 6 rehearsal (pauses included)
LENGTH_RANGE = (0.60, 1.50)     # publish only if audio is 60-150% of the expected length
TITLE = "Daily News Brief"
DESCRIPTION = "A private daily news briefing: markets, higher education, AI, the Royals and the Chiefs."
CENTRAL = ZoneInfo("America/Chicago")
STEM = re.compile(r"^\d{4}-\d{2}-\d{2}(?:-[A-Za-z0-9]+)?$")
LINK = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")
ITUNES = "http://www.itunes.com/dtds/podcast-1.0.dtd"
ATOM = "http://www.w3.org/2005/Atom"
ET.register_namespace("itunes", ITUNES)
ET.register_namespace("atom", ATOM)

SAMPLE_TEXT = f"""[SECTION] Pronunciation sample.
This is the Daily News Brief with the {VOICE} voice.
Travis Kelce and Patrick Mahomes led the 9-3 Chiefs past the Los Angeles Chargers, 27-20, with 1:05 left.
Tyler Shough and Notre Dame both have a strong resume. Play will resume at 7 p.m. Central.
The S&P 500 rose 0.40 percent on December 4. The Royals' ace finished with a 2.35 ERA.
Your 401(k) and Super Bowl LX. King Charles III. The AI boom and the CEO's $3.50 guidance.
AI stocks fell after Houthi rebels fired on ships; the Houthis claimed the attack.
The restaurant opened in May. Two other restaurants closed, and the restaurant's owner moved away."""


def episode_stems():
    stems = set()
    for f in EPISODES.iterdir():
        if f.suffix in (".md", ".txt", ".mp3") and STEM.match(f.stem):
            stems.add(f.stem)
    return sorted(stems, reverse=True)


def fetch(url, dest=None, allow_404=False):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "briefing-feed"}),
                                        timeout=60) as r:
                if dest is None:
                    return r.read()
                with open(dest, "wb") as out:
                    shutil.copyfileobj(r, out)
                return True
        except urllib.error.HTTPError as e:
            if e.code == 404 and allow_404:
                return None
            if attempt == 3 or 400 <= e.code < 500:
                raise
        except (urllib.error.URLError, TimeoutError):
            if attempt == 3:
                raise
        time.sleep(2 ** attempt)


def live_episodes(site_url):
    """Map stem -> (enclosure url, byte length) from the published feed, or None if no site yet."""
    data = fetch(site_url + "/feed.xml", allow_404=True)
    if data is None:
        return None
    found = {}
    for item in ET.fromstring(data).findall("./channel/item"):
        guid, enc = item.findtext("guid", ""), item.find("enclosure")
        if guid.startswith("briefing-") and enc is not None:
            found[guid[len("briefing-"):]] = (enc.get("url"), int(enc.get("length", "0")))
    if not found:
        raise SystemExit("Live feed exists but lists no episodes. Stopping so no episodes are lost.")
    return found


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                          str(path)], capture_output=True, text=True).stdout.strip()
    return float(out or 0)


def spoken_words(script):
    """Words that will actually be read: drop [SECTION]/[STORY] markers and phoneme spellings."""
    text = re.sub(r"\[(SECTION|STORY)\] ", "", script)
    text = re.sub(r"\[([^\]]+)\]\(/[^)]*/\)", r"\1", text)
    return len(text.split())


def check_length(words, seconds):
    """Stop if the recording is far shorter (cut off) or longer (garbled) than the script implies."""
    expected = words / WORDS_PER_MINUTE * 60
    low, high = expected * LENGTH_RANGE[0], expected * LENGTH_RANGE[1]
    print(f"Length check: {words} words, expected about {expected / 60:.1f} min, "
          f"got {seconds / 60:.1f} min (allowed {low / 60:.1f} to {high / 60:.1f})", flush=True)
    if not low <= seconds <= high:
        raise SystemExit(f"Recording length {seconds / 60:.1f} min is outside {low / 60:.1f} to "
                         f"{high / 60:.1f} min for {words} words. Not publishing.")


def render(md, out_mp3, model_dir):
    import speak
    script_text = make_script.clean(md.read_text(encoding="utf-8"))
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as script:
        script.write(script_text)
    try:
        speak.speak(script.name, model_dir, str(out_mp3), VOICE)
    finally:
        os.unlink(script.name)
    check_length(spoken_words(script_text), duration(out_mp3))


def read(path):
    return path.read_text(encoding="utf-8").strip() if path.exists() else ""


def show_notes(stem, title):
    """Summary, any correction, then each story with its source links (from the .md briefing)."""
    md = read(EPISODES / f"{stem}.md")
    summary = read(EPISODES / f"{stem}.txt")
    if not summary and md:
        paras = [p.strip() for p in re.split(r"\n\s*\n", md) if p.strip() and not p.lstrip().startswith(("#", "|", "---"))]
        summary = paras[0] if paras else ""
    parts = [f"<p>{html.escape(summary or title)}</p>"]
    for note in filter(None, re.split(r"\n\s*\n", read(EPISODES / f"{stem}.corrections"))):
        parts.append(f"<p><b>Correction:</b> {html.escape(note.strip())}</p>")
    section, story, links, open_list = None, None, [], False

    def flush():
        nonlocal story, links, open_list
        if story and links:
            if not open_list:
                parts.append("<ul>")
                open_list = True
            anchors = ", ".join(f'<a href="{html.escape(u, quote=True)}">{html.escape(l)}</a>' for l, u in links)
            parts.append(f"<li>{html.escape(story)}: {anchors}</li>")
        story, links = None, []

    for line in md.splitlines():
        s = line.strip()
        if s.startswith("## "):
            flush()
            if open_list:
                parts.append("</ul>")
                open_list = False
            section = re.sub(r"^\d+\.\s*", "", s[3:]).strip()
            parts.append(f"<p><b>{html.escape(section)}</b></p>")
        elif s.startswith("### "):
            flush()
            story = s[4:].strip().rstrip(":")
        elif story:
            links += [(l, u) for l, u in LINK.findall(s) if (l, u) not in links]
    flush()
    if open_list:
        parts.append("</ul>")
    # drop section headings that ended up with no linked stories under them
    text = "".join(parts)
    return re.sub(r"<p><b>[^<]*</b></p>(?=<p><b>|$)", "", text)


def build(site_url, model_dir, out, allow_empty):
    out = Path(out)
    if out.exists():
        raise SystemExit(f"{out} already exists; remove it first.")
    media = out / "episodes"
    media.mkdir(parents=True)
    live = live_episodes(site_url)
    legacy = {p.stem for p in EPISODES.glob("*.mp3")}
    if live is None and not legacy and not allow_empty:
        raise SystemExit("No live feed and no legacy MP3s. Use --allow-empty only for a brand-new feed.")
    live = live or {}

    items = []
    for stem in episode_stems():
        if len(items) == KEEP:
            break
        dest = media / f"{stem}.mp3"
        md = EPISODES / f"{stem}.md"
        if stem in live:
            url, length = live[stem]
            fetch(url, dest)
            if length and dest.stat().st_size != length:
                raise SystemExit(f"Size mismatch downloading {url}")
            source = "live site"
        elif stem in legacy:
            shutil.copyfile(EPISODES / f"{stem}.mp3", dest)
            source = "legacy repo file"
        elif md.exists():
            print(f"Rendering {stem} with {VOICE}...", flush=True)
            render(md, dest, model_dir)
            source = "new render"
        else:
            continue
        seconds = duration(dest)
        if seconds <= 0 or dest.stat().st_size == 0:
            raise SystemExit(f"{stem}.mp3 is empty or unreadable ({source}).")
        print(f"{stem}: {source}, {int(seconds)} s, {dest.stat().st_size:,} bytes", flush=True)
        items.append((stem, dest, seconds))

    if not items:
        raise SystemExit("No episodes to publish.")
    rss = ET.Element("rss", version="2.0")
    ch = ET.SubElement(rss, "channel")
    for tag, value in [("title", TITLE), ("link", site_url + "/"), ("language", "en-us"),
                       ("description", DESCRIPTION), (f"{{{ITUNES}}}author", TITLE),
                       (f"{{{ITUNES}}}explicit", "false"), (f"{{{ITUNES}}}block", "Yes"),
                       ("lastBuildDate", format_datetime(dt.datetime.now(dt.timezone.utc)))]:
        ET.SubElement(ch, tag).text = value
    ET.SubElement(ch, f"{{{ITUNES}}}image", href=site_url + "/cover.jpg")
    ET.SubElement(ch, f"{{{ATOM}}}link", href=site_url + "/feed.xml", rel="self", type="application/rss+xml")
    for stem, dest, seconds in items:
        day = dt.date.fromisoformat(stem[:10])
        title = read(EPISODES / f"{stem}.title") or f"Daily News Briefing: {day:%A, %B} {day.day}, {day.year}"
        it = ET.SubElement(ch, "item")
        ET.SubElement(it, "title").text = title
        ET.SubElement(it, "description").text = show_notes(stem, title)
        ET.SubElement(it, "enclosure", url=f"{site_url}/episodes/{stem}.mp3",
                      length=str(dest.stat().st_size), type="audio/mpeg")
        ET.SubElement(it, "guid", isPermaLink="false").text = f"briefing-{stem}"
        ET.SubElement(it, "pubDate").text = format_datetime(dt.datetime.combine(day, dt.time(5), CENTRAL))
        ET.SubElement(it, f"{{{ITUNES}}}duration").text = str(int(seconds))
    ET.indent(rss)
    ET.ElementTree(rss).write(out / "feed.xml", encoding="utf-8", xml_declaration=True)
    shutil.copyfile(ROOT / "cover.jpg", out / "cover.jpg")
    (out / ".nojekyll").touch()
    (out / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
    (out / "index.html").write_text('<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex">'
                                    f'<title>{TITLE}</title><p><a href="feed.xml">Podcast feed</a></p>\n')
    print(f"Built feed with {len(items)} episodes.", flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--site-url")
    p.add_argument("--model-dir", required=True)
    p.add_argument("--out", default="site")
    p.add_argument("--allow-empty", action="store_true")
    p.add_argument("--sample", help="render only the pronunciation sample to this MP3")
    p.add_argument("--rehearsal", help="render this briefing .md to rehearsal.mp3 without publishing")
    a = p.parse_args()
    if a.sample:
        import speak
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write(make_script.clean(SAMPLE_TEXT, closing=""))
        print(open(f.name, encoding="utf-8").read(), flush=True)
        speak.speak(f.name, a.model_dir, a.sample, VOICE)
        print(f"Sample: {int(duration(a.sample))} s", flush=True)
        return
    if a.rehearsal:
        start = time.time()
        render(Path(a.rehearsal), Path("rehearsal.mp3"), a.model_dir)
        minutes = (time.time() - start) / 60
        report = f"Rehearsal: {int(duration('rehearsal.mp3'))} s of audio, recorded in {minutes:.1f} minutes"
        print(report, flush=True)
        if os.environ.get("GITHUB_STEP_SUMMARY"):
            open(os.environ["GITHUB_STEP_SUMMARY"], "a").write(report + "\n")
        return
    if not a.site_url:
        p.error("--site-url is required")
    build(a.site_url.rstrip("/"), a.model_dir, a.out, a.allow_empty)


if __name__ == "__main__":
    main()
