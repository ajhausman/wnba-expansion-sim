"""Item 8a: turn the Spotrac cap tables (research/spotrac_caps_*.txt) into salaries.json:
each player's cap hit per season as a share of that season's cap. Caps: 2026 $7.0M (league),
2027 and 2028 from Spotrac's own totals (allocations + space on teams with a real space figure)."""
import collections, json, os, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "research", "spotrac_caps_2026-12-23.txt")
norm = lambda s: unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().replace("-", " ").strip()
ALIAS = {"azura stevens": "azura stevens", "xu han": "han xu", "justine pissot": "justine pissott",
         "anastasiia kosu": "anastasiia olairi kosu", "skylar diggins": "skylar diggins", "awa fam thiam": "awa fam", "flau'jae johnson": "flaujae johnson"}
caps = collections.defaultdict(collections.Counter); sal = collections.defaultdict(dict); team = {}
season = t = None
for line in open(src, encoding="utf-8"):
    line = line.rstrip("\n")
    if not line or line.startswith("# "):
        continue
    if line.startswith("#"):
        season, t, alloc, space = line[1:].split(","); season = int(season)
        if int(space) > 0:
            caps[season][int(alloc) + int(space)] += 1
        continue
    sec, name, kind, hit = line.split("|")
    if not hit.isdigit():
        continue
    k = norm(name); k = ALIAS.get(k, k)
    sal[k][season] = int(hit); team[(k, season)] = t
CAP = {2026: 7_000_000}
for y, c in caps.items():
    if y != 2026:
        CAP[y] = c.most_common(1)[0][0]
out = {"_source": os.path.basename(src) + " (Spotrac, read 2026-12-23)", "cap": CAP, "players": {}}
for k, d in sal.items():
    out["players"][k] = {str(y): round(100 * v / CAP[y], 1) for y, v in sorted(d.items())}
json.dump(out, open(os.path.join(HERE, "salaries.json"), "w"), indent=1, ensure_ascii=False)
print("caps", CAP, "players", len(out["players"]))
