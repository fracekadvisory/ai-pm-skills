"""Zip every skill as a .skill file for upload in the Claude apps.

Run:    python tools/package_skills.py [out_dir]     (default: dist/, which is not committed)
Output: one <skill>.skill per skill, plus ai-pm-skills-all.zip holding all of them.
"""
import pathlib, sys, zipfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / "dist")
OUT.mkdir(parents=True, exist_ok=True)
made = []
for d in sorted(p for p in (ROOT / "skills").iterdir() if p.is_dir()):
    path = OUT / f"{d.name}.skill"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(d.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts: z.write(f, f.relative_to(d.parent))
    made.append(path)
with zipfile.ZipFile(OUT / "ai-pm-skills-all.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for p in made: z.write(p, p.name)
print(f"{len(made)} skills packaged in {OUT}")
