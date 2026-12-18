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
4. Letter cutoffs: use the class's syllabus if known (`brain/school/private/syllabi/` or what the
   owner uploaded); otherwise say you're assuming 93/90/87/83/80/77/73/70/67/63/60.
   Known: COURSE-E is strict, no rounding (A- 90-92.999, B+ 86-89.999...).
5. GPA: A 4.0, A- 3.7, B+ 3.3, B 3.0, B- 2.7, C+ 2.3, C 2.0. Assume 3 credits per class and
   1 for COURSE-C unless told otherwise; say so.

Report: a table (class, %, likely letter), the GPA, then only the things that matter: classes near a
cutoff, zeros or "graded but no score" items worth asking about, grades that moved since last time
(compare to `brain/school/private/canvas.json` if present), and work still ungraded.
Never contact a professor or change anything in Canvas; draft emails for the owner to send.
