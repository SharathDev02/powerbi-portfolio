# P&L and Budget Variance Analytics — Power BI

A full financial reporting model for **Maple Ridge Foods Inc.** (fictional), a Canadian
protein and prepared-foods manufacturer with five sites, three operating business units
and ~$460M in annual revenue. Four fiscal years of general ledger data across Actual,
Budget and Forecast scenarios, on a fiscal calendar that runs April to March.

**The question it answers:** the business missed its FY2026 EBITDA plan by $24.4M. Why,
and is FY2027 recoverable?

---

## The finding

> FY2026 EBITDA came in at **$35.9M against a $60.3M plan** — a 40% miss, with gross
> margin down **4.5 points**. Only $8.7M of it is a revenue shortfall. The rest is input
> cost inflation ($7.7M), an unbudgeted restructuring charge ($3.4M), a deliberate trade
> promotion overspend ($3.1M) — and **$2.3M of co-packer fees that the plan simply never
> included**, which made a profitable new business line look like a margin failure.
>
> FY2027 is tracking better but still $12.3M behind plan, and the gap has moved from the
> cost side to the revenue side.

The full analysis, with the "so what" for each driver, is in
**[docs/05_FINDINGS.md](docs/05_FINDINGS.md)**.

<!-- Replace with your own screenshots once the report is built -->
<!-- ![Executive summary](assets/screenshots/01-executive-summary.png) -->
<!-- ![Budget variance](assets/screenshots/02-budget-variance.png) -->

---

## What is in here

```
finance-pnl/
├── data/          10 CSVs — the modelled company (630 KB, git-friendly)
├── scripts/       generate_data.py  ·  validate.py
├── docs/          01 Power Query  02 Data model  03 Report build
│                  04 Data dictionary  05 Findings
├── dax/           the full measure library, 7 files, ~150 measures
├── assets/        Power BI theme JSON + screenshots
└── report/        MapleRidge_PnL.pbix
```

## Build it yourself

You need Power BI Desktop (free). Roughly two to three hours end to end.

1. Clone the repo. The data is already generated — to rebuild it,
   `cd scripts && python3 generate_data.py`.
2. Follow **[docs/01_POWER_QUERY.md](docs/01_POWER_QUERY.md)** — set the `pDataFolder`
   parameter to your local `data/` path and paste in the ten queries.
3. Wire up the relationships in **[docs/02_DATA_MODEL.md](docs/02_DATA_MODEL.md)**.
4. Paste the measures from `dax/` in file order (01 → 06). `07` is an optional
   Tabular Editor calculation group that replaces most of `02`.
5. Build the pages from **[docs/03_REPORT_BUILD.md](docs/03_REPORT_BUILD.md)**, applying
   `assets/maple-ridge-theme.json` first.
6. `cd scripts && python3 validate.py` to confirm the numbers on your build match the
   ones quoted in the findings.

---

## What this project demonstrates

**Modelling**

- Star schema, three fact tables on conformed dimensions, one deliberate snowflake
- Scenario handled as a dimension rather than as parallel columns, so a new scenario is a
  data change and not a model change
- A custom fiscal calendar (year ends 31 March) with fiscal YTD time intelligence
- Semi-additive headcount handled with `AVERAGEX` over months rather than summed

**DAX**

- ~150 measures organised into display folders
- A dynamic P&L statement driven by a statement-line dimension and a `SWITCH`, so
  subtotals like Gross Profit and EBITDA sit in the right rows
- A budget-to-actual EBITDA waterfall built on a disconnected step table, with a
  price/volume decomposition that ties to the cent
- Written commentary measures that name the top variance drivers in a sentence
- Optional calculation group (Tabular Editor) collapsing 20 scenario measures into 5 items

**Analysis**

- Separating *execution* variances from *planning* variances — the co-packer omission is
  a plan defect, not an overspend, and they need different responses
- Flagging favourable variances that are not good news (a tax benefit from lower profit;
  a salary "saving" that is really a hiring delay)
- Reporting margin movement in **percentage points**, and truncating the budget to the
  last closed month so a part-year actual is never compared to a full-year plan

**Craft**

- A Power BI theme file rather than per-visual formatting
- No dual-axis charts anywhere, and no reliance on colour alone for
  favourable/unfavourable — every variance carries an arrow and a text label
- A validation harness that re-checks referential integrity, the P&L identity, the
  variance decomposition, and every headline figure quoted in the write-up

---

## Design decisions worth asking me about

**Signed amounts.** `FactGL[Amount]` stores revenue positive and every cost negative, so
the ledger sums to net income and, on every line of the statement, a positive variance is
favourable. One conditional-formatting rule covers the whole P&L. The trade-off is that
costs display as negatives, which some stakeholders dislike —
[docs/02_DATA_MODEL.md](docs/02_DATA_MODEL.md) covers how to give them the other view.

**Budget is grey and dashed, not a third colour.** A plan is a reference line, not a peer
series, and encoding it that way keeps the categorical hues for things that are actually
categories.

**The forecast equals the actual, to the cent, for closed months.** A re-forecast that
disagrees with the ledger for a period that has already closed is how you lose a finance
audience in the first thirty seconds.

---

## Data

Entirely synthetic, generated with a fixed seed so every figure reproduces. No real
company's data is used. Nine specific variance "stories" are deliberately built into the
actuals — they are documented in
**[docs/04_DATA_DICTIONARY.md](docs/04_DATA_DICTIONARY.md)**, so you can check that a
measure you have written finds the thing it should find.
