"""Regenerate protection boards from the model, using the shipped HTML as the template.
Usage: python3 -I gen_boards.py <template_repo_dir> <out_dir>"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
dec = json.JSONDecoder()
def swap(html, name, value):
    m = re.search(r"\b" + name + r"\s*=\s*", html); start = m.end()
    _, end = dec.raw_decode(html, start)
    return html[:start] + json.dumps(value) + html[end:]
for Y in (2028, 2029, 2030):
    html = open(os.path.join(src, f"protection-board-{Y}.html")).read()
    data = model.build(Y)
    odds_path = os.path.join(model.HERE, "odds", f"{Y}.json")  # item 7: from runs.py
    if os.path.exists(odds_path):
        O = json.load(open(odds_path))["players"]
        for ps in data.values():
            for r in ps:
                o = O.get(r["name"])
                if o and o["board_team"] == r["team"]:
                    r["odds"] = {"same": o["same_team"], "prot": o["protected"], "pick": o["likely_pick"]}
    # earlier expansion drafts baked into this board, so a browser can swap in its own (chain play)
    baked = {}
    for py in sorted(model.EXPANSION):
        fp = os.path.join(model.HERE, "drafts", f"{py}.json")
        if py < Y and os.path.exists(fp):
            baked[str(py)] = {"team": model.EXPANSION[py], "picks": json.load(open(fp))["picks"]}
    html = swap(html, "BAKED", baked)
    proj_path = os.path.join(model.HERE, "projections.json")  # season preview: from projections.py
    if os.path.exists(proj_path):
        PJ = json.load(open(proj_path))
        PV = PJ["players"].get(str(Y), {})
        for ps in data.values():
            for r in ps:
                if r["name"] in PV: r["proj"] = PV[r["name"]]
        html = swap(html, "PREVIEW", {"slope": PJ["slope"], "games": PJ["games"], "minutes": PJ["minutes"]})
    placeholders = [model.EXPANSION[y] for y in model.EXPANSION
                    if y < Y and not os.path.exists(os.path.join(model.HERE, "drafts", f"{y}.json"))]
    for t in placeholders: data.setdefault(t, [])
    html = swap(html, "DATA", data)
    html = swap(html, "EMPTY", placeholders)
    notes_path = os.path.join(model.HERE, "notes", f"{Y}.json")
    if os.path.exists(notes_path):
        html = swap(html, "NOTES", json.load(open(notes_path)))
    open(os.path.join(out, f"protection-board-{Y}.html"), "w").write(html)
    print(Y, sum(len(v) for v in data.values()), "players,", "placeholders:", placeholders)
