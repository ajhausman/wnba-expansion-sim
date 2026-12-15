"""Baseline test: the model must reproduce the shipped 2028 board with the shipped rule (cored_only).
Usage: python3 -I test_model.py"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model
base = {r["name"]: r for r in json.load(open(os.path.join(model.HERE, "baseline_2028.json")))["rows"]}
d = model.build(2028, "cored_only", legacy=True)
rows = {r["name"]: r for ps in d.values() for r in ps}
fails = []
for n, b in base.items():
    r = rows.get(n)
    if r is None: fails.append(f"{n}: missing"); continue
    if r["team"] != b["board_team"]: fails.append(f"{n}: team {r['team']} vs {b['board_team']}")
    if abs(r["final"] - b["p_roster"]) > 0.001: fails.append(f"{n}: P {r['final']} vs {b['p_roster']}")
    if abs(r["value"] - b["value"]) > 0.15: fails.append(f"{n}: value {r['value']} vs {b['value']}")
    if r["likely"] != b["likely"]: fails.append(f"{n}: likely")
    if r["suggest"] != b["suggest"]: fails.append(f"{n}: suggest")
extra = set(rows) - set(base)
if extra: fails.append(f"unexpected players: {sorted(extra)}")
print(f"{len(base)} players checked, {len(fails)} failures"); [print(" -", f) for f in fails[:40]]
sys.exit(1 if fails else 0)
