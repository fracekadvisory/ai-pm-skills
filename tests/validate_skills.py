"""Check every skill against the Agent Skills authoring rules."""
import pathlib, re, sys, zipfile
root = pathlib.Path(__file__).resolve().parent.parent / "skills"
KIT = (root.parent / "tools" / "visual-kit.md").read_text()
errors = []
for d in sorted(p for p in root.iterdir() if p.is_dir()):
    f = d / "SKILL.md"
    if not f.exists(): errors.append(f"{d.name}: no SKILL.md"); continue
    text = f.read_text()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not m: errors.append(f"{d.name}: missing frontmatter"); continue
    fm = dict(l.split(":", 1) for l in m.group(1).splitlines() if ":" in l)
    name, desc = fm.get("name", "").strip(), fm.get("description", "").strip()
    if name != d.name: errors.append(f"{d.name}: name '{name}' does not match folder")
    if not re.fullmatch(r"[a-z0-9-]{1,64}", name): errors.append(f"{d.name}: name must be lowercase letters, digits, hyphens, max 64")
    if "claude" in name or "anthropic" in name: errors.append(f"{d.name}: reserved word in name")
    if not desc or len(desc) > 1024: errors.append(f"{d.name}: description empty or over 1024 chars ({len(desc)})")
    if "<" in desc or ">" in desc: errors.append(f"{d.name}: angle brackets in description")
    if "Use when" not in desc: errors.append(f"{d.name}: description should say when to use it")
    if re.match(r"^(I|You|We)\b", desc): errors.append(f"{d.name}: description should be third person")
    # Every deliverable opens with the answer, and the examples and templates show it.
    if "\n## Deliver it\n" not in text: errors.append(f"{d.name}: no 'Deliver it' section")
    for part in ("references/example.md", "assets/template.md"):
        head = "\n".join((d / part).read_text().splitlines()[:3]) if (d / part).exists() else ""
        if "**Bottom line.**" not in head: errors.append(f"{d.name}: {part} does not open with a bottom line")
    if (d / "references/visual-kit.md").read_text() != KIT: errors.append(f"{d.name}: visual-kit.md differs from tools/visual-kit.md")
    nums = [int(n) for n in re.findall(r"^## (\d+)\.", text, re.M)]
    if nums != sorted(nums): errors.append(f"{d.name}: numbered sections are out of order {nums}")
    lines = text.count("\n")
    if lines > 500: errors.append(f"{d.name}: SKILL.md is {lines} lines (keep under 500)")
    for ref in re.findall(r"`((?:scripts|references|assets)/[\w./-]+)", text):
        if not (d / ref).exists(): errors.append(f"{d.name}: referenced file {ref} not found")
    print(f"ok  {name:24s} desc {len(desc):4d} chars, {lines:3d} lines")
# The files people download must match the skills. Rebuild with tools/package_skills.py.
for d in sorted(p for p in root.iterdir() if p.is_dir()):
    z = root.parent / "downloads" / f"{d.name}.skill"
    want = {str(f.relative_to(root)): f.read_bytes() for f in d.rglob("*") if f.is_file() and "__pycache__" not in f.parts}
    if not z.exists(): errors.append(f"{d.name}: no download; run tools/package_skills.py"); continue
    with zipfile.ZipFile(z) as f: have = {n: f.read(n) for n in f.namelist()}
    if have != want: errors.append(f"{d.name}: download is out of date; run tools/package_skills.py")
if errors:
    print("\n".join(["", "FAIL"] + errors)); sys.exit(1)
print("\nAll skills pass.")
