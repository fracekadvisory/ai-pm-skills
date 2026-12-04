"""Turn an evidence ledger (and optional PRD tasks) into a build plan for a linked discovery hub.

Usage: python hub_plan.py evidence.jsonl [--tasks tasks.json] [--tracker notion|linear] [--out hub.json]
Prints the funnel summary for the hub's overview page. With --out, writes the plan:
one database per layer with its properties and two-way relations, every row with its
relations by ledger id, and the tasks as Notion rows or Linear issues.
"""
import json, sys, collections

DBS = [  # layer prefix, database name, title field, properties
    ("Q", "Questions", "question", ["answered_by"]),
    ("S", "Sources", "title", ["kind", "date", "locator"]),
    ("F", "Evidence", "claim", ["strength", "stage", "segment", "job", "count"]),
    ("I", "Insights", "statement", []),
    ("J", "Opportunities", "job", ["label", "horizon"]),
    ("A", "Assumptions", "statement", ["risk", "status", "test"]),
    ("T", "Tensions", "pulls", ["reopen_if"]),
    ("D", "Decisions", "call", ["rejected", "why", "tradeoff", "change_mind"]),
    ("M", "Metrics", "name", ["baseline", "target"]),
    ("P", "Prompt log", "purpose", ["prompt", "review", "corrections"]),
]
REL = [  # from layer, field, to layer, relation name, reverse name
    ("F", "sources", "S", "Sources", "Evidence"),
    ("I", "findings", "F", "Evidence", "Insights"),
    ("I", "against", "F", "Evidence against", "Contradicts"),
    ("A", "findings", "F", "Evidence", "Assumptions"),
    ("D", "insights", "I", "Insights", "Decisions"),
    ("D", "findings", "F", "Evidence", "Decisions"),
    ("D", "tensions", "T", "Tensions", "Decisions"),
    ("D", "assumptions", "A", "Assumptions", "Decisions"),
    ("J", "bet", "D", "Decision", "Opportunities"),
    ("M", "decision", "D", "Decision", "Metrics"),
]
STRENGTH = {"O": "Observed", "R": "Reported", "A": "Assumed"}

def L(v):
    return v if isinstance(v, list) else ([v] if v else [])

def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__); sys.exit(2)
    rows = [json.loads(l) for l in open(a[0], encoding="utf-8") if l.strip()]
    by = {r["id"]: r for r in rows}
    tasks = json.load(open(a[a.index("--tasks") + 1])) if "--tasks" in a else []
    tracker = a[a.index("--tracker") + 1] if "--tracker" in a else "notion"
    layer = collections.defaultdict(list)
    for r in rows:
        layer[r["id"][0]].append(r)
    label_to_j = {r["label"]: r["id"] for r in layer["J"]}
    plan = {"databases": [], "rows": [], "tasks": []}
    for p, name, title, props in DBS:
        rels = [(rn, to) for fr, f, to, rn, _ in REL if fr == p] + [(rv, fr) for fr, f, to, _, rv in REL if to == p]
        if p == "F" and layer["J"]:
            rels.append(("Opportunity", "J"))
        if p == "J":
            rels.append(("Evidence", "F"))
        plan["databases"].append({"layer": p, "name": name, "title": title, "properties": ["ID"] + props,
                                  "relations": [{"name": n, "to": dict((x[0], x[1]) for x in DBS)[t]} for n, t in rels]})
    for r in rows:
        p = r["id"][0]
        d = next(x for x in DBS if x[0] == p)
        t = r.get(d[2])
        row = {"database": d[1], "ID": r["id"], "title": " / ".join(t) if isinstance(t, list) else t,
               "properties": {k: (STRENGTH.get(r[k], r[k]) if k == "strength" else r[k]) for k in d[3] if k in r}, "relations": {}}
        for fr, f, to, rn, _ in REL:
            if fr == p and L(r.get(f)):
                row["relations"][rn] = L(r.get(f))
        if p == "F" and r.get("job") in label_to_j:
            row["relations"]["Opportunity"] = [label_to_j[r["job"]]]
        plan["rows"].append(row)
    if tasks:
        plan["databases"].append({"layer": "TK", "name": "Tasks" if tracker == "notion" else "Linear issues",
                                  "title": "title", "properties": ["ID", "owner", "depends_on", "size"],
                                  "relations": [{"name": "Decisions", "to": "Decisions"}]})
    for t in tasks:
        body = "Acceptance criteria:\n" + "\n".join("- " + x for x in L(t.get("acceptance"))) + \
               "\n\nEval gate: " + (t.get("eval_gate") or "none") + \
               "\nRequirements: " + ", ".join(L(t.get("requirements"))) + "\nTraces to: " + ", ".join(L(t.get("decisions")))
        item = {"ID": t["id"], "title": t["title"], "description": body, "owner": t.get("owner"),
                "depends_on": L(t.get("depends_on")), "size": t.get("size"), "decisions": L(t.get("decisions"))}
        if tracker == "linear":
            item["labels"] = ["discovery-loop"] + (["eval-gate"] if t.get("eval_gate") else [])
        plan["tasks"].append(item)
    if "--out" in a:
        json.dump(plan, open(a[a.index("--out") + 1], "w"), indent=1)
    st = collections.Counter(r.get("strength") for r in layer["F"])
    hz = collections.Counter(r.get("horizon") for r in layer["J"])
    srcs = collections.Counter(r.get("kind") for r in layer["S"])
    print("Where it stands")
    print(f"{len(layer['S'])} sources (" + ", ".join(f"{n} {k}" for k, n in srcs.most_common()) + ")")
    print(f"→ {len(layer['F'])} evidence rows ({st['O']} observed, {st['R']} reported, {st['A']} assumed)")
    print(f"→ {len(layer['I'])} insights")
    print(f"→ {len(layer['J'])} opportunities (" + ", ".join(f"{hz[h]} {h}" for h in ("now", "next", "later", "not now") if hz[h]) + ")")
    print(f"→ {len(layer['D'])} decisions, {len(layer['M'])} metrics, {sum(1 for r in layer['A'] if r.get('status') == 'open')} open assumptions")
    if tasks:
        print(f"→ {len(tasks)} tasks in {'Linear' if tracker == 'linear' else 'Notion'}, {sum(1 for t in tasks if t.get('eval_gate'))} with an eval gate")
    nrel = sum(len(v) for r in plan["rows"] for v in r["relations"].values())
    print(f"\nPlan: {len(plan['databases'])} databases, {len(plan['rows'])} rows, {nrel} relation links" + (f", {len(tasks)} tasks" if tasks else ""))

if __name__ == "__main__":
    main()
