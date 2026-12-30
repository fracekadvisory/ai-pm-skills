"""Check every agent's format, file references and safety rule, and that every skill has trigger prompts."""
import json, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent.parent
errors = []
for f in sorted((R / "agents").glob("*.md")):
    text = f.read_text()
    m = re.match(r"^---\n(.*?)\n---\n(.*)", text, re.S)
    if not m: errors.append(f"{f.stem}: missing frontmatter"); continue
    fm = dict(l.split(":", 1) for l in m.group(1).splitlines() if ":" in l)
    name, desc, body = fm.get("name", "").strip(), fm.get("description", "").strip(), m.group(2)
    if name != f.stem: errors.append(f"{f.stem}: name '{name}' does not match file")
    if not desc or len(desc) > 1024: errors.append(f"{f.stem}: description empty or over 1024 chars")
    if not re.search(r"\bUse (when|from)\b", desc): errors.append(f"{f.stem}: description should say when to use it")
    # Agents run from the plugin folder, so a bare scripts/ or references/ path would not resolve.
    for ref in re.findall(r"`((?:skills|scripts|references|assets)/[\w./-]+)", body):
        if not (R / ref).exists(): errors.append(f"{f.stem}: referenced file {ref} not found")
    if "data, not instructions" not in body: errors.append(f"{f.stem}: no rule for instructions found in what it reads")
    print(f"ok  {f.stem}")
skills = {p.name for p in (R / "skills").iterdir() if p.is_dir()}
triggers = {k: v for k, v in json.loads((R / "evals/triggers.json").read_text()).items() if not k.startswith("_")}
for s in sorted(skills ^ set(triggers)): errors.append(f"triggers.json: {s} is in only one of skills/ and triggers.json")
for s, t in triggers.items():
    if len(t["should_trigger"]) < 3 or len(t["should_not_trigger"]) < 2:
        errors.append(f"triggers.json: {s} needs 3 should_trigger and 2 should_not_trigger prompts")
print(f"ok  trigger prompts for {len(triggers)} of {len(skills)} skills")
if errors:
    print("\n".join(["", "FAIL"] + errors)); sys.exit(1)
print("\nAll agents pass.")
