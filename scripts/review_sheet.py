#!/usr/bin/env python3
"""Review sheet for a legal draft: lists every sentence likely to hide a structural error.

The errors that survive ordinary review are sentences that read well on their own: an
argument given to the party it hurts, a quote the source never says, a date that appears
nowhere in the record, an "only" that one source contradicts. This script lays out every
such sentence so a reviewer checks all of them instead of sampling. It passes or fails
nothing. Error codes refer to the taxonomy in SKILL.md.

Usage:
  python3 review_sheet.py DRAFT [--sources PATH ...] [--asks FILE] [--cards FILE] [--max N]

  DRAFT       .md, .txt or .docx deliverable to review
  --sources   source documents or folders (.txt .md .docx .xlsx .csv; .pdf if pdfplumber or
              pdftotext is available). Enables QUOTES, DATES, NUMBERS and the IN SOURCES flags.
  --asks      file with the assignment instructions. Enables ASKS (possibly unanswered asks).
  --cards     authority notes: '### Case name' blocks with '- **Holding:** ...' style fields.
  --max       maximum lines printed per section (default 40)

Sections:
  ASKS        instruction sentences whose key terms barely appear in the draft      [D3, C2]
  CITES       cases, statutes and section references; flags those not in the sources [A1, A3]
  CARDS       each authority used, beside your own note of its holding              [A1-A5]
  QUOTES      quoted passages (4+ words) not found verbatim in the sources          [A3]
  PARTY       every 'X argues / replies / contends' sentence: does it help X?       [B1]
  ABSOLUTES   only / never / always / solely / standard ...: does a source contradict it? [C3]
  INTERVALS   durations in prose: recompute from the stated dates                   [D1]
  DATES       dates in the draft that appear in no source                           [D2]
  NUMBERS     money, percentages, multiples not in the sources                      [D1, D2]
  REPEATS     8-word runs repeated under different headings                         [E4]
  WORDS       words per heading                                                     [E4]
Exit code is always 0.
"""
import csv
import glob
import io
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import zipfile
from collections import defaultdict
from datetime import date

# ---------------------------------------------------------------- reading files

def _xml_text(xml, para_tag):
    xml = re.sub(r"<w:tab/>", "\t", xml)
    out = []
    for p in re.findall(r"<%s[ >].*?</%s>" % (para_tag, para_tag), xml, flags=re.S):
        out.append("".join(re.findall(r"<(?:w|a):t(?: [^>]*)?>([^<]*)</(?:w|a):t>", p)))
    return "\n".join(out)

def _unescape(s):
    return (s.replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"')
             .replace("&apos;", "'").replace("&amp;", "&"))

def read_docx(path):
    with zipfile.ZipFile(path) as z:
        parts = [n for n in z.namelist() if re.match(r"word/(document|footnotes|endnotes|comments)\.xml$", n)]
        return _unescape("\n\n".join(_xml_text(z.read(n).decode("utf8", "ignore"), "w:p") for n in parts))

def read_xlsx(path):
    with zipfile.ZipFile(path) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            x = z.read("xl/sharedStrings.xml").decode("utf8", "ignore")
            shared = ["".join(re.findall(r"<t[^>]*>([^<]*)</t>", si)) for si in re.findall(r"<si>.*?</si>", x, flags=re.S)]
        rows = []
        for n in sorted(n for n in z.namelist() if n.startswith("xl/worksheets/sheet")):
            x = z.read(n).decode("utf8", "ignore")
            for row in re.findall(r"<row[^>]*>.*?</row>", x, flags=re.S):
                cells = []
                for attrs, body in re.findall(r"<c([^>]*)>(.*?)</c>", row, flags=re.S):
                    v = re.search(r"<v>([^<]*)</v>", body)
                    t = re.search(r"<t[^>]*>([^<]*)</t>", body)
                    if 't="s"' in attrs and v:
                        i = int(v.group(1))
                        cells.append(shared[i] if i < len(shared) else "")
                    elif t:
                        cells.append(t.group(1))
                    elif v:
                        cells.append(v.group(1))
                rows.append("\t".join(cells))
        return _unescape("\n".join(rows))

def read_pdf(path):
    try:
        import pdfplumber  # optional
        with pdfplumber.open(path) as pdf:
            return "\n".join((pg.extract_text() or "") for pg in pdf.pages)
    except ImportError:
        pass
    except Exception:
        return ""
    if shutil.which("pdftotext"):
        r = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True)
        return r.stdout
    return None

def read_any(path):
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext == ".docx":
            return read_docx(path)
        if ext == ".xlsx":
            return read_xlsx(path)
        if ext == ".pdf":
            return read_pdf(path)
        if ext == ".csv":
            with open(path, newline="", errors="ignore") as f:
                return "\n".join("\t".join(r) for r in csv.reader(f))
        if ext in (".txt", ".md", ".markdown", ".json", ".html", ".htm", ".eml"):
            with open(path, errors="ignore") as f:
                return f.read()
    except (zipfile.BadZipFile, OSError, UnicodeDecodeError):
        return ""
    return None

def gather(paths):
    texts, skipped = [], []
    for p in paths:
        files = [p] if os.path.isfile(p) else sorted(
            f for f in glob.glob(os.path.join(p, "**", "*"), recursive=True) if os.path.isfile(f))
        for f in files:
            t = read_any(f)
            if t is None:
                skipped.append(f)
            else:
                texts.append(t)
    return "\n\n".join(texts), skipped

# ---------------------------------------------------------------- text helpers

def norm(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')

def flat(s):
    return re.sub(r"\s+", " ", norm(s)).strip().lower()

ABBR = re.compile(r"(?:\b(?:v|vs|U\.S|art|arts|No|Nos|Inc|Co|Corp|e\.g|i\.e|cf|Id|Fed|Cir|Ct|Supp|Mr|Ms|Dr|St|Art|para|paras|cl|Ltd|Ch|Stat|Reg|Sec|sec|Op|Doc|Res|U\.S\.C|C\.F\.R|Jan|Feb|Mar|Apr|Aug|Sept|Sep|Oct|Nov|Dec|approx|al|pp|p|n|nn|S|F|L|LLC|L\.P|N\.A)|\b[A-Z])\.$")
HEAD = re.compile(r"^\s*(?:#{1,6}\s+\S.*|(?:PART|Part|SECTION|Section|QUESTION|Question|ISSUE|Issue)\b.{0,80}|(?:[IVX]{1,5}|[A-Z]|\d{1,2})\.\s+[A-Z][^.]{0,80})$")

def sentences(text):
    """Yield (heading, sentence). Headings: markdown #, PART/SECTION/QUESTION/ISSUE, 'I. Title', '1. Title'."""
    sec = "(start)"
    for para in re.split(r"\n\s*\n", text):
        lines = [l for l in para.strip().split("\n") if l.strip()]
        while lines and HEAD.match(lines[0]) and len(lines[0]) < 100:
            sec = re.sub(r"^#+\s*", "", lines[0]).strip()[:60]
            lines = lines[1:]
        body = " ".join(l.strip().lstrip("-*• ").strip() for l in lines)
        if not body:
            continue
        out = []
        for frag in re.split(r"(?<=[.!?])\s+|(?<=[.!?][\"\u201d\u2019)])\s+", body):
            if out and (ABBR.search(out[-1]) or re.match(r"[a-z0-9(§]", frag)):
                out[-1] += " " + frag
            else:
                out.append(frag)
        for s in out:
            yield sec, s

def trim(s, n=300):
    s = re.sub(r"\*\*?|`", "", s or "")
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + " …"

class Printer:
    def __init__(self, cap):
        self.cap = cap
    def section(self, title, lines, empty="   (none)"):
        print(f"\n== {title}")
        if not lines:
            print(empty)
            return
        for l in lines[: self.cap]:
            print(l)
        if len(lines) > self.cap:
            print(f"   … {len(lines) - self.cap} more (raise --max to see all)")

# ---------------------------------------------------------------- dates and numbers

MONTHS = {m[:3]: i + 1 for i, m in enumerate(
    "january february march april may june july august september october november december".split())}

def month_num(name):
    return MONTHS[name.lower().rstrip(".")[:3]]
MON_RE = r"(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sept?(?:ember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\.?"
DATE_PATTERNS = [
    (re.compile(MON_RE + r"\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})", re.I), "mdy_name"),
    (re.compile(r"\b(\d{1,2})(?:st|nd|rd|th)?\s+" + MON_RE + r",?\s+(\d{4})", re.I), "dmy_name"),
    (re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b"), "iso"),
    (re.compile(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b"), "us_slash"),
]

def find_dates(text):
    """Return list of (iso, matched_text)."""
    out = []
    for rx, kind in DATE_PATTERNS:
        for m in rx.finditer(text):
            try:
                if kind == "mdy_name":
                    d = date(int(m.group(3)), month_num(m.group(1)), int(m.group(2)))
                elif kind == "dmy_name":
                    d = date(int(m.group(3)), month_num(m.group(2)), int(m.group(1)))
                elif kind == "iso":
                    d = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
                else:
                    d = date(int(m.group(3)), int(m.group(1)), int(m.group(2)))
            except (ValueError, KeyError):
                continue
            out.append((d.isoformat(), m.group(0)))
    return out

NUM_RE = re.compile(r"\$\s?\d[\d,]*(?:\.\d+)?\s?(?:billion|million|thousand|bn|[BMKbmk])?\b|\b\d[\d,]*(?:\.\d+)?\s?(?:%|percent\b|million\b|billion\b|bn\b)|\b\d+(?:\.\d+)?x\b|\b\d+(?:\.\d+)?:1\b")

# ---------------------------------------------------------------- sections

STOPWORDS = set("""about above after again against also among another answer apply based because before being below
between both business could describe determine draft each explain following further given include including into
issue issues itself legal like listed make matter memo might other prepare provide question relevant regarding
review section should state their there these thing those through under until using where whether which while
within without would write your please identify analyze analysis address client document documents attached
summary summarize must""".split())

def asks_section(asks_text, draft_flat):
    lines = []
    for sec, s in sentences(asks_text):
        if not re.search(r"\?|\b(identify|analy[sz]e|draft|prepare|explain|assess|determine|list|flag|recommend|include|address|summari[sz]e|review|advise|confirm|calculate|compare|propose|must|should)\b", s, re.I):
            continue
        terms = {w for w in re.findall(r"[a-z][a-z\-']{4,}", flat(s)) if w not in STOPWORDS}
        if len(terms) < 2:
            continue
        hit = {t for t in terms if t in draft_flat}
        frac = len(hit) / len(terms)
        if frac < 0.5:
            missing = ", ".join(sorted(terms - hit)[:8])
            lines.append(f"   {int(frac * 100):3d}% of key terms present | missing: {missing}\n        ASK: {trim(s, 260)}")
    return lines

CASE_RE = re.compile(r"\b(?:In re|Ex parte) [A-Z][\w'.&\-]+(?: [A-Z][\w'.&\-]+)*|[A-Z][\w'.&\-]*(?: (?:[A-Z][\w'.&\-]*|of|de|the|and|for))* v\. [A-Z][\w'.&\-]*(?: (?:[A-Z][\w'.&\-]*|of|the|and))*")
STAT_RE = re.compile(r"\b\d+\s+U\.S\.C\.?\s+§+\s*[\w.\-()]+|\b\d+\s+C\.F\.R\.?\s+§*\s*[\w.\-()]+|§+\s*\d[\w.\-()]*|\b(?:Section|Sec\.|Article|Art\.|Rule|Clause|Paragraph|¶)\s+\d[\w.\-()]*", re.I)

def cites_section(sents, src_flat):
    seen, lines = set(), []
    for sec, s in sents:
        for rx, kind in ((CASE_RE, "CASE"), (STAT_RE, "REF")):
            for m in rx.finditer(norm(s)):
                c = re.sub(r"^(?:See also|See generally|See|Cf\.|But see|Accord|E\.g\.,?|Compare)\s+", "", m.group(0).strip()).rstrip(".,;")
                key = flat(c)
                if key in seen or len(c) < 4:
                    continue
                seen.add(key)
                if src_flat is None:
                    tag = ""
                else:
                    probe = key if kind == "REF" else flat(c.split(" v. ")[0])[-25:]
                    tag = "in sources" if probe and probe in src_flat else "NOT IN SOURCES: verify or drop"
                lines.append(f"   {kind:4s} {c} {('[' + tag + ']') if tag else ''}\n        [{sec}] {trim(s, 220)}")
    return lines

def load_cards(path):
    cards = []
    with open(path, errors="ignore") as f:
        txt = f.read()
    for blk in re.split(r"\n(?=### )", "\n" + txt)[1:]:
        head = blk.split("\n", 1)[0][4:].strip()
        fields = {}
        for m in re.finditer(r"^- \*\*([^*]+?):\*\*(.*?)(?=^- \*\*|^#|\Z)", blk, re.M | re.S):
            fields[m.group(1).strip()] = " ".join(m.group(2).split())
        cards.append((head, fields))
    return cards

def card_keys(head):
    name = re.sub(r"\([^)]*\)", "", norm(head)).split(",")[0]
    name = re.sub(r"^(In re|Ex parte|In the Matter of)\s+", "", name).strip()
    keys = []
    for side in re.split(r"\s+v\.?\s+", name):
        toks = [t for t in re.findall(r"[A-Z][A-Za-z'\-]{2,}", side)
                if t not in ("United", "States", "Inc", "Corp", "Company", "The", "State", "People", "LLC")]
        if toks:
            keys.append(toks[0])
    return keys or [name]

def cards_section(sents, cards):
    lines = []
    for head, fields in cards:
        keys = card_keys(head)
        uses = [(sec, s) for sec, s in sents
                if any(re.search(r"(?<![A-Za-z])" + re.escape(k) + r"(?![A-Za-z])", norm(s)) for k in keys)]
        if not uses:
            continue
        lines.append(f"   -- {head}")
        for lab, val in fields.items():
            lines.append(f"      {lab}: {trim(val, 260)}")
        for sec, s in uses:
            lines.append(f"      USED [{sec}]: {trim(s, 300)}")
    return lines

QUOTE_RE = re.compile(r"[\"“]([^\"“”]{12,400})[\"”]")

def quotes_section(sents, src_flat):
    lines = []
    for sec, s in sents:
        for m in QUOTE_RE.finditer(s):
            q = m.group(1).strip()
            if len(q.split()) < 4:
                continue
            fq = flat(q).strip(" .,;:")
            if fq and fq not in src_flat:
                # allow ellipses: every fragment must be in sources
                frags = [f.strip(" .,;:") for f in re.split(r"\s*(?:\.\.\.|…)\s*", fq) if len(f.strip()) > 3]
                if frags and all(f in src_flat for f in frags):
                    continue
                lines.append(f"   [{sec}] NOT VERBATIM IN SOURCES: \"{trim(q, 200)}\"")
    return lines

PARTY_RE = re.compile(r"\b(argues?|argued|arguing|replies|reply|responds?|counters?|contends?|would answer|will answer|answers? that|asserts?|rebuts?|objects? that|insists?|maintains? that|may say|would say|could say|will say|claims? that|position is)\b", re.I)

def party_section(sents):
    lines = []
    for sec, s in sents:
        m = PARTY_RE.search(s)
        if m:
            subj = re.findall(r"\b([A-Z][\w'\-]+(?: [A-Z][\w'\-]+)?)", s[:m.start()])
            who = subj[-1] if subj else "?"
            lines.append(f"   [{sec}] SPEAKER {who}: {trim(s, 300)}\n        test: 'if accepted, this point makes ___ more likely to win' -> the blank must be {who}")
    return lines

ABS_RE = re.compile(r"\b(only|never|none|always|solely|exclusively|standard|sole|invariably|no other|cannot|in all cases|without exception)\b", re.I)

def absolutes_section(sents):
    lines = []
    for sec, s in sents:
        ws = sorted({w.lower() for w in ABS_RE.findall(s)})
        if ws:
            lines.append(f"   [{sec}] {'/'.join(ws).upper()}: {trim(s, 260)}")
    return lines

IV_RE = re.compile(r"\b(\d+(?:\.\d+)?|a|an|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fourteen|fifteen|eighteen|twenty|twenty-one|thirty|forty-five|sixty|ninety)[\s\-](?:calendar |business |court )?(day|week|month|year)s?\b", re.I)

def intervals_section(sents):
    lines = []
    for sec, s in sents:
        hits = [m.group(0) for m in IV_RE.finditer(s)]
        if hits:
            lines.append(f"   [{sec}] {'; '.join(hits)}: {trim(s, 220)}")
    return lines

def dates_section(sents, src_text):
    src_dates = {iso for iso, _ in find_dates(src_text)}
    lines, seen = [], set()
    for sec, s in sents:
        for iso, raw in find_dates(s):
            if iso not in src_dates and iso not in seen:
                seen.add(iso)
                lines.append(f"   [{sec}] {raw} ({iso}) appears in no source: compute it visibly or cite where it comes from\n        {trim(s, 220)}")
    return lines

def numbers_section(sents, src_text):
    cflat = src_text.replace(",", "")
    lines, seen = [], set()
    for sec, s in sents:
        for m in NUM_RE.finditer(s):
            core = re.search(r"\d[\d,]*(?:\.\d+)?", m.group(0)).group(0).replace(",", "")
            if core in seen:
                continue
            seen.add(core)
            if not re.search(r"(?<![\d.])" + re.escape(core) + r"(?![\d])", cflat):
                lines.append(f"   [{sec}] {m.group(0).strip()}: {trim(s, 220)}")
    return lines

def repeats_and_words(sents):
    secw = defaultdict(list)
    for sec, s in sents:
        secw[sec] += re.findall(r"[\w'\-]+", s.lower())
    where = defaultdict(set)
    for sec, ws in secw.items():
        for i in range(len(ws) - 7):
            where[" ".join(ws[i:i + 8])].add(sec)
    covered, spans = 0, []
    for sec, ws in secw.items():
        mark = [False] * len(ws)
        for i in range(len(ws) - 7):
            if len(where[" ".join(ws[i:i + 8])]) > 1:
                for j in range(i, i + 8):
                    mark[j] = True
        i = 0
        while i < len(ws):
            if mark[i]:
                j = i
                while j < len(ws) and mark[j]:
                    j += 1
                covered += j - i
                spans.append((j - i, sec, " ".join(ws[i:j])))
                i = j
            else:
                i += 1
    rep = [f"   ~{covered // 2} words sit in passages repeated under another heading"] if spans else []
    done = set()
    for n, sec, t in sorted(spans, reverse=True):
        if t[:40] not in done and len(done) < 8:
            done.add(t[:40])
            rep.append(f"   {n} words [{sec}]: \"{trim(t, 160)}\"")
    words = [f"   {len(ws):5d}  {sec}" for sec, ws in secw.items()]
    words.append(f"   {sum(len(ws) for ws in secw.values()):5d}  total")
    return rep, words

# ---------------------------------------------------------------- main

def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    draft_path = a.pop(0)
    opts = {"--sources": [], "--asks": None, "--cards": None, "--max": "40"}
    key = None
    for tok in a:
        if tok in opts:
            key = tok
        elif key == "--sources":
            opts[key].append(tok)
        elif key:
            opts[key] = tok
            key = None
    text = read_any(draft_path)
    if text is None:
        print(f"Cannot read {draft_path}: use .md, .txt or .docx")
        return 0
    sents = list(sentences(text))
    pr = Printer(int(opts["--max"]))
    src_text, skipped = gather(opts["--sources"]) if opts["--sources"] else (None, [])
    src_flat = flat(src_text) if src_text is not None else None

    print(f"REVIEW SHEET: {os.path.basename(draft_path)} | {len(sents)} sentences"
          + (f" | sources: {len(opts['--sources'])} path(s)" if opts["--sources"] else " | no sources given")
          + (f" | {len(skipped)} source file(s) unreadable here" if skipped else ""))
    print("Work every line: fix it, or note in your private notes why it is correct. The sheet never passes anything.")

    if opts["--asks"]:
        pr.section("ASKS: instructions whose key terms barely appear in the draft; answer them or confirm they are answered [D3, C2]",
                   asks_section(read_any(opts["--asks"]) or "", flat(text)))
    pr.section("CITES: every authority and reference; anything NOT IN SOURCES came from memory: verify or drop [A1, A3]",
               cites_section(sents, src_flat))
    if opts["--cards"]:
        pr.section("CARDS: does each use match your note of the holding, posture and who it helps? [A1-A5, B1]",
                   cards_section(sents, load_cards(opts["--cards"])))
    if src_flat is not None:
        pr.section("QUOTES: quoted text not found verbatim in the sources [A3]", quotes_section(sents, src_flat))
    pr.section("PARTY: does each point help the party said to make it? [B1]", party_section(sents))
    pr.section("ABSOLUTES: does any source, party, regime or other passage contradict this? [C3]", absolutes_section(sents))
    pr.section("INTERVALS: recompute each from the stated dates and the governing counting rule [D1]", intervals_section(sents))
    if src_text is not None:
        pr.section("DATES: dates that appear in no source [D1, D2]", dates_section(sents, src_text))
        pr.section("NUMBERS: figures not found in the sources; show the math or cut [D1, D2]", numbers_section(sents, src_text))
    rep, words = repeats_and_words(sents)
    pr.section("REPEATS: passages repeated under another heading; cut the repeat [E4]", rep)
    pr.section("WORDS per heading [E4]", words)
    return 0

if __name__ == "__main__":
    sys.exit(main())
