"""Turn a briefing .md file into a plain listening script for text to speech.

Usage: python3 tools/make_script.py episodes/YYYY-MM-DD.md > script.txt

The spoken-form rules for times, dates, records, Roman numerals and 401(k) come from
GeminiPod's speech_prep.py (listener-reviewed there). Names in pronunciation.json are
wrapped as [word](/phonemes/), which speak.py hands to the misaki phonemizer.
"""
import datetime as dt
import json
import re
import sys
from pathlib import Path

OVERRIDES = Path(__file__).with_name("pronunciation.json")
CLOSING = "That's your briefing for today. Thanks for listening."

SPELL = ["AFC", "ETFs", "SAP", "ISM", "APRs", "ICCB", "IBHE", "ISAC", "AACC", "SEC", "ANT", "OPS", "FIP",
         "WHIP", "CBT", "CBA", "USTR", "IPO", "NFC", "RBIs", "DRS", "OAA", "WAR", "KC",
         "NFL", "MLB", "GDP", "CPI", "CEO", "FBI", "UAW"]
WORDS = {"wOBA": "woba", "xwOBA": "expected woba", "wRC+": "W R C plus", "OPEC+": "OPEC plus",
         "Mahomes": "Muh-homes", "Thielbar": "Teel-bar", "S&P": "S and P", "No. ": "number ",
         "vs.": "versus", "Pt Diff": "point differential", "8-K": "8 K filing",
         "r/Professors": "the R slash Professors forum", "FAQs": "F A Qs"}

ORDINALS = ("", "first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth",
            "eleventh", "twelfth", "thirteenth", "fourteenth", "fifteenth", "sixteenth", "seventeenth",
            "eighteenth", "nineteenth", "twentieth", "twenty-first", "twenty-second", "twenty-third",
            "twenty-fourth", "twenty-fifth", "twenty-sixth", "twenty-seventh", "twenty-eighth",
            "twenty-ninth", "thirtieth", "thirty-first")
MONTH_NAMES = "January February March April May June July August September October November December".split()
ROMAN_VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
ROMAN_VALID = re.compile(r"M{0,3}(?:CM|CD|D?C{0,3})(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})$")
TEAM_NAMES = ("Cardinals Falcons Ravens Bills Panthers Bears Bengals Browns Cowboys Broncos Lions "
              "Packers Texans Colts Jaguars Chiefs Raiders Chargers Rams Dolphins Vikings Patriots Saints "
              "Giants Jets Eagles Steelers Seahawks Buccaneers Titans Commanders Royals Yankees Mets Dodgers "
              "Cubs Brewers Guardians Tigers Twins Orioles Astros Rangers Mariners Athletics Angels Phillies "
              "Braves Marlins Nationals Pirates Reds Rockies Padres Diamondbacks 49ers").split() + \
             ["Red Sox", "White Sox", "Blue Jays"]
TEAM_PATTERN = "|".join(re.escape(n) for n in sorted(TEAM_NAMES, key=len, reverse=True))
MERIDIEM = re.compile(r"(?<![\w:])((?:1[0-2]|0?[1-9])(?::[0-5]\d)?)[ \t]*([ap])\.?[ \t]*m(\.)?(?!\w)", re.I)
TIME_CONTINUATION = re.compile(
    r"(?:Eastern|Central|Mountain|Pacific|Atlantic|Alaska|Hawaii|ET|CT|MT|PT|EST|CST|MST|PST|EDT|CDT|MDT|PDT|"
    r"UTC|GMT|Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|" + "|".join(MONTH_NAMES) + r")\b")


def spell(word):
    return " ".join(word.rstrip("s")) + ("s" if word.endswith("s") and word[:-1].isupper() else "")


def money(m):
    amt, scale = m.group(1), m.group(2)
    if scale:
        return f"{amt} {scale} dollars"
    if "." in amt:
        d, c = amt.split(".")
        c = int((c + "0")[:2])  # $3.5 is 50 cents, not 5
        return f"{d} dollars" + (f" and {c} cents" if c else "")
    return f"{amt} dollars"


def stat(m):  # .249 -> two forty-nine
    n = m.group(1)
    return f"{n[0]} {n[1:]}" if n[1] != "0" else f"{n[0]} oh {n[2]}"


HEAD = {"w-l-t": "record", "w-l": "record", "pct": None, "pt diff": "point differential",
        "div": "division record", "record": "record", "seed": "seed"}


def spoken_num(v):
    v = re.sub(r"^(\d+)-(\d+)-0$", r"\1 and \2", v)
    v = re.sub(r"^(\d+)-(\d+)-(\d+)$", r"\1 and \2 and \3 ties", v)
    v = re.sub(r"^(\d+)-(\d+)$", r"\1 and \2", v)
    v = re.sub(r"^\+(\d)", r"plus \1", v)
    v = re.sub(r"^-(\d)", r"minus \1", v)
    return v


def table_row(header, cells):
    parts = [cells[0]]
    for h, c in zip(header[1:], cells[1:]):
        label = HEAD.get(h.lower(), h)
        if label is None or not c:
            continue
        parts.append(f"{label} {spoken_num(c)}")
    return ", ".join(parts) + "."


def roman_value(value):
    if not value or not ROMAN_VALID.fullmatch(value):
        return None
    return sum(-ROMAN_VALUES[c] if i + 1 < len(value) and ROMAN_VALUES[c] < ROMAN_VALUES[value[i + 1]]
               else ROMAN_VALUES[c] for i, c in enumerate(value))


def normalize_meridiem(text):
    def replace_time(m):
        tail = text[m.end():].lstrip(" \t")
        suffix = ""
        if m[3]:  # keep a real sentence-ending period, not abbreviation punctuation
            if not tail or tail.startswith("\n"):
                suffix = "."
            elif re.match(r"[A-Z]", tail) and not TIME_CONTINUATION.match(tail):
                suffix = "."
            elif tail.startswith(("\"", "”", "'", "’")) and (len(tail) == 1 or tail[1:2] in (" ", "\n")):
                suffix = "."
        return m[1] + " " + m[2].upper() + " M" + suffix
    return MERIDIEM.sub(replace_time, text)


def spoken_notation(text):
    """Times, game clocks, 401(k), records, dates, Roman numerals and résumé (from GeminiPod)."""
    def iso_date(m):
        try:
            d = dt.date.fromisoformat(m[0])
        except ValueError:
            return m[0]
        return f"{d:%B} {ORDINALS[d.day]}, {d.year}"
    text = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", iso_date, text)
    text = normalize_meridiem(text)

    def clock(m):
        minutes, seconds = int(m[1]), int(m[2])
        parts = []
        if minutes:
            parts.append(f"{minutes} minute" + ("s" if minutes != 1 else ""))
        if seconds or not minutes:
            parts.append(f"{seconds} second" + ("s" if seconds != 1 else ""))
        return " and ".join(parts)
    text = re.sub(r"(?<![\d:])(\d{1,3}):([0-5]\d)(?=\s+(?:remaining|left|to go|on the (?:game|shot) clock)\b)",
                  clock, text, flags=re.I)
    text = re.sub(r"\b401\s*\(\s*k\s*\)(?=s\b|\W|$)", "four-oh-one K", text, flags=re.I)
    text = re.sub(r"\b(\d+)-(\d+)(?:-(\d+))?(\s+(?:overall\s+)?record\b)",
                  lambda m: "record of " + m[1] + " wins and " + m[2] + " losses" +
                  (" and " + m[3] + " ties" if m[3] else ""), text, flags=re.I)
    text = re.sub(r"\b(\d{1,3})[-–](\d{1,3})(?:[-–](\d{1,3}))?(?=\s+(?:" + TEAM_PATTERN + r")\b)",
                  lambda m: m[1] + " and " + m[2] + (" and " + m[3] if m[3] else ""), text)
    months = "|".join(MONTH_NAMES + [m[:3] + r"\." for m in MONTH_NAMES if m != "May"])

    def month_date(m):
        day = int(m[2])
        month = m[1].rstrip(".")
        if len(month) == 3 and month.lower() != "may":
            month = next((n for n in MONTH_NAMES if n.lower().startswith(month.lower())), month)
        return month + " " + ORDINALS[day] if 1 <= day <= 31 else m[0]
    text = re.sub(r"\b(" + months + r")\s+([0-9]{1,2})(?:st|nd|rd|th)?(?![\w\d])", month_date, text, flags=re.I)

    def numeral(m):
        value = roman_value(m[2])
        return m[1] + str(value) if value is not None else m[0]
    text = re.sub(r"\b((?:Super Bowl|World War|Division|Title|Chapter|Article|Section|Act|Part|Phase|Type|"
                  r"Level|Volume|Book|Class|Category)\s+)([IVXLCDM]+)\b", numeral, text)

    def name_suffix(m):
        value = roman_value(m[2])
        if value is None or not 1 <= value <= 31:
            return m[0]
        return m[1] + "the " + ORDINALS[value]
    text = re.sub(r"\b((?:(?:King|Queen|Pope|Prince|Emperor)\s+[A-Z][a-z]+|[A-Z][a-z]+\s+[A-Z][a-z]+)\s+)"
                  r"([IVX]{1,6})\b", name_suffix, text)
    text = re.sub(r"\b((?:a|an|the|his|her|their|its|our|your|my|strong|impressive|weak|tournament|playoff)\s+)"
                  r"resume\b", lambda m: m[1] + "résumé", text, flags=re.I)
    return text


def apply_overrides(text, overrides):
    """Wrap dictionary names as [name](/phonemes/) once, longest name first, whole words only."""
    if not overrides:
        return text
    names = sorted(overrides, key=len, reverse=True)
    lookup = {k.casefold(): v for k, v in overrides.items()}
    pattern = r"(?<![\w\[])(?:" + "|".join(re.escape(n) for n in names) + r")(?![\w\]])"
    return re.sub(pattern, lambda m: "[" + m[0] + "](/" + lookup[m[0].casefold()]["phonemes"] + "/)",
                  text, flags=re.I)


AI_PHONEMES = {"": "ˌAˈI", "s": "ˌAˈIz", "'s": "ˌAˈIz", "’s": "ˌAˈIz"}


def spoken_ai(text):
    """Say "AI" as the letters A-I (long A, eye). Spelled out as "A I", the phonemizer read the
    first letter as the article "a" (uh) at the start of a phrase. Case-sensitive, so "Ai" and
    "OpenAI" are left alone."""
    return re.sub(r"(?<![\w\[])AI(s|'s|’s)?(?![\w\]])",
                  lambda m: "[" + m[0] + "](/" + AI_PHONEMES[m[1] or ""] + "/)", text)


SUFFIXES = {"Jr": "Junior", "Sr": "Senior"}


def name_suffixes(text):
    """Say "Jr." and "Sr." after a name as "Junior" and "Senior" (Kokoro read the letters).
    The abbreviation's period is dropped mid-sentence and kept when it also ends the sentence."""
    def say(m):
        ends = bool(m[3]) and re.match(r"\s*(?:$|[A-Z\"'”’])", text[m.end():]) is not None
        return m[1] + SUFFIXES[m[2]] + ("." if ends else "")
    return re.sub(r"(?<=[A-Za-z])(,?\s+)(Jr|Sr)\b(\.)?", say, text)


def clean(text, overrides=None, closing=CLOSING):
    if overrides is None:
        overrides = json.loads(OVERRIDES.read_text(encoding="utf-8"))
    out = []
    header = None
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("|"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if all(re.fullmatch(r":?-+:?", c) for c in cells):
                continue
            if header is None:
                header = cells
                continue
            if header[0].lower() in ("index",):
                continue  # market table: the prose already reads these out
            out.append(table_row(header, cells))
            continue
        header = None
        if not s or s == "---":
            continue
        if re.fullmatch(r"(?:\*{0,2}(?:Sources?|Links?):?\*{0,2}\s*)?(\[[^\]]+\]\([^)]+\)\s*[|,·]?\s*)+", s):
            continue  # source-link lines
        if s.startswith("# "):
            out.append(s[2:].replace("Daily News Briefing:", "This is your daily news briefing for") + ".")
            continue
        if s.startswith("## "):
            out.append("[SECTION] " + re.sub(r"^\d+\.\s*", "", s[3:]).replace("&", "and") + ".")
            continue
        if s.startswith("### "):
            out.append("[STORY] " + s[4:].rstrip(":") + ".")
            continue
        s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)   # links -> text
        s = re.sub(r"[*_`]", "", s)
        out.append(s)
    t = "\n".join(out)
    for k, v in WORDS.items():
        t = t.replace(k, v)
    t = spoken_notation(t)
    t = name_suffixes(t)
    t = re.sub(r"(?<=\d)\s*°\s*F\b", " degrees Fahrenheit", t, flags=re.I)
    t = re.sub(r"(?<=\d)\s*mph\b", " miles per hour", t, flags=re.I)
    t = re.sub(r"(?<=\d)\s*%", " percent", t)
    t = re.sub(r"\bERA\b", "earned run average", t)
    t = re.sub(r"\$([\d,]+(?:\.\d+)?)(?:\s+(million|billion|trillion))?", money, t)
    t = re.sub(r"dollars (deal|floor|cap|contract|extension|salary)", r"dollar \1", t)
    t = re.sub(r"(\d+)\.00\b", r"\1", t)
    t = re.sub(r"(?<![\d.])\.(\d{3})\b", stat, t)
    t = re.sub(r"(\d)/(?=\d)", r"\1, ", t)
    t = re.sub(r"\b(\d{4})-(\d{2})\b", r"\1 to \2", t)
    t = re.sub(r"(\d+\.\d*?)0+ percent", lambda m: m.group(1).rstrip(".") + " percent", t)
    for w in dict.fromkeys(SPELL):
        t = re.sub(rf"\b{re.escape(w)}\b", spell(w), t)
    t = re.sub(r"(\d+)-(\d+)-(\d+)", r"\1 \2 \3", t)
    t = apply_overrides(t, overrides)
    t = spoken_ai(t)
    if closing and not t.rstrip().endswith(closing):
        t = t.rstrip() + "\n" + closing
    return t


if __name__ == "__main__":
    print(clean(open(sys.argv[1], encoding="utf-8").read()))
