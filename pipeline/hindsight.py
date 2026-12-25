"""Hindsight check for the real 2024 and 2026 expansion drafts.
For each team that lost players, compares who the new team really took with who the model would have taken
(its top open players by pick score behind its own protections), using how they played in the first season
after the draft. Production = Game Score per 36 x minutes / 36 (a box-score total), from data/stats/season_per36.csv.
Reads the replay boards, so run it after gen_real.py:  python3 -I hindsight.py ..  -> data/history/hindsight.json"""
import csv, json, sys, unicodedata, re
from pathlib import Path
ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "..")
HERE = Path(__file__).resolve().parent
SEASON = {2024: 2025, 2026: 2026}

def norm(s):
    s = unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z ]", "", s).strip()

def const(s, k):
    i = s.index("=", s.index(k)) + 1
    while s[i] == " ": i += 1
    return json.JSONDecoder().raw_decode(s[i:])[0]

def main():
    stats = {}
    for r in csv.DictReader(open(HERE / "data/stats/season_per36.csv", encoding="utf-8")):
        k = (int(r["season"]), norm(r["player"]))
        m, g = float(r["minutes"]), float(r["gmsc_per36"])
        a = stats.setdefault(k, [0, 0.0, 0]); a[0] += m; a[1] += g * m / 36; a[2] += int(r["games"])
    out = {}
    for d, season in SEASON.items():
        s = (ROOT / f"protection-board-{d}.html").read_text(encoding="utf-8")
        data, real = const(s, "const DATA = "), const(s, "const REAL = ")
        def line(name):
            m, prod, g = stats.get((season, norm(name)), [0, 0.0, 0])
            return {"name": name, "games": g, "minutes": round(m), "prod": round(prod, 1), "per36": round(prod * 36 / m, 1) if m else None}
        teams = {}
        for r in real: teams.setdefault(r["team"], []).append(r["name"])
        rows, tot_r, tot_m, played_r, played_m, same = [], 0, 0, 0, 0, 0
        for t, took in sorted(teams.items()):
            open_ = sorted((p for p in data[t] if not p.get("suggest") and p.get("likely")), key=lambda p: -(p.get("pick") or p["value"]))
            model = [p["name"] for p in open_[:len(took)]]
            R, M = [line(n) for n in took], [line(n) for n in model]
            same += len(set(took) & set(model))
            pr, pm = sum(x["prod"] for x in R), sum(x["prod"] for x in M)
            tot_r += pr; tot_m += pm; played_r += sum(x["minutes"] > 0 for x in R); played_m += sum(x["minutes"] > 0 for x in M)
            rows.append({"team": t, "real": R, "model": M, "edge": "real" if pr > pm + 0.5 else "model" if pm > pr + 0.5 else "tie"})
        out[d] = {"season": season, "rows": rows, "real_total": round(tot_r), "model_total": round(tot_m),
                  "real_played": played_r, "model_played": played_m, "picks": len(real), "same": same,
                  "real_wins": sum(r["edge"] == "real" for r in rows), "model_wins": sum(r["edge"] == "model" for r in rows)}
        print(d, {k: v for k, v in out[d].items() if k != "rows"})
    json.dump(out, open(HERE / "data/history/hindsight.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
