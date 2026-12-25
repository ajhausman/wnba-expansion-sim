"""Build history.html: every WNBA expansion draft, who each new team took, and how its first season went.
Data: data/history/drafts.json (each draft lists its sources). Run: python3 -I gen_history.py .."""
import json, re, sys
from pathlib import Path
ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "..")
HERE = Path(__file__).resolve().parent

def esc(s): return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")

def main():
    D = json.load(open(HERE / "data/history/drafts.json", encoding="utf-8"))
    rows, wins, games, made = [], 0, 0, 0
    for d in D:
        for t in d["teams"]:
            rec, po = d["records"][t]; w, l = map(int, rec.split("-"))
            wins += w; games += w + l; made += po
            n = sum(1 for p in d["picks"] if p["team"] == t)
            rows.append(f'<tr><td>{d["year"]}</td><td><a href="#d{d["year"]}">{esc(t)}</a></td><td class="num">{n}</td>'
                        f'<td class="num">{rec}</td><td>{"Yes" if po else "No"}</td></tr>')
    nteams = len(rows)
    allrec = [(int(r.split("-")[0]) / sum(map(int, r.split("-"))), t, r, d["season"]) for d in D for t in d["teams"] for r in [d["records"][t][0]]]
    best, worst = max(allrec), min(allrec)
    facts = [f"{nteams} new teams since 1998. {made} made the playoffs in year one.",
             f"Together they won {wins / games * 100:.0f}% of their first-season games.",
             f"Best start: {best[1]}, {best[2]} in {best[3]}. Worst: {worst[1]}, {worst[2]} in {worst[3]}."]
    cards = []
    for d in D:
        multi = len(d["teams"]) > 1
        prot = f'{d["protect"]} protected per team.' if d["protect"] else "Protection count not listed in the source."
        recs = " ".join(f'{esc(t)} went {d["records"][t][0]}{" and made the playoffs" if d["records"][t][1] else ""} in {d["season"]}.' for t in d["teams"])
        body = "".join(f'<tr>{"<td>" + str(p["pick"]) + "</td>" if "pick" in p else ""}{"<td>" + esc(p["team"]) + "</td>" if multi else ""}'
                       f'<td>{esc(p["player"])}</td><td>{esc(p["from"])}</td></tr>' for p in d["picks"])
        head = ("<th scope=\"col\">Pick</th>" if "pick" in d["picks"][0] else "") + ("<th scope=\"col\">New team</th>" if multi else "")
        replay = f'<p><a class="play" href="{d["replay"]}">Replay this draft</a></p>' if d.get("replay") else ""
        src = " ".join(f'<a href="{esc(u)}">{esc(u.split("/")[2])}</a>' for u in d["src"])
        cards.append(f'''<section class="yr" id="d{d["year"]}"><h3>{d["year"]}: {esc(" and ".join(d["teams"]))}</h3>
<p class="meta">{esc(prot)} {esc(d["note"])}</p><p>{recs}</p>
<div class="scroll" tabindex="0" role="region" aria-label="{d["year"]} picks"><table><thead><tr>{head}<th scope="col">Player</th><th scope="col">From</th></tr></thead><tbody>{body}</tbody></table></div>
{replay}<p class="meta">Sources: {src}</p></section>''')
    hind = ""
    hp = HERE / "data/history/hindsight.json"
    if hp.exists():
        H = json.load(open(hp, encoding="utf-8")); parts = []
        def who(l): return "<br>".join(f'{esc(x["name"])} <span class="meta">{x["minutes"]} min, {x["prod"]:.0f}</span>' if x["minutes"] else f'{esc(x["name"])} <span class="meta">did not play</span>' for x in l)
        for y, h in H.items():
            body = "".join(f'<tr><td>{esc(r["team"])}</td><td>{who(r["real"])}</td><td>{who(r["model"])}</td>'
                           f'<td>{"Real pick" if r["edge"] == "real" else "Model" if r["edge"] == "model" else "Same"}</td></tr>' for r in h["rows"])
            parts.append(f'''<h3>{y} draft, judged on the {h["season"]} season</h3>
<p>The real picks put up <b>{h["real_total"]}</b> in total production. The model's picks would have put up <b>{h["model_total"]}</b>.
The real pick did better at {h["real_wins"]} teams, the model at {h["model_wins"]}, and they took the same player {h["same"]} of {h["picks"]} times.
{h["real_played"]} of the {h["picks"]} real picks played in the WNBA that season, against {h["model_played"]} of the model's.</p>
<div class="scroll" tabindex="0" role="region" aria-label="{y} hindsight"><table><thead><tr><th scope="col">Lost by</th><th scope="col">Real pick</th><th scope="col">Model's pick</th><th scope="col">Better</th></tr></thead><tbody>{body}</tbody></table></div>''')
        hind = ('<h2 id="hindsight">Hindsight: real picks vs the model</h2><p class="small">Who each new team really took, against who the model would have taken from the same team, '
                'by how they played the next season. Production is Game Score per 36 minutes times minutes played, divided by 36: a box-score total that rewards playing a lot and playing well. '
                'One catch: the real picks played for a new team that needed bodies, so they likely got more minutes than they would have elsewhere.</p>' + "".join(parts))
    idx = (ROOT / "index.html").read_text(encoding="utf-8")
    style = re.search(r"<style>.*?</style>", idx, re.S).group(0)
    page = TEMPLATE.replace("/*STYLE*/", style).replace("/*ROWS*/", "".join(rows)).replace("/*FACTS*/", "".join(f"<li>{esc(f)}</li>" for f in facts)).replace("/*CARDS*/", "\n".join(cards)).replace("/*HIND*/", hind)
    assert "\u2014" not in page
    (ROOT / "history.html").write_text(page, encoding="utf-8")
    print("history.html:", len(D), "drafts,", sum(len(d["picks"]) for d in D), "picks")

TEMPLATE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="dark light">
<link rel="manifest" href="manifest.webmanifest"><meta name="theme-color" content="#0f1115"><link rel="apple-touch-icon" href="icon-180.png">
<title>Expansion draft history - WNBA Expansion Draft Simulator</title>
<meta name="description" content="Every WNBA expansion draft since 1998: who each new team took and how its first season went.">
/*STYLE*/
<style>
table{width:100%;border-collapse:collapse;font-size:14.5px}
th,td{text-align:left;padding:7px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--dim);font-weight:600;font-size:13px}td.num{text-align:right}
.scroll{overflow-x:auto}
.yr{background:var(--card);border:1px solid var(--line);border-left:5px solid var(--c-replay);border-radius:11px;padding:16px 20px;margin:0 0 14px}
.yr h3{margin:0 0 6px;font-size:19px;color:var(--c-replay)}
.meta{color:var(--dim);font-size:13.5px}
main a{color:var(--accent)}
</style>
</head><body><main class="wrap">
<p class="small"><a href="./">Home</a></p>
<header class="hero">
<h1>Expansion draft history</h1>
<p class="lede">Every WNBA expansion draft since 1998: who each new team took, and how year one went.</p>
</header>
<h2>Quick facts</h2>
<ul>/*FACTS*/</ul>
<h2>First seasons</h2>
<div class="scroll" tabindex="0" role="region" aria-label="First seasons"><table><thead><tr><th scope="col">Draft</th><th scope="col">New team</th><th scope="col">Players taken</th><th scope="col">Year-one record</th><th scope="col">Playoffs</th></tr></thead>
<tbody>/*ROWS*/</tbody></table></div>
/*HIND*/
<h2>Every draft</h2>
/*CARDS*/
<footer>Picks come from Wikipedia's WNBA expansion draft page, and for 2024 and 2026 from the teams' and league's own announcements. Records come from each season's standings. Players a team got outside the draft (allocations) aren't listed. <a href="how-it-works.html">How the model works</a></footer>
</main>
<script>if ('serviceWorker' in navigator) addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {}));</script>
</body></html>
"""

if __name__ == "__main__":
    main()
