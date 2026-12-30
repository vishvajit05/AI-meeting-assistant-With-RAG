"""Rule-based deadlines for English, Hindi and Marathi."""
import re
from datetime import date, timedelta

DAYS = [("monday", "सोमवार"), ("tuesday", "मंगलवार", "मंगळवार"), ("wednesday", "बुधवार"),
        ("thursday", "गुरुवार"), ("friday", "शुक्रवार"), ("saturday", "शनिवार"),
        ("sunday", "रविवार")]
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august",
          "september", "october", "november", "december"]
L, R = r"(?<![\u0900-\u097F\w])", r"(?![\u0900-\u097F\w])"
SUFFIX = r"(?:\s?(?:पर्यंत|पर्यन्त|तक))?"
WORDS = ["day after tomorrow", "today", "tomorrow", "next week", "आज", "उद्या", "कल", "परवा",
         "अगले हफ्ते", "अगले सप्ताह", "पुढच्या आठवड्यात"] + [w for d in DAYS for w in d]
MONTH = "|".join(MONTHS)
PATTERN = re.compile(
    L + r"(?:(?:next\s)?(?:" + "|".join(WORDS) + ")" + SUFFIX +
    rf"|\d{{1,2}}(?:st|nd|rd|th)?\s(?:{MONTH})|(?:{MONTH})\s\d{{1,2}}(?:st|nd|rd|th)?)" + R,
    re.IGNORECASE)

def resolve(expr: str, meeting: date | None) -> str | None:
    """ISO date, or None when the date is unknown or ambiguous."""
    if not meeting:
        return None
    e = re.sub(r"\s?(पर्यंत|पर्यन्त|तक)$", "", expr.lower())
    if e in ("today", "आज"):
        return meeting.isoformat()
    if e in ("tomorrow", "उद्या"):
        return (meeting + timedelta(1)).isoformat()
    if e == "day after tomorrow":
        return (meeting + timedelta(2)).isoformat()
    for i, names in enumerate(DAYS):
        if e in names:  # "next friday" is left unresolved on purpose
            return (meeting + timedelta((i - meeting.weekday()) % 7)).isoformat()
    number, month = re.search(r"\d+", e), re.search(MONTH, e)
    if number and month:
        try:
            d = date(meeting.year, MONTHS.index(month.group()) + 1, int(number.group()))
            return (d if d >= meeting else d.replace(year=d.year + 1)).isoformat()
        except ValueError:
            return None
    return None

def find(text: str, meeting: date | None = None) -> list[dict]:
    return [{"expression": m.group(), "date": resolve(m.group(), meeting)}
            for m in PATTERN.finditer(text)]
