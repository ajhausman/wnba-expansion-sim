"""Build teams.html: one outlook per team across the 2028, 2029 and 2030 boards.

Reads the data already baked into the three protection boards, so run it after gen_boards.py:
    python3 -I gen_teams.py ..
Uses the same rules as the boards: the model's five protections, then the likely pick is the
open player with the best expansion-team score who isn't a free agent.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "..")
YEARS = (2028, 2029, 2030)
NAMES = {2028: "Cleveland Sirens", 2029: "Detroit", 2030: "Philadelphia"}


def const(s, k):
    i = s.index("=", s.index(k + " = ")) + 1
    while s[i] == " ":
        i += 1
    return json.JSONDecoder().raw_decode(s[i:])[0]


def row(p):
    return [p["name"], p.get("pos") or "", p["age"], p["tier"], p.get("sal")]


def build():
    out = {}
    for y in YEARS:
        s = (ROOT / f"protection-board-{y}.html").read_text(encoding="utf-8")
        data = const(s, "const DATA")
        yr = {}
        for t, rows in data.items():
            prot = [p for p in rows if p.get("suggest")]
            open_ = sorted((p for p in rows if not p.get("suggest") and not p.get("ufa")),
                           key=lambda p: -(p["pick"] if p.get("pick") is not None else p["value"]))
            fa = [p for p in rows if not p.get("suggest") and p.get("ufa") and p.get("likely")]
            yr[t] = {
                "prot": [row(p) for p in sorted(prot, key=lambda p: -p["value"])],
                "loss": row(open_[0]) if open_ else None,
                "next": [row(p) for p in open_[1:3]],
                "fa": [p["name"] for p in sorted(fa, key=lambda p: -p["value"])][:4],
                "pay": round(sum(p.get("sal") or 0 for p in prot)),
            }
        out[y] = yr
    return out


def main():
    data = build()
    teams = sorted({t for y in data.values() for t in y})
    idx = (ROOT / "index.html").read_text(encoding="utf-8")
    style = re.search(r"<style>.*?</style>", idx, re.S).group(0)
    js = "const T = " + json.dumps(data, separators=(",", ":")) + ";\nconst NAMES = " + json.dumps(NAMES) + \
         ";\nconst TEAMS = " + json.dumps(teams) + ";\n"
    page = TEMPLATE.replace("/*STYLE*/", style).replace("/*DATA*/", js)
    assert "\u2014" not in page
    (ROOT / "teams.html").write_text(page, encoding="utf-8")
    print("teams.html:", len(teams), "teams")


TEMPLATE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="dark light">
<title>Team outlook - WNBA Expansion Draft Simulator</title>
<link rel="manifest" href="manifest.webmanifest"><meta name="theme-color" content="#0f1115"><link rel="apple-touch-icon" href="icon-180.png">
<meta name="description" content="Who each WNBA team would likely protect and lose in the 2028, 2029 and 2030 expansion drafts.">
/*STYLE*/
<style>
.tchips{display:flex;flex-wrap:wrap;gap:7px;margin:0 0 22px}
.tchips a{padding:6px 12px;border:1px solid var(--line);border-radius:20px;color:var(--ink);text-decoration:none;font-size:14px;background:var(--card)}
.tchips a:hover,.tchips a[aria-current]{border-color:var(--accent);color:var(--accent)}
table{width:100%;border-collapse:collapse;font-size:14.5px}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--dim);font-weight:600;font-size:13px}
.scroll{overflow-x:auto}
.yr{background:var(--card);border:1px solid var(--line);border-radius:11px;padding:16px 20px;margin:0 0 14px}
.yr h3{margin:0 0 10px;font-size:19px}
.yr ol{margin:4px 0 12px;padding-left:22px}
.loss{font-size:17px;font-weight:700;color:var(--warn)}.loss .meta{font-weight:400}
.meta{color:var(--dim);font-size:13.5px}
.lab{font-size:12px;letter-spacing:.06em;color:var(--dim);font-weight:700;margin-top:10px}
a.play{color:var(--accent)}
</style>
</head><body><main class="wrap">
<p class="small"><a href="./" style="color:var(--accent)">Home</a></p>
<header class="hero">
<h1>Team outlook</h1>
<p class="lede">Who each team would likely protect, and lose, in the next three expansion drafts. These are the model's picks. Run the draft to make your own.</p>
</header>
<nav class="tchips" id="chips" aria-label="Teams"></nav>
<div id="out"></div>
<footer>Same data as the draft boards. Pay is the share of that year's cap. Free agents (deal over, no rights held) can't be a team's likely loss, since the new team only gets one of them. <a href="how-it-works.html">How it works</a></footer>
</main>
<script>
/*DATA*/
const YEARS = [2028, 2029, 2030];
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const slug = t => t.toLowerCase().replace(/[^a-z]+/g, '-');
const tier = t => t[0] + t.slice(1).toLowerCase();
const who = r => `${esc(r[0])} <span class="meta">${esc(r[1])}, ${r[2]}, ${tier(r[3])}${r[4] != null ? ', ' + Math.round(r[4]) + '% of cap' : ''}</span>`;
function overview(){
  const rows = TEAMS.map(t => `<tr><th scope="row"><a href="#${slug(t)}" style="color:var(--ink)">${esc(t)}</a></th>` + YEARS.map(y => {
    const d = T[y][t]; if (!d) return `<td class="meta">${joins(t, y)}</td>`;
    return `<td>${d.loss ? esc(d.loss[0]) + ` <span class="meta">${d.loss[2]}</span>` : '<span class="meta">nobody open</span>'}</td>`;
  }).join('') + '</tr>').join('');
  return `<h2>Likely loss by team</h2><div class="scroll" tabindex="0" role="region" aria-label="Likely loss by team"><table><thead><tr><th scope="col">Team</th>`
    + YEARS.map(y => `<th scope="col">${y} to ${esc(NAMES[y])}</th>`).join('') + `</tr></thead><tbody>${rows}</tbody></table></div>`;
}
function joins(t, y){ const j = YEARS.find(x => NAMES[x].startsWith(t)); return j && j >= y ? (j === y ? 'Is the new team' : 'Not in the league yet') : '-'; }
function detail(t){
  return `<h2>${esc(t)}</h2>` + YEARS.map(y => {
    const d = T[y][t];
    if (!d) return `<div class="yr"><h3>${y}</h3><p class="meta">${joins(t, y)}.</p></div>`;
    return `<div class="yr"><h3>${y} draft: ${esc(NAMES[y])} picks</h3>
      <div class="lab">LIKELY LOSS</div><div class="loss">${d.loss ? who(d.loss) : 'Nobody open'}</div>
      ${d.next.length ? `<div class="meta">Next in line: ${d.next.map(r => esc(r[0])).join(', ')}</div>` : ''}
      <div class="lab">PROTECTS</div><ol>${d.prot.map(r => `<li>${who(r)}</li>`).join('')}</ol>
      <div class="meta">Protected pay: ${d.pay}% of the cap${d.fa.length ? `. Free agents left open: ${d.fa.map(esc).join(', ')}` : ''}.</div>
      <p style="margin:10px 0 0"><a class="play" href="protection-board-${y}.html">Run the ${y} draft</a></p></div>`;
  }).join('');
}
function render(){
  const t = TEAMS.find(x => slug(x) === location.hash.slice(1));
  document.getElementById('chips').innerHTML = `<a href="#"${t ? '' : ' aria-current="page"'}>All teams</a>` +
    TEAMS.map(x => `<a href="#${slug(x)}"${x === t ? ' aria-current="page"' : ''}>${esc(x)}</a>`).join('');
  document.getElementById('out').innerHTML = t ? detail(t) : overview();
  document.title = (t ? t + ' outlook' : 'Team outlook') + ' - WNBA Expansion Draft Simulator';
  if (t) document.getElementById('out').scrollIntoView({block: 'start'});
}
addEventListener('hashchange', render); render();
if ('serviceWorker' in navigator) addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {}));
</script>
</body></html>
"""

if __name__ == "__main__":
    main()
