---
name: test-it
description: "Check that something really works, runs fast and holds up: apps, pages, scripts, automations, agents and the brain itself. Use for \"does it work\", \"test it\", \"check it\", \"is it good\", \"make sure it runs well\", and always before saying anything is finished."
---

# Prove it works

Reading your own work again is not a test. A test can fail.

1. **Write what must be true** before looking, as 3-8 checks with a yes/no answer.
2. **Pages and apps:** `node brain/build/check_page.js <file or address> --click --out <folder>`. It opens phone, tablet and desktop sizes, presses every button (local files only), and reports crashes, sideways scrolling, faint text, tiny buttons, missing names, broken pictures, jumping and slow loading. Then open all three screenshots and judge them with your eyes: the tool cannot see ugly.
3. **Be the worst user.** Nothing typed, nonsense typed, huge text, a script tag, an emoji, two quick presses, refresh halfway, no connection, a wrong date.
4. **Scripts:** a normal case, an empty one, a broken one, and one whose answer you worked out separately. Plant a fault on purpose: if the test stays green, the test is broken.
5. **Speed:** measure first, change the slowest thing, measure again. Report before and after.
6. **Automations:** a job can say "success" and do almost nothing. Print what it checked and how many, and compare with how many there should be.
7. **Agents and skills:** give a fresh agent a real task without telling it the right answer, and grade the result against step 1. A skill that does not beat no skill gets deleted.
8. **The brain:** `python3 -m unittest discover -s brain/tests` and `python3 brain/doctor.py`.

Report: works / does not / not checked, with what you saw. Never "should work".
