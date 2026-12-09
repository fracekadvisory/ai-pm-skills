# Worked example: one live build round

**Case 6:** "Help field service business owners get paid faster." Run as practice with Claude as the build tool.

## The notes, as typed by minute 30
```text
Q: help field service biz owners get paid faster
MISSION: small operators should not wait weeks for their money
AUD: solo operators / crews 2-10 / their customers -> PICK: solo operators, they do the billing themselves at night
PROBLEM: job done at 2pm, invoice sent at 10pm or days later; customer pays in 2-3 wks; 1 in 5 needs a reminder
SOLUTION: request payment on site the moment the job is marked done; tap to pay link by text; auto reminder day 3 and 7; payout next day
REJECTED: full accounting (QuickBooks owns it); financing at launch (risk, later); customer app (customers won't install)
```

## Written at minute 30
```text
JOURNEY: 1. operator marks job done on phone 2. reviews line items and adds a photo 3. sends payment request by text 4. customer pays by card or bank from the link 5. operator sees paid and next-day payout
EDGE: 1) customer disputes one line item 2) no signal at the job site, request queued and sent when back online
```

## The assembled prompt
Role line, then the notes above as context, then the journey and edge cases, then the task line from `live-build.md`.

## What the prototype showed
Five clickable phone screens: job complete, review with photo, request sent, customer pay page, paid with payout date. The dispute edge case appeared as a one-line-item hold on the customer page; the offline case as a "queued, sends when online" banner.

**One fix during the build:** the first version added an "Accounting" tab. Fix prompt: "Remove the Accounting tab. We rejected full accounting." Fixed in one turn.

## Scorecard
| Dimension | Score | Why |
|---|---|---|
| Notes by minute 30 | 5 | All six headings filled, rejected options explicit |
| Choice | 4 | Solo operators chosen with a reason; crews were dismissed quickly |
| Prompt | 4 | Specific journey; the second edge case could name the screen |
| Prototype | 4 | Picked journey with realistic data; one invented tab, removed |
| Demo | 3 | Opened with the screens, not the problem |

**Most valuable fix:** open the demo with the problem in one sentence before touching the prototype.
**Stronger sentence:** instead of "So here's the job screen," say "A solo operator finishes at 2pm and won't see the money for three weeks. Here's what happens instead."
