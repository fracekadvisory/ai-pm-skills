# Worked example: how big is Return check?

**Bottom line.** Build Return check to protect retention, not for add-on revenue. The add-on is worth $45k to $90k in year one, while each point of S1 retention is worth $32k a year. New stores could bring up to $386k, but that is mostly assumption: test it with a four-week app store listing.

**Scenario (fictional).** The discovery loop chose Return check for S1 teams. Before the PRD, the PM checks where the money actually is. Counts come from the ICP's targeting rules; ids refer to the shared ledger. Evidence labels: **[O]** observed, **[R]** reported, **[A]** assumed.

## Inputs
| Segment | Accounts | Adoption, year one | Value per account a year | Evidence |
|---|---|---|---|---|
| S1 in the Tandem base, add-on | 640, from the targeting rules [O] | 15% to 30% [A] | $468: $39 a month [A, price untested] | O / A / A |
| Other Tandem workspaces with returns 10% to 20% of tickets | 410 [O] | 5% to 10% [A] | $468 [A] | O / A / A |
| New S1-like stores reached through the Shopfront app store | 4,000 to 7,000 [A, from Shopfront's public app directory filters] | 0.3% to 1% [A] | $5,508: Tandem's average S1 plan of $420 a month plus the add-on [O, billing] | A / A / O |

**Lever:** S1 retention. S1 workspaces are worth $5,040 a year on their core plan [O, billing]; each point of 12-month retention on 640 workspaces is about 6 workspaces.

## Output
```text
$ python scripts/sizing.py sizing.example.json
Return check  (year-one revenue, bottom-up)

Segment                                         accounts     adoption  value/yr           revenue  evidence
S1 in the Tandem base (add-on)                       640      15%-30%      $468         $45k-$90k  O/A/A
Other Tandem workspaces, returns 10-20%              410       5%-10%      $468        $9.6k-$19k  O/A/A
New S1-like stores via Shopfront app store   4,000-7,000      0.3%-1%     $5.5k        $66k-$386k  A/A/O
Total                                                                                 $121k-$495k

Largest upside: New S1-like stores via Shopfront app store ($386k at the high end, 78% of the total)
Assumed inputs (test these before trusting the range):
- S1 in the Tandem base (add-on): adoption
- S1 in the Tandem base (add-on): value per year
- Other Tandem workspaces, returns 10-20%: adoption
- Other Tandem workspaces, returns 10-20%: value per year
- New S1-like stores via Shopfront app store: accounts
- New S1-like stores via Shopfront app store: adoption

Lever: S1 retention: 1 point of retention on 640 accounts at $5.0k a year = $32k a year [O]
```

## What it says
- **As an add-on to the base, Return check is small:** $45k to $90k in year one. On add-on revenue alone it would not justify a team.
- **Retention is worth more than the add-on.** One point of S1 retention is $32k a year, and S1 already retains 91% vs 68% for the rest (F-01). If Return check protects S1 retention by two or three points, that matters more than its price.
- **The largest upside is new stores,** which come for Return check and stay for the helpdesk. It is also the least proven: every input except the plan value is assumed, and the range runs from $66k to $386k.

## Where to play, and horizons
| Opportunity | Horizon | Why |
|---|---|---|
| Return check for S1 in the base | **Now** | Proven pain, observed counts; protects retention |
| Shopfront app store listing as an acquisition channel | **Next** | Biggest upside, least proven; test cheaply first |
| Other Tandem workspaces | **Later** | Small and the pain is weaker |
| Return-reason analytics (J4) | **Not now** | Asked for in sales notes, not by users (F-13) |

## Cheapest test for the widest range
A Shopfront app store listing for Return check with a waitlist, running for four weeks during the January peak. Signal: at least 40 S1-sized stores join the waitlist, which would put the new-store segment near the middle of its range.

## Back to the ledger
- New finding: the base add-on is worth $45k to $90k in year one [A]; the retention lever $32k per point [O].
- J1 and J2 stay **now**; a new opportunity, "acquire S1 stores through the Shopfront app store", is added as **next**, with the listing test as its first step.
