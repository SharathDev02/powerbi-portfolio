# FY2026 performance review — what the report found

*Maple Ridge Foods Inc. · fiscal year ended 31 March 2026 · all figures CAD*

This is the analysis the dashboard exists to support. Every number below is reproducible
from the data in `/data`; the measure that produces it is named in brackets.

---

## Headline

| | Actual | Plan | Variance |
| --- | ---: | ---: | ---: |
| Net revenue | $464.3M | $476.4M | **−$12.1M** (−2.5%) |
| Gross margin | 20.0% | 24.6% | **−4.5 pts** |
| EBITDA | $35.9M | $60.3M | **−$24.4M** (−40.4%) |
| EBITDA margin | 7.7% | 12.7% | −5.0 pts |
| Net income | $14.4M | $34.6M | −$20.2M |

FY2026 missed plan by $24.4M at EBITDA. Revenue explains only half a point of the five
point margin decline — **the miss is overwhelmingly a cost and mix story, not a demand
story.**

For context, FY2025 landed almost exactly on plan (EBITDA $48.1M against $48.3M), so this
is a break in trend rather than chronic optimism in the planning process.

---

## What drove it

| Driver | Impact | Type |
| --- | ---: | --- |
| Gross product sales below plan | −$8.7M | Volume + price |
| Raw material — protein | −$6.8M | Input cost |
| Unbudgeted restructuring | −$3.4M | One-time |
| Trade promotion overspend | −$3.1M | Commercial decision |
| Co-packer fees omitted from plan | −$2.3M | **Planning error** |
| Raw material — ingredients | −$0.9M | Input cost |
| Calgary utilities & maintenance | −$1.0M | Site execution |
| Lower income tax on lower profit | +$7.3M | Mechanical offset |

### 1. Input cost, not demand, is the main event — $7.7M

Protein material cost ran **$4.322/kg against a planned $4.114/kg** — 5.1% higher
[`Protein Cost per kg Var`]. The gap opens in August 2025, peaks in November at roughly
7.8% above plan, and has closed to under 1% by June 2026. This has the signature of a
commodity cycle, not a procurement failure: it hits all four processing sites
simultaneously and in the same proportion.

**So what:** the FY2027 plan should be built on a hedged or indexed protein assumption
rather than a point estimate. On FY2026 protein spend of $253.0M, the exposure is about
**$2.5M of EBITDA per 1% move in protein cost** — the largest single sensitivity in the
P&L.

### 2. Volume missed, and price missed with it — $8.7M

Volume came in at **58.5M kg against 59.8M kg planned** (−2.2%), while the plan itself
assumed +6.0% growth on FY2025 against the +3.0% actually delivered. Decomposing the
gross sales variance [`Volume Variance`, `Price & Mix Variance`] shows the shortfall is
split between the two, with Ready Meals a specific case: volume ran **ahead** of plan on
a new listing, but at a realised price about 1.8% below plan. That trade was probably
worth making — it just was not in the budget.

**So what:** the FY2027 volume assumption of +4.5% deserves the same scrutiny. Two
consecutive years of planning above delivery would make it a pattern.

### 3. Trade spend was a decision, not a leak — $3.1M

Prepared Meals ran promotions at **11.2% of gross sales against 8.8% planned**. Paired
with the volume result above, this reads as a deliberate, and partly successful, defence
of shelf space. It belongs in a different conversation from the protein cost — one about
whether the return justified the spend, not about control.

### 4. The plan was wrong about co-manufacturing — $2.3M

The FY2026 budget booked $4.0M of co-manufacturing revenue from the new Vancouver line
but **carried no co-packer fee against it**. Actual fees were $2.3M — about 60% of the
revenue, which is the normal economics of a pass-through arrangement.

This is the finding worth escalating, because it is not an execution problem. Nobody
overspent. The plan was internally inconsistent, and it made a genuinely accretive new
business line look like a margin failure. **Recommend a plan-integrity check for FY2027:
every revenue line with a variable cost driver should reconcile to a matching cost line
before the budget is locked.**

### 5. Calgary is the only site-specific story — $1.0M

Utilities and maintenance at Calgary ran about 19% above plan; the other four sites were
within tolerance. Isolated to one site and to two accounts, this is an operational
question with an owner, not a market condition.

### 6. Two "favourable" variances that are not good news

- **Income tax, +$7.3M.** Entirely mechanical — lower pre-tax income. It flatters net
  income and should never be presented as a saving.
- **Salaries, +$0.1M for the year.** Roles were held vacant through H1 and filled in H2.
  The FY2026 saving was a timing effect that has already reversed; it is a full-year cost
  in FY2027.

Both are worth flagging explicitly, because a variance table sorted by favourability puts
them at the top and invites exactly the wrong conclusion.

---

## Where FY2027 is heading

Three months of actuals (Apr–Jun 2026) plus the current re-forecast:

| | Forecast | Plan | Variance |
| --- | ---: | ---: | ---: |
| Net revenue | $507.2M | $523.1M | −$15.9M |
| EBITDA | $57.1M | $69.4M | **−$12.3M** |
| EBITDA margin | 11.3% | 13.3% | −2.0 pts |

The trajectory is improving but the plan is still out of reach. Q1 shows two clear
positives — **materials +$0.6M** as protein normalises, and **distribution +$0.4M** from
the carrier contract renegotiated effective April — against a **gross sales shortfall of
$4.7M** that has not corrected.

**The open question for the business:** the cost side has stabilised, so the FY2027 gap is
now a revenue gap. That is a different problem from the one FY2026 had, and it needs a
different response.

---

## How to verify any of this

Every figure comes from the model. To check the headline, open the report, set the fiscal
year slicer to FY2026, and read the P&L matrix — or run:

```bash
cd scripts && python3 validate.py
```

which recomputes the headline table straight from the CSVs and prints it alongside the
values quoted here.
