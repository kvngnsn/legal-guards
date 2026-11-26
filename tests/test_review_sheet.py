import contextlib
import importlib.util
import io
import os
import tempfile
import unittest
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("review_sheet", os.path.join(ROOT, "scripts", "review_sheet.py"))
rs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rs)
EX = os.path.join(ROOT, "examples", "memo-review")


def run(*args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rs.main(list(args))
    return buf.getvalue()


def section(out, name):
    start = out.index("== " + name)
    nxt = out.find("\n== ", start + 3)
    return out[start: nxt if nxt > 0 else None]


class SeededExample(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = run(os.path.join(EX, "draft-memo.md"), "--sources", os.path.join(EX, "sources"),
                      "--asks", os.path.join(EX, "assignment.md"))

    def test_unanswered_ask_flagged(self):
        s = section(self.out, "ASKS")
        self.assertIn("security deposit", s)
        self.assertNotIn("cure deadline under Section 12.1", s)

    def test_case_from_memory_flagged(self):
        s = section(self.out, "CITES")
        self.assertIn("Kessler v. Marlow Realty [NOT IN SOURCES", s)
        self.assertIn("Section 12.1 [in sources]", s)
        self.assertNotIn("See Kessler", s.split("\n")[3] if len(s.split("\n")) > 3 else "")

    def test_misquote_flagged(self):
        self.assertIn("fails to pay rent within ten days of the due date", section(self.out, "QUOTES"))

    def test_party_sentence_listed(self):
        s = section(self.out, "PARTY")
        self.assertIn("SPEAKER Ridgeview", s)
        self.assertIn("the blank must be Ridgeview", s)

    def test_absolute_flagged(self):
        self.assertIn("received by Tenant personally", section(self.out, "ABSOLUTES"))

    def test_interval_flagged(self):
        self.assertIn("ten-day", section(self.out, "INTERVALS"))

    def test_unsourced_date_flagged_and_sourced_dates_not(self):
        s = section(self.out, "DATES")
        self.assertIn("2026-03-16", s)
        for iso in ("2026-03-04", "2026-03-12", "2026-03-13"):
            self.assertNotIn(iso, s)

    def test_unsourced_number_flagged_and_sourced_not(self):
        s = section(self.out, "NUMBERS")
        self.assertIn("$225", s)
        self.assertNotIn("$4,500", s)

    def test_headings_detected(self):
        s = section(self.out, "WORDS")
        for h in ("I. Question", "II. Cure deadline", "III. Cure", "IV. Conclusion"):
            self.assertIn(h, s)

    def test_expected_output_file_is_current(self):
        with open(os.path.join(EX, "expected-review-sheet.txt")) as f:
            self.assertEqual(f.read(), self.out)


class Units(unittest.TestCase):
    def test_date_formats(self):
        isos = {iso for iso, _ in rs.find_dates("On 4 March 2026, then 2026-03-05, 3/6/2026, Sept. 7, 2026 and Mar. 8, 2026.")}
        self.assertEqual(isos, {"2026-03-04", "2026-03-05", "2026-03-06", "2026-09-07", "2026-03-08"})

    def test_invalid_date_ignored(self):
        self.assertEqual(rs.find_dates("February 30, 2026"), [])

    def test_verbatim_and_ellipsis_quotes_pass(self):
        src = rs.flat("Landlord may terminate this Lease if Tenant fails to cure a monetary default within ten (10) days after written notice.")
        sents = [("s", 'The lease says "Tenant fails to cure a monetary default within ten (10) days" and "Landlord may terminate … within ten (10) days after written notice."')]
        self.assertEqual(rs.quotes_section(sents, src), [])

    def test_sentence_split_keeps_case_names_and_citations(self):
        sents = [s for _, s in rs.sentences("See Doe v. Roe, 1 F.4th 2 (9th Cir. 2026). It held for the tenant. Next point.")]
        self.assertEqual(len(sents), 3)
        self.assertTrue(sents[0].startswith("See Doe v. Roe"))

    def test_reads_docx(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "memo.docx")
            body = ('<w:document xmlns:w="w"><w:body>'
                    '<w:p><w:r><w:t>Acme argues the clause is void.</w:t></w:r></w:p>'
                    '<w:p><w:r><w:t xml:space="preserve">Notice was </w:t></w:r><w:r><w:t>never sent.</w:t></w:r></w:p>'
                    '</w:body></w:document>')
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("word/document.xml", body)
            out = run(p)
            self.assertIn("SPEAKER Acme", section(out, "PARTY"))
            self.assertIn("Notice was never sent.", section(out, "ABSOLUTES"))

    def test_reads_xlsx_sources(self):
        with tempfile.TemporaryDirectory() as d:
            x = os.path.join(d, "ledger.xlsx")
            with zipfile.ZipFile(x, "w") as z:
                z.writestr("xl/sharedStrings.xml", "<sst><si><t>Invoice total</t></si></sst>")
                z.writestr("xl/worksheets/sheet1.xml",
                           '<worksheet><sheetData><row><c t="s"><v>0</v></c><c><v>12750</v></c></row></sheetData></worksheet>')
            draft = os.path.join(d, "d.md")
            with open(draft, "w") as f:
                f.write("The invoice total was $12,750 and the fee was $9,999.\n")
            s = section(run(draft, "--sources", x), "NUMBERS")
            self.assertIn("$9,999", s)
            self.assertNotIn("$12,750:", s)

    def test_max_caps_output(self):
        with tempfile.TemporaryDirectory() as d:
            draft = os.path.join(d, "d.md")
            with open(draft, "w") as f:
                f.write(" ".join(f"Party{i} argues point {i}." for i in range(10)) + "\n")
            s = section(run(draft, "--max", "3"), "PARTY")
            self.assertIn("7 more", s)

    def test_help_and_unreadable(self):
        self.assertIn("Usage", run("--help"))
        self.assertIn("Cannot read", run("file.pdfx"))


if __name__ == "__main__":
    unittest.main()
