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
python3 gen_boards.py .. ..
```

`test_model.py` checks the model still reproduces the original 2028 board (220 players, exact).
`gen_boards.py` uses the boards in the repo root as templates and rewrites them in place.

## Files

| File | What it is |
|---|---|
| `model.py` | The model. Builds the board for any target year. |
| `controls.json` | Every setting: re-signing rates, age curve, tier weights, free-agency rules. |
| `updates.json` | Confirmed changes since 2 Aug 2026: contracts, draft order, tiers, retirements. Each has a source. |
| `signals.json` / `signal_updates.json` | Per-player adjustments, and the reviewed overrides. |
| `moves_2026.json` | The 2026 free-agency moves from the original board, kept so 2028 reproduces. |
| `teams.json` | Team direction (contender, rising, middle, rebuilding) used in free agency. |
| `drafts/` | Resolved expansion drafts. Each one carries into the next board. |
| `notes/` | Team notes shown on each board. |
| `build_players.py` | Builds `players.json` and the 2028 test baseline from `data/`. |
| `validate.py` | Sanity checks on `players.json`. |
| `extract_boards.py` | Pulls the data back out of a finished board page. |
| `data/` | Player data as of 2 Aug 2026, the 2028 draft class, and the 2028 draft session. |
| `research/` | December 2026 research: re-signing history, contracts, tiers, prospects, transactions. |

## Adding a draft

After a group resolves a draft, save the picks as `drafts/<year>.json` in the same shape as
`drafts/2028.json`, then rerun `gen_boards.py`. The next board picks it up.
