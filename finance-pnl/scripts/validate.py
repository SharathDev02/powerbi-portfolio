"""
Validation harness for the Maple Ridge P&L dataset.

Checks four things:
  1. referential integrity of every fact -> dimension key
  2. the P&L is internally consistent (all accounts sum to net income)
  3. the price/volume decomposition ties exactly (this is the identity the
     EBITDA bridge in Power BI depends on)
  4. the headline figures quoted in docs/05_FINDINGS.md still reproduce

Run:  python3 validate.py        (exit code 1 if anything fails)
"""

import sys
import pandas as pd
from pathlib import Path

DATA = str(Path(__file__).resolve().parent.parent / "data")
FAILURES = []


def check(name, ok, detail=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}{'  ' + detail if detail else ''}")
    if not ok:
        FAILURES.append(name)


def load(n):
    return pd.read_csv(f"{DATA}/{n}.csv")


gl = load("FactGL")
vol = load("FactVolume")
hc = load("FactHeadcount")
acc = load("DimAccount")
ccx = load("DimCostCenter")
ent = load("DimEntity")
plx = load("DimProductLine")
scn = load("DimScenario")
pll = load("DimPLLine")
dat = load("DimDate")

# ---------------------------------------------------------------- 1. integrity
print("\n1. Referential integrity")
for fact, col, dim, key in [
    (gl, "AccountKey", acc, "AccountKey"),
    (gl, "CostCenterKey", ccx, "CostCenterKey"),
    (gl, "EntityKey", ent, "EntityKey"),
    (gl, "ScenarioKey", scn, "ScenarioKey"),
    (gl, "DateKey", dat, "DateKey"),
    (vol, "EntityKey", ent, "EntityKey"),
    (vol, "ProductLineKey", plx, "ProductLineKey"),
    (vol, "ScenarioKey", scn, "ScenarioKey"),
    (vol, "DateKey", dat, "DateKey"),
    (hc, "CostCenterKey", ccx, "CostCenterKey"),
    (hc, "ScenarioKey", scn, "ScenarioKey"),
    (hc, "DateKey", dat, "DateKey"),
    (acc, "PLLineKey", pll, "PLLineKey"),
]:
    orphans = set(fact[col]) - set(dim[key])
    check(f"{col} -> {key}", not orphans, f"{len(orphans)} orphan(s)" if orphans else "")

check("DimDate has no duplicate keys", dat["DateKey"].duplicated().sum() == 0)
check("no null GL amounts", gl["Amount"].notna().all())
check("every account is used", not set(acc.AccountKey) - set(gl.AccountKey))
check("every cost centre is used", not set(ccx.CostCenterKey) - set(gl.CostCenterKey))

# --------------------------------------------------------- 2. P&L consistency
print("\n2. P&L consistency")
df = (gl.merge(acc, on="AccountKey")
        .merge(scn, on="ScenarioKey")
        .merge(dat[["DateKey", "FiscalYearLabel", "FiscalPeriod"]].drop_duplicates(),
               on="DateKey"))

for fy in ["FY2024", "FY2025", "FY2026"]:
    for s in ["Actual", "Budget"]:
        x = df[(df.FiscalYearLabel == fy) & (df.ScenarioName == s)]
        if x.empty:
            continue
        total = x.Amount.sum()
        ladder = (
            x[x.AccountCategory == "Revenue"].Amount.sum()
            + x[x.AccountCategory == "COGS"].Amount.sum()
            + x[x.AccountCategory == "Operating Expenses"].Amount.sum()
            + x[x.AccountCategory == "Depreciation & Amortisation"].Amount.sum()
            + x[x.AccountCategory == "Other Income & Expense"].Amount.sum()
            + x[x.AccountCategory == "Tax"].Amount.sum()
        )
        check(f"{fy} {s}: categories sum to net income", abs(total - ladder) < 0.5)

# forecast must equal actual for months already closed
closed = df[(df.ScenarioName == "Actual") & (df.DateKey >= 20260401)] \
    .groupby("DateKey").Amount.sum()
fcst = df[(df.ScenarioName == "Forecast") & (df.DateKey <= 20260601)] \
    .groupby("DateKey").Amount.sum()
check("forecast ties to actual for closed months",
      bool(((closed - fcst).abs() < 0.01).all()), f"{len(closed)} months")

# --------------------------------------------------- 3. price/volume identity
print("\n3. Price / volume decomposition")
gsales = df[df.AccountCode == 4000]
v = vol.merge(scn, on="ScenarioKey").merge(
    dat[["DateKey", "FiscalYearLabel"]].drop_duplicates(), on="DateKey")

for label, keys in [("company", ["FiscalYearLabel"]),
                    ("by site", ["FiscalYearLabel", "EntityKey"])]:
    a = gsales.pivot_table(index=keys, columns="ScenarioName",
                           values="Amount", aggfunc="sum")
    b = v.pivot_table(index=keys, columns="ScenarioName",
                      values="VolumeKg", aggfunc="sum")
    j = a.join(b, rsuffix="_v").dropna()
    bud_price = j["Budget"] / j["Budget_v"]
    vol_var = (j["Actual_v"] - j["Budget_v"]) * bud_price
    px_var = j["Actual"] - j["Actual_v"] * bud_price
    resid = (vol_var + px_var) - (j["Actual"] - j["Budget"])
    check(f"volume + price/mix = gross sales variance ({label})",
          bool(resid.abs().max() < 0.01), f"max residual {resid.abs().max():.4f}")

# ------------------------------------------------------- 4. headline figures
print("\n4. Headline figures quoted in docs/05_FINDINGS.md")
x = df[df.FiscalYearLabel == "FY2026"]


def kpi(s):
    y = x[x.ScenarioName == s]
    r = y[y.AccountCategory == "Revenue"].Amount.sum()
    c = y[y.AccountCategory == "COGS"].Amount.sum()
    o = y[y.AccountCategory == "Operating Expenses"].Amount.sum()
    return r / 1e6, (r + c) / r * 100, (r + c + o) / 1e6, y.Amount.sum() / 1e6


a_rev, a_gm, a_eb, a_ni = kpi("Actual")
b_rev, b_gm, b_eb, b_ni = kpi("Budget")

expected = [
    ("FY2026 actual net revenue $464.3M", a_rev, 464.3),
    ("FY2026 plan net revenue $476.4M", b_rev, 476.4),
    ("FY2026 actual gross margin 20.0%", a_gm, 20.0),
    ("FY2026 plan gross margin 24.6%", b_gm, 24.6),
    ("FY2026 actual EBITDA $35.9M", a_eb, 35.9),
    ("FY2026 plan EBITDA $60.3M", b_eb, 60.3),
    ("FY2026 actual net income $14.4M", a_ni, 14.4),
    ("FY2026 plan net income $34.6M", b_ni, 34.6),
]
for name, got, want in expected:
    check(name, abs(got - want) < 0.1, f"got {got:,.1f}")

print(f"\n{'ALL CHECKS PASSED' if not FAILURES else str(len(FAILURES)) + ' CHECK(S) FAILED'}")
sys.exit(1 if FAILURES else 0)
