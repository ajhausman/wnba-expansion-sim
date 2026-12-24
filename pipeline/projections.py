"""Season preview numbers for the boards.
For each board year Y (first season of that expansion team), every board player gets a projected
Game Score per 36 minutes: seasons through 2026 blended 0.6/0.3/0.1 (newest first, short seasons count less),
then one age step per season from 2027 to Y. Players with no WNBA minutes get the typical value for their tier.
Source: data/stats/season_per36.csv (ESPN box scores via sportsdataverse, regular season, 2022-2026; Game Score
per 36 pulled toward bench level when minutes are few). Tested in backtest/preview.py: typical miss about
5 wins a season across 2024-2026, against about 7 for guessing .500.
Usage (from pipeline/): python3 -I projections.py  -> projections.json"""
import csv, json, os, statistics, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import model
n = lambda s: unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower().strip()
LAST = 2026
def age_step(age): return 0.6 if age <= 24 else 0.3 if age <= 26 else 0.0 if age <= 29 else -0.4 if age <= 32 else -0.8
S = {}
for r in csv.DictReader(open(os.path.join(HERE, 'data', 'stats', 'season_per36.csv'))):
    S.setdefault(n(r['player']), {})[int(r['season'])] = (float(r['minutes']), float(r['gmsc_per36']))
def base(k):
    h = S.get(k, {}); W = {LAST: 0.6, LAST - 1: 0.3, LAST - 2: 0.1}; num = den = 0
    for y, w in W.items():
        if y in h: ww = w * min(1, h[y][0] / 400); num += ww * h[y][1]; den += ww
    return num / den if den else None
out = {}
for Y in (2028, 2029, 2030):
    rows = [r for ps in model.build(Y).values() for r in ps]
    tiers = {}
    for r in rows:
        b = base(n(r['name']))
        if b is not None: tiers.setdefault(r['tier'], []).append(b)
    med = {t: statistics.median(v) for t, v in tiers.items()}
    proj = {}
    for r in rows:
        b = base(n(r['name'])); born = Y - r['age']
        if b is None: v = med.get(r['tier'], 6.0)
        else: v = b + sum(age_step(y - born) for y in range(LAST + 1, Y + 1))
        proj[r['name']] = round(v, 1)
    out[str(Y)] = proj
    print(Y, len(proj), 'players; tier typical values', {t: round(v, 1) for t, v in sorted(med.items())})
json.dump({'note': 'Projected Game Score per 36 for the first season after each expansion draft. See projections.py.',
           'slope': 0.018, 'games': 44, 'minutes': [30]*5 + [18]*3 + [10]*2, 'players': out},
          open(os.path.join(HERE, 'projections.json'), 'w'), indent=0)
