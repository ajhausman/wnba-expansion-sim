# Pipeline

Everything that builds the boards. The August 2026 version of this was lost because only the
finished pages were uploaded, so it now lives here next to them.

## Rebuild the boards

Needs Python 3, nothing else.

```
cd pipeline
python3 build_players.py data/players_2028.csv data/draftees_2028_class.csv .
python3 validate.py players.json controls.json
python3 test_model.py
python3 runs.py 1000
python3 -I projections.py          # season preview numbers (after any data change)
python3 gen_boards.py .. ..
python3 -I gen_real.py ..
python3 -I gen_teams.py ..
python3 -I gen_players.py ..
python3 -I gen_history.py ..
python3 -I gen_city.py ..
```

- `test_model.py` checks the model still reproduces the original 2028 board (220 players, exact).
  It runs the model in its original form, so later changes don't affect it.
- `runs.py` reruns the 2029 and 2030 boards 1,000 times with different free-agent moves and writes
  `odds/`. Run it before `gen_boards.py`, because the boards show those odds. About 10 seconds.
- `gen_boards.py` uses the boards in the repo root as templates and rewrites them in place.
  Running it twice in a row should change nothing.
- `gen_real.py` builds the real 2024 and 2026 boards from the 2029 board's code and the data in
  `data/2024/` and `data/2026/`. Run it after `gen_boards.py`, so it picks up any change to the board code.
- `gen_teams.py` builds `teams.html` (every team's protections and likely loss in all three drafts)
  from the data baked into the three future boards. Run it last.
- `gen_players.py` builds `players.html` (search a player) and `data.html` (spreadsheet downloads and
  notable numbers) from the same data. Run it after `gen_teams.py`.
- `gen_history.py` builds `history.html` (every past expansion draft) from `data/history/drafts.json`,
  which lists a source for each draft.
- `gen_city.py` builds `city.html` (a made-up 2031 draft for a city you name) from the 2030 board. Run it after `gen_boards.py`.

## Monthly refresh

A scheduled task runs on the 1st of each month. It researches changes, tests them in a scratch
copy, and reports. Nothing goes live until Andrew replies OK. Then it applies the changes, runs
the steps above (plus the salary and note steps below when needed), checks the build, and pushes.

## Salaries

Spotrac's team cap tables can't be pulled with a plain web lookup, so they're read in a browser and
saved as text, one block per team and season (see `research/spotrac_caps_2026-12-23.txt`).

```
python3 salaries.py research/spotrac_caps_<date>.txt
```

This writes `salaries.json`: each player's cap hit per season as a share of that season's cap.
The model shows the share for the draft season. Past a player's contract or the data, it uses her
last known share and marks it as an estimate. Draftees use the 2026 rookie scale, and anyone
unknown gets the minimum (3.9%).

## Most typical run

The 2029 and 2030 boards show one free-agency run. `typical.py` scores all 1,000 runs by how common
their landings are and reports the best seed.

```
python3 typical.py 1000
```

To switch, set `free_agency.seed` in `controls.json`, rerun `runs.py` and `gen_boards.py`, and
rewrite any team notes that break (see below). Switching reshuffles free agency, so ask first.

## Team notes

`notes/<year>.json` holds one short note per team. Each note should name that team's best exposed
player (highest value among likely players not suggested) and its fifth protection (lowest value
among suggested players). After any change, check every team against the new board and rewrite the
notes that no longer match. Plain words, no em dashes.

## Files

| File | What it is |
|---|---|
| `model.py` | The model. Builds the board for any target year. |
| `controls.json` | Every setting: re-signing rates, age curve, tier weights, free-agency rules, seed. |
| `updates.json` | Confirmed changes since 2 Aug 2026, each with a source: contracts, teams, draft order, the 2027 and 2028 draft classes, tiers, retirements, and `new_players` (players missing from the August data). |
| `signals.json` / `signal_updates.json` | Per-player adjustments, and the reviewed overrides. |
| `moves_2026.json` | The 2026 free-agency guesses from the original board. Skipped for anyone signed past 2026, and for stars, starters and cored players. |
| `teams.json` | Team direction (contender, rising, middle, rebuilding) used in free agency. |
| `salaries.py` / `salaries.json` | Cap tables to salary shares (see above). |
| `runs.py` / `odds/` | The 1,000-run odds and their write-up. |
| `typical.py` | Finds the most typical run. |
| `drafts/` | Resolved expansion drafts. Each one carries into the next board by player name. `2029.json` is the computer's draft (model protections, then the likely pick per team) and should be replaced by the group's picks once the 2029 draft is played; then rewrite the 2030 notes. |
| `projections.py` / `data/stats/season_per36.csv` | Season preview: projected Game Score per 36 for each board player's first season (box scores 2022-2026, age steps, tier typical for players with no minutes). Writes `projections.json`, which `gen_boards.py` puts on the boards. |
| `gen_real.py` / `data/2024/`, `data/2026/` | The playable real-draft boards (2024 Golden State, 2026 Portland and Toronto): 2025 stats, ESPN rights lists with Kevin Pelton's predicted protections, and the 22 real picks. |
| `gen_resolution.py` | Builds a results board from a draft export, and saves the resolved picks. |
| `notes/` | Team notes shown on each board. |
| `build_players.py` | Builds `players.json` and the 2028 test baseline from `data/`. |
| `validate.py` | Sanity checks on `players.json`. |
| `extract_boards.py` | Pulls the data back out of a finished board page. |
| `data/` | Player data as of 2 Aug 2026, the 2028 draft class, and the 2028 draft session. |
| `research/` | Research behind the data: re-signing history, contracts, tiers, prospects, transactions, Spotrac cap tables. |

## Rules the model applies

- Stars, starters and cored players never move on a random free-agent draw.
- From 2027 on, only a player with six or fewer years of service can be cored (2026 CBA).
- The "likely pick" uses the expansion team's view: rights it takes over count as controlled, and a
  big salary lowers the score by up to a quarter (judgment, not backtested).

## Results board for a new draft

After a group finishes a draft on a protection board, export the draft results (the text or the
link) to a file, then:

```
python3 gen_resolution.py results.txt
```

This writes `resolution-board-<year>.html` in the repo root: the picks everyone agreed on, the
splits, and a live roster readout. Once the group settles it there and exports the canonical roster:

```
python3 gen_resolution.py --save-draft resolved.txt
```

That writes `drafts/<year>.json`, which the next board picks up (see below).

## Adding a draft

After a group resolves a draft, save the picks as `drafts/<year>.json` in the same shape as
`drafts/2028.json`, then rerun `runs.py` and `gen_boards.py`. The next board picks it up.

## Adding a missing player

Add an entry to `new_players` in `updates.json` with name, position, birth year, team, tier,
contract end year, service years, rights after the deal, a short note and a source. See Jovana
Nogic for the shape.
