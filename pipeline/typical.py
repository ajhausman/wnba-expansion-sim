"""Pick the most typical free-agency seed: the run whose landings are the most common ones across all runs.
Score per seed = mean over players of how often (across all runs) she lands where this run puts her, on the
2029 and 2030 boards together. Usage: python3 typical.py [n_runs]"""
import collections, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model
n = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
seeds = list(range(1, n + 1)) + [model.C["free_agency"]["seed"]]
land = {}; freq = {Y: collections.defaultdict(collections.Counter) for Y in (2029, 2030)}
for s in seeds:
    for Y in (2029, 2030):
        d = model.build(Y, seed=s)
        land[(s, Y)] = {p["name"]: t for t, ps in d.items() for p in ps}
        if s != seeds[-1]:
            for k, t in land[(s, Y)].items():
                freq[Y][k][t] += 1
score = {s: sum(freq[Y][k][t] / n for Y in (2029, 2030) for k, t in land[(s, Y)].items()) /
         sum(len(land[(s, Y)]) for Y in (2029, 2030)) for s in seeds}
best = max(seeds[:-1], key=score.get)
cur = seeds[-1]
print(f"current seed {cur}: {score[cur]:.3f}; most typical seed {best}: {score[best]:.3f}; "
      f"current ranks {sorted(score.values(), reverse=True).index(score[cur]) + 1} of {len(seeds)}")
json.dump({"best": best, "score": score[best], "current": cur, "current_score": score[cur]}, open("odds/typical.json", "w"))
