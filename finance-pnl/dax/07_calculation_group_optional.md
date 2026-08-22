# Optional — replace the scenario measures with a calculation group

`02_scenario_and_variance.dax` defines Actual / Budget / Variance versions of each
headline metric by hand. That is explicit and works in plain Power BI Desktop, but it
scales badly: every new metric costs four more measures.

A **calculation group** collapses all of it into five reusable items that apply to *any*
measure. This is the version to build if you want the model to look like production work.
It needs [Tabular Editor 2](https://github.com/TabularEditor/TabularEditor/releases)
(free) — External Tools → Tabular Editor.

## Build it

1. In Tabular Editor: right-click **Tables** → **Create New** → **Calculation Group**.
2. Name it `Scenario Analysis`, and name its column `Scenario View`.
3. Add the five calculation items below (right-click the calculation group →
   **Create New** → **Calculation Item**), setting **Ordinal** so they sort correctly.
4. **Save** (Ctrl+S) back to the model, then refresh Power BI Desktop.

### Item 1 — Actual (ordinal 0)

```dax
CALCULATE (
    SELECTEDMEASURE (),
    REMOVEFILTERS ( DimScenario ),
    DimScenario[ScenarioCode] = "ACT"
)
```

### Item 2 — Budget (ordinal 1)

```dax
CALCULATE (
    SELECTEDMEASURE (),
    REMOVEFILTERS ( DimScenario ),
    DimScenario[ScenarioCode] = "BUD"
)
```

### Item 3 — Forecast (ordinal 2)

```dax
CALCULATE (
    SELECTEDMEASURE (),
    REMOVEFILTERS ( DimScenario ),
    DimScenario[ScenarioCode] = "FCT"
)
```

### Item 4 — Variance (ordinal 3)

```dax
VAR Act =
    CALCULATE ( SELECTEDMEASURE (), REMOVEFILTERS ( DimScenario ), DimScenario[ScenarioCode] = "ACT" )
VAR Bud =
    CALCULATE ( SELECTEDMEASURE (), REMOVEFILTERS ( DimScenario ), DimScenario[ScenarioCode] = "BUD" )
RETURN
    Act - Bud
```

### Item 5 — Variance % (ordinal 4)

```dax
VAR Act =
    CALCULATE ( SELECTEDMEASURE (), REMOVEFILTERS ( DimScenario ), DimScenario[ScenarioCode] = "ACT" )
VAR Bud =
    CALCULATE ( SELECTEDMEASURE (), REMOVEFILTERS ( DimScenario ), DimScenario[ScenarioCode] = "BUD" )
RETURN
    DIVIDE ( Act - Bud, ABS ( Bud ) )
```

Set this item's **Format String Expression** so the percentage does not inherit the
currency format of the base measure:

```dax
"0.0%;-0.0%;—"
```

## Using it

Put `Scenario Analysis[Scenario View]` on the **columns** of the P&L matrix and any single
measure — `[Net Revenue]`, `[EBITDA]`, `[P&L Value]` — in **values**. You get Actual,
Budget, Forecast, Variance and Variance % columns for a measure you never wrote scenario
logic for.

## The two things that catch people out

**Percentages.** A calculation item applies to whatever measure is selected, including
ratio measures. `[Gross Margin %]` under the *Variance* item returns
`Actual GM% − Budget GM%` — a difference in percentage **points**, which is what you want,
but it will be formatted as a percentage and read as though it were a percentage change.
Label the column carefully, or add a sixth item that returns blank for ratio measures.

**Precedence.** If you later add a second calculation group (a Time Intelligence one, for
example), set the **Precedence** property on both. The higher number is applied first.
Two calculation groups with the same precedence produce results that are technically
undefined and practically wrong.

## Keeping both

The hand-written measures and the calculation group can coexist. A reasonable split:
calculation group for the exploratory matrix pages, hand-written measures for the KPI
cards, where you want one specific number and a stable format string.
