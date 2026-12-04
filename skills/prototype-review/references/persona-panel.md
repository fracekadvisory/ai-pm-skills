# The simulated persona panel

A panel of agents, each playing one persona built from the ledger, runs the prototype before real users do. It is a fast, cheap screen for obvious problems: dead ends, confusing wording, missing steps. It is not customer evidence. Its findings are logged as `simulation` with strength `A`, and its value is measured by comparing it with real sessions.

## Building a persona
Start from the ICP's persona seeds (`icp-builder`) and the discovery findings. Every line cites a ledger id; a trait with no id does not go in.

```text
Persona P2: Seasonal agent, first January [ICP role: user; trigger F-06]
Job: decide whether a return is eligible and reply (J1, J2)
Today: helpdesk, store admin and a returns spreadsheet, three tools per return (F-05)
Slowest part: checking the return window and final-sale status (F-04)
Fears: approving a final-sale item and being overruled by the lead (I-01 interviews)
Not this persona: store owners answering their own tickets (disqualified, F-02)
```

Three to five personas: one per ICP role that touches the flow (user, champion, approver), plus a new hire and a heavy user if the trigger involves a peak. Remove any persona the ICP disqualifies.

## Running it
- Give each persona the tasks as customer goals, the prototype link or screens, and nothing else about the design.
- Ask for: where they got stuck, what they expected to happen, what they would do next, and anything that would make them stop using it. In character, about the task, not about the design.
- Where an agent can drive the prototype in a browser, let it; otherwise give it screenshots step by step.
- Run each persona at least twice; keep issues that appear in both runs.

## Calibrating it
After the real sessions on the same version, list both sets of issues in one CSV and match them (`scripts/sim_calibration.py`). Report:
- the share of real issues the panel caught, by severity and by kind (flow, wording, domain, data)
- the panel's false alarms
- what it missed, and why

Panels tend to catch flow dead ends and wording, and to miss domain cases that need real data (partial orders, edge policies). Add each miss to the personas as a cited finding, and log the correction as a `P-` line. Trust the panel more only after it catches more on the next version.

## What it may and may not decide
- May: what to fix before real sessions, which tasks to watch closely, which wording to try.
- May not: whether a problem is solved, whether to build, or anything a decision rests on.
