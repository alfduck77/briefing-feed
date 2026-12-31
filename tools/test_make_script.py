"""Offline tests for make_script.py. Run: python3 tools/test_make_script.py"""
import unittest
from make_script import clean, CLOSING, name_suffixes


def say(text, overrides=None):
    return clean(text, overrides or {}, closing="")


class SpeechRules(unittest.TestCase):
    def test_name_suffixes(self):
        f = name_suffixes
        self.assertEqual(f("linebacker Demetrius Knight Jr. did not practice"),
                         "linebacker Demetrius Knight Junior did not practice")
        self.assertEqual(f("He praised Martin Luther King Jr. Then he left."),
                         "He praised Martin Luther King Junior. Then he left.")
        self.assertEqual(f("Ken Griffey Sr., his father"), "Ken Griffey Senior, his father")

    def test_units(self):
        self.assertEqual(say("32°F, 15 mph, 2.35 ERA, 52%, $2.4 billion, a 9-3 record."),
                         "32 degrees Fahrenheit, 15 miles per hour, 2.35 earned run average, 52 percent, "
                         "2.4 billion dollars, a record of 9 wins and 3 losses.")

    def test_iso_and_month_dates(self):
        self.assertEqual(say("2026-12-05 and $25."), "December fifth, 2026 and 25 dollars.")
        self.assertEqual(say("December 2, January 1 and March 31."),
                         "December second, January first and March thirty-first.")
        self.assertEqual(say("The 2025-26 season."), "The 2025 to 26 season.")

    def test_roman_numerals(self):
        self.assertEqual(say("King Charles III met Joe Milton III. Super Bowl LX; World War II; Title IX."),
                         "King Charles the third met Joe Milton the third. Super Bowl 60; World War 2; Title 9.")
        self.assertEqual(say("MI6, I agree, IV therapy."), "MI6, I agree, IV therapy.")

    def test_401k_and_clock(self):
        self.assertEqual(say("401(k) plans."), "four-oh-one K plans.")
        self.assertEqual(say("1:01 left; 0:30 to go."), "1 minute and 1 second left; 30 seconds to go.")

    def test_meridiem(self):
        self.assertEqual(say("At 11:55 a.m. the market opens. At 4 p.m. Eastern Time, it closes."),
                         "At 11:55 A M the market opens. At 4 P M Eastern Time, it closes.")
        self.assertEqual(say("The game begins at 7 p.m. Fans arrive early."),
                         "The game begins at 7 P M. Fans arrive early.")

    def test_team_record_not_score(self):
        self.assertEqual(say("The 3-8 Saints and 9–3 Chiefs. A 34-17 victory."),
                         "The 3 and 8 Saints and 9 and 3 Chiefs. A 34-17 victory.")

    def test_resume(self):
        self.assertEqual(say("Utah had a resume featuring wins. Play will resume."),
                         "Utah had a résumé featuring wins. Play will resume.")

    def test_acronyms_and_money(self):
        self.assertEqual(say("The AI boom lifted ETFs; the CEO said $3.50."),
                         "The [AI](/ˌAˈI/) boom lifted E T Fs; the C E O said 3 dollars and 50 cents.")

    def test_ai_said_as_letters(self):
        self.assertEqual(say("AI tools, AIs, AI's role and OpenAI. Ai Weiwei."),
                         "[AI](/ˌAˈI/) tools, [AIs](/ˌAˈIz/), [AI's](/ˌAˈIz/) role and OpenAI. Ai Weiwei.")

    def test_houthi_from_dictionary(self):
        text = clean("The Houthis said a Houthi drone fell.", closing="")
        self.assertIn("[Houthis](/hˈuθiz/)", text)
        self.assertIn("[Houthi](/hˈuθi/)", text)

    def test_restaurant_from_dictionary(self):
        text = clean("Restaurants closed. The restaurant's owner and a restaurant’s chef left one restaurant. "
                     "A restaurateur stayed.", closing="")
        for expected in ("[Restaurants](/ɹˈɛstɹˌɑnts/)", "[restaurant's](/ɹˈɛstɹˌɑnts/)",
                         "[restaurant’s](/ɹˈɛstɹˌɑnts/)", "one [restaurant](/ɹˈɛstɹˌɑnt/).",
                         "A restaurateur stayed."):
            self.assertIn(expected, text)

    def test_one_digit_cents(self):
        self.assertEqual(say("$3.5 and $3.05 and $3.50 and $2.5 billion."),
                         "3 dollars and 50 cents and 3 dollars and 5 cents and 3 dollars and 50 cents "
                         "and 2.5 billion dollars.")

    def test_overrides_from_dictionary(self):
        text = clean("Kelce and the Los Angeles Rams. Notre Dame has a resume. Play will resume. Kelceville.",
                     closing="")
        for expected in ("[Kelce](/kˈɛlsi/)", "[Los Angeles](/lɔs ˈænʤələs/)", "[Notre Dame](/nˈOɾəɹ dˈAm/)",
                         "[résumé](/ɹˈɛzəmˌA/)", "Play will resume.", "Kelceville."):
            self.assertIn(expected, text)


class Markdown(unittest.TestCase):
    SAMPLE = """# Daily News Briefing: Monday, December 7, 2026

Good morning. Markets were calm.

---

## 1. Markets & Economy

### Stocks drift:
The S&P 500 rose 0.40 percent at 4 p.m. Eastern.

[Reuters](https://example.com/a) | [AP](https://example.com/b)

| Team | W-L | Pct |
|---|---|---|
| Chiefs | 9-3 | .750 |
"""

    def test_structure(self):
        lines = clean(self.SAMPLE, {}).splitlines()
        self.assertEqual(lines[0], "This is your daily news briefing for Monday, December seventh, 2026.")
        self.assertIn("[SECTION] Markets and Economy.", lines)
        self.assertIn("[STORY] Stocks drift.", lines)
        self.assertIn("The S and P 500 rose 0.4 percent at 4 P M Eastern.", lines)
        self.assertIn("Chiefs, record 9 and 3.", lines)
        self.assertFalse(any("example.com" in line or "Reuters" in line for line in lines))
        self.assertEqual(lines[-1], CLOSING)

    def test_closing_not_doubled(self):
        self.assertEqual(clean("Hello.\n" + CLOSING, {}).count(CLOSING), 1)


if __name__ == "__main__":
    unittest.main()
