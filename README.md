# WNBA Expansion Draft Simulator

Cleveland 2028 · Detroit 2029 · Philadelphia 2030 · plus the real 2024 and 2026 drafts

Run the expansion drafts yourself: protect five players per team, draft a roster, compare with
friends. Static HTML, no backend, no cookies, no visitor tracking.

**Live:** https://ajhausman.github.io/wnba-expansion-sim/
**Player data current to:** 23 December 2026 (2027 draft order, contracts and salaries checked against Spotrac team cap sheets)

---

## The honest part

The WNBA still hasn't published anything about these drafts: no rules, no dates, no protection
number. The league usually announces the mechanics a week or two before.

So everything here is an assumption, stated openly:

- **5 protections per team.** That's the 2026 precedent (Toronto and Portland), down from 6 in 2024.
  Each board lets you switch to 4 or 6, and turn the free-agent pick off, before protecting starts.
- **Single round**, one selection per existing team. 2026 used two rounds because two teams
  entered together. These teams enter alone.
- **One PUFA selection.** A player with 5+ years of service whose contract is done can be taken
  as a free agent. The new team then holds her negotiating rights.
- **Re-signing odds do most of the work.** Most deals run one to three years, so few players are
  signed through the draft year. Who re-signs decides who is worth protecting.

A correction worth repeating: **Bridget Carleton was not cored** before Portland took her first
overall in 2026. She was an unrestricted free agent, and Portland used its free-agent pick on her.
There is no precedent for a cored player being taken in an expansion draft.

## What the numbers mean

| Column | Meaning |
|---|---|
| **Roster %** | Odds she is on a WNBA roster that year at all. Driven by age and by how many re-signing decisions stand between now and then. Not a quality rating. |
| **Value** | Tier weight × age curve × roster %. Protection priority. Rewards young certainty, so a 24-year-old under contract can outrank a better 34-year-old. |
| **Pay % cap** | Her cap hit for the draft season as a share of that season's cap (Spotrac, December 2026). A * marks an estimate: past her contract she keeps her last known share, draftees use the rookie scale, and anyone unknown gets the minimum. |
| **Confidence** | Quality of the underlying data, not of the projection. Hidden on the boards for now (`SHOW_CONF` in each board). |
| **here in N% of runs** | Shown when a player lands on that team in under 80% of 1,000 simulated free agencies. |
| **likely pick** | In the draft step, the player the model expects the expansion team to take from each team. |

## How the model works

**Re-signing odds come from real history** (WNBA free agency 2022-2025), and they're used two ways:

| Status when her deal ends | Stays with the same team | Still on some roster |
|---|---|---|
| Cored | 90% | 99% |
| Restricted or reserved (per team cap sheets) | 58% | 80% |
| Unrestricted star or starter | 50% | 90% |
| Unrestricted rotation or fringe | 16% | 70% |

- The **"some roster"** rates set roster %. They compound once for each re-signing decision
  before the draft year.
- The **"same team"** rates decide who leaves in the simulated free agency. Players who leave
  are placed with teams that have open spots, weighted by fit (veterans to contenders, young
  players to rebuilding teams).
- **Stars, starters and cored players never move on a random draw.** One coin flip shouldn't
  relocate an MVP.
- A free-agent signing counts as a one-year deal. After that she faces the normal odds.
- **Age** lowers the odds from 30 on, faster for bench players than for stars.
- A handful of players carry a **specific adjustment** for a real injury or a waiver. Each one
  was checked against December 2026 news.
- **Draft results carry forward.** The Cleveland draft you resolve becomes Cleveland's roster on
  the 2029 board.
- The random draws are seeded per player, so the boards come out the same every time, and
  changing one player doesn't reshuffle anyone else. The boards show the most typical of 1,000
  runs, so no player sits somewhere she lands only rarely.
- **Core rule (2026 CBA):** from 2027 on, only a player with six or fewer years of service can be
  cored, so today's cored veterans lose that protection when their deals end.
- **The likely pick** uses the expansion team's view: rights it takes over count as controlled,
  and a big salary lowers a player's appeal by up to a quarter. Checked against the real 2024 and
  2026 drafts (the salary part couldn't be, since past salaries weren't collected).

Tiers (STAR, STARTER, ROTATION, FRINGE) were reviewed against full 2026 season stats and honors.

## Known limitations

- **Salaries are shares of the cap, not a hard limit.** Nothing stops a roster from going over.
  The 2027 and 2028 caps are Spotrac projections ($8.25M and $9.75M); later seasons are estimates.
- **Guessing the pick is the weak part.** In the backtest, the model's top exposed player was the
  real pick 8 of 33 times. Its protections matched or beat ESPN's predictions.
- **No trade engine.** Completed trades are in the data. Future ones aren't modeled.
- **Rookie deals are four seasons.** That's confirmed. Whether the fourth year is a team option
  under the 2026 CBA isn't.
- **2027 and 2028 draft classes are projections** from December 2026 mock drafts. JuJu Watkins
  and Hannah Hidalgo may stay in school. The 2028 class uses November and December 2026 rankings;
  picks 10 to 16 come from a single source.
- **No overseas departures** and no EPIC extensions beyond deals already signed.

## Game modes

Each draft page opens with a mode picker: Draft only, Protect your team, Protect only, Surprise draft, Chaos draft, Shot clock and Full draft. You can also pick the new team's GM style (Balanced, Win now, Youth movement or Bargain hunter). The rules lab in step 1 can switch to two rounds, like 2026. Step 1 also has a trade tool (players only, saved in your browser). After a draft, Play the season runs one 44-game season and Play three years runs the new team's first three seasons. Every finished draft gets a grade, and Challenge a friend sends a link for a best-of-seven series.

## Files

| File | What it is |
|---|---|
| `index.html` | Landing page |
| `protection-board-2024.html` | The real 2024 Golden State draft: protect, then see who was really taken |
| `protection-board-2026.html` | The real 2026 Portland and Toronto draft: protect, then see who was really taken |
| `protection-board-2028.html` | Cleveland 2028 |
| `protection-board-2029.html` | Detroit 2029, with Cleveland's roster from the 2028 draft |
| `protection-board-2030.html` | Philadelphia 2030. Detroit's roster comes from the computer's 2029 draft (`pipeline/drafts/2029.json`) until the group plays its own |
| `players.html` | Player outlook: search a player, see her status in each draft and the year she's most at risk |
| `city.html` | Your city 2031: a what-if fourth expansion draft, built from the 2030 board |
| `history.html` | Every WNBA expansion draft since 1998, with first-season records |
| `data.html` | Every board as a spreadsheet download, plus notable numbers |
| `teams.html` | Team outlook: each team's likely protections and loss in 2028, 2029 and 2030 |
| `resolution-board-2028.html` | Settle three drafters' disagreements into one roster |
| `manifest.webmanifest`, `sw.js`, `icon-*.png` | Lets phones add the site to the home screen and open it offline |
| `pipeline/` | The model, data and research that build the boards. See `pipeline/README.md`. |

Each board is a single self-contained file. No build step, nothing to install. Open one in a
browser and it works.

## Running a session

1. **Set up.** Add everyone playing and split the teams between them.
2. **Protect, blind.** Each person sees only their own teams. Hand the laptop round, or work
   separately and merge the exported codes.
3. **Reveal.** All protection lists at once.
4. **Draft.** Each person builds their own roster from the same exposed pool.
5. **Compare.** Side by side, with consensus and solo picks flagged. Pick one as canonical.
6. **Export or share.** Progress saves in your browser until you press Start over. "Copy link" makes a link that opens your
   protections or draft results on any device. "Computer drafts the rest" fills any team you skip.

## Privacy

The site has no visitor counter and loads no tracking scripts. Your protections and drafts are saved
in your browser (localStorage, the browser's own storage) and are never sent anywhere. (A cookie-free Cloudflare counter is ready to add
later with `python3 set_analytics.py <token>`.)

## Legal

Not affiliated with the WNBA or any team. Team and player names are used descriptively. No league
imagery, logos or photographs are used anywhere.

## Copyright

Copyright 2026 ajhausman. All rights reserved. See `LICENSE`.
