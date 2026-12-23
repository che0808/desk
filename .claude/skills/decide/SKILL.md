---
name: decide
description: "Make a hard call using every area of the brain: specialists give views, a critic attacks, one clear answer comes back. Use for \"should I\", \"which one\", \"what would you do\", \"is it worth it\", big choices, or plans that touch several areas."
---

# One question, whole brain

Small or easily undone choices: answer directly in a few lines. Use the full version when it costs real money, months, grades or reputation.

1. **Frame:** the actual decision, the deadline, what the owner is really after, and what can be undone. Add the options they did not mention, including doing nothing and a cheap trial.
2. **Gather:** read the MIND block (or `python3 brain/mind.py "<question>"`), then live numbers.
3. **Specialists, in parallel:** the 2-4 areas that truly matter, each asked separately for: its call, the two facts that drive it, the biggest risk in its area, what would change its mind. They do not see each other's answers.
4. **Critic:** give the leading option to the `critic` agent with the facts but not your reasoning. Its job is to break it.
5. **Weigh:** upside, downside, chance and cost of being wrong, in numbers where possible (`python3`). Agreement between agents is not evidence: they share the same notes. Facts decide.
6. **Call it.** One answer, why, the strongest argument against, what would flip it, and the first step that can be done today. If it is close, say so and choose the option easiest to undo.
7. **Remember:** log the decision and a prediction with a date (`brain/forecast.py add`), so the brain learns whether its advice was any good.

Never average the views into mush. Money and school actions still wait for the owner's yes.
