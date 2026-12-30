# Visual kit

How to present this skill's output as a polished page. `assets/example.html` is the reference: a complete output built with these components. When you produce HTML, copy its whole `<style>` block into your page and reuse the class names below; do not invent new colors.

## Rules
- One self-contained HTML page: header, the answer, a short "At a glance" visual, then the full content.
- The answer block is the first thing under the header: two to four plain sentences a busy reader could act on alone.
- Color carries meaning only. Green / amber / red = low / medium / high cost or pass / warning / fail. Blue = the recommended option or "after". Gray = the baseline or "before". Black = a person or a hard stop.
- Every visual has a text label; never rely on color alone.
- Numbers in visuals must match the numbers in the text exactly.
- Keep charts simple: horizontal bars, one axis, labels on the bars.

## Page structure
```html
<header class="top"><div class="wrap">
  <div class="tag">AI PM skills <code>skill-name</code></div>
  <h1>Title</h1><p>One line on what this is for.</p>
  <div class="kpi"><div><b>56%</b><span>what the number means</span></div> ... (3 tiles)</div>
</div></header>
<main class="wrap">
  <section class="answer"><span>Bottom line</span><p>The recommendation and the numbers behind it.</p></section>
  <section class="glance"><h2>At a glance</h2><div class="vis"> ...headline visual... </div></section>
  <section class="doc-body"> ...full content: h2 sections, tables, lists... </section>
</main>
```

## Components
| Component | Markup | Use for |
|---|---|---|
| Answer | `<section class="answer"><span>Bottom line</span><p>...</p></section>` | The recommendation, once, at the top |
| Cost chip | `<i class="ch lo">L</i>` `<i class="ch md">M</i>` `<i class="ch hi">H</i>` | Low / medium / high cost, risk or severity |
| Autonomy pill | `<span class="au a4">Act silently</span>` (`a3` act and report, `a2` act with confirmation, `a1` suggest, `a0` person only) | How much the AI may do |
| Evidence label | `<i class="ev o">observed</i>` `<i class="ev r">reported</i>` `<i class="ev a">assumed</i>` | Where a claim comes from |
| Badge | `<span class="badge pass">Pass</span>` `<span class="badge fail">Fail</span>` `<span class="badge info">Note</span>` | Status in a table |
| KPI tiles | `<div class="kpis"><div><b>0.70 → 0.90</b><span>label</span></div></div>` | Two to four headline numbers |
| Bar list | `<div class="hb"><div class="hbr"><span>Label</span><div class="hbt"><i style="width:60%"></i></div><em>6</em></div></div>` (add `red` or `amb` to `.hb` for failure counts or scores) | Counts, costs, scores |
| Gate chart | `<div class="gr"><span>Common</span><div class="gt"><i class="b0" style="width:81%"></i><i class="b1" style="width:94%"></i><u style="left:90%"></u></div><em>81% → 94%</em></div>` | Before / after against a pass bar |
| Margin bar | `.mr2` row with `.mt`, `i.pos` / `i.neg` and a `u` zero line | Values that can go negative |
| Stacked bar | `<div class="stack"><i class="s1" style="width:56%">341 light edits</i>...</div>` | Shares of a whole |
| Budget bar | `<div class="bud"><i class="c1" style="width:20%"></i>...</div>` plus a `.bl` legend | Token or time budgets |
| Step flow | `<div class="flow2"><div class="fs m"><span>Model</span><b>Classify</b></div>...` (`m` model, `c` code, `p` person) | Who does each step |
| Rank strip | `<div class="rk"><i>1</i><i class="g">2</i>...</div>` | Where the right item ranked |
| Case cards | `<div class="cases"><div class="cs"><div class="csh"><b>Title</b><span class="ty">Type</span></div>...` | Diagnosed failures side by side |
| Message vs system | `<div class="inj"><div class="msg">...</div><div class="arr">→</div><div class="sys">...</div></div>` | An input and how the system handled it |
| Before / after text | `<div class="bas"><div>Before</div><div class="s">Stronger</div></div>` | Rewrites |
| Document card | `<div class="doc"><div class="dt">Title</div><div class="dl"><b>Section</b><p>...</p></div></div>` | One-page documents |
| Tables | Plain `<table>` inside `.doc-body`, wrapped in `<div class="tw">` | Everything tabular |

## When you can only write Markdown
Keep the same structure and headings, starting with a **Bottom line** paragraph. Replace chips and pills with text labels in brackets: `[LOW]` `[MED]` `[HIGH]`, `[PASS]` `[FAIL]`, `[SUGGEST]` `[ACT AND REPORT]`, `[observed]` `[assumed]`. Put headline numbers in a short bulleted list at the top, and charts as tables.
