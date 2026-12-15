# WNBA Expansion Draft Simulator

Cleveland 2028 · Detroit 2029 · Philadelphia 2030

Run the expansion drafts yourself: protect five players per team, draft a roster, compare with
friends. Static HTML, no backend, no cookies. A cookie-free visitor counter counts page views
(see Privacy below).

**Live:** https://ajhausman.github.io/wnba-expansion-sim/
**Player data current to:** 15 December 2026 (2027 draft order, contracts checked against team cap sheets)

---

## The honest part

The WNBA still hasn't published anything about these drafts: no rules, no dates, no protection
number. The league usually announces the mechanics a week or two before.

So everything here is an assumption, stated openly:

- **5 protections per team.** That's the 2026 precedent (Toronto and Portland), down from 6 in 2024.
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
| **P(roster)** | Odds she is on a WNBA roster that year at all. Driven by age and by how many re-signing decisions stand between now and then. Not a quality rating. |
| **Value** | Tier weight × age curve × P(roster). Protection priority. Rewards young certainty, so a 24-year-old under contract can outrank a better 34-year-old. |
| **Confidence** | Quality of the underlying data, not of the projection. |

## How the model works

**Re-signing odds come from real history** (WNBA free agency 2022-2025), and they're used two ways:

| Status when her deal ends | Stays with the same team | Still on some roster |
|---|---|---|
| Cored | 90% | 99% |
| Restricted or reserved (per team cap sheets) | 58% | 80% |
| Unrestricted star or starter | 50% | 90% |
| Unrestricted rotation or fringe | 16% | 70% |

- The **"some roster"** rates set P(roster). They compound once for each re-signing decision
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
  changing one player doesn't reshuffle anyone else.

Tiers (STAR, STARTER, ROTATION, FRINGE) were reviewed against full 2026 season stats and honors.

## Known limitations

- **No salaries.** The constraint is roster spots. The future caps can't be known yet, so salary
  matching would be invented precision.
- **No trade engine.** Completed trades are in the data. Future ones aren't modeled.
- **Rookie deals are four seasons.** That's confirmed. Whether the fourth year is a team option
  under the 2026 CBA isn't.
- **2027 and 2028 draft classes are projections** from December 2026 mock drafts. JuJu Watkins
  and Hannah Hidalgo may stay in school. The 2028 class still uses August 2026 names.
- **No overseas departures** and no EPIC extensions beyond deals already signed.

## Files

| File | What it is |
|---|---|
| `index.html` | Landing page |
| `protection-board-2028.html` | Cleveland 2028 |
| `protection-board-2029.html` | Detroit 2029, with Cleveland's roster from the 2028 draft |
| `protection-board-2030.html` | Philadelphia 2030. Detroit is a placeholder until its 2029 draft is run |
| `resolution-board-2028.html` | Settle three drafters' disagreements into one roster |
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
6. **Export.** Nothing saves automatically.

## Privacy

Each page loads Cloudflare Web Analytics, a visitor counter. It counts page views and rough
location (country). It sets no cookies, doesn't fingerprint your browser, and doesn't follow you
to other sites. Your protections and drafts stay in your browser and are never sent anywhere.

## Legal

Not affiliated with the WNBA or any team. Team and player names are used descriptively. No league
imagery, logos or photographs are used anywhere.

## Licence

MIT. See `LICENSE`. Anyone can use, copy or change this, as long as the copyright and licence note
stay with it.
