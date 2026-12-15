"""Step 1: build players.json (inputs only, real teams as of 2 Aug 2026) and controls.json.
Usage: python3 -I build_players.py players_2028.csv draftees_2028_class.csv out_dir"""
import csv, json, re, sys, os
p28, dr28, out = sys.argv[1:4]
TEAMS = ["Atlanta","Chicago","Connecticut","Dallas","Golden State","Houston","Indiana","Las Vegas",
         "Los Angeles","Minnesota","New York","Phoenix","Portland","Seattle","Toronto","Washington"]
def parse_thru(t):
    m = re.fullmatch(r"(\d{4})", t)
    if m: return int(m.group(1)), True
    m = re.match(r"(\d{4})", t)
    return (int(m.group(1)) if m else None), False
players, base = [], []
for src, cls in ((p28, None), (dr28, 2028)):
    for r in csv.DictReader(open(src)):
        fa = r["fa"] == "1"; draftee = r["draftee"] == "1"
        team = r["team"]
        if fa:
            m = re.match(r"Left (.+?) in free agency", r["note"])
            team = m.group(1)
        if draftee:
            m = re.search(r"(\d{4}) draft, pick (\d+)", r["note"])
            dclass, pick = int(m.group(1)), int(m.group(2))
        ty, firm = parse_thru(r["thru"])
        players.append({
            "name": r["name"], "pos": r["pos"], "birth_year": int(r["birth_year"]),
            "team_2026_08_02": team, "tier": r["tier"],
            "thru_raw": r["thru"], "thru_year": ty, "thru_confirmed": firm,
            "service_years": int(r["svc"]), "cored": r["cored"] == "1",
            "projected_draftee": ({"class": dclass, "pick": pick, "pick_owner": r["team"]} if draftee else None),
            "confidence": r["conf"], "note": r["note"],
            "free_agent_after_2026": fa,
        })
        if cls is None:
            base.append({"name": r["name"], "board_team": r["team"], "p_roster": float(r["p_roster"]),
                         "value": float(r["value"]), "likely": r["likely"] == "1", "suggest": r["suggest"] == "1"})
json.dump({"data_as_of": "2026-08-02", "players": players}, open(os.path.join(out, "players.json"), "w"), indent=1, ensure_ascii=False)
json.dump({"board": 2028, "source": "protection-board-2028.html, commit 3953702", "rows": base},
          open(os.path.join(out, "baseline_2028.json"), "w"), indent=1, ensure_ascii=False)
