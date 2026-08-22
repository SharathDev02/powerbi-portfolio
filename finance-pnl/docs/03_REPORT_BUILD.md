# Step 3 — Building the report, page by page

Six pages: four for people to read, one drillthrough, one tooltip. Canvas is
**1280 × 720** throughout (View → Page view → Actual size; Format page → Canvas
settings → Custom, 1280 × 720).

Load `assets/maple-ridge-theme.json` first: **View → Themes → Browse for themes**.
Everything below assumes it is applied, so most formatting is already done.

---

## The colour system, and why it is not green-and-red everywhere

| Role | Colour | Encoding |
| --- | --- | --- |
| Actual | `#2a78d6` blue | solid 2px line / solid fill |
| Forecast | `#eb6834` orange | solid 2px line |
| **Budget / plan** | `#52514e` grey | **dashed 2px line, no fill** |
| Favourable | `#0ca30c` | always with ▲ and the word "Favourable" |
| Unfavourable | `#d03b3b` | always with ▼ and the word "Unfavourable" |
| Product lines / sites (up to 5) | theme slots 1–5 | direct labels required |

Three decisions worth stating out loud:

- **Budget is grey and dashed, not a third colour.** A plan is a *reference*, not a
  peer series. Encoding it as a dashed grey line means the eye reads actual-vs-plan as
  distance from a benchmark rather than as a three-way comparison, and it frees the
  categorical hues for things that really are categories.
- **Favourable/unfavourable never rides on colour alone.** Green and red are the two
  hues red-green colourblind readers cannot separate — roughly 1 in 12 men. Every
  variance in this report carries an arrow glyph and, in tables, a text column
  (`[Variance Direction]`). Remove the colour and the report still reads.
- **No dual-axis charts anywhere.** Power BI's "Line and clustered column" visual is
  tempting for revenue-and-margin, but two y-scales let you imply any relationship you
  like by rescaling. Where two measures of different magnitude belong together, this
  report uses two stacked charts sharing an x-axis instead.

---

## Page 1 — Executive Summary

**What it answers:** where did we land, against plan and against last year?

### Layout

```
┌──────────────────────────────────────────────────────────────────────┐
│  [Page Title]                                          FY slicer  ▼  │  y 0–56
│  [Page Subtitle]                                       BU slicer  ▼  │
├──────────┬──────────┬──────────┬──────────┬──────────────────────────┤
│ Net Rev  │ Gross    │ EBITDA   │ Net      │                          │  y 64–176
│  card    │ Margin % │  card    │ Income   │   [EBITDA Headline]      │
├──────────┴──────────┴──────────┴──────────┴──────────────────────────┤
│                                        │                             │
│   P&L statement matrix                 │  EBITDA by month            │  y 184–560
│   (rows = PLLineDisplay)               │  (actual / budget /         │
│                                        │   forecast)                 │
│                                        ├─────────────────────────────┤
│                                        │  Gross margin % trend       │  y 568–700
└────────────────────────────────────────┴─────────────────────────────┘
```

### Visuals

**1. Title & subtitle** — two Card (new) visuals, or text boxes bound to measures.
Fields: `[Page Title]` (Segoe UI Semibold 20) and `[Page Subtitle]` (Segoe UI 10,
`#898781`). Turn the visual background off.

**2. Slicers** (top right, 200 × 40 each)

| Slicer | Field | Style |
| --- | --- | --- |
| Fiscal year | `DimDate[FiscalYearLabel]` | Dropdown, single select, default FY2026 |
| Business unit | `DimCostCenter[BusinessUnit]` | Dropdown, multi-select |

Sync both across all pages: **View → Sync slicers**, tick *Sync* and *Visible* for
pages 1–4, *Sync* only for the drillthrough page.

**3. Four KPI cards** (Card (new) visual, 232 × 104)

| Card | Value | Reference label |
| --- | --- | --- |
| Net revenue | `[Net Revenue ACT]` | `[Net Revenue Var]` |
| Gross margin | `[Gross Margin % ACT]` | `[Gross Margin Var (pts)]` |
| EBITDA | `[EBITDA ACT]` | `[EBITDA Var]` |
| Net income | `[Net Income ACT]` | `[Net Income Var]` |

Format each: **Callout value** → format `$#,##0.0,,"M"` (margins: `0.0%`).
**Reference label** → conditional font colour, Format style *Field value*, field
`[Variance Colour]`. Prefix the reference label with `[Variance Arrow]` by making a
combined measure if you want the glyph inline.

> Margin cards show **percentage points**, not a percent change. `[Gross Margin Var
> (pts)]` is `ACT% − BUD%`. Reporting "margin fell 18%" when it moved from 24.6% to
> 20.0% is technically true and completely misleading; it fell **4.6 points**.

**4. Headline sentence** — Card (new) with `[EBITDA Headline]`, left aligned, Segoe UI
12, wrap on. This is the single most valuable object on the page: it survives being
screenshotted into an email.

**5. P&L statement matrix** (Matrix, 620 × 516)

| Well | Field |
| --- | --- |
| Rows | `DimPLLine[PLLineDisplay]` |
| Values | `[P&L Actual]`, `[P&L Budget]`, `[P&L Variance]`, `[P&L Variance %]` |

- Format → **Row headers → Stepped layout: Off**, **+/− icons: Off**.
- Format → **Specific column** → set `[P&L Variance]` background colour → *Field value*
  → `[PL Variance Colour]`.
- Custom format string on the three currency measures: `#,##0,;(#,##0,);—`
  (thousands, negatives in brackets, zero as an em dash).
- Format → **Grid → Options → Row subtotals: Off** (`DimPLLine` already has its own
  subtotal rows; Power BI's would double them up).

**6. EBITDA by month** (Line chart, 620 × 300)

| Well | Field |
| --- | --- |
| X axis | `DimDate[FiscalPeriodLabel]` |
| Y axis | `[EBITDA ACT]`, `[EBITDA BUD]`, `[EBITDA FCT]` |

Format → Lines → apply per series: Actual `#2a78d6` solid; Budget `#52514e` **dashed**;
Forecast `#eb6834` solid. Legend on, top-left. Actual stops of its own accord after the
last closed month because no actuals exist beyond it — no extra logic needed.

**7. Gross margin % trend** (Line chart, 620 × 124) — same x-axis,
`[Gross Margin % ACT]` and `[Gross Margin % BUD]`. Y axis: **do not** start at zero
here; a margin chart anchored at zero hides every movement that matters. Set
Y-axis min 0.15, max 0.30, and label the axis so the truncation is visible.

---

## Page 2 — Budget Variance

**What it answers:** what explains the gap between plan and actual?

### Visuals

**1. EBITDA bridge** (Waterfall, 1220 × 300)

Create the `BridgeStep` table first (Home → Enter data) exactly as listed in the header
comment of `dax/05_pl_statement.dax`. Then:

| Well | Field |
| --- | --- |
| Category | `BridgeStep[StepName]` |
| Y axis | `[EBITDA Bridge]` |
| Breakdown | *(leave empty — the steps are already the breakdown)* |

Format → **Sentiment colours**: increase `#0ca30c`, decrease `#d03b3b`, total `#52514e`.
Format → **Y axis → Start at zero: Off**; a bridge between two similar totals is
unreadable when the axis is anchored at zero.

Sort by `BridgeStep[StepKey]` ascending. Set "Budget EBITDA" and "Actual EBITDA" as
totals in the *Breakdown → Total* pane, or leave them as ordinary bars and rely on the
grey fill — Power BI's waterfall only supports one implicit total, so the pragmatic
option is to colour them grey and let the shape do the talking.

**2. Variance by account** (Table, 600 × 340)

| Column | Measure |
| --- | --- |
| Account | `DimAccount[AccountDisplay]` |
| Actual | `[GL Amount ACT]` |
| Budget | `[GL Amount BUD]` |
| Variance | `[Variance to Budget]` |
| Var % | `[Variance to Budget %]` |
| Direction | `[Variance Direction]` |

Sort ascending by Variance so the worst rows sit at the top. Add a visual-level filter:
`[Variance to Budget (clean)]` **is not blank**, to strip empty accounts. Conditional
formatting: data bars on Variance, diverging, `#d03b3b` minimum / `#0ca30c` maximum.
The **Direction** text column is the accessibility relief — do not delete it because it
looks redundant.

**3. Variance by cost centre** (Bar chart, 600 × 340)

| Well | Field |
| --- | --- |
| Y axis | `DimCostCenter[CostCentreDisplay]` |
| X axis | `[Variance to Budget]` |

Top-N filter: bottom 12 by `[Variance to Budget]`. Data colours → conditional →
*Field value* → `[Variance Colour]`. Enable **drillthrough** to page 5.

**4. Commentary block** (Card (new), 1220 × 60) — `[Variance Commentary]` on one line
and `[Favourable Commentary]` beneath it.

---

## Page 3 — Cost Centre & Site Deep Dive

**What it answers:** who owns the overspend, and is it volume-driven or rate-driven?

**1. Site map** (Azure map or filled map, 400 × 300) — `DimEntity[Latitude]` /
`[Longitude]`, bubble size `[Net Revenue ACT]`, bubble colour `[Variance Colour]`.
Five sites in Canada; a map earns its space here only because location is a real
dimension of the business. If it feels decorative when you look at it, replace it with a
bar chart — that is the honest call.

**2. Cost per kg by site** (Clustered bar, 400 × 300) — `DimEntity[EntityName]` by
`[Protein Cost per kg ACT]` and `[Protein Cost per kg BUD]`. This is the chart that
separates "we made more" from "it cost more per unit", which is the whole question in a
processing business.

**3. Cost centre table** (Table, 800 × 300)

`DimCostCenter[CostCentreDisplay]`, `DimCostCenter[CostCenterManager]`,
`[GL Amount ACT]`, `[GL Amount BUD]`, `[Variance to Budget]`, `[Headcount (avg FTE)]`,
`[Cost per FTE]`.

**4. Monthly spend trend** (Line chart, 800 × 280) — `DimDate[FiscalPeriodLabel]` by
`[GL Amount ACT]` and `[GL Amount BUD]`, filtered by whatever the table selects.

---

## Page 4 — Forecast & Outlook

**What it answers:** given where we are, where will the year land?

**1. Outlook cards** — `[EBITDA FCT]`, `[EBITDA Outlook Var]`,
`[EBITDA Outlook vs Plan %]`, `[Net Revenue FCT]`.

**2. Monthly landing chart** (Line chart, 1220 × 320) — `DimDate[MonthYear]` on X,
`[EBITDA ACT]`, `[EBITDA BUD]`, `[EBITDA FCT]`. Filter to the current fiscal year. The
forecast line overlays actuals exactly for closed months and diverges from the budget
line thereafter — which is precisely the picture a CFO wants.

**3. Cumulative FYTD** (Area chart, 610 × 280) — `[EBITDA FYTD ACT]` against
`[EBITDA FYTD BUD (to date)]`.

> `(to date)` matters. Comparing three months of actuals against a twelve-month
> budget is the most common false alarm in budget reporting, and it is entirely
> self-inflicted.

**4. Outlook by business unit** (Clustered bar, 610 × 280) —
`DimCostCenter[BusinessUnit]` by `[EBITDA FCT]` and `[EBITDA BUD]`.

---

## Page 5 — Account Detail (drillthrough)

Hide the page (right-click the tab → Hide page).

**Drillthrough field:** `DimCostCenter[CostCentreDisplay]`. Add a second drillthrough
field `DimAccount[AccountCategory]` so the page serves both entry points.

Contents: a back button (Insert → Buttons → Back), a title card bound to
`[Page Title]`, and one table at month × account grain:
`DimDate[MonthYear]`, `DimAccount[AccountDisplay]`, `[GL Amount ACT]`,
`[GL Amount BUD]`, `[Variance to Budget]`.

---

## Page 6 — Tooltip

Format page → **Page information → Allow use as tooltip: On**. Page size **Tooltip**
(320 × 240).

Contents: `[EBITDA Headline]` in a card, plus a small line chart of
`[GL Amount ACT]` vs `[GL Amount BUD]` by `DimDate[FiscalPeriodLabel]`.

Then on pages 1–4, set each chart's **Format → Tooltips → Type: Report page → Page:
Tooltip**.

---

## Finishing checklist

- [ ] File → Options → Current file → Data load → **Auto date/time: Off**
- [ ] `DimDate` marked as a date table
- [ ] All eight sort-by-column pairs set (see `01_POWER_QUERY.md` §1.7)
- [ ] Every `*Key` column hidden
- [ ] Measures organised into the display folders named in the `.dax` files
- [ ] `_Variance Bridge Check` and `_Bridge Tie Out` both read 0 — then hide them
- [ ] Tab order set on every page (Selection pane → Tab order) for screen readers
- [ ] Alt text written on every visual
- [ ] Page names are the ones a reader would use, not "Page 1"
- [ ] Turn off the visual header on published visuals you do not want users exporting

## Accessibility pass

Power BI has no built-in checker, so this is manual:

1. **Colour is never the only channel.** Variance visuals carry arrows and a Direction
   column; series carry legends; the product-line palette needs direct labels because
   three of its five hues fall below 3:1 contrast on a white surface.
2. **Tab order** matches reading order on every page, and decorative shapes are
   excluded from it.
3. **Alt text** on every visual, describing the finding, not the chart type. "EBITDA
   $35.9M against a $60.3M plan" beats "line chart of EBITDA".
4. **Table view available.** The variance table on page 2 is the text alternative to
   the bridge — keep them on the same page for exactly that reason.
