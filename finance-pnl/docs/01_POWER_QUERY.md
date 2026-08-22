# Step 1 — Power Query (M)

Everything loads from the ten CSVs in `/data`. One parameter points at the folder so the
file moves between machines without breaking.

Open **Power BI Desktop → Transform data → Advanced Editor** and paste each query below
into a new blank query of the same name.

---

## 1.1 Parameter: `pDataFolder`

Home → Manage Parameters → New Parameter

| Setting | Value |
| --- | --- |
| Name | `pDataFolder` |
| Type | Text |
| Current Value | `C:\Projects\maple-ridge-pnl\data` *(your local path)* |

---

## 1.2 Helper function: `fnLoadCsv`

Every table uses the same load pattern, so it is written once. This is the single change
that keeps the query pane readable — nine of the ten queries become two lines.

```m
// fnLoadCsv
(FileName as text) as table =>
let
    Source = Csv.Document(
        File.Contents(pDataFolder & "\" & FileName & ".csv"),
        [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
    ),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true])
in
    Promoted
```

---

## 1.3 `DimDate`

The only query with real work in it: the fiscal calendar starts **1 April**, so the fiscal
year, period and quarter columns are pre-computed here rather than in DAX. Sort-order
columns are integers so `Sort by column` works in the model.

```m
// DimDate
let
    Source = fnLoadCsv("DimDate"),
    Typed = Table.TransformColumnTypes(Source, {
        {"Date",                 type date},
        {"DateKey",              Int64.Type},
        {"Year",                 Int64.Type},
        {"Quarter",              type text},
        {"MonthNo",              Int64.Type},
        {"MonthName",            type text},
        {"MonthYear",            type text},
        {"MonthYearSort",        Int64.Type},
        {"FiscalYear",           Int64.Type},
        {"FiscalYearLabel",      type text},
        {"FiscalPeriod",         Int64.Type},
        {"FiscalQuarter",        type text},
        {"FiscalYearQuarter",    type text},
        {"FiscalYearPeriodSort", Int64.Type},
        {"IsClosedPeriod",       type logical},
        {"DayOfMonth",           Int64.Type},
        {"IsMonthEnd",           type logical},
        {"MonthStartDate",       type date},
        {"MonthEndDate",         type date}
    }),
    // Fiscal-period label used on the x-axis of monthly trends (P01 Apr … P12 Mar)
    AddPeriodLabel = Table.AddColumn(Typed, "FiscalPeriodLabel",
        each "P" & Text.PadStart(Text.From([FiscalPeriod]), 2, "0") & " " & [MonthName],
        type text),
    // Relative-month offset: 0 = last closed month, -1 = month before, +1 = next month
    LastClosed = List.Max(Table.SelectRows(Typed, each [IsClosedPeriod] = true)[MonthStartDate]),
    AddOffset = Table.AddColumn(AddPeriodLabel, "MonthOffset",
        each (Date.Year([MonthStartDate]) * 12 + Date.Month([MonthStartDate]))
           - (Date.Year(LastClosed)        * 12 + Date.Month(LastClosed)),
        Int64.Type)
in
    AddOffset
```

> **Why `MonthOffset` matters** — it lets every "last 12 months" visual filter on
> `MonthOffset >= -11 && MonthOffset <= 0` instead of a hard-coded date, so the report
> stays correct when the data refreshes.

---

## 1.4 Dimension queries

```m
// DimAccount
let
    Source = fnLoadCsv("DimAccount"),
    Typed = Table.TransformColumnTypes(Source, {
        {"AccountKey", Int64.Type}, {"AccountCode", type text},
        {"AccountName", type text}, {"AccountCategory", type text},
        {"AccountSubCategory", type text}, {"AccountSort", Int64.Type},
        {"NaturalSign", Int64.Type}, {"IsExpense", type logical},
        {"AccountDisplay", type text}, {"IsAboveEBITDA", type logical},
        {"PLLineKey", Int64.Type}
    })
in
    Typed
```

```m
// DimCostCenter
let
    Source = fnLoadCsv("DimCostCenter"),
    Typed = Table.TransformColumnTypes(Source, {
        {"CostCenterKey", Int64.Type}, {"CostCenterCode", type text},
        {"CostCenterName", type text}, {"Function", type text},
        {"EntityKey", Int64.Type}, {"BusinessUnitKey", Int64.Type},
        {"CostCenterManager", type text}, {"BusinessUnit", type text},
        {"IsOverhead", type logical}, {"EntityName", type text}
    }),
    // "CC1000 Brampton Production" reads better than either column alone
    AddDisplay = Table.AddColumn(Typed, "CostCentreDisplay",
        each [CostCenterCode] & " " & [CostCenterName], type text)
in
    AddDisplay
```

```m
// DimEntity
let
    Source = fnLoadCsv("DimEntity"),
    Typed = Table.TransformColumnTypes(Source, {
        {"EntityKey", Int64.Type}, {"EntityCode", type text},
        {"EntityName", type text}, {"Province", type text},
        {"Region", type text}, {"SiteType", type text},
        {"Latitude", type number}, {"Longitude", type number}
    })
in
    Typed
```

```m
// DimProductLine
let
    Source = fnLoadCsv("DimProductLine"),
    Typed = Table.TransformColumnTypes(Source, {
        {"ProductLineKey", Int64.Type}, {"ProductLineName", type text},
        {"Category", type text}, {"EntityKey", Int64.Type},
        {"BasePricePerKg", type number}, {"BaseMaterialCostPerKg", type number}
    }),
    // EntityKey here is descriptive only — the fact table carries the real relationship
    Removed = Table.RemoveColumns(Typed, {"EntityKey"})
in
    Removed
```

```m
// DimScenario
let
    Source = fnLoadCsv("DimScenario"),
    Typed = Table.TransformColumnTypes(Source, {
        {"ScenarioKey", Int64.Type}, {"ScenarioName", type text},
        {"ScenarioCode", type text}, {"ScenarioSort", Int64.Type},
        {"ScenarioDescription", type text}
    })
in
    Typed
```

```m
// DimPLLine
let
    Source = fnLoadCsv("DimPLLine"),
    Typed = Table.TransformColumnTypes(Source, {
        {"PLLineKey", Int64.Type}, {"PLLineName", type text},
        {"PLLineType", type text}, {"PLLineSort", Int64.Type},
        {"PLLineLevel", Int64.Type}, {"RollsUpTo", type text}
    })
in
    Typed
```

---

## 1.5 Fact queries

```m
// FactGL
let
    Source = fnLoadCsv("FactGL"),
    Typed = Table.TransformColumnTypes(Source, {
        {"DateKey", Int64.Type}, {"AccountKey", Int64.Type},
        {"CostCenterKey", Int64.Type}, {"EntityKey", Int64.Type},
        {"ScenarioKey", Int64.Type}, {"Amount", Currency.Type}
    }),
    // Guard: a null amount would silently vanish from every measure
    Cleaned = Table.SelectRows(Typed, each [Amount] <> null)
in
    Cleaned
```

> `Currency.Type` (fixed decimal, 4 dp) rather than `type number`. Floating point sums of
> 14,000 signed rows will not tie to the penny; fixed decimal will.

```m
// FactVolume
let
    Source = fnLoadCsv("FactVolume"),
    Typed = Table.TransformColumnTypes(Source, {
        {"DateKey", Int64.Type}, {"EntityKey", Int64.Type},
        {"ProductLineKey", Int64.Type}, {"ScenarioKey", Int64.Type},
        {"VolumeKg", Int64.Type}
    })
in
    Typed
```

```m
// FactHeadcount
let
    Source = fnLoadCsv("FactHeadcount"),
    Typed = Table.TransformColumnTypes(Source, {
        {"DateKey", Int64.Type}, {"CostCenterKey", Int64.Type},
        {"ScenarioKey", Int64.Type}, {"Headcount", Int64.Type}
    })
in
    Typed
```

---

## 1.6 Load settings

| Query | Enable load | Include in refresh |
| --- | --- | --- |
| `pDataFolder` | n/a | n/a |
| `fnLoadCsv` | **off** | n/a |
| all Dim/Fact queries | on | on |

Right-click `fnLoadCsv` → untick **Enable load** so it does not appear as a table.

---

## 1.7 Model settings after load

1. **Mark `DimDate` as a date table** (Table tools → Mark as date table → `Date`).
   Without this, `DATESYTD` and `SAMEPERIODLASTYEAR` can silently return wrong results.
2. **Sort-by-column** pairs:

   | Column | Sort by |
   | --- | --- |
   | `DimDate[MonthYear]` | `MonthYearSort` |
   | `DimDate[MonthName]` | `MonthNo` |
   | `DimDate[FiscalPeriodLabel]` | `FiscalPeriod` |
   | `DimDate[FiscalYearQuarter]` | `FiscalYearPeriodSort` |
   | `DimScenario[ScenarioName]` | `ScenarioSort` |
   | `DimAccount[AccountName]` | `AccountSort` |
   | `DimAccount[AccountDisplay]` | `AccountSort` |
   | `DimPLLine[PLLineName]` | `PLLineSort` |

3. **Hide from report view**: every `*Key` column, `DimAccount[NaturalSign]`,
   `DimCostCenter[EntityKey]`, all `*Sort` columns, and `FactGL[Amount]`
   (the raw column — users should reach it only through measures).
