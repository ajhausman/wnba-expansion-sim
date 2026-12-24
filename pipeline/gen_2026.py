"""Build protection-board-2026.html: the real 2026 Portland and Toronto expansion draft, playable.
People protect five per team on the usual board, then the last step shows who the two teams really
took, scored against their protections, the model's and ESPN's (Kevin Pelton's pre-draft guess).
Usage (from pipeline/): python3 -I gen_2026.py ..   (template: ../protection-board-2029.html)
Inputs in data/2026/: 2025_rosters.csv (2025 box-score totals), 2026_rights_pelton.csv (ESPN rights
lists with Pelton's predicted protections), 2026_picks.csv (the real picks), 2026_rules.md.
The model here is the same one the backtest scored (backtest/FINDINGS.md, fix B pick score)."""
import csv, json, os, re, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "data", "2026")
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..")
C = json.load(open(os.path.join(HERE, "controls.json")))
RATES = C['p_roster']['resign_rate_sets'][C['p_roster']['resign_rate_set']]
TW = C['value']['tier_weight']; AM = C['value']['age_multiplier']; CUT = C['flags']['likely_cutoff']
N, Y = 5, 2026
n = lambda s: unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower().strip()
ALIAS = {'alexa held': 'lexi held', 'isabel borlase': 'isobel borlase', 'skylar diggins': 'skylar diggins-smith'}
NICK = ('Dream', 'Sky', 'Sun', 'Wings', 'Fever', 'Aces', 'Sparks', 'Lynx', 'Liberty', 'Mercury', 'Storm', 'Mystics', 'Valkyries')
team_of = lambda t: ' '.join(t.split()[:-1]) if t.split()[-1] in NICK else t
STATUS = {'': 'Contract', 'R': 'RFA', 'RS': 'Reserved', 'S': 'Suspended', 'DP': 'Draft pick', 'U': 'UFA'}
STATUS_LONG = {'': 'under contract for 2026', 'R': 'restricted free agent', 'RS': 'reserved (team holds her rights)',
               'S': 'suspended contract (team holds her rights)', 'DP': 'unsigned draft pick', 'U': 'unrestricted free agent'}

def age_mult(a): return next(m for mx, m in AM if a <= mx)
def surv(tier, a):
    c = C['p_roster']['age_survival']['HI' if tier in ('STAR', 'STARTER') else 'LO']; ks = sorted(int(k) for k in c)
    return c[str(ks[0])] if a <= ks[0] else (0.0 if a > ks[-1] else c[str(a)])

birth, pos = {}, {}
for r in csv.DictReader(open(os.path.join(HERE, "data", "players_2028.csv"))):
    birth[n(r['name'])] = int(r['birth_year']); pos[n(r['name'])] = r['pos']
stats = {n(r['player']): r for r in csv.DictReader(open(os.path.join(D, "2025_rosters.csv")))}
for k, r in stats.items():
    birth.setdefault(k, int(r['birth_year'])) if r['birth_year'] else None
    pos.setdefault(k, r['pos'])
ranked = sorted(stats.values(), key=lambda r: -float(r['gmsc_per36']) * float(r['mpg']) / 36)
tier = {n(r['player']): ('STAR' if i < 15 else 'STARTER' if i < 60 else 'ROTATION' if i < 120 else 'FRINGE') for i, r in enumerate(ranked)}

DATA, PELTON = {}, {}
for r in csv.DictReader(open(os.path.join(D, "2026_rights_pelton.csv"))):
    t = team_of(r['team'])
    if r['pelton_list'] == 'ineligible' or t == 'Chicago':
        continue
    k = n(r['player']); tr = tier.get(k, 'FRINGE'); age = Y - birth.get(k, Y - 27); lab = r['label']
    P = surv(tr, age) if lab == '' else (RATES['restricted'] if lab in ('R', 'RS', 'S', 'DP') else RATES[tr]) * surv(tr, age)
    P = min(0.99, P)
    Pp = min(0.99, (0.99 if lab in ('R', 'RS', 'S', 'DP') else RATES[tr] if lab == 'U' else 1.0) * surv(tr, age))
    tp = 'ROTATION' if (k not in tier and lab in ('RS', 'S', 'DP')) else tr
    st = stats.get(k)
    note = (f"2025: {st['ppg']} pts, {st['rpg']} reb, {st['apg']} ast in {st['mpg']} min ({st['g']} games). "
            if st else "No 2025 WNBA minutes. ") + STATUS_LONG[lab].capitalize() + "."
    if k not in birth: note += " Birth year unknown, age assumed 27."
    conf = 'High' if (st and k in birth) else 'Medium' if (st or k in birth) else 'Low'
    DATA.setdefault(t, []).append(dict(
        name=r['player'], pos=pos.get(k, ''), age=age, tier=tr, thru=STATUS[lab], final=round(P, 2),
        value=round(TW[tr] * age_mult(age) * P, 1), conf=conf, svc=0, team=t, cored=False, draftee=lab == 'DP',
        fa=False, carried=False, note=note, likely=P >= CUT, sal=None, sal_est=False,
        pick=round(TW[tp] * age_mult(age) * Pp, 1), suggest=False))
    PELTON.setdefault(t, []).append(r['player']) if r['pelton_list'] == 'protected' else None
DATA = dict(sorted(DATA.items()))
NOTES = {}
for t, ps in DATA.items():
    ps.sort(key=lambda p: (-p['likely'], -p['value']))
    for p in [p for p in ps if p['likely']][:N]: p['suggest'] = True
    prot = [p['name'] for p in ps if p['suggest']]
    best = max((p for p in ps if not p['suggest']), key=lambda p: p['value'], default=None)
    NOTES[t] = (f"The model protects {', '.join(prot[:-1])} and {prot[-1]}." if len(prot) > 1 else f"The model protects {prot[0]}.") + \
        (f" Best player it leaves open: {best['name']} ({best['value']:.0f})." if best else "")

names = {t: {n(p['name']): p['name'] for p in ps} for t, ps in DATA.items()}
REAL = []
for r in sorted(csv.DictReader(open(os.path.join(D, "2026_picks.csv"))), key=lambda r: int(r['pick'])):
    t = team_of(r['from_team']); k = ALIAS.get(n(r['player']), n(r['player']))
    k2 = next((x for x in names.get(t, {}) if x == k or ALIAS.get(x) == k or x == n(r['player'])), None)
    REAL.append(dict(pick=int(r['pick']), by=r['expansion_team'].split()[0], name=names[t][k2] if k2 else r['player'],
                     team=t, listed=bool(k2)))
assert all(x['listed'] for x in REAL), [x for x in REAL if not x['listed']]
assert len(REAL) == 22 and len(DATA) == 12, (len(REAL), len(DATA))

# ---------------- page ----------------
s = open(os.path.join(ROOT, "protection-board-2029.html"), encoding="utf-8").read()
dec = json.JSONDecoder()
def swap(html, name, value):
    m = re.search(r"\b" + name + r"\s*=\s*", html); start = m.end(); _, end = dec.raw_decode(html, start)
    return html[:start] + json.dumps(value, ensure_ascii=False) + html[end:]
def sub(html, old, new, count=1):
    assert html.count(old) == count, (old[:70], html.count(old)); return html.replace(old, new)
def resub(html, pat, new):
    out, k = re.subn(pat, new, html, flags=re.S); assert k == 1, pat; return out

s = swap(s, "DATA", DATA); s = swap(s, "EMPTY", []); s = swap(s, "NOTES", NOTES)
desc = "Replay the real 2026 WNBA expansion draft: protect five players on each of 12 teams, then see who Portland and Toronto really took."
s = sub(s, "<title>2029 Expansion Draft - Detroit</title>", "<title>2026 Expansion Draft - Portland and Toronto (the real one)</title>")
s = resub(s, r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc}">')
s = sub(s, '<meta property="og:title" content="2029 Expansion Draft - Detroit">', '<meta property="og:title" content="2026 Expansion Draft - Portland and Toronto (the real one)">')
s = resub(s, r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{desc}">')
s = sub(s, "og-2029.png", "og.png"); s = sub(s, "protection-board-2029.html", "protection-board-2026.html")
s = re.sub(r'(<meta name="twitter:(?:title|description)" content=")[^"]*"', lambda m: m.group(1) + (desc if 'description' in m.group(0) else "2026 Expansion Draft - Portland and Toronto") + '"', s)
s = sub(s, "<h1>2029 Expansion Draft - Detroit</h1>", "<h1>2026 Expansion Draft - Portland and Toronto</h1>")
s = sub(s, '<b>Step 4</b>Draft Detroit</div>', '<b>Step 4</b>The real draft</div>')
s = resub(s, r'<div class="banner"><b>These are assumptions, not rules\.</b>.*?</div>',
          '<div class="banner"><b>This one really happened.</b> Portland and Toronto took 22 players from 12 teams, '
          'in two rounds. Chicago was left out (the league set its list aside because of trades). The real protected '
          'lists were never published, so you\'re playing the GM: protect <b><span class="protn">5</span></b> per team, '
          'then step 4 shows who was really taken and whether you\'d have kept her. Rosters and stats are as of the end of '
          'the 2025 season.</div>')
s = sub(s, "split the 16 teams", "split the 12 teams")
s = sub(s, '<h2 style="margin-top:18px">Rules</h2>', '<h2 style="margin-top:18px">Rules</h2>\n  <div class="meta">Five protections per team, as in the real draft. No choices to make here.</div>')
s = sub(s, "const YEAR = 2029, EXPANSION = \"Detroit\";", "const YEAR = 2026, EXPANSION = \"Portland and Toronto\";\nconst REAL = " + json.dumps(REAL, ensure_ascii=False) + ", PELTON = " + json.dumps(PELTON, ensure_ascii=False) + ";")
s = sub(s, "let PROT = 5, PUFA_ON = true;", "let PROT = 5, PUFA_ON = false;")
s = sub(s, "const rulesText = () => `${PROT} protected, free-agent pick ${PUFA_ON?'on':'off'}`;",
        "const rulesText = () => `${PROT} protected per team, the real 2026 rule`;")
s = sub(s, "`${EXPANSION} enters in ${YEAR}. Each of the ${TEAMS.length} existing teams protects ${PROT}. Everyone else is exposed.`",
        "`Portland and Toronto entered in 2026. Each of these ${TEAMS.length} teams protected ${PROT}. Protect yours, then see who they really took.`")
s = sub(s, "S.phase==='reveal' ? 'Go to draft →' : 'Reveal all';", "S.phase==='reveal' ? 'See the real draft →' : 'Reveal all';")
s = sub(s, "{k:'thru',  l:'Thru',", "{k:'thru',  l:'Status',")
s = sub(s, "curve x probability the player is on a 2029 roster.", "curve x probability the player is on a 2026 roster. Real picks: wnba.com and Wikipedia.")
CSS = (".step[data-p=compare],.step[data-p=done],#rulesctl,#rulesctl+.hide+.meta,#rulesctl ~ .meta,"
       "#p-draft .bar label,#autodraft,#clrdraft,#tocompare,#rosterbox{display:none!important}\n"
       ".card table th:nth-child(9),.card table td:nth-child(9),#lgtable th:nth-child(10),#lgtable td:nth-child(10){display:none}\n"
       ".score{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;margin:0 0 16px}\n"
       ".score div{background:var(--card);border:1px solid var(--line);border-radius:9px;padding:12px 14px}\n"
       ".score b{display:block;font-size:26px}.score span{color:var(--dim);font-size:13px}\n"
       ".rk{font-weight:700}.rk.kept{color:var(--good)}.rk.open{color:var(--dim)}\n")
s = sub(s, "/* light mode: follows the device setting */", CSS + "/* light mode: follows the device setting */")
REAL_JS = r"""
/* ================= the real 2026 draft (replaces the draft step) ================= */
function renderDraft(){
  const call = (set, n) => set.has(n) ? '<span class="rk kept">Protected</span>' : '<span class="rk open">Left open</span>';
  const peltonSet = t => new Set(PELTON[t] || []);
  const modelSet = t => new Set(DATA[t].filter(isSug).map(p => p.name));
  const mine = REAL.filter(r => S.picked[r.team].has(r.name)).length;
  const model = REAL.filter(r => modelSet(r.team).has(r.name)).length;
  const pel = REAL.filter(r => peltonSet(r.team).has(r.name)).length;
  const byPerson = S.people.length > 1 ? S.people.map(who => {
    const rs = REAL.filter(r => S.assign[r.team] === who);
    return rs.length ? `${esc(who)}: left ${rs.filter(r => !S.picked[r.team].has(r.name)).length} of ${rs.length} open` : '';
  }).filter(Boolean).join(' · ') : '';
  document.getElementById('drafthow').innerHTML = `<b>Here's who Portland and Toronto really took.</b>
    Every one of these 22 players was left open by her real team, so the closer you are to 22 "left open",
    the more you thought like the real GMs. A "Protected" means you'd have kept her.${byPerson ? '<br>' + byPerson : ''}`;
  document.getElementById('dtxt').textContent = `You left ${REAL.length - mine} of ${REAL.length} open`;
  document.getElementById('dfill').style.width = ((REAL.length - mine) / REAL.length * 100) + '%';
  const rows = REAL.map(r => {
    const p = byName[r.name] || {};
    return `<tr><td class="num">${r.pick}</td><td>${esc(r.by)}</td><td class="nm">${esc(r.name)}<div class="sub">${esc(p.note || '')}</div></td>
      <td>${esc(r.team)}</td><td>${p.tier ? `<span class="tier t${esc(p.tier)}">${esc(p.tier)}</span>` : ''}</td>
      <td>${call(S.picked[r.team], r.name)}</td><td>${call(modelSet(r.team), r.name)}</td><td>${call(peltonSet(r.team), r.name)}</td></tr>`;
  }).join('');
  document.getElementById('draftview').innerHTML = `
    <div class="score">
      <div><b>${REAL.length - mine} of ${REAL.length}</b><span>real picks you left open</span></div>
      <div><b>${REAL.length - model} of ${REAL.length}</b><span>the model left open</span></div>
      <div><b>${REAL.length - pel} of ${REAL.length}</b><span>ESPN's Kevin Pelton left open in his pre-draft guess</span></div>
    </div>
    <section class="card"><header><div><h3>The 22 picks</h3>
      <div class="meta">Round 1 was picks 1 to 11 (Toronto passed at 12), round 2 picks 13 to 24 (Portland passed at 22).
      Bridget Carleton and Marina Mabrey were free-agent picks.</div></div></header>
      <div style="overflow-x:auto"><table tabindex="0" aria-label="The 22 picks"><thead><tr><th>Pick</th><th>By</th><th>Player</th><th>From</th><th>Tier</th>
      <th>You</th><th>Model</th><th>ESPN guess</th></tr></thead><tbody>${rows}</tbody></table></div></section>`;
}
"""
s = sub(s, "/* ================= save progress (this browser only) ================= */",
        REAL_JS.lstrip("\n") + "\n/* ================= save progress (this browser only) ================= */")
s = s.replace("\u2014", "-")
open(os.path.join(ROOT, "protection-board-2026.html"), "w", encoding="utf-8").write(s)
print("2026:", sum(len(v) for v in DATA.values()), "players on", len(DATA), "teams;", len(REAL), "real picks;",
      "model protects", sum(1 for r in REAL if any(p['name'] == r['name'] and p['suggest'] for p in DATA[r['team']])), "of them")
