"""Build a resolution board (resolution-board-<year>.html) from a group's draft results, and save
the resolved picks for the next board.

  python3 gen_resolution.py results.txt            # build the resolution board for that draft
  python3 gen_resolution.py --save-draft resolved.txt   # after the group resolves: write drafts/<year>.json

The input file holds what a board's export box shows (the "RESULTS ..." text, plain JSON), or a
share link (#p= or #z=). The first form needs a protection board's "Draft results" export; the
second needs the resolution board's own export. Template: ../resolution-board-2028.html."""
import base64, collections, json, os, re, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)

def read_export(path):
    s = open(path, encoding="utf-8").read().strip()
    m = re.search(r"#([pz])=([A-Za-z0-9_-]+)", s)
    if m:
        raw = base64.urlsafe_b64decode(m.group(2) + "=" * (-len(m.group(2)) % 4))
        s = (zlib.decompress(raw, -15) if m.group(1) == "z" else raw).decode("utf-8")
    return json.loads(s[s.index("{"):])

def board_data(year):
    s = open(os.path.join(ROOT, f"protection-board-{year}.html"), encoding="utf-8").read()
    i = s.index("const DATA = ") + len("const DATA = ")
    return json.JSONDecoder().raw_decode(s[i:])[0]

def build(res):
    year, exp = int(res["draft"]), res["expansion"]
    people = res.get("people") or list(res["allDrafts"])
    drafts = res["allDrafts"]; canon = res.get("canonical") or people[0]
    D = board_data(year); by = {(t, p["name"]): p for t, ps in D.items() for p in ps}
    prot = res.get("protections", {})
    decisions = []
    for t in D:
        votes = collections.OrderedDict()
        for who in people:
            n = drafts.get(who, {}).get(t)
            if n: votes.setdefault(n, []).append(who)
        if not votes: continue
        opts = []
        for n, who in sorted(votes.items(), key=lambda kv: -len(kv[1])):
            p = by.get((t, n), {})
            opts.append({"name": n, "votes": len(who), "who": who, "pos": p.get("pos", ""), "age": p.get("age"),
                         "tier": p.get("tier", ""), "value": p.get("value"), "final": p.get("final"),
                         "conf": p.get("conf", ""), "note": (p.get("note") or "")[:160]})
        top = opts[0]["votes"]; voters = sum(o["votes"] for o in opts)
        status = "agreed" if len(opts) == 1 and voters == len(people) else "majority" if top * 2 > len(people) else "split"
        default = opts[0]["name"] if status != "split" else drafts.get(canon, {}).get(t, opts[0]["name"])
        exposed = sum(1 for p in D[t] if p["likely"] and p["name"] not in set(prot.get(t, [])))
        decisions.append({"team": t, "status": status, "options": opts, "default": default, "exposed": exposed})
    order = {"split": 0, "majority": 1, "agreed": 2}
    decisions.sort(key=lambda d: order[d["status"]])
    return {"year": year, "expansion": exp, "people": people, "decisions": decisions, "rosterMax": 14, "rosterGtd": 12,
            "protections": prot, "assign": res.get("assign", {}), "allDrafts": drafts}

def write_board(ctx):
    y, exp, n = ctx["year"], ctx["expansion"], len(ctx["people"])
    s = open(os.path.join(ROOT, "resolution-board-2028.html"), encoding="utf-8").read()
    i = s.index("const CTX = ") + len("const CTX = "); j = i + json.JSONDecoder().raw_decode(s[i:])[1]
    s = s[:i] + json.dumps(ctx, ensure_ascii=False) + s[j:]
    words = {2: "Two", 3: "Three", 4: "Four", 5: "Five"}.get(n, str(n))
    reps = [("<title>2028 Resolution Board - Cleveland</title>", f"<title>{y} Resolution Board - {exp}</title>"),
            ("<h1>2028 Resolution Board</h1>", f"<h1>{y} Resolution Board - {exp}</h1>"),
            ("Three rosters into one.", f"{words} rosters into one."),
            ("competitive in 2028, or built for 2031?", f"competitive in {y}, or built for {y + 3}?"),
            ("Work the red three-way splits and the amber majorities.", "Work the red splits and the amber majorities."),
            ("Built from the 2028 session export.", f"Built from the {y} session export."),
            ("the player is on a 2028 roster", f"the player is on a {y} roster"),
            ("Player data current to 2 August 2026.", "Player data as on the protection board."),
            ("Canonical roster - paste this back to Claude", "Canonical roster"),
            ("split:'THREE-WAY SPLIT'", "split:'SPLIT'"),
            ("Agreed - all three of you picked the same player", "Agreed - everyone picked the same player")]
    for a, b in reps:
        if a in s: s = s.replace(a, b)
    s = s.replace("\u2014", "-")
    out = os.path.join(ROOT, f"resolution-board-{y}.html")
    open(out, "w", encoding="utf-8").write(s)
    return out

def save_draft(res):
    y = int(res["draft"]); picks = dict(res["selections"])
    out = os.path.join(HERE, "drafts", f"{y}.json")
    json.dump({"_note": f"{res['expansion']} {y} expansion draft: resolved pick per team ({', '.join(res.get('people', []))}).",
               "year": y, "picks": picks}, open(out, "w"), indent=1, ensure_ascii=False)
    return out

if __name__ == "__main__":
    if sys.argv[1] == "--save-draft":
        res = read_export(sys.argv[2]); print("wrote", save_draft(res), len(res["selections"]), "picks")
    else:
        ctx = build(read_export(sys.argv[1]))
        print("wrote", write_board(ctx), {k: sum(d["status"] == k for d in ctx["decisions"]) for k in ("split", "majority", "agreed")})
