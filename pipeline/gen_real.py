"""Build the playable boards for the real expansion drafts: protection-board-2024.html (Golden State)
and protection-board-2026.html (Portland and Toronto). People protect on the usual board, then the last
step shows who was really taken, scored against their protections, the model's and ESPN's (Kevin
Pelton's pre-draft guess). The model is the one the backtest scored (backtest/FINDINGS.md, fix B).
Usage (from pipeline/): python3 -I gen_real.py .. [2024] [2026]   (template: ../protection-board-2029.html)
Inputs in data/<draft>/: <season>_rosters.csv (box-score totals for the season before the draft),
<draft>_rights_pelton.csv (ESPN rights lists with Pelton's predicted protections), <draft>_picks.csv
(the real picks), <draft>_rules.md (rules and sources)."""
import csv, json, os, re, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..")
YEARS = [int(a) for a in sys.argv[2:]] or [2024, 2026]
C = json.load(open(os.path.join(HERE, "controls.json")))
RATES = C['p_roster']['resign_rate_sets'][C['p_roster']['resign_rate_set']]
TW = C['value']['tier_weight']; AM = C['value']['age_multiplier']; CUT = C['flags']['likely_cutoff']
n = lambda s: unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower().strip()
ALIAS = {'alexa held': 'lexi held', 'isabel borlase': 'isobel borlase', 'skylar diggins': 'skylar diggins-smith'}
NICK = ('Dream', 'Sky', 'Sun', 'Wings', 'Fever', 'Aces', 'Sparks', 'Lynx', 'Liberty', 'Mercury', 'Storm', 'Mystics', 'Valkyries')
team_of = lambda t: ' '.join(t.split()[:-1]) if t.split()[-1] in NICK else t
STATUS = {'': 'Contract', 'R': 'RFA', 'RS': 'Reserved', 'S': 'Suspended', 'DP': 'Draft pick', 'U': 'UFA'}
STATUS_LONG = {'': 'under contract', 'R': 'restricted free agent', 'RS': 'reserved (team holds her rights)',
               'S': 'suspended contract (team holds her rights)', 'DP': 'unsigned draft pick', 'U': 'unrestricted free agent'}


CFG = {
  2024: dict(season=2024, N=6, skip=None, picks=11, by='Golden State', who='Golden State', title='2024 Expansion Draft - Golden State',
    banner="<b>This one really happened.</b> Golden State took 11 players, one from every team but Seattle, which it passed on. "
           "Teams could protect six, and only one unrestricted free agent could be taken in total. The real protected lists were "
           "never published, so you're playing the GM: protect <b><span class=\"protn\">6</span></b> per team, then step 4 shows who "
           "was really taken and whether you'd have kept her. Rosters and stats are as of the end of the 2024 season; ages are for 2025.",
    rules="Six protections per team, as in the real draft. No choices to make here.",
    meta="The league never published a pick order, so picks are listed by team. Golden State passed on Seattle.",
    sources="Real picks: valkyries.wnba.com."),
  2026: dict(season=2025, N=5, skip='Chicago', picks=22, by=None, who='Portland and Toronto', title='2026 Expansion Draft - Portland and Toronto',
    banner="<b>This one really happened.</b> Portland and Toronto took 22 players from 12 teams, in two rounds. Chicago was left out "
           "(the league set its list aside because of trades). The real protected lists were never published, so you're playing the GM: "
           "protect <b><span class=\"protn\">5</span></b> per team, then step 4 shows who was really taken and whether you'd have kept her. "
           "Rosters and stats are as of the end of the 2025 season.",
    rules="Five protections per team, as in the real draft. No choices to make here.",
    meta="Round 1 was picks 1 to 11 (Toronto passed at 12), round 2 picks 13 to 24 (Portland passed at 22). Bridget Carleton and Marina Mabrey were free-agent picks.",
    sources="Real picks: wnba.com and Wikipedia."),
}
WORDS = {5: 'five', 6: 'six'}

def age_mult(a): return next(m for mx, m in AM if a <= mx)
def surv(tier, a):
    c = C['p_roster']['age_survival']['HI' if tier in ('STAR', 'STARTER') else 'LO']; ks = sorted(int(k) for k in c)
    return c[str(ks[0])] if a <= ks[0] else (0.0 if a > ks[-1] else c[str(a)])

def build(DRAFT):
    G = CFG[DRAFT]; N = G['N']; Y = G['season'] + 1; SEA = G['season']; D = os.path.join(HERE, 'data', str(DRAFT))
    birth, pos = {}, {}
    for r in csv.DictReader(open(os.path.join(HERE, "data", "players_2028.csv"))):
        birth[n(r['name'])] = int(r['birth_year']); pos[n(r['name'])] = r['pos']
    stats = {n(r['player']): r for r in csv.DictReader(open(os.path.join(D, f"{SEA}_rosters.csv")))}
    for k, r in stats.items():
        birth.setdefault(k, int(r['birth_year'])) if r['birth_year'] else None
        pos.setdefault(k, r['pos'])
    ranked = sorted(stats.values(), key=lambda r: -float(r['gmsc_per36']) * float(r['mpg']) / 36)
    tier = {n(r['player']): ('STAR' if i < 15 else 'STARTER' if i < 60 else 'ROTATION' if i < 120 else 'FRINGE') for i, r in enumerate(ranked)}

    DATA, PELTON = {}, {}
    for r in csv.DictReader(open(os.path.join(D, f"{DRAFT}_rights_pelton.csv"))):
        t = team_of(r['team'])
        if r['pelton_list'] == 'ineligible' or t == G['skip']:
            continue
        k = n(r['player']); tr = tier.get(k, 'FRINGE'); age = Y - birth.get(k, Y - 27); lab = r['label']
        P = surv(tr, age) if lab == '' else (RATES['restricted'] if lab in ('R', 'RS', 'S', 'DP') else RATES[tr]) * surv(tr, age)
        P = min(0.99, P)
        Pp = min(0.99, (0.99 if lab in ('R', 'RS', 'S', 'DP') else RATES[tr] if lab == 'U' else 1.0) * surv(tr, age))
        tp = 'ROTATION' if (k not in tier and lab in ('RS', 'S', 'DP')) else tr
        st = stats.get(k)
        note = (f"{SEA}: {st['ppg']} pts, {st['rpg']} reb, {st['apg']} ast in {st['mpg']} min ({st['g']} games). "
                if st else f"No {SEA} WNBA minutes. ") + (STATUS_LONG[lab] + (f" for {Y}" if lab == '' else '')).capitalize() + "."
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
    for r in csv.DictReader(open(os.path.join(D, f"{DRAFT}_picks.csv"))):
        t = team_of(r['from_team']); k = ALIAS.get(n(r['player']), n(r['player']))
        k2 = next((x for x in names.get(t, {}) if x == k or ALIAS.get(x) == k or x == n(r['player'])), None)
        REAL.append(dict(pick=int(r['pick']) if r['pick'].isdigit() else None, by=r['expansion_team'].split()[0] if G['by'] is None else G['by'], name=names[t][k2] if k2 else r['player'],
                         team=t, listed=bool(k2)))
    assert all(x['listed'] for x in REAL), [x for x in REAL if not x['listed']]
    REAL.sort(key=lambda x: x['pick'] or 0)
    assert len(REAL) == G['picks'] and len(DATA) == 12, (len(REAL), len(DATA))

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
    W = G['who']; desc = f"Replay the real {DRAFT} WNBA expansion draft: protect {WORDS[N]} players on each of 12 teams, then see who {W} really took."
    s = sub(s, "<title>2029 Expansion Draft - Detroit</title>", f"<title>{G['title']} (the real one)</title>")
    s = resub(s, r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc}">')
    s = sub(s, '<meta property="og:title" content="2029 Expansion Draft - Detroit">', f'<meta property="og:title" content="{G["title"]} (the real one)">')
    s = resub(s, r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{desc}">')
    s = sub(s, "og-2029.png", "og.png"); s = sub(s, "protection-board-2029.html", f"protection-board-{DRAFT}.html")
    s = re.sub(r'(<meta name="twitter:(?:title|description)" content=")[^"]*"', lambda m: m.group(1) + (desc if 'description' in m.group(0) else G['title']) + '"', s)
    s = sub(s, "<h1>2029 Expansion Draft - Detroit</h1>", f"<h1>{G['title']}</h1>")
    s = sub(s, '<b>Step 4</b>Draft Detroit</div>', '<b>Step 4</b>The real draft</div>')
    s = resub(s, r'<div class="banner"><b>These are assumptions, not rules\.</b>.*?</div>', lambda m: '<div class="banner">' + G['banner'] + '</div>')
    s = sub(s, "split the 16 teams", "split the 12 teams")
    s = sub(s, '<h2 style="margin-top:18px">Rules</h2>', '<h2 style="margin-top:18px">Rules</h2>\n  <div class="meta">' + G['rules'] + '</div>')
    s = sub(s, "const YEAR = 2029, EXPANSION = \"Detroit\";", f"const YEAR = {DRAFT}, EXPANSION = " + json.dumps(W) + ";\nconst REAL = " + json.dumps(REAL, ensure_ascii=False) + ", PELTON = " + json.dumps(PELTON, ensure_ascii=False) + ", PICKS_META = " + json.dumps(G['meta']) + ";")
    s = sub(s, "let PROT = 5, PUFA_ON = true;", f"let PROT = {N}, PUFA_ON = false;")
    s = sub(s, "const rulesText = () => `${PROT} protected, free-agent pick ${PUFA_ON?'on':'off'}`;",
            "const rulesText = () => `${PROT} protected per team, the real " + str(DRAFT) + " rule`;")
    s = sub(s, "`${EXPANSION} enters in ${YEAR}. Each of the ${TEAMS.length} existing teams protects ${PROT}. Everyone else is exposed.`",
            "`" + W + " entered in " + str(DRAFT if DRAFT == 2026 else 2025) + ". Each of these ${TEAMS.length} teams could protect ${PROT}. Protect yours, then see who " + ("they" if DRAFT == 2026 else "it") + " really took.`")
    s = sub(s, "S.phase==='reveal' ? 'Go to draft →' : 'Reveal all';", "S.phase==='reveal' ? 'See the real draft →' : 'Reveal all';")
    s = sub(s, "{k:'thru',  l:'Thru',", "{k:'thru',  l:'Status',")
    s = sub(s, "{k:'age',   l:'Age '+YEAR,", "{k:'age',   l:'Age " + str(Y) + "',")
    s = sub(s, "curve x probability the player is on a 2029 roster.", f"curve x probability the player is on a {Y} roster. " + G['sources'])
    CSS = (".step[data-p=compare],.step[data-p=done],#rulesctl,#rulesctl+.hide+.meta,#rulesctl ~ .meta,"
           "#p-draft .bar label,#autodraft,#clrdraft,#tocompare,#rosterbox{display:none!important}\n"
           ".card table th:nth-child(9),.card table td:nth-child(9),#lgtable th:nth-child(10),#lgtable td:nth-child(10){display:none}\n"
           ".score{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;margin:0 0 16px}\n"
           ".score div{background:var(--card);border:1px solid var(--line);border-radius:9px;padding:12px 14px}\n"
           ".score b{display:block;font-size:26px}.score span{color:var(--dim);font-size:13px}\n"
           ".rk{font-weight:700}.rk.kept{color:var(--good)}.rk.open{color:var(--dim)}\n")
    s = sub(s, "/* light mode: follows the device setting */", CSS + "/* light mode: follows the device setting */")
    REAL_JS = r"""
    /* ================= the real draft (replaces the draft step) ================= */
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
      document.getElementById('drafthow').innerHTML = `<b>Here's who ${esc(EXPANSION)} really took.</b>
        Every one of these ${REAL.length} players was left open by her real team, so the closer you are to ${REAL.length} "left open",
        the more you thought like the real GMs. A "Protected" means you'd have kept her.${byPerson ? '<br>' + byPerson : ''}`;
      document.getElementById('dtxt').textContent = `You left ${REAL.length - mine} of ${REAL.length} open`;
      document.getElementById('dfill').style.width = ((REAL.length - mine) / REAL.length * 100) + '%';
      const num = REAL[0].pick != null, two = new Set(REAL.map(r => r.by)).size > 1;
      const rows = REAL.map(r => {
        const p = byName[r.name] || {};
        return `<tr>${num ? `<td class="num">${r.pick}</td>` : ''}${two ? `<td>${esc(r.by)}</td>` : ''}<td class="nm">${esc(r.name)}<div class="sub">${esc(p.note || '')}</div></td>
          <td>${esc(r.team)}</td><td>${p.tier ? `<span class="tier t${esc(p.tier)}">${esc(p.tier)}</span>` : ''}</td>
          <td>${call(S.picked[r.team], r.name)}</td><td>${call(modelSet(r.team), r.name)}</td><td>${call(peltonSet(r.team), r.name)}</td></tr>`;
      }).join('');
      document.getElementById('draftview').innerHTML = `
        <div class="score">
          <div><b>${REAL.length - mine} of ${REAL.length}</b><span>real picks you left open</span></div>
          <div><b>${REAL.length - model} of ${REAL.length}</b><span>the model left open</span></div>
          <div><b>${REAL.length - pel} of ${REAL.length}</b><span>ESPN's Kevin Pelton left open in his pre-draft guess</span></div>
        </div>
        <section class="card"><header><div><h3>The ${REAL.length} picks</h3>
          <div class="meta">${esc(PICKS_META)}</div></div></header>
          <div style="overflow-x:auto"><table tabindex="0" aria-label="The ${REAL.length} picks"><thead><tr>${num ? '<th>Pick</th>' : ''}${two ? '<th>By</th>' : ''}<th>Player</th><th>From</th><th>Tier</th>
          <th>You</th><th>Model</th><th>ESPN guess</th></tr></thead><tbody>${rows}</tbody></table></div></section>`;
    }
    """
    s = sub(s, "/* ================= save progress (this browser only) ================= */",
            REAL_JS.lstrip("\n") + "\n/* ================= save progress (this browser only) ================= */")
    s = s.replace("\u2014", "-")
    open(os.path.join(ROOT, f"protection-board-{DRAFT}.html"), "w", encoding="utf-8").write(s)
    print(f"{DRAFT}:", sum(len(v) for v in DATA.values()), "players on", len(DATA), "teams;", len(REAL), "real picks;",
          "model protects", sum(1 for r in REAL if any(p['name'] == r['name'] and p['suggest'] for p in DATA[r['team']])), "of them")

for y in YEARS: build(y)
