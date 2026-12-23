"""Item 7: run the 2029 and 2030 boards many times with different free-agency draws.
For each player: how often she lands on each team, is protected (model suggestion), is exposed (likely but not
suggested), and is the model's likely pick. Writes odds/<year>.json. Usage: python3 runs.py [n_runs]"""
import collections, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model

def run(Y, n):
    team = collections.defaultdict(collections.Counter)
    prot, expo, pick, likely = (collections.Counter() for _ in range(4))
    nlikely = collections.defaultdict(list)
    for s in range(1, n + 1):
        d = model.build(Y, seed=s)
        for t, ps in d.items():
            nlikely[t].append(sum(p["likely"] for p in ps))
            ex = [p for p in ps if p["likely"] and not p["suggest"]]
            top = max(ex, key=lambda p: p.get("pick", p["value"]))["name"] if ex else None
            for p in ps:
                k = p["name"]; team[k][t] += 1
                likely[k] += p["likely"]; prot[k] += p["suggest"]
                expo[k] += p["likely"] and not p["suggest"]; pick[k] += k == top
    default = model.build(Y)
    out = {"runs": n, "players": {}, "teams": {}}
    for t, ps in default.items():
        for p in ps:
            k = p["name"]; c = team[k]
            out["players"][k] = {"board_team": t, "same_team": round(c[t] / n, 3),
                                 "other_teams": {x: round(v / n, 3) for x, v in c.most_common(4) if x != t},
                                 "likely": round(likely[k] / n, 3), "protected": round(prot[k] / n, 3),
                                 "exposed": round(expo[k] / n, 3), "likely_pick": round(pick[k] / n, 3)}
    for t, v in nlikely.items():
        v = sorted(v); out["teams"][t] = {"likely_players_min": v[0], "median": v[len(v) // 2], "max": v[-1],
                                          "board": sum(p["likely"] for p in default.get(t, []))}
    os.makedirs("odds", exist_ok=True)
    json.dump(out, open(f"odds/{Y}.json", "w"), indent=1, ensure_ascii=False)
    return out

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    for Y in (2029, 2030):
        o = run(Y, n)
        P = o["players"]
        moved = sum(1 for p in P.values() if p["same_team"] < 0.5)
        print(Y, f"{len(P)} players; {moved} land on their board team in under half the runs")
