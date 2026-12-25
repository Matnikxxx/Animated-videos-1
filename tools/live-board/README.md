# Live match board

A football board for YouTube livestreams. It reads a free data feed, so nobody has to watch the match. The score, goals, cards, substitutions and half-time come from the feed. The passes and runs between them are animation, and the board says so on screen.

## What you need
- A computer with Python 3 (no other installs) and OBS, which is free.
- For most leagues: a free key from https://highlightly.net (no credit card; their rules say 18 or older). Save it in a file called `.highlightly_key` in this folder. Never share it or commit it.
- For German leagues: nothing. OpenLigaDB needs no key.

## Match day
1. Find the match: `python3 server.py find 2026-12-26 "Premier League" England` (uses 1 request), or `python3 server.py find-german bl1`.
2. Start the board with one or two of the codes it prints: `python3 server.py run hl:111 hl:222`, or mix feeds: `python3 server.py run hl:111 ol:83282`.
3. In OBS, add a Browser source: `http://localhost:8080/`, 1920 by 1080, and tick "Control audio via OBS". Use `/?m=1` or `/?m=2` to show one match.
4. Leave it running. It stops asking for data at the final whistle.

Try it first with `python3 server.py demo`, which plays a made-up match.

## How often it updates
Highlightly's free plan has 100 requests a day. One request reads every match of a league that day, so two matches from the same league share it. The board spreads the requests to last until the final whistle:

| Matches | Score check |
|---|---|
| One match, or two from the same league at the same time | about every 75 to 90 seconds |
| Two from different leagues | about every 2.5 to 3 minutes |
| German matches through OpenLigaDB | about every minute |

A goal is looked up straight away for the scorer. Cards and substitutions appear within about 15 minutes, or with the next goal or break. The feed itself can add a delay. The count is kept in `.usage.json`, so a restart cannot overspend. Do not open a second account to get more requests: Highlightly's rules forbid getting around the limits.

## Rules checked on 25 December 2026
- **Highlightly** (https://highlightly.net/terms/, 6.1): you may use the data to run your own products and show it to their users. You may not pass the data on as data, or use it for betting. Section 4.1 says the free plan "is not subject to the same terms as paid plans", without saying what differs. Ask them in writing before a monetised stream.
- **OpenLigaDB** (https://www.openligadb.de/lizenz): open licence (ODbL), commercial use allowed. The credit is already on the board. People type in the goals, so they can be late or wrong.
- **API-Football** is not used: developers report that its free plan refuses the current season.
- No badges, league logos, player photos, match footage or TV sound. The crowd is made by the page.
- YouTube title: say what it is, for example "LIVE score board, animated". Never suggest it shows the real match.

## Limits
- OpenLigaDB has no lineups, cards or clock. The circles show positions instead of names, and the minute is worked out from kick-off and marked "about".
- The Highlightly side was tested with made-up answers in the format from its documentation, not with a real key yet.
