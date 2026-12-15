"""Validate players.json. Usage: python3 -I validate.py players.json controls.json"""
import json, sys
P = json.load(open(sys.argv[1]))["players"]; C = json.load(open(sys.argv[2]))
TEAMS = {"Atlanta","Chicago","Dallas","Golden State","Houston","Indiana","Las Vegas","Los Angeles",
         "Minnesota","New York","Phoenix","Portland","Seattle","Toronto","Washington","Cleveland"}
err = []
names = [p["name"] for p in P]
for n in {n for n in names if names.count(n) > 1}: err.append(f"duplicate name: {n}")
for p in P:
    n = p["name"]
    if p["team_2026_08_02"] not in TEAMS: err.append(f"{n}: bad team {p['team_2026_08_02']}")
    if p["tier"] not in C["value"]["tier_weight"]: err.append(f"{n}: bad tier")
    if not 1984 <= p["birth_year"] <= 2008: err.append(f"{n}: birth year {p['birth_year']}")
    if p["thru_year"] is not None and not 2026 <= p["thru_year"] <= 2032: err.append(f"{n}: thru {p['thru_year']}")
    if p["projected_draftee"] and p["service_years"] != 0: err.append(f"{n}: draftee with service")
    if p["cored"] and p["service_years"] < 4: err.append(f"{n}: cored with <4 service years")
    if p["team_2026_08_02"] == "Cleveland" and not p["projected_draftee"]: err.append(f"{n}: Cleveland in Aug 2026")
print(f"{len(P)} players, {len(err)} problems"); [print(" -", e) for e in err]
sys.exit(1 if err else 0)
