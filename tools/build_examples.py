"""Render each skill's worked example as a self-contained visual report page.

Output: skills/<skill>/assets/example.html (also the visual template the skill points to).
Run:    python tools/build_examples.py
Needs:  pip install markdown
"""
import html, json, pathlib, re
import markdown

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "tools" / "visuals.json").read_text())
KIT = DATA["kit"]
REPO = "https://github.com/fracekadvisory/ai-pm-skills"

KPIS = {
 "ai-ux-risk-map": [("6", "workflow steps mapped"), ("2", "steps where a missed action costs High"), ("3", "trust moments designed")],
 "ai-product-strategy": [("3", "advantages, each with a mechanism"), ("2", "stress tests passed"), ("3", "dated kill criteria")],
 "ai-prototype": [("56%", "of drafts sent with light edits (bar: 50%)"), ("−28%", "handle time on target tickets"), ("4 days", "to build with coding agents")],
 "eval-suite": [("6", "failure types from 60 real traces"), ("0.91", "grader catch rate on bad outputs"), ("100%", "on must-pass categories")],
 "context-rag-debug": [("0.70 → 0.90", "retrieval recall in the top 5"), ("3", "wrong answers, three different causes"), ("6,000", "token context budget")],
 "agent-workflow-design": [("Fixed", "workflow, not an agent"), ("$150", "refund limit enforced in code"), ("6", "boundary tests, 5 runs each")],
 "model-compare": [("92 / 8", "routing split, model M / model L"), ("$22", "per 1,000 drafts, cached"), ("40 × 3", "prompts × runs per model")],
 "ai-cost-reliability": [("1.9¢", "cost per draft after levers"), ("42% / 46%", "margin, typical / heavy"), ("6", "failure modes with a recovery")],
 "ai-case-study": [("−28%", "handle time"), ("81% → 94%", "common-case eval pass rate"), ("1", "failure told with its fix")],
 "ai-pm-interview-prep": [("11 / 25", "first answer, five dimensions"), ("1", "most valuable improvement"), ("2 min", "model answer to say out loud")],
 "icp-builder": [("640", "workspaces match the S1 rules"), ("91% vs 68%", "12-month retention, S1 vs the rest"), ("3 of 9", "traits separate best from worst")],
 "discovery-research": [("55%", "of return time is the eligibility check"), ("12 + 6", "interviews and screen recordings"), ("1", "belief the evidence overturned")],
 "competitive-teardown": [("5", "options compared on 4 jobs"), ("1", "job nobody serves in the ticket"), ("3", "moves, each with a kill signal")],
 "saas-product-teardown": [("29", "screens mapped, 12 plan-gated"), ("9 steps", "to decide a return, 3m40s"), ("22m40s", "sign-up to first value")],
 "feedback-synthesis": [("120", "items from 4 channels"), ("81.0", "top theme score: eligibility checks"), ("27 / 30", "agent codes confirmed by hand")],
 "prototype-review": [("1m20s", "to decide a return, from 3m40s"), ("3 of 6", "real issues the simulated panel caught"), ("8 of 8", "agents decided correctly")],
 "discovery-loop": [("60", "ledger lines, 0 errors"), ("5 of 5", "questions answered"), ("1", "bet, with its riskiest assumption")],
 "ai-prd": [("11", "requirements, each traced to a decision"), ("160", "eval cases, 3 must-pass categories"), ("12", "tasks, 9 gated by evals")],
 "market-sizing": [("$121k–$495k", "year-one range, bottom-up"), ("$32k", "a year per point of S1 retention"), ("78%", "of the upside rests on assumed inputs")],
 "gtm-readiness": [("61%", "ready across 6 functions"), ("5", "blockers before go/no-go"), ("GO", "scoped, if 3 fixes land")],
 "discovery-hub": [("11", "linked databases"), ("75", "relation links, every one traceable"), ("12", "Linear issues with eval gates")],
}
LABELS = {"ai-ux-risk-map": "Risk map", "ai-product-strategy": "Strategy", "ai-prototype": "Prototype", "eval-suite": "Evals",
          "context-rag-debug": "Context and retrieval", "agent-workflow-design": "Agent design", "model-compare": "Model choice",
          "ai-cost-reliability": "Cost and reliability", "ai-case-study": "Case study", "ai-pm-interview-prep": "Interview practice",
          "icp-builder": "ICP", "discovery-research": "Discovery", "competitive-teardown": "Competitive", "saas-product-teardown": "Product teardown",
          "feedback-synthesis": "Feedback", "prototype-review": "Prototype review", "discovery-loop": "Discovery loop", "ai-prd": "AI PRD",
          "market-sizing": "Market sizing", "gtm-readiness": "GTM readiness", "discovery-hub": "Discovery hub"}

PAGE_CSS = """
:root{--ink:#1d1d1f;--sub:#6e6e73;--line:#e3e3e8;--bg:#f5f5f7;--blue:#0071e3}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;font-family:Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;color:var(--ink);background:#fff;line-height:1.5}
.wrap{max-width:1040px;margin:0 auto;padding:0 28px}
.top{background:#000;color:#fff;padding:56px 0 48px}
.top .tag{display:inline-flex;gap:8px;align-items:center;font-size:13px;font-weight:600;color:#a1a1a6}
.top .tag code{font-family:ui-monospace,Menlo,monospace;color:#2997ff;font-weight:500}
.top h1{font-family:"Inter Tight",Inter,sans-serif;font-size:clamp(34px,5vw,56px);letter-spacing:-.035em;line-height:1.04;margin:12px 0 10px}
.top p{margin:0;color:#a1a1a6;font-size:18px;max-width:760px}
.kpi{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:24px;margin-top:36px}
.kpi b{display:block;font-family:"Inter Tight",Inter,sans-serif;font-size:clamp(28px,3.6vw,42px);letter-spacing:-.03em;line-height:1.05;background:linear-gradient(90deg,#fff,#a1c9ff);-webkit-background-clip:text;background-clip:text;color:transparent}
.kpi span{display:block;font-size:13.5px;color:#a1a1a6;margin-top:6px}
.answer{margin:36px 0 0;border-left:4px solid var(--blue);padding:2px 0 2px 22px}.answer span{display:block;font-size:13px;font-weight:600;color:var(--blue);margin-bottom:6px}
.answer p{margin:0;font-family:"Inter Tight",Inter,sans-serif;font-size:clamp(19px,2.1vw,23px);line-height:1.42;letter-spacing:-.012em;font-weight:500;max-width:880px;text-wrap:pretty}
.vis svg.sc{display:block;max-width:640px;margin:0 auto}
.glance{margin:40px 0 8px}.glance>h2,.doc-body h2{font-family:"Inter Tight",Inter,sans-serif;font-size:28px;letter-spacing:-.025em;margin:0 0 14px}
.vis{background:var(--bg);border-radius:22px;padding:22px 22px 24px}
.vh{display:flex;justify-content:space-between;gap:12px;font-size:13px;font-weight:600;color:var(--sub);margin-bottom:14px}
.sub{font-size:14px;font-weight:600;color:var(--ink);margin-bottom:10px}.vn{font-size:13.5px;line-height:1.55;color:var(--sub);margin:12px 0 0}
.doc-body{margin:44px 0 64px}
.doc-body h1{display:none}
.doc-body h2{margin-top:44px;padding-top:28px;border-top:1px solid var(--line)}
.doc-body h3{font-size:19px;margin:26px 0 8px}
.doc-body p,.doc-body li{font-size:16px;line-height:1.65;color:#1d1d1f}
.doc-body p strong:first-child{color:var(--ink)}
.doc-body ul,.doc-body ol{padding-left:22px}
.doc-body code{font-family:ui-monospace,Menlo,monospace;font-size:13.5px;background:var(--bg);border-radius:6px;padding:2px 6px}
.doc-body pre{background:#0b0b0d;color:#d2d2d7;border-radius:14px;padding:16px 18px;overflow-x:auto}
.doc-body pre code{background:none;color:inherit;padding:0}
.tw{overflow-x:auto;margin:16px 0;border-radius:14px;box-shadow:0 0 0 1px var(--line)}
.doc-body table{width:100%;border-collapse:collapse;font-size:14px;background:#fff}
.doc-body th{text-align:left;font-size:12.5px;color:var(--sub);font-weight:600;background:#fbfbfd;padding:10px 12px;white-space:nowrap}
.doc-body td{padding:10px 12px;border-top:1px solid #ececf0;vertical-align:top;line-height:1.5}
.doc-body td:first-child{font-weight:600}
.doc-body hr{border:0;border-top:1px solid var(--line);margin:32px 0}
.scenario{background:var(--bg);border-radius:16px;padding:16px 18px;font-size:15px;line-height:1.6}
.doc-body .au{white-space:normal;display:inline-block;line-height:1.3;border-radius:9px}.cn{display:block;font-size:12.5px;color:var(--sub);margin-top:4px}
.badge{display:inline-block;font-size:11.5px;font-weight:700;border-radius:980px;padding:3px 10px;white-space:nowrap}
.badge.pass{background:#e8f5ec;color:#1a7f37}.badge.fail{background:#ffe4e1;color:#c0392b}.badge.info{background:#eaf2fd;color:#0b4f96}
.foot{border-top:1px solid var(--line);padding:22px 0 40px;font-size:13.5px;color:var(--sub);display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
.foot a{color:var(--blue);text-decoration:none}
@media(max-width:760px){.kpi{grid-template-columns:1fr;gap:18px}.wrap{padding:0 18px}
.moat,.stx,.cases,.board,.bas,.cmg{grid-template-columns:1fr!important}.flow2{flex-wrap:wrap}.fs{flex:1 1 44%}
.top{padding:40px 0 34px}.top .tag{flex-wrap:wrap;gap:2px 8px}.top .tag code{white-space:nowrap}.vis{padding:18px 16px 20px}.vis .rm{display:block;overflow-x:auto}.vis .rm th,.vis .rm td{padding-left:7px;padding-right:7px}.vis .stack{height:auto;min-height:38px}.vis .stack i{padding:5px 4px;min-width:0;font-size:10.5px;letter-spacing:-.01em;line-height:1.2;white-space:normal}
.inj{grid-template-columns:1fr}.hbr{grid-template-columns:110px minmax(0,1fr) 40px}.gr{grid-template-columns:90px minmax(0,1fr) 80px}.mr2{grid-template-columns:100px minmax(0,1fr) 46px}}
@media print{*{-webkit-print-color-adjust:exact;print-color-adjust:exact}.top{background:#fff;color:#1d1d1f;padding:0 0 18px;border-bottom:1px solid var(--line)}.top p,.top .tag,.kpi span{color:#6e6e73}.kpi b{background:none;color:#1d1d1f}
.vis,.answer,.tw,.scenario,tr{break-inside:avoid}h2,h3{break-after:avoid}.wrap{max-width:none;padding:0}.tw{overflow:visible}.doc-body th{white-space:normal}.vis .rm{display:table}.doc-body th,.doc-body td{padding:6px 7px;font-size:9pt}.doc-body td code{font-size:8pt;overflow-wrap:anywhere;padding:1px 3px}.doc-body pre{white-space:pre-wrap;font-size:8.5pt}.doc-body h2{margin-top:26px;padding-top:18px}.doc-body p,.doc-body li{font-size:11pt}}
"""

CHIP = {"L": "lo", "M": "md", "H": "hi"}
PILL = {"Act silently": "a4", "Act and report": "a3", "Act with confirmation": "a2", "Suggest": "a1",
        "Human only": "a0", "Person only": "a0"}

def enhance(body):
    # risk chips: "L / M / H"
    body = re.sub(r"<td>([LMH]) / ([LMH]) / ([LMH])\s*(?:\(([^<]*)\))?</td>",
                  lambda m: "<td>" + "".join(f'<i class="ch {CHIP[x]}">{x}</i>' for x in m.groups()[:3])
                  + (f'<span class="cn">{m.group(4)}</span>' if m.group(4) else "") + "</td>", body)
    # autonomy pills
    def pill(m):
        txt = m.group(1)
        for k, c in PILL.items():
            if txt.startswith(k):
                rest = txt[len(k):]
                return f'<td><span class="au {c}">{k}</span>{rest}</td>'
        return m.group(0)
    body = re.sub(r"<td>(?:<strong>)?((?:Act silently|Act and report|Act with confirmation|Suggest|Human only|Person only)[^<]*)(?:</strong>)?</td>", pill, body)
    # pass / fail badges
    body = re.sub(r"<td>(Pass|Accepted for gating)</td>", r'<td><span class="badge pass">\1</span></td>', body)
    body = re.sub(r"<td>(\d+/\d+)</td>", r'<td><span class="badge pass">\1</span></td>', body)
    body = re.sub(r"<td>(\d+) of (\d+)</td>", lambda m: f'<td><span class="badge {"pass" if m[1] == m[2] else "fail"}">{m[1]} of {m[2]}</span></td>', body)
    # evidence labels [O] [R] [A]
    for tag, cls, word in (("O", "o", "observed"), ("R", "r", "reported"), ("A", "a", "assumed")):
        body = re.sub(r"<strong>\[" + tag + r"\]</strong>|\[" + tag + r"(?:, ([^\]]+))?\]",
                      lambda m: f'<i class="ev {cls}">{word}{", " + m.group(1) if m.groups() and m.group(1) else ""}</i>', body)
    # keep ids such as R-01 on one line
    body = re.sub(r"<td>([A-Z]{1,2}-\d+)</td>", r'<td style="white-space:nowrap">\1</td>', body)
    # wrap tables for horizontal scroll
    body = body.replace("<table>", '<div class="tw"><table>').replace("</table>", "</table></div>")
    return body

def fix_lists(text):
    out = []
    for line in text.splitlines():
        if re.match(r"^(\s*[-*] |\s*\d+\. )", line) and out and out[-1].strip() and not re.match(r"^(\s*[-*] |\s*\d+\. |\|)", out[-1]):
            out.append("")
        out.append(line)
    return "\n".join(out)

def build(slug):
    md_text = fix_lists((ROOT / "skills" / slug / "references" / "example.md").read_text())
    title = md_text.splitlines()[0].lstrip("# ").replace("Worked example: ", "")
    title = title[:1].upper() + title[1:]
    rest = "\n".join(md_text.splitlines()[1:])
    m = re.search(r"\*\*Bottom line\.\*\* (.*?)\n\n", rest, re.S)
    answer = m.group(1).strip()
    rest = rest.replace(m.group(0), "", 1)
    scen = ""
    m = re.search(r"\*\*Scenario \(fictional\)\.\*\*(.*?)\n\n", rest, re.S)
    if m:
        scen = m.group(1).strip()
        rest = rest.replace(m.group(0), "", 1)
    body = enhance(markdown.markdown(rest, extensions=["tables", "fenced_code"]))
    v = DATA["vis"][slug]
    kpis = "".join(f"<div><b>{html.escape(a)}</b><span>{html.escape(b)}</span></div>" for a, b in KPIS[slug])
    scen_html = f'<div class="scenario"><b>Scenario (fictional).</b> {markdown.markdown(scen)[3:-4]}</div>' if scen else ""
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} | {LABELS[slug]} example</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Inter+Tight:wght@600;700&display=swap" rel="stylesheet">
<style>{PAGE_CSS}
/* visual kit */
{KIT}</style></head><body>
<header class="top"><div class="wrap"><div class="tag">AI PM skills <code>{slug}</code> · worked example</div>
<h1>{html.escape(title)}</h1><p>{html.escape(v["when"])}</p><div class="kpi">{kpis}</div></div></header>
<main class="wrap"><section class="answer"><span>Bottom line</span>{markdown.markdown(answer)}</section><section class="glance"><h2>At a glance</h2><div class="vis"><div class="vh">{html.escape(v["vt"])}</div>{v["v"]}</div></section>
<section class="doc-body">{scen_html}{body}</section></main>
<footer class="wrap foot"><span>The kind of output the <b>{slug}</b> skill produces. Tandem, Reply Assist and Return check are a fictional example used across all 21 skills.</span><a href="{REPO}/tree/main/skills/{slug}">{REPO.replace("https://","")}</a></footer>
</body></html>"""

if __name__ == "__main__":
    for slug in DATA["vis"]:
        out = ROOT / "skills" / slug / "assets" / "example.html"
        out.write_text(build(slug))
        print("wrote", out.relative_to(ROOT))
