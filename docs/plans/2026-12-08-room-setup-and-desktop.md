# Plan: room setup view + desktop layout

Date: 2026-12-08. Target: `index.html` (internal team tool). Source of truth for setup:
`inbox/Програма_CRASH_2026_розстановка_стільців.docx`.

## 1. Room setup view (`#setup`, new tab "Розстановка")

- Transcribe the docx table into a data block in the script: day, time, duration, and per hall
  (Київ, Одеса, Ялта, Донецьк) the exact list of items, verbatim, in document order.
  Non-session rows too (вступне слово, перерви, обід, вечеря, катання, закриття).
  Empty cells are shown as "у документі нічого не вказано", not dropped.
- Typos and oddities in the docx stay verbatim in the text list (e.g. "два стілеці",
  duplicated "два УЗД апарата" in Донецьк 11.12 14:30, "10 год" for the dinner); they get a
  small "перевірити" mark, they are not silently fixed.
- Automated check: a script compares every docx cell with the page data, item by item,
  and fails if anything is missing, extra or changed.
- Decisions (2026-12-08): base is the root `index.html` (not `inbox/`); docx data only,
  no comparison with the program and no "Уточнити" marks.
- Each hall card per slot: a top-down schematic (screen at front, tribune, moderator table, chair rows, couches,
  chairs at couch, ultrasound, mannequin), a legend under **each** schematic with only the
  icons used there and their counts, and the verbatim docx list.
- Filters: day + hall, same style as the program.
- Schematics are not to scale: the docx has no room sizes or door positions.

## 2. Desktop layout (≥1100 px)

Problems seen in Chrome at 1440 and 1920 px:
- content capped at 1200 px, a third of a wide screen is empty margins;
- halls jump between columns from slot to slot; Донецьк/Клініка drop to a second row
  under the wide Київ card, leaving big empty blocks and stretched empty cards;
- the filter panel takes ~250 px of height before the first session.

Fix:
- wider container on desktop (up to ~1600 px);
- program as a timetable: one fixed column per hall (Київ | Одеса | Ялта | Донецьк |
  Клініка) with a sticky hall header row; an empty cell when a hall has no session;
  hidden halls (filter) remove their column;
- compact filters on desktop: day + hall + format on one row, person/search/buttons on a second;
- setup view uses the same hall columns.
- Phone layout (<700 px) stays as it is now.

## 3. Verification

- Docx-vs-data comparison script passes.
- Chrome at 1440, 1920 and 390 px: program, setup, phones; no horizontal scroll,
  no console errors; light and dark theme.
