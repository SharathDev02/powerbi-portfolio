# Power BI portfolio — Sharath Dev

Business intelligence projects built end to end: data model, DAX, report design, and the
analysis the report exists to support. Each project is a complete build you can reproduce
from this repo — the data, the code, and the write-up are all here.

Microsoft Certified: Power BI Data Analyst Associate (PL-300).
[LinkedIn](https://linkedin.com/in/sharathdev02) · [GitHub](https://github.com/SharathDev02)

---

## Projects

### 1. [P&L and Budget Variance Analytics](finance-pnl/)

A four-year financial reporting model for a Canadian food manufacturer — Actual, Budget
and Forecast across five sites, on an April-to-March fiscal calendar.

**The finding:** FY2026 EBITDA missed plan by $24.4M. Only a third of that is a revenue
shortfall; the rest is input cost inflation, an unbudgeted restructuring charge, a
deliberate trade-spend decision, and $2.3M of pass-through cost the plan never included.

**Techniques:** star schema with three fact tables · scenario-as-dimension ·
custom fiscal calendar and fiscal YTD · a dynamic P&L statement driven by a statement-line
dimension · an EBITDA waterfall with a price/volume decomposition that ties exactly ·
DAX-written commentary · optional Tabular Editor calculation group.

| | |
| --- | --- |
| **Rows** | ~19,500 across 3 fact tables |
| **Measures** | ~150 in 7 organised files |
| **Build time** | 2–3 hours from the docs |
| **Validation** | `python3 scripts/validate.py` — integrity, P&L identity, and every quoted figure |

---

## How these are built

Every project follows the same shape, because that is the shape of the job:

1. **A business question first.** Not "here is a dataset" — a decision somebody has to
   make.
2. **A modelled star schema**, with the design trade-offs written down rather than
   assumed.
3. **A measure library** in plain `.dax` files, commented, so the logic is reviewable
   without opening Power BI.
4. **A report** built from a theme file, checked against accessibility rules that most
   dashboards skip.
5. **A written finding** with a "so what" — and a script that re-verifies every number in
   it.

All data is synthetic and generated from committed code with a fixed seed. Nothing here
comes from an employer.

---

## Repo layout

```
powerbi-portfolio/
└── finance-pnl/        P&L and budget variance analytics
    ├── data/           generated CSVs
    ├── scripts/        data generator + validation harness
    ├── docs/           build guide, data dictionary, findings
    ├── dax/            measure library
    ├── assets/         theme + screenshots
    └── report/         the .pbix
```
