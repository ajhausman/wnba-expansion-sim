"""Build city.html: a made-up 2031 expansion draft for a city the player names.
Starts from the 2030 board: Philadelphia's roster is the player's carried 2030 draft (or the model's likely pick from
each team), everyone is a year older, deals that ended before 2031 lower a player's roster odds, and the model's
protections are redone. Run after gen_boards.py:  python3 -I gen_city.py .."""
import sys
from pathlib import Path
ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "..")

ROLL = r"""
/* ================= roll the league forward to 2031 (your city) =================
   Philadelphia: your 2030 roster if you carried one, else the model's likely pick from each team.
   Everyone: one year older. Value = tier weight x age multiplier x roster odds, as on the other boards.
   Roster odds: x0.9 (Stars, Starters) or x0.7 (everyone else) if her deal ended before 2031; x0.9 at 34-35,
   x0.7 at 36-37, x0.4 at 38 or older. Projections get the usual age step. Protections are the top five by value. */
(function rollTo2031(){
  const AM = a => a <= 26 ? 1.15 : a <= 29 ? 1.05 : a <= 31 ? 0.95 : a <= 33 ? 0.80 : a <= 35 ? 0.60 : 0.40;
  const TW = {STAR: 100, STARTER: 68, ROTATION: 38, FRINGE: 14}, PHI = 'Philadelphia';
  let picks = null;
  try { const c = JSON.parse(localStorage.getItem('wnba-chain') || '{}'); if (!c.off && c[2030]) picks = c[2030].picks; } catch(e){}
  CITY_FROM = picks ? 'your' : "the computer's";
  DATA[PHI] = [];
  TEAMS.forEach(t => {
    let name = picks && picks[t];
    if (!name){ const open = DATA[t].filter(p => !p.suggest && p.likely && !p.ufa).sort((a, b) => (b.pick ?? b.value) - (a.pick ?? a.value)); name = open[0] && open[0].name; }
    const i = DATA[t].findIndex(p => p.name === name);
    if (i >= 0){ const [row] = DATA[t].splice(i, 1); row.team = PHI; row.carried = true; DATA[PHI].push(row); }
  });
  TEAMS.push(PHI); S.picked[PHI] = new Set();
  TEAMS.forEach(t => DATA[t].forEach(p => {
    const a0 = p.age, a1 = a0 + 1, m = String(p.thru || '').match(/\d{4}/), end = m ? +m[0] : 2030;
    const keep = end < 2031 ? ((p.tier === 'STAR' || p.tier === 'STARTER') ? 0.9 : 0.7) : 1;
    const stay = a1 >= 38 ? 0.4 : a1 >= 36 ? 0.7 : a1 >= 34 ? 0.9 : 1;
    p.final = Math.min(0.99, (p.final || 0) * keep * stay); p.age = a1;
    p.value = +(TW[p.tier] * AM(a1) * p.final).toFixed(1);
    if (p.pick != null) p.pick = +(p.pick * AM(a1) / AM(a0) * keep * stay).toFixed(1);
    p.likely = p.final >= 0.4;
    if (p.proj != null) p.proj = +(p.proj + (a1 <= 24 ? 0.6 : a1 <= 26 ? 0.3 : a1 <= 29 ? 0 : a1 <= 32 ? -0.4 : -0.8)).toFixed(1);
    p.svc_draft = (p.svc_draft ?? 0) + 1;
    if (end < 2031 && !p.cored) p.ufa = p.svc_draft >= 5;
    delete p.odds;
  }));
  TEAMS.forEach(t => {
    DATA[t].sort((a, b) => (b.likely - a.likely) || (b.value - a.value));
    DATA[t].forEach(p => p.suggest = false);
    DATA[t].filter(p => p.likely).slice(0, 5).forEach(p => p.suggest = true);
    NOTES[t] = t === PHI ? `Philadelphia's roster from ${CITY_FROM} 2030 draft, a year older.`
      : 'Rolled forward a year from the 2030 board: everyone is a year older, and players whose deals ended are less sure to be back.';
  });
})();
"""

def main():
    s = (ROOT / "protection-board-2030.html").read_text(encoding="utf-8")
    def sub(a, b, n=1):
        nonlocal s
        assert s.count(a) == n, (a[:70], s.count(a)); s = s.replace(a, b)
    sub('const YEAR = 2030, EXPANSION = "Philadelphia";',
        "let CITY_FROM = '';\nconst YEAR = 2031, EXPANSION = (() => { try { return localStorage.getItem('wnba-city-name') || 'Your city'; } catch(e){ return 'Your city'; } })();")
    sub("2030 Expansion Draft - Philadelphia", "2031 Expansion Draft - Your city", n=3)
    s = s.replace("og-2030.png", "og.png")
    i = s.index('<p class="intro">'); j = s.index("</p>", i) + 4
    s = s[:i] + ('<p class="intro">A what-if: no city has a 2031 team. Your city picks one player from each of the 18 teams. '
                 'Philadelphia is one of them now, with its 2030 roster, and everyone is a year older. '
                 'No rules yet, so we use 2026\'s: <span class="protn">5</span> protected per team. Change it in step 1.</p>\n'
                 '<p class="cityname"><label>Name your city <input id="cityname" maxlength="24" placeholder="Nashville" style="max-width:180px"></label> '
                 '<button id="citysave">Save</button></p>') + s[j:]
    sub("function computeSuggest(){", ROLL.lstrip("\n") + "function computeSuggest(){")
    sub("const chOk = () => !TRADED.length && !CHAINED.length;", "const chOk = () => false;   // the city board depends on this browser's own 2030 draft")
    sub("Challenge a friend works on the standard board. Undo your trades or carried-over drafts to use it.",
        "Challenge a friend isn't available on the city board, since it depends on your own 2030 draft.")
    sub("if (TRADED.length) document.getElementById('errbox').insertAdjacentHTML('afterbegin',",
        "document.querySelector('h1').textContent = '2031 Expansion Draft - ' + EXPANSION;\n"
        "document.getElementById('cityname').value = EXPANSION === 'Your city' ? '' : EXPANSION;\n"
        "document.getElementById('citysave').onclick = () => { const v = document.getElementById('cityname').value.trim().slice(0, 24);\n"
        "  try { v ? localStorage.setItem('wnba-city-name', v) : localStorage.removeItem('wnba-city-name'); } catch(e){} location.reload(); };\n"
        "if (TRADED.length) document.getElementById('errbox').insertAdjacentHTML('afterbegin',")
    assert "\u2014" not in s
    (ROOT / "city.html").write_text(s, encoding="utf-8")
    print("city.html built")

if __name__ == "__main__":
    main()
