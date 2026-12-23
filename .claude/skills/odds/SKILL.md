---
name: odds
description: "Work out fair chances, compare them with a price, and keep an honest record: sports, prediction markets, elections, weather, anything uncertain. Use for \"what are the odds\", \"is this a good bet\", \"Kalshi\", \"Polymarket\", \"predict\", or when any decision hangs on a guess."
---

# Put a number on it, then find out if you were right

1. **Read the rule that settles it**, word for word. Most surprises live there.
2. **Base rate first**, before seeing the price: how often do things like this happen? Then adjust, naming each adjustment and its size.
3. **Fair price:** `python3 brain/forecast.py odds -110 -110` removes the bookmaker's cut. Compare at the price you could really get, after fees, never the middle price.
4. **Record before the answer:** `python3 brain/forecast.py add <area> "<claim>" <chance> <date> --market <price> --why "..."`.
5. **Settle:** `forecast.py due`, then `close <id> yes|no --closing <last price>`.
6. **Score:** `forecast.py score`. The only question is whether our miss is smaller than the market's on the same items.

**Truths to keep in view:** at normal odds a real 5% edge needs about 1,450 bets to show; 2% needs about 9,100. Whether the price moves our way after we record it tells us much sooner. Large markets are usually right. Small, odd markets are the better hunting ground, with little money in them. Winning accounts at sportsbooks get limited.

**Say it like this:** our chance, the market's, the gap after fees, how sure, what would change it. Show how the method works and its honest odds; the choice is the owner's. Everything here is on paper. A real bet needs the owner's yes each time, legal age and location, no athlete restriction, and money that is fine to lose. If betting is being used to fix a money problem, say so kindly and mention 1-800-MY-RESET.
