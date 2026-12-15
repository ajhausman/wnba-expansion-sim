"""Rebuild data from the published WNBA sim boards.
Usage: python3 -I extract_boards.py <repo_dir> <out_dir>
Reads protection-board-20XX.html and resolution-board-2028.html, pulls the
embedded JS literals (DATA, NOTES, EMPTY, CTX) and writes CSV/JSON."""
import re, json, sys, os, csv
src, out = sys.argv[1], sys.argv[2]
dec = json.JSONDecoder()
COLS = ["team","name","pos","age","birth_year","tier","thru","p_roster","value","conf",
        "svc","cored","draftee","fa","likely","suggest","note"]
def consts(path):
    s = open(path).read(); s = s[s.find("<script>"):]
    got = {}
    for m in re.finditer(r"\b([A-Z][A-Z_0-9]*)\s*=\s*(?=[\[{\"0-9])", s):
        try: v, _ = dec.raw_decode(s, m.end())
        except Exception: continue
        got.setdefault(m.group(1), v)
    return got
os.makedirs(out, exist_ok=True)
for y in (2028, 2029, 2030):
    c = consts(os.path.join(src, f"protection-board-{y}.html"))
    with open(os.path.join(out, f"board_{y}.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(COLS)
        for t, ps in c["DATA"].items():
            for p in ps:
                w.writerow([p["team"], p["name"], p["pos"], p["age"], y - p["age"], p["tier"],
                            p["thru"], p["final"], p["value"], p["conf"], p["svc"],
                            int(p["cored"]), int(p["draftee"]), int(p["fa"]),
                            int(p["likely"]), int(p["suggest"]), p["note"]])
    json.dump({"year": y, "prot": c["PROT"], "expansion": c["EXPANSION"],
               "placeholder_teams": c["EMPTY"], "team_notes": c["NOTES"]},
              open(os.path.join(out, f"board_{y}_meta.json"), "w"), indent=1, ensure_ascii=False)
r = consts(os.path.join(src, "resolution-board-2028.html"))["CTX"]
json.dump(r, open(os.path.join(out, "resolution_2028_session.json"), "w"), indent=1, ensure_ascii=False)
