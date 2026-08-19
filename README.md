# WNBA Expansion Draft Simulator

Cleveland 2028 · Detroit 2029 · Philadelphia 2030

Run the expansion drafts yourself: protect five players per team, draft a roster, compare with
friends. Static HTML, no backend, no tracking.

**Live:** _add your URL here_
**Player data current to:** 2 August 2026 (includes that day's trade deadline)

---

## The honest part

The WNBA has published **nothing** about these drafts — no rules, no dates, no protection number.
The March 2026 CBA contains no expansion-draft provisions, and historically the league announces
mechanics a week or two beforehand.

So everything here is an assumption, stated openly:

- **5 protections per team** — the 2026 precedent (Toronto and Portland), down from 6 in 2024.
  The trend is toward fewer. Anything you read claiming six is extrapolating from 2024.
- **Single round**, one selection per existing team. 2026 used a two-round snake because two
  teams entered together; these teams enter alone.
- **One PUFA selection** — a player with 5+ years service whose contract is complete may be taken
  as a free agent, and the selecting team then holds exclusive negotiating rights.
- **Retention rates, not contracts.** The CBA reset produced overwhelmingly 1–3 year deals, so
  almost nobody is signed through 2029. Assumptions about who re-signs do most of the work here,
  and that should be said out loud.

A correction worth repeating, because it circulates as fact: **Bridget Carleton was not cored**
before Portland took her first overall in 2026. She was an unrestricted free agent and Portland
used its UFA selection. There is no precedent for a cored player being taken in an expansion draft.

## What the numbers mean

| Column | Meaning |
|---|---|
| **P(roster)** | Odds she is on a roster that year at all. Driven by age and by how many re-signing decisions stand between now and then. Not a quality rating. |
| **Value** | Tier weight × age curve × P(roster). Protection priority. Rewards young certainty, so a 24-year-old under contract can outrank a better 34-year-old. |
| **Confidence** | Quality of the underlying *data*, not of the projection. A player can be near-certain to be rostered and still red, if that certainty rests on an unpublished figure. |

## Known limitations

- **No salaries.** The constraint is roster spots. The 2029 cap is a formula on 2028 revenue that
  cannot be computed yet, so salary matching would be invented precision.
- **No trade engine.** Completed trades are in the data; future ones are manual entry only.
- **Rookie-scale contract length is assumed to be four years.** The new CBA scale is unpublished
  anywhere. This assumption is what makes 26 players the most certain — and therefore most
  exposed — in the pool. If the real scale is three years, the exposed pool changes substantially.
- **Portland's birth years are unsourced**, plus or minus a year, and ages drive the retirement curve.
- **~70% of contract expirations for Washington, Toronto and Portland are unconfirmed** and
  default to the pessimistic case, so those teams look thinner than they may be.
- **No overseas departures, no expansion-team free agency, no EPIC extensions** beyond the one
  real signed deal.

## Files

| File | What it is |
|---|---|
| `index.html` | Landing page |
| `protection-board-2028.html` | Cleveland 2028 — ready to run |
| `protection-board-2029.html` | Detroit 2029 — provisional until 2028 is run |
| `protection-board-2030.html` | Philadelphia 2030 — provisional until 2029 is run |
| `resolution-board-2028.html` | Settle three drafters' disagreements into one roster |

Each board is a single self-contained file. No build step, no dependencies, nothing to install —
open one in a browser and it works.

## Running a session

1. **Set up** — add everyone playing and split the teams between them.
2. **Protect, blind** — each person sees only their own teams. Hand the laptop round, or work
   separately and merge the exported codes.
3. **Reveal** — all protection lists at once.
4. **Draft** — each person builds their own roster from the same exposed pool.
5. **Compare** — side by side, with consensus and solo picks flagged. Pick one as canonical.
6. **Export** — nothing saves automatically.

## Model, if you want to check the work

Retirement is an age curve with a per-player signal multiplier. Retention is a base re-sign rate
by tier (90% cored/restricted, 70% stars and starters, 45% rotation and fringe) raised to the
power of the number of re-signing **cycles** before the draft — which is the mechanic that matters
most. A player whose deal expires in 2026 must survive two decisions to reach 2029, and 45% twice
compounds to 20%. Someone signed through 2029 survives none.

Free agency then redistributes whoever failed retention to teams with open roster spots, weighted
by team trajectory. Manual transactions are applied last and override everything.

## Legal

Not affiliated with the WNBA, the Detroit franchise, or any team. Team and player names are used
descriptively. No league imagery, logos, or photographs are used anywhere.

## Licence

_Choose one — MIT is the usual pick if you're happy for others to build on it._
