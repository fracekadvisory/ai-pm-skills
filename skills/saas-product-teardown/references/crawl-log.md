# Crawl log format

The browser agent writes one JSON file per product walk. `scripts/teardown_map.py crawl.json` turns it into the information architecture tree, plan gates, flow table and friction list.

```json
{
  "product": "Loopback Returns",
  "date": "2026-11-20",
  "access": "14-day Pro trial with a test store and made-up orders",
  "base_plan": "Starter",
  "screens": [
    {"path": "Returns/Return detail", "title": "Return detail", "purpose": "One return, rule result, actions",
     "plan": "Starter", "shot": "shots/returns__return-detail.png"},
    {"path": "Rules/Fraud checks", "title": "Fraud checks", "purpose": "Serial-returner flags",
     "plan": "Pro", "seen": false}
  ],
  "flows": [
    {"name": "Decide a return from a helpdesk ticket", "job": "J1", "steps": [
      {"screen": "Returns/Return detail (rule result)", "clicks": 1, "fields": 0, "seconds": 40,
       "friction": "The rule's reason sits in a tooltip"}
    ]}
  ]
}
```

## Fields
- `path`: section and screen, separated by `/`, as the navigation shows them
- `plan`: the lowest plan that unlocks the screen; anything above `base_plan` is counted as gated
- `seen`: set to `false` for screens listed in navigation but not opened; the map reports them as assumed
- `shot`: screenshot file, named after the path; keep the date and plan in the folder name
- `job`: the ICP job id the flow serves, or `TTFV` for sign-up to first value
- `seconds`: measured on the walk, not estimated; a timer per step is enough

## Rules for the walking agent
- Use the trial, demo or account the user set up. Never create accounts, accept terms or enter payment details on your own.
- Never bypass a paywall, CAPTCHA or login, and stop if the terms forbid this kind of review.
- Made-up data only. Record what you saw; mark anything inferred from a label or a docs page as not seen.
