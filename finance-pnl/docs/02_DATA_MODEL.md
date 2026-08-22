# Step 2 — The data model

A star schema with three fact tables sharing conformed dimensions, plus one deliberate
snowflake (`DimPLLine → DimAccount`) that drives the dynamic P&L statement.

```mermaid
erDiagram
    DimDate        ||--o{ FactGL         : DateKey
    DimAccount     ||--o{ FactGL         : AccountKey
    DimCostCenter  ||--o{ FactGL         : CostCenterKey
    DimEntity      ||--o{ FactGL         : EntityKey
    DimScenario    ||--o{ FactGL         : ScenarioKey
    DimPLLine      ||--o{ DimAccount     : PLLineKey

    DimDate        ||--o{ FactVolume     : DateKey
    DimEntity      ||--o{ FactVolume     : EntityKey
    DimProductLine ||--o{ FactVolume     : ProductLineKey
    DimScenario    ||--o{ FactVolume     : ScenarioKey

    DimDate        ||--o{ FactHeadcount  : DateKey
    DimCostCenter  ||--o{ FactHeadcount  : CostCenterKey
    DimScenario    ||--o{ FactHeadcount  : ScenarioKey
```

## Relationships to create

All are **one-to-many**, **single direction** (dimension filters fact), and **active**.

| From (1) | To (many) | Key |
| --- | --- | --- |
| DimDate | FactGL | `DateKey` |
| DimDate | FactVolume | `DateKey` |
| DimDate | FactHeadcount | `DateKey` |
| DimAccount | FactGL | `AccountKey` |
| DimCostCenter | FactGL | `CostCenterKey` |
| DimCostCenter | FactHeadcount | `CostCenterKey` |
| DimEntity | FactGL | `EntityKey` |
| DimEntity | FactVolume | `EntityKey` |
| DimProductLine | FactVolume | `ProductLineKey` |
| DimScenario | FactGL | `ScenarioKey` |
| DimScenario | FactVolume | `ScenarioKey` |
| DimScenario | FactHeadcount | `ScenarioKey` |
| DimPLLine | DimAccount | `PLLineKey` |

**Do not** create a relationship between `DimCostCenter` and `DimEntity`. `DimCostCenter`
carries `EntityKey`/`EntityName` as descriptive columns only; relating them as well would
create two filter paths from `DimEntity` to `FactGL` and Power BI would reject the model.
Hide `DimCostCenter[EntityKey]` after load.

## Three design decisions worth defending in an interview

### 1. Signed amounts, not absolute values

`FactGL[Amount]` stores revenue as **positive** and every cost as **negative**, so the
whole ledger sums to net income with no sign gymnastics:

```
SUM(FactGL[Amount])  ==  Net Income
```

The payoff shows up in variance analysis. With this convention, for **every** line —
revenue or cost — `Actual − Budget > 0` is **favourable** and `< 0` is **unfavourable**.
One conditional-formatting rule works across the whole statement. If costs were stored
positive you would need per-line sign logic, which is where P&L reports usually break.

The trade-off: cost figures display as negatives. `DimAccount[NaturalSign]` is kept in the
model so an "absolute cost" view can be built when a stakeholder insists on it.

### 2. `DimPLLine` as a snowflake, not a hierarchy on `DimAccount`

A P&L is not a hierarchy — it contains **subtotal rows that are not sums of the rows above
them in the same column** (Gross Profit, EBITDA, EBIT, PBT). Modelling those as a
dimension of statement lines, then computing subtotal rows in DAX with `SWITCH`, gives a
matrix that reads like a real income statement — ordered, indented, with subtotals in the
right places — instead of a generic drill-down. See `dax/05_pl_statement.dax`.

### 3. Scenario as a dimension, not as separate columns

`Budget` and `Forecast` live in the same fact table as `Actual`, distinguished by
`ScenarioKey`. Adding a "Plan v2" scenario later is a data change, not a model change, and
every existing measure picks it up. The alternative — `AmountActual`, `AmountBudget`
columns side by side — forces a new measure for every new scenario.

## Storage and performance notes

- ~14,100 rows in `FactGL`. Everything runs in Import mode; no DirectQuery needed.
- All key columns are integers, which keeps VertiPaq dictionaries small.
- `Auto date/time` should be **turned off** (File → Options → Data Load). It creates a
  hidden date table per date column and makes the fiscal calendar ambiguous.
