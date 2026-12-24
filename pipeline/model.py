"""WNBA expansion sim model (rebuild, 2026-12-15).

Builds the board for a target year from:
  players.json   inputs, real teams as of 2 Aug 2026 (built by build_players.py)
  controls.json  every constant
  teams.json     team trajectory labels
  signals.json   per-player multipliers backed out of the shipped 2028 board
  moves_2026.json  the free-agency moves the shipped 2028 board made (frozen, so the
                 played 2028 board reproduces exactly)
  drafts/*.json  resolved expansion drafts, chained into later boards

  updates.json   confirmed changes after 2 Aug 2026 (used when controls.data_refresh is true)
  signal_updates.json  reviewed per-player adjustment overrides (also refresh only)

Usage: python3 -I model.py <year> [--restricted cored_only|rookie_deal|rookie_deal_hi|rights_data] [--out board.json]
"""
import hashlib, json, os, random, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
def load(name, default=None):
    p = os.path.join(HERE, name)
    return json.load(open(p)) if os.path.exists(p) else default

C = load("controls.json")
EXPANSION = {2028: "Cleveland", 2029: "Detroit", 2030: "Philadelphia"}
HI = {"STAR", "STARTER"}


def age_mult(age):
    return next(m for mx, m in C["value"]["age_multiplier"] if age <= mx)


def age_survival(tier, age):
    curve = C["p_roster"]["age_survival"]["HI" if tier in HI else "LO"]
    keys = sorted(int(k) for k in curve)
    if age <= keys[0]:
        return curve[str(keys[0])]
    if age > keys[-1]:
        return 0.0
    return curve[str(age)]


def prng(seed, *key):
    """Per-player, per-offseason random stream: changing one player never reshuffles another."""
    h = hashlib.sha256(("|".join(map(str, (seed,) + key))).encode()).hexdigest()
    return random.Random(int(h[:16], 16))


def is_rookie_deal(p):
    if p["thru_year"] is None or p["projected_draftee"]:
        return bool(p["projected_draftee"])
    svc_at_expiry = p["service_years"] + (p["thru_year"] - 2025)
    dev = re.search(r"\b(dev|camp|hardship|training camp|min)\b", p["note"], re.I)
    young = p["thru_year"] - p["birth_year"] <= C["p_roster"]["rookie_deal_max_age_at_expiry"]
    return svc_at_expiry <= C["p_roster"]["rookie_deal_max_service_at_expiry"] and young and not dev


def core_lapsed(p):
    """2026 CBA: from the 2027 free agency on, only a player with six or fewer years of service can be cored.
    Service here counts through 2025, as in is_rookie_deal."""
    t = p["thru_year"] if p["thru_year"] is not None else C["p_roster"]["unknown_thru_default"]
    return t >= 2026 and p["service_years"] + (t - 2025) > 6


RATESET = None
LEGACY = False
PICK_VIEW = False


def resign_rate(p, rule, purpose="p"):
    """purpose 'p' = the P(roster) column; 'stay' = free-agency draw for staying with the same team."""
    r = dict(C["p_roster"]["resign_rate"])
    key = "resign_rate_set" if purpose == "p" else "stay_rate_set"
    rs = "shipped" if LEGACY else (RATESET or C["p_roster"].get(key, "shipped"))
    if rs != "shipped":
        r = C["p_roster"]["resign_rate_sets"][rs]
    rr = r.get("restricted", r["cored"])
    if PICK_VIEW and purpose == "p":
        rr = 0.99  # the expansion team takes over the rights, so a restricted player counts as controlled
    if p["cored"] and (LEGACY or not core_lapsed(p)):
        return r["cored"]
    if rule == "rookie_deal" and is_rookie_deal(p):
        return rr
    if rule == "rights_data":
        ra = p.get("rights_after")
        if ra in ("RFA", "reserved") or (ra is None and is_rookie_deal(p)):
            return rr
    if rule == "rookie_deal_hi" and is_rookie_deal(p) and p["tier"] in HI:
        return rr
    return r[p["tier"]]


def thru(p):
    if p["projected_draftee"]:
        return p["projected_draftee"]["class"] + 3
    return p["thru_year"] if p["thru_year"] is not None else C["p_roster"]["unknown_thru_default"]


SAL = None
ROOKIE_PCT = [(3, 7.0), (6, 6.0), (12, 5.0), (24, 4.0), (99, 3.9)]  # 2026 rookie scale as % of cap, by pick


def salary_pct(p, Y):
    """Item 8: pay for season Y as a share of that season's cap, and whether it is an estimate.
    Known contract year: Spotrac figure. Past the data or the deal: last known share (re-signs at about
    the same share). Draftee with no deal yet: rookie scale by pick. Nothing known: 3.9% (the minimum)."""
    global SAL
    if SAL is None:
        SAL = load("salaries.json", {"players": {}})["players"]
    import unicodedata
    k = unicodedata.normalize("NFKD", p["name"]).encode("ascii", "ignore").decode().lower().replace("-", " ").strip()
    d = SAL.get(k)
    if d:
        if str(Y) in d:
            return d[str(Y)], False
        last = max(d, key=int)
        return d[last], True
    if p["projected_draftee"]:
        return next(v for mx, v in ROOKIE_PCT if (p["projected_draftee"]["pick"] or 99) <= mx), True
    return 3.9, True


def p_roster(p, Y, rule, signals):
    cap = C["p_roster"]["cap"]
    if p.get("retired_after") is not None and Y > p["retired_after"]:
        return 0.0
    age = Y - p["birth_year"]
    if p.get("_fa_signed_after") is not None:
        extra = max(0, Y - p["_fa_signed_after"] - 2)
        P = C["p_roster"]["fa_signee_flat"] * resign_rate(p, rule) ** extra
        if extra:
            P *= age_survival(p["tier"], age)
        return round(min(cap, P), 3)
    if p["projected_draftee"]:
        n = max(0, Y - thru(p))
        return round(min(cap, C["p_roster"]["projected_draftee_flat"] * resign_rate(p, rule) ** n), 3)
    n = max(0, Y - thru(p))
    P = resign_rate(p, rule) ** n * age_survival(p["tier"], age) * signals.get(p["name"], 1.0)
    return round(min(cap, P), 3)


def apply_updates(players, moves26):
    U = load("updates.json", {})
    owner = U.get("draft_2027_owner_by_pick", {})
    new27 = U.get("draft_2027_class", {}).get("players")
    for cls in (2027, 2028):
        new = U.get(f"draft_{cls}_class", {}).get("players")
        if not new:
            continue
        slot_owner = {p["projected_draftee"]["pick"]: p["projected_draftee"]["pick_owner"]
                      for p in players if p["projected_draftee"] and p["projected_draftee"]["class"] == cls}
        players = [p for p in players if not (p["projected_draftee"] and p["projected_draftee"]["class"] == cls)]
        for d in new:
            own = d.get("owner") or (owner[str(d["pick"])] if cls == 2027 else slot_owner[d["pick"]])
            players.append({"name": d["name"], "pos": d["pos"], "birth_year": d["birth_year"],
                            "team_2026_08_02": None, "tier": d["tier"], "thru_raw": str(cls + 3), "thru_year": cls + 3,
                            "thru_confirmed": False, "service_years": 0, "cored": False,
                            "projected_draftee": {"class": cls, "pick": d["pick"], "pick_owner": own},
                            "confidence": "Low", "note": d["note"], "free_agent_after_2026": False})
    for d in U.get("new_players", []):  # players missing from the August data (not draftees)
        if not any(p["name"] == d["name"] for p in players):
            players.append(dict({"projected_draftee": None, "thru_confirmed": False, "cored": False,
                                 "confidence": "Medium", "free_agent_after_2026": False}, **{k: v for k, v in d.items() if not k.startswith("_")}))
    for p in players:
        d = p["projected_draftee"]
        if d and d["class"] == 2027 and not new27 and str(d["pick"]) in owner:
            p["projected_draftee"] = dict(d, pick_owner=owner[str(d["pick"])])
        u = U.get("players", {}).get(p["name"])
        if u:
            if "team_2026_08_02" in u:
                p["team_2026_08_02"] = u["team_2026_08_02"]; moves26.pop(p["name"], None)
            for k in ("retired_after", "thru_year", "thru_confirmed", "birth_year", "rights_after", "tier"):
                if k in u:
                    p[k] = u[k]
    return players


def build(Y, rule=None, seed=None, refresh=None, legacy=False):
    global LEGACY
    LEGACY = legacy
    if legacy:
        refresh = False
    rule = rule or C["p_roster"]["restricted_rule"]
    seed = C["free_agency"]["seed"] if seed is None else seed
    refresh = C.get("data_refresh", False) if refresh is None else refresh
    players = [dict(p) for p in load("players.json")["players"]]
    signals = dict(load("signals.json", {}).get("signals", {}))
    if refresh:
        signals.update({k: v for k, v in load("updates.json", {}).get("signals", {}).items() if not k.startswith("_")})
        signals.update(load("signal_updates.json", {}).get("signals", {}))
    traj = load("teams.json")["trajectory"]
    moves26 = dict(load("moves_2026.json", {}).get("moves", {}))
    if refresh:
        players = apply_updates(players, moves26)
    by = {p["name"]: p for p in players}
    # who is in the league for this board: drafted classes up to Y-1
    pool = [p for p in players if (not p["projected_draftee"] or p["projected_draftee"]["class"] <= Y - 1)
            and not (p.get("retired_after") is not None and p["retired_after"] < Y)]
    for p in pool:
        p["team"] = p["projected_draftee"]["pick_owner"] if p["projected_draftee"] else p["team_2026_08_02"]
        p["_fa_signed_after"] = None
    gtd = C["free_agency"]["roster_guaranteed"]
    for s in range(2026, Y - 1):  # offseasons whose signings show on board Y
        # expansion draft held in the offseason before the expansion team's first season
        if s + 1 in EXPANSION and s + 1 < Y:
            d = load(os.path.join("drafts", f"{s + 1}.json"))
            if d:
                for name in d["picks"].values():
                    if name in by:
                        by[name]["team"] = EXPANSION[s + 1]
        if s == 2026:
            for name, team in moves26.items():
                if name in by and by[name] in pool:
                    q = by[name]
                    if not LEGACY and (q["cored"] or q["tier"] not in C["free_agency"]["movable_tiers"]):
                        continue  # ruling F also undoes the shipped random moves of stars and starters
                    if not LEGACY and thru(q) > 2026:
                        continue  # signed beyond 2026 (newer contract data), so the shipped guess no longer applies
                    by[name]["team"] = team; by[name]["_fa_signed_after"] = 2026
            continue
        expiring = [p for p in pool if not p["projected_draftee"] and
                    (p["_fa_signed_after"] + 1 if p["_fa_signed_after"] is not None else thru(p)) == s]
        fa = []
        for p in sorted(expiring, key=lambda p: p["name"]):
            if age_survival(p["tier"], s + 1 - p["birth_year"]) < 0.5:
                continue  # treated as retired: stays listed on old team with near-zero P
            if not LEGACY and ((p["cored"] and not core_lapsed(p)) or p["tier"] not in C["free_agency"]["movable_tiers"]):
                continue  # stars, starters and cored players stay put (ruling F)
            if prng(seed, "resign", p["name"], s).random() >= resign_rate(p, rule, "stay"):
                fa.append(p)
        teams = sorted({p["team"] for p in pool} | {EXPANSION[y] for y in EXPANSION if y <= s + 1})
        count = {t: sum(1 for p in pool if p["team"] == t and p not in fa) for t in teams}
        fa.sort(key=lambda p: -C["value"]["tier_weight"][p["tier"]])
        for p in fa:
            open_t = [t for t in teams if count[t] < gtd and t != p["team"]]
            if not open_t:
                continue
            vet = (s + 1 - p["birth_year"]) >= C["free_agency"]["veteran_age"]
            w = [C["free_agency"]["fit_weight"] if (vet and traj.get(t) == "contender") or
                 (not vet and traj.get(t) in ("rebuilding", "rising")) else 1.0 for t in open_t]
            t = prng(seed, "dest", p["name"], s).choices(open_t, weights=w)[0]
            count[p["team"]] -= 1; count[t] += 1
            p["note"] = f"Left {p['team']} in free agency after {s}. Signed by {t} ({traj.get(t, 'new')}, {gtd - count[t] + 1} roster spots open)."
            p["team"] = t; p["_fa_signed_after"] = s
    if Y in EXPANSION:
        pass  # the expansion team itself has no roster on its own board
    N = C["draft"]["protections_per_team"]; cut = C["flags"]["likely_cutoff"]
    data = {}
    for p in pool:
        P = p_roster(p, Y, rule, signals)
        global PICK_VIEW
        PICK_VIEW = True; Pp = p_roster(p, Y, rule, signals); PICK_VIEW = False
        age = Y - p["birth_year"]
        row = {"name": p["name"], "pos": p["pos"], "age": age, "tier": p["tier"],
               "thru": p["thru_raw"] if p["_fa_signed_after"] is None else str(p["_fa_signed_after"] + 1),
               "final": P, "value": round(C["value"]["tier_weight"][p["tier"]] * age_mult(age) * P, 1),
               "conf": p["confidence"], "svc": p["service_years"], "team": p["team"],
               "cored": p["cored"], "draftee": bool(p["projected_draftee"]),
               "fa": p["_fa_signed_after"] is not None, "carried": False, "note": p["note"],
               "likely": P >= cut}
        if not legacy:  # backtest fix B: the expansion team's view, used for the "likely pick" tag
            sal, est = salary_pct(p, Y)
            row["sal"] = sal; row["sal_est"] = est
            # item 8: a max deal (about 17-20% of the cap) cuts the pick score by up to a quarter (judgment, not backtested)
            row["pick"] = round(C["value"]["tier_weight"][p["tier"]] * age_mult(age) * Pp * (1 - 0.25 * min(1.0, sal / 20)), 1)
            # free-agent status at the draft (held in December before season Y): the deal has ended and no team
            # keeps her rights (not restricted, reserved or cored). Only one such player can be taken, as the PUFA.
            end = (p["_fa_signed_after"] + 1) if p["_fa_signed_after"] is not None else thru(p)
            ra = p.get("rights_after")
            held = ra in ("RFA", "reserved") or (ra is None and is_rookie_deal(p)) or (p["cored"] and not core_lapsed(p))
            row["ufa"] = bool(not p["projected_draftee"] and end < Y and not held)
            row["svc_draft"] = (Y - 1 - p["projected_draftee"]["class"]) if p["projected_draftee"] else p["service_years"] + max(0, Y - 1 - 2025)
        data.setdefault(p["team"], []).append(row)
    for t, ps in data.items():
        ps.sort(key=lambda r: (-r["likely"], -r["value"]))
        top = {r["name"] for r in [r for r in ps if r["likely"]][:N]}
        for r in ps:
            r["suggest"] = r["name"] in top
    return data


if __name__ == "__main__":
    Y = int(sys.argv[1]); rule = None; out = None
    a = sys.argv[2:]
    if "--restricted" in a: rule = a[a.index("--restricted") + 1]
    if "--out" in a: out = a[a.index("--out") + 1]
    d = build(Y, rule)
    s = json.dumps(d, indent=1)
    open(out, "w").write(s) if out else print(s)
