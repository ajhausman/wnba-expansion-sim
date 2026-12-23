# Thousands of runs (item 7)

Run 2026-12-17. Script: `runs.py` (1,000 runs per board, seeds 1 to 1,000, about 10 seconds). Output: `odds/2029.json`, `odds/2030.json`.

Only free agency changes between runs: who leaves her team in the 2027 and 2028 offseasons and where she signs. The 2026 moves, the 2028 Cleveland session picks, tiers and rates stay fixed. The 2028 board has no random part, so it is not run.

## How stable the boards are
| | 2029 | 2030 |
|---|---|---|
| Suggested protections that hold in 90%+ of runs | 75 of 80 | 77 of 84 |
| Suggested protections that hold in under half the runs | 0 | 6 |
| Board's likely pick is still the likely pick in half the runs or more | 14 of 16 | 12 of 16 |

The core of every team (stars, starters, cored players, draftees) is stable, because those players never move on a random draw. All the swing comes from rotation and bench players who change teams in free agency.

## Where the shown board is unusual
The shown board is one run (seed 20261215). Some of its free-agent landings are rare:
- Diamond Miller is on Atlanta in 0.2% of runs (2029 and 2030 boards). She is Atlanta's likely pick on the 2030 board in about 1% of runs.
- Dana Evans on Seattle (2029): 1% of runs. Emma Cechova on Seattle: 2 to 5%.
- DiJonai Carrington on Minnesota: 12% (2029), 2% (2030).
- Te-Hina Paopao on Dallas (2030): 3%. Aziaha James on Houston (2030): 7%.

## Team size swings
- Detroit 2030 (all free-agent signings, since its 2029 draft has not been run): 1 to 12 likely players, median 4. The board's 4 is typical, not bad luck.
- Golden State 2030: 6 to 12, board shows 6. Houston 2030: 9 to 15.
- Every other team stays within about 3 players of its board count.

## On the boards
- A tag "here in N% of runs" shows on any player who lands on that team in under 80% of runs (18 players on 2029, 34 on 2030).
- The "likely pick" tag's hover text gives how often she is the likely pick across runs.

## Open question for Andrew
The shown board could use the most typical run instead of one fixed seed, so rare landings like Miller in Atlanta stop showing. Not changed.

## Update 2026-12-23: boards now show the most typical run
`typical.py` scores each of 1,000 runs by how common its landings are and picks the highest. Seed 865
(score 0.962) replaced 20261215 (0.954, ranked 425th). Likely players in a rare spot (under 20% of
runs): 2029 went from 2 to 0, 2030 from 4 to 0. Six team notes rewritten. Odds were rerun after the
salary, core-rule and Spotrac contract fixes, so the rare landings listed above are out of date.
