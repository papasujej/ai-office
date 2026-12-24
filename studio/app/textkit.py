"""Text helpers shared by narration, captions and checks.

The script keeps written forms ("1883", "Nov. 18"); the narrator gets spoken forms ("eighteen eighty-three",
"November eighteenth"). Each written word knows which spoken words it became, so captions can show the written
word at the time the spoken words were heard.
"""
import difflib
import re

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen " \
       "seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
ORD = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth", "nine": "ninth",
       "twelve": "twelfth"}
MONTHS = {"jan": "January", "feb": "February", "mar": "March", "apr": "April", "jun": "June", "jul": "July",
          "aug": "August", "sep": "September", "sept": "September", "oct": "October", "nov": "November",
          "dec": "December"}
MONTH_NAMES = set(m.lower() for m in MONTHS.values()) | {"may"}
SPOKEN = {"&": "and", "%": "percent", "st.": "Saint", "mr.": "Mister", "mrs.": "Missus", "dr.": "Doctor",
          "u.s.": "U S", "a.m.": "A M", "p.m.": "P M", "vs.": "versus", "etc.": "et cetera"}


def under_100(n):
    if n < 20:
        return ONES[n]
    return TENS[n // 10] + ("-" + ONES[n % 10] if n % 10 else "")


def cardinal(n):
    if n < 0:
        return "minus " + cardinal(-n)
    if n < 100:
        return under_100(n)
    if n < 1000:
        return ONES[n // 100] + " hundred" + (" " + under_100(n % 100) if n % 100 else "")
    for size, name in ((10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand")):
        if n >= size:
            rest = n % size
            return cardinal(n // size) + " " + name + (" " + cardinal(rest) if rest else "")
    return str(n)


def ordinal(n):
    words = cardinal(n)
    head, _, last = words.rpartition(" ") if " " in words else ("", "", words)
    pre, dash, unit = last.rpartition("-")
    unit = ORD.get(unit) or (unit[:-1] + "ieth" if unit.endswith("y") else unit + "th")
    last = pre + dash + unit
    return (head + " " + last).strip()


def year(n):
    if 1100 <= n <= 1999 or 2010 <= n <= 2099:
        hi, lo = divmod(n, 100)
        if lo == 0:
            return under_100(hi) + " hundred"
        return under_100(hi) + " " + ("oh " + ONES[lo] if lo < 10 else under_100(lo))
    return cardinal(n)


def speak_token(tok, prev="", nxt=""):
    """Spoken form of one written token (a word with its punctuation)."""
    low = tok.lower()
    if low in SPOKEN:
        return SPOKEN[low]
    core = re.sub(r"^[\"'“‘(]+|[\"'”’),.;:!?]+$", "", tok)
    lead, trail = tok[:tok.find(core)] if core else "", tok[tok.find(core) + len(core):] if core else ""
    lc = core.lower().rstrip(".")
    if lc in MONTHS and (nxt[:1].isdigit() or core.endswith(".")):
        return lead + MONTHS[lc] + trail.replace(".", "", 1)
    m = re.fullmatch(r"(\d{1,2})(st|nd|rd|th)", lc)
    if m:
        return lead + ordinal(int(m.group(1))) + trail
    m = re.fullmatch(r"\$(\d[\d,]*)", core)
    if m:
        return lead + cardinal(int(m.group(1).replace(",", ""))) + " dollars" + trail
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", core)
    if m:
        h, mi = int(m.group(1)), int(m.group(2))
        return lead + cardinal(h) + (" o'clock" if mi == 0 else " " + ("oh " + ONES[mi] if mi < 10 else under_100(mi))) + trail
    m = re.fullmatch(r"(\d+)s", core)  # 1880s
    if m:
        w = year(int(m.group(1)))
        return lead + (w[:-1] + "ies" if w.endswith("y") else w + "s") + trail
    m = re.fullmatch(r"\d[\d,]*(\.\d+)?%?", core)
    if m:
        pct = core.endswith("%")
        num = core.rstrip("%").replace(",", "")
        if "." in num:
            a, b = num.split(".")
            words = cardinal(int(a)) + " point " + " ".join(ONES[int(d)] for d in b)
        else:
            n = int(num)
            is_year = len(num) == 4 and "," not in core and 1100 <= n <= 2099 and not pct
            prev_l = prev.lower().strip(".,")
            if is_year:
                words = year(n)
            elif prev_l in MONTH_NAMES or prev_l in MONTHS:
                words = ordinal(n)
            else:
                words = cardinal(n)
        return lead + words + (" percent" if pct else "") + trail
    return tok


def to_speech(text, lexicon=None):
    """Return (spoken text, groups): groups[i] is the list of spoken words that written word i became."""
    toks = text.split()
    spoken, groups = [], []
    for i, tok in enumerate(toks):
        s = speak_token(tok, toks[i - 1] if i else "", toks[i + 1] if i + 1 < len(toks) else "")
        for word, say in (lexicon or {}).items():
            s = re.sub(rf"\b{re.escape(word)}\b", say, s, flags=re.I)
        spoken.append(s)
        groups.append(words(s))
    return " ".join(spoken), groups


def words(text):
    """Comparable word list: lower case, letters and digits, hyphens split."""
    return re.findall(r"[a-z0-9']+", text.lower().replace("-", " ").replace("’", "'"))


def norm_heard(text):
    """Whisper sometimes writes numbers as digits; turn them into words the same way."""
    out = []
    toks = text.split()
    for i, tok in enumerate(toks):
        out.extend(words(speak_token(tok, toks[i - 1] if i else "")))
    return out


def align(expected, heard):
    """Map expected word positions to heard word positions (difflib on normalised words).
    Returns {expected_index: heard_index} for matched words, and the match ratio."""
    sm = difflib.SequenceMatcher(None, expected, heard, autojunk=False)
    mapping = {}
    for block in sm.get_matching_blocks():
        for k in range(block.size):
            mapping[block.a + k] = block.b + k
    ratio = len(mapping) / max(1, len(expected))
    return mapping, ratio
