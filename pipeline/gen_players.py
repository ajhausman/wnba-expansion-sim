"""Build players.html (search any player, see her outlook in 2028, 2029 and 2030) and data.html
(spreadsheet downloads of every board plus a list of notable numbers for articles).

Reads the data baked into the three future boards, so run it after gen_boards.py:
    python3 -I gen_players.py ..
"""
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_teams import const, YEARS, NAMES

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "..")


def strength(rows, minutes):
    top = sorted((p.get("proj") if p.get("proj") is not None else 6 for p in rows), reverse=True)[:10]
    top += [6] * (10 - len(top))
    return sum(m * v / 36 for m, v in zip(minutes, top))


def load():
    boards = {}
    for y in YEARS:
        s = (ROOT / f"protection-board-{y}.html").read_text(encoding="utf-8")
        boards[y] = (const(s, "const DATA"), const(s, "const PREVIEW"), const(s, "EXPANSION"))
    return boards


def status_rows(data):
    """Per player: status on the model's board (protected / likely loss / at risk / free agent)."""
    out = []
    for t, rows in data.items():
        prot = sorted((p for p in rows if p.get("suggest")), key=lambda p: -p["value"])
        open_ = sorted((p for p in rows if not p.get("suggest") and not p.get("ufa")),
                       key=lambda p: -(p["pick"] if p.get("pick") is not None else p["value"]))
        for p in rows:
            if p.get("suggest"):
                st, rank = "Protected", prot.index(p) + 1
            elif p.get("ufa"):
                st, rank = "Free agent", None
            else:
                rank = open_.index(p) + 1
                st = "Likely loss" if rank == 1 else "Open"
            odds = p.get("odds") or {}
            out.append({"team": t, "name": p["name"], "pos": p.get("pos") or "", "age": p["age"], "tier": p["tier"],
                        "value": p["value"], "pick": p.get("pick"), "pay": p.get("sal"), "thru": p.get("thru"),
                        "status": st, "rank": rank, "proj": p.get("proj"), "likely": p.get("likely"),
                        "prot_odds": odds.get("prot"), "pick_odds": odds.get("pick"), "note": p.get("note") or ""})
    return out


def facts(y, data, preview, exp, rows):
    f = []
    prot = [r for r in rows if r["status"] == "Protected"]
    loss = [r for r in rows if r["status"] == "Likely loss"]
    if prot:
        o = max(prot, key=lambda r: r["age"])
        f.append(f"Oldest player the model protects: {o['name']} ({o['team']}), {o['age']}.")
    if loss:
        b = max(loss, key=lambda r: r["value"])
        f.append(f"Best likely loss: {b['name']} ({b['team']}), value {b['value']:.1f}.")
        yg = min(loss, key=lambda r: r["age"])
        f.append(f"Youngest likely loss: {yg['name']} ({yg['team']}), {yg['age']}.")
        stars = [r for r in loss if r["tier"] == "STAR"]
        f.append(f"Teams set to lose a Star: {len(stars)}" + (f" ({', '.join(r['team'] for r in stars)})." if stars else "."))
        pay = sum(r["pay"] or 0 for r in loss)
        f.append(f"Pay of the model's {len(loss)} likely picks: {pay:.0f}% of the cap.")
        # projected record if the new team took every likely loss
        avg = sum(strength([p for p in rs if p.get("likely")], preview["minutes"]) for rs in data.values() if len(rs) >= 5) \
            / sum(1 for rs in data.values() if len(rs) >= 5)
        names = {r["name"] for r in loss}
        mine = [p for rs in data.values() for p in rs if p["name"] in names]
        pct = max(0.05, min(0.95, 0.5 + preview["slope"] * (strength(mine, preview["minutes"]) - avg)))
        w = round(pct * preview["games"])
        f.append(f"{NAMES[y]} with every likely loss: about {w}-{preview['games'] - w} in year one.")
    fa = [r for r in rows if r["status"] == "Free agent" and r["likely"]]
    if fa:
        b = max(fa, key=lambda r: r["value"])
        f.append(f"Best free agent left open (the one PUFA pick): {b['name']} ({b['team']}), value {b['value']:.1f}.")
    young = [r for r in rows if r["status"] == "Open" and r["age"] <= 24]
    if young:
        b = max(young, key=lambda r: r["value"])
        f.append(f"Best open player 24 or younger who isn't the likely pick: {b['name']} ({b['team']}), {b['age']}.")
    return f


def main():
    boards = load()
    per = {y: status_rows(boards[y][0]) for y in YEARS}
    allfacts = {y: facts(y, boards[y][0], boards[y][1], boards[y][2], per[y]) for y in YEARS}
    players = {}
    for y in YEARS:
        for r in per[y]:
            players.setdefault(r["name"], {})[y] = [r["team"], r["pos"], r["age"], r["tier"], round(r["value"], 1),
                                                    r["status"], r["rank"], r["pay"], r["prot_odds"], r["pick_odds"]]
    idx = (ROOT / "index.html").read_text(encoding="utf-8")
    style = re.search(r"<style>.*?</style>", idx, re.S).group(0)
    names = json.dumps(NAMES)
    p1 = PLAYERS.replace("/*STYLE*/", style).replace("/*DATA*/",
        "const P = " + json.dumps(players, separators=(",", ":")) + ";\nconst NAMES = " + names + ";\n")
    p2 = DATAPAGE.replace("/*STYLE*/", style).replace("/*DATA*/",
        "const ROWS = " + json.dumps(per, separators=(",", ":")) + ";\nconst FACTS = " + json.dumps(allfacts) +
        ";\nconst NAMES = " + names + ";\n")
    for name, page in (("players.html", p1), ("data.html", p2)):
        assert "\u2014" not in page, name
        (ROOT / name).write_text(page, encoding="utf-8")
    print("players.html:", len(players), "players; data.html:", sum(len(v) for v in per.values()), "rows")


HEAD = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="dark light">
<link rel="manifest" href="manifest.webmanifest"><meta name="theme-color" content="#0f1115"><link rel="apple-touch-icon" href="icon-180.png">
"""
CSS = """<style>
table{width:100%;border-collapse:collapse;font-size:14.5px}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--dim);font-weight:600;font-size:13px}
.scroll{overflow-x:auto}
.yr{background:var(--card);border:1px solid var(--line);border-radius:11px;padding:16px 20px;margin:0 0 14px}
.yr h3{margin:0 0 6px;font-size:19px}
.st{font-weight:700}.st-p{color:var(--good)}.st-l{color:var(--warn)}
.meta{color:var(--dim);font-size:13.5px}
input[type=search]{width:100%;max-width:420px;padding:10px 12px;font-size:16px;border-radius:9px;border:1px solid var(--line);background:var(--card);color:var(--ink)}
button.dl{padding:9px 14px;border-radius:9px;border:1px solid var(--accent);background:transparent;color:var(--accent);font-size:15px;cursor:pointer;margin:0 8px 8px 0}
button.dl:hover{background:var(--accent);color:var(--bg)}
.hits a{display:inline-block;margin:6px 10px 0 0;color:var(--accent)}
</style>
"""
SW = "if ('serviceWorker' in navigator) addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {}));\n"

PLAYERS = HEAD + """<title>Player outlook - WNBA Expansion Draft Simulator</title>
<meta name="description" content="Search any WNBA player: protected or exposed in the 2028, 2029 and 2030 expansion drafts.">
/*STYLE*/
""" + CSS + """</head><body><main class="wrap">
<p class="small"><a href="./" style="color:var(--accent)">Home</a> &middot; <a href="teams.html" style="color:var(--accent)">Team outlook</a></p>
<header class="hero">
<h1>Player outlook</h1>
<p class="lede">Search a player to see whether the model protects her in each expansion draft, and which year she's most at risk.</p>
</header>
<label for="q" class="meta">Player name</label><br>
<input type="search" id="q" list="names" autocomplete="off" placeholder="Start typing a name">
<datalist id="names"></datalist>
<div class="hits" id="hits"></div>
<div id="out" aria-live="polite"></div>
<footer>Same data as the draft boards. Odds come from 1,000 runs with different free-agent moves (2029 and 2030 only).
Pay is the share of that year's cap. <a href="how-it-works.html">How it works</a></footer>
</main>
<script>
/*DATA*/
const YEARS = [2028, 2029, 2030];
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const slug = n => n.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g, '').replace(/[^a-z]+/g, '-').replace(/^-|-$/g, '');
const ALL = Object.keys(P).sort((a, b) => a.split(' ').slice(-1)[0].localeCompare(b.split(' ').slice(-1)[0]));
const BY = Object.fromEntries(ALL.map(n => [slug(n), n]));
document.getElementById('names').innerHTML = ALL.map(n => `<option value="${esc(n)}">`).join('');
const tier = t => t[0] + t.slice(1).toLowerCase();
function card(n){
  const d = P[n];
  const risk = YEARS.filter(y => d[y]).map(y => [y, d[y][9] != null ? d[y][9] : (d[y][5] === 'Likely loss' ? 1 : 0)]);
  const top = risk.filter(r => r[1] > 0).sort((a, b) => b[1] - a[1])[0];
  const head = top && top[1] >= 0.1 ? `Most at risk in ${top[0]}, when ${esc(NAMES[top[0]])} picks.` : 'Unlikely to be taken in any of the three drafts.';
  return `<h2>${esc(n)}</h2><p>${head}</p>` + YEARS.map(y => {
    const r = d[y];
    if (!r) return `<div class="yr"><h3>${y}</h3><p class="meta">Not on a team that year in the model (taken earlier, or not in the league yet).</p></div>`;
    const [team, pos, age, t, val, st, rank, pay, po, pk] = r;
    const cls = st === 'Protected' ? 'st-p' : st === 'Likely loss' ? 'st-l' : '';
    const why = st === 'Protected' ? `No. ${rank} of ${team}'s protections` : st === 'Likely loss' ? `${team}'s top open player` :
      st === 'Open' ? `No. ${rank} among ${team}'s open players` : 'Deal over and no rights held, so only the one PUFA pick can take her';
    return `<div class="yr"><h3>${y}: ${esc(team)}</h3>
      <div class="st ${cls}">${esc(st)}</div><div class="meta">${esc(why)}</div>
      <p class="meta" style="margin:8px 0 0">${esc(pos)}, ${age}, ${tier(t)}, value ${val}${pay != null ? ', ' + Math.round(pay) + '% of cap' : ''}${
        po != null ? `. Protected in ${Math.round(po * 100)}% of runs, taken in ${Math.round(pk * 100)}%` : ''}.</p>
      <p style="margin:8px 0 0"><a href="protection-board-${y}.html" style="color:var(--accent)">Run the ${y} draft</a></p></div>`;
  }).join('');
}
function render(){
  const n = BY[location.hash.slice(1)];
  document.getElementById('out').innerHTML = n ? card(n) : '';
  document.title = (n ? n + ' outlook' : 'Player outlook') + ' - WNBA Expansion Draft Simulator';
}
const q = document.getElementById('q');
q.addEventListener('input', () => {
  const v = q.value.trim().toLowerCase();
  if (P[q.value]) { location.hash = slug(q.value); document.getElementById('hits').innerHTML = ''; return; }
  const hits = v.length < 2 ? [] : ALL.filter(n => n.toLowerCase().includes(v)).slice(0, 8);
  document.getElementById('hits').innerHTML = hits.map(n => `<a href="#${slug(n)}">${esc(n)}</a>`).join('');
});
addEventListener('hashchange', render); render();
""" + SW + """</script>
</body></html>
"""

DATAPAGE = HEAD + """<title>Numbers and downloads - WNBA Expansion Draft Simulator</title>
<meta name="description" content="Download the model's picks for the 2028, 2029 and 2030 WNBA expansion drafts as spreadsheets.">
/*STYLE*/
""" + CSS + """</head><body><main class="wrap">
<p class="small"><a href="./" style="color:var(--accent)">Home</a></p>
<header class="hero">
<h1>Numbers and downloads</h1>
<p class="lede">Every player on every board, with the model's call. Opens in Excel, Numbers or Google Sheets.</p>
</header>
<div id="dls"></div>
<div id="facts"></div>
<footer>Value = tier weight x age x chance she's on the roster. Pay is the share of that year's cap.
Odds come from 1,000 runs with different free-agent moves (2029 and 2030 only). <a href="how-it-works.html">How it works</a></footer>
</main>
<script>
/*DATA*/
const YEARS = [2028, 2029, 2030];
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const COLS = [['Draft','year'],['Team','team'],['Player','name'],['Pos','pos'],['Age','age'],['Tier','tier'],['Value','value'],
  ['Pick score','pick'],['Status','status'],['Rank','rank'],['Pay % cap','pay'],['Deal through','thru'],['Projected GmSc/36','proj'],
  ['On roster','likely'],['Protected odds','prot_odds'],['Taken odds','pick_odds'],['Note','note']];
const cell = v => { if (v == null) return ''; const s = String(v); return /[",\\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; };
function csv(years){
  const lines = [COLS.map(c => c[0]).join(',')];
  years.forEach(y => ROWS[y].forEach(r => lines.push(COLS.map(([, k]) => cell(k === 'year' ? y : r[k])).join(','))));
  return lines.join('\\n');
}
function download(years){
  const blob = new Blob(['\\ufeff' + csv(years)], {type: 'text/csv'});
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob);
  a.download = `wnba-expansion-${years.length > 1 ? 'all' : years[0]}.csv`;
  document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
}
document.getElementById('dls').innerHTML = '<h2>Download</h2>' +
  YEARS.map(y => `<button class="dl" data-y="${y}">${y} board (${ROWS[y].length} players)</button>`).join('') +
  `<button class="dl" data-y="all">All three</button>`;
document.getElementById('dls').addEventListener('click', e => {
  const b = e.target.closest('button.dl'); if (!b) return;
  download(b.dataset.y === 'all' ? YEARS : [Number(b.dataset.y)]);
});
document.getElementById('facts').innerHTML = '<h2>Notable numbers</h2>' + YEARS.map(y =>
  `<h3>${y}: ${esc(NAMES[y])}</h3><ul>${FACTS[y].map(f => `<li>${esc(f)}</li>`).join('')}</ul>`).join('');
""" + SW + """</script>
</body></html>
"""

if __name__ == "__main__":
    main()
