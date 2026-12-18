---
name: grades
description: The owner's grades right now - per class, weighted breakdown, GPA estimate, and what could move each grade. Use for "what's my GPA", "how am I doing in X", "what do I need on Y", "what if I get Z".
---

Run from the repo root. All read-only.

1. `python3 brain/school/canvas.py grades` - current % per class (ignore rows that aren't classes,
   e.g. advising hubs; real classes look like `ABC123_...`).
2. For any class the owner asks about, or any class within 1 point of a letter cutoff:
   `python3 brain/school/canvas.py breakdown <CODE>` - every item by category, zeros, ungraded
   submissions, and what +10 in each category is worth.
3. What-if: `python3 brain/school/canvas.py whatif <CODE> "<item text>=<score>" ...`
4. Letters, GPA and distance to the next cutoff: `python3 brain/school/gpa.py live` (tested code;
   never do this arithmetic by hand). Cutoffs/credits per course live in
   `brain/school/private/cutoffs.json` (syllabus beats default; "assumed" rows use
   93/90/87/83/80...). When a new syllabus shows a chart, add it there.
   Hypothetical mixes: `python3 brain/school/gpa.py mix "B+ A- A" 3 3 1`.

Report: a table (class, %, likely letter), the GPA, then only the things that matter: classes near a
cutoff, zeros or "graded but no score" items worth asking about, grades that moved since last time
(compare to `brain/school/private/canvas.json` if present), and work still ungraded.
Never contact a professor or change anything in Canvas; draft emails for the owner to send.
