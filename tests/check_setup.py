"""Check that the room-setup data in index.html matches the source .docx exactly.

Usage: python3 tests/check_setup.py [path/to/setup.docx] [path/to/index.html]

Every non-empty paragraph of every table cell in the docx must appear in the page
data (`const SU=[...]`) in the same day, time, hall and order, and nothing extra.
Exit code 0 = match, 1 = differences (listed).
"""

import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

DOCX = (
    sys.argv[1]
    if len(sys.argv) > 1
    else "inbox/Програма_CRASH_2026_розстановка_стільців.docx"
)
HTML = sys.argv[2] if len(sys.argv) > 2 else "index.html"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
HALLS = "KOYD"


def docx_rows(path):
    root = ET.fromstring(zipfile.ZipFile(path).read("word/document.xml"))
    tables = list(root.iter(W + "tbl"))
    assert len(tables) == 1, f"expected 1 table, got {len(tables)}"
    rows = []
    for tr in tables[0].iter(W + "tr"):
        cells = []
        for tc in tr.findall(W + "tc"):
            pr = tc.find(W + "tcPr")
            if pr is not None and pr.find(W + "gridSpan") is not None:
                raise AssertionError("merged cells are not expected in this table")
            paras = [
                "".join(t.text or "" for t in p.iter(W + "t")).strip()
                for p in tc.iter(W + "p")
            ]
            cells.append([p for p in paras if p])
        assert len(cells) == 6, f"expected 6 columns, got {len(cells)}"
        rows.append(cells)
    return rows


def expected(rows):
    """Flatten the docx into comparable records: (day, time, duration, hall, lines)."""
    header = rows[0]
    assert [c[0] if c else "" for c in header][:5] == [
        "година",
        "Зала Київ",
        "Зала Одеса",
        "Зала Ялта",
        "Зала Донецьк",
    ], header
    day, out = 0, []
    for cells in rows[1:]:
        t, halls, dur = cells[0], cells[1:5], cells[5]
        if not any(cells):
            continue
        if not t:
            assert (
                halls[0] and "грудня" in halls[0][0] and not any(halls[1:]) and not dur
            ), cells
            day += 1
            continue
        tm = t[0].replace(".", ":")
        for h, lines in zip(HALLS, halls):
            out.append((day, tm, dur[0] if dur else "", h, lines))
    return out


def page_rows(path):
    src = open(path, encoding="utf-8").read()
    m = re.search(r"const SU=(\[.*?\]);\n", src, re.DOTALL)
    assert m, "const SU=[...]; not found in page"
    js = re.sub(r"([{,])([KOYD]):", r'\1"\2":', m.group(1))
    out = []
    for d, t, dur, body in json.loads(js):
        if isinstance(
            body, str
        ):  # general row: text sits in the Київ column of the docx
            body = {"K": [body]}
        for h in HALLS:
            out.append((d, t, dur, h, body.get(h, [])))
    return out


def main():
    exp, got = expected(docx_rows(DOCX)), page_rows(HTML)
    errors = []
    if len(exp) != len(got):
        errors.append(f"record count differs: docx {len(exp)}, page {len(got)}")
    for i, (e, g) in enumerate(zip(exp, got)):
        if e != g:
            errors.append(f"#{i}\n  docx: {e}\n  page: {g}")
    lines = sum(len(e[4]) for e in exp)
    if errors:
        print("MISMATCH\n" + "\n".join(errors))
        return 1
    days = len({e[0] for e in exp})
    print(
        f"OK: {days} days, {len(exp) // 4} rows, {lines} docx lines match the page data exactly"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
