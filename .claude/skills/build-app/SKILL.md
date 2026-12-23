---
name: build-app
description: "Build a real, working app, website, game page or tool to a high standard, from idea to checked result. Use for \"build me an app\", \"make a site\", \"code this\", \"add a feature\", \"fix this bug\", or any software the owner will actually use."
---

# Build it properly

1. **Pin the job.** One sentence each: who uses it, the one thing they must be able to do, what "done" looks like as something you can test. Pick sensible defaults for the rest and state them; ask only if two answers would lead to different products.
2. **Look first.** Read the code, data and style that already exist. Reuse before adding. Check `brain/knowledge/private/` for what is already known.
3. **Smallest whole version.** Build the main path end to end before any extras: open, do the thing, see the result, come back later and it is still there. Fewest moving parts: one HTML file beats a framework until it cannot.
4. **Every state exists.** Empty, loading, error, one item, a thousand items, very long text, offline, pressed twice, back button. A screen without these is a mock, not an app.
5. **Design it** with the `/design` skill before polishing code.
6. **Bugs: reproduce, then fix.** Make the failure happen, write a test that fails, find the cause (not the symptom), fix it, watch the test pass, look for the same mistake elsewhere.
7. **Protect people.** Never trust input; escape anything shown; no keys or passwords in the page or repo; collect the least data; payments and logins go through an established service, set up by the owner.
8. **Prove it** with `/test-it`. Then use it yourself as the target user, start to finish.
9. **Hand over**: what it does, how to open it, what was checked, what it does not do. No code talk unless asked.

Installing packages, creating accounts, buying a domain or putting it online for others: ask first. Private pages on the owner's own claude.ai are fine. Vercel's free plan does not allow commercial use, so client sites need their own hosting.
