"""Check the models, team and phones in index.html against the models .docx.

Usage: python3 tests/check_models.py [path/to/models.docx] [path/to/index.html]

- Every "Моделі DD.12.2026" line (hall, time, names) must match the `mdl` list of the
  session in the page data at that day, hall and time, in the same order; sessions the
  docx does not list must have no models.
- A hall line with names but no title/time (e.g. "Даня" under Одеса) means that person
  is the model for every live-scanning session in that hall on that day.
- Every "Відповідальн..." person must be in STAFF with the same phone.
- Every contact must be in PHONE with the same phone.
Exit code 0 = match, 1 = differences (listed).
"""

import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile

DOCX = sys.argv[1] if len(sys.argv) > 1 else "inbox/CRASH ‘26.docx"
HTML = sys.argv[2] if len(sys.argv) > 2 else "index.html"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
HALLS = {"Київ": "K", "Одеса": "O", "Ялта": "Y", "Донецьк": "D", "Клініка": "C"}
# times missing in the docx, confirmed by the organisers
TIME_FIX = {(3, "O", "РА операцій на молочній залозі"): "13:45"}


def paragraphs(path):
    root = ET.fromstring(zipfile.ZipFile(path).read("word/document.xml"))
    for p in root.iter(W + "p"):
        text = "".join(t.text or "" for t in p.iter(W + "t")).strip()
        if text:
            yield re.sub(r"\s+", " ", text)


def names(s):
    return [n.strip() for n in s.split(",") if n.strip()]


def parse_docx(path):
    models, staff, phones = [], {}, {}
    day = hall = None
    section = "staff"
    for line in paragraphs(path):
        if m := re.fullmatch(r"Моделі (\d{1,2})\.12\.2026", line):
            day, hall, section = int(m[1]) - 9, None, "models"
        elif line.rstrip(":") == "Контакти":
            section = "contacts"
        elif section == "staff":
            m = re.fullmatch(r"Відповідальн\S+ .+? - (\S+) \(([\d ]+)\)", line)
            assert m, f"unexpected staff line: {line!r}"
            staff[m[1]] = m[2]
        elif section == "contacts":
            m = re.fullmatch(r"(\S+) ([\d ]+)", line)
            assert m, f"unexpected contact line: {line!r}"
            phones[m[1]] = m[2]
        elif m := re.match(r"Зал (\S+)", line):
            hall = HALLS[m[1]]
        elif line == "Клініка":
            hall = "C"
        else:
            assert day and hall, f"line outside a day/hall: {line!r}"
            m = re.fullmatch(r"(.+?)(?: (\d{1,2}:\d{2}))? - (.+)", line)
            if m:
                time = m[2] or TIME_FIX.get((day, hall, m[1]))
                assert time, f"no time for: {line!r}"
                time = time.lstrip("0")  # page writes 9:15, docx 09:15
                models.append((day, hall, time, m[1], names(m[3])))
            else:  # whole-day model for the hall's live-scanning sessions
                models.append((day, hall, None, "", names(line)))
    return models, staff, phones


def page_data(path):
    js = r"""
const fs=require("fs");const src=fs.readFileSync(process.argv[1],"utf8");
const cut=(a,b)=>{const i=src.indexOf(a),j=src.indexOf(b,i);if(i<0||j<0)throw new Error("marker: "+a);return src.slice(i,j)};
const r=new Function(cut("const HALL=","/* ---------- розстановка")+"return {S,STAFF,PHONE};")();
console.log(JSON.stringify(r));
"""
    out = subprocess.run(
        ["node", "-e", js, path], capture_output=True, text=True, check=True
    )
    return json.loads(out.stdout)


def main():
    models, staff, phones = parse_docx(DOCX)
    data = page_data(HTML)
    sessions = data["S"]
    errors = []

    want = {}
    for day, hall, time, title, who in models:
        if time is None:
            hits = [
                x
                for x in sessions
                if x["d"] == day and x["h"] == hall and x["k"] == "LS"
            ]
        else:
            hits = [
                x
                for x in sessions
                if x["d"] == day and x["h"] == hall and x["t"] == time
            ]
        if not hits:
            errors.append(f"no session for docx line: day {day} {hall} {time} {title}")
        for x in hits:
            want[(x["d"], x["h"], x["t"])] = who

    for x in sessions:
        key = (x["d"], x["h"], x["t"])
        got, exp = x["mdl"], want.get(key, [])
        if got != exp:
            errors.append(
                f"day {key[0]} {key[1]} {key[2]} «{x['title'][:40]}»: page {got} != docx {exp}"
            )

    page_staff = {n: ph for n, _, ph in data["STAFF"]}
    for n, ph in staff.items():
        if page_staff.get(n) != ph:
            errors.append(f"STAFF {n}: page {page_staff.get(n)!r} != docx {ph!r}")
    for n, ph in phones.items():
        if data["PHONE"].get(n) != ph:
            errors.append(f"PHONE {n}: page {data['PHONE'].get(n)!r} != docx {ph!r}")

    if errors:
        print("\n".join(errors))
        print(f"FAIL: {len(errors)} difference(s)")
        sys.exit(1)
    print(
        f"OK: {len(models)} model lines, {len(staff)} staff, {len(phones)} contacts match"
    )


if __name__ == "__main__":
    main()
