"""
Maple Ridge Foods Inc. - synthetic financial dataset generator
==============================================================
Builds a realistic multi-entity P&L dataset for a Canadian food manufacturer:

  DimDate.csv          calendar + fiscal (FY starts 1 April)
  DimAccount.csv       40-line chart of accounts + P&L statement line mapping
  DimCostCenter.csv    21 cost centres mapped to entity / business unit
  DimEntity.csv        5 plants & distribution sites
  DimScenario.csv      Actual / Budget / Forecast
  DimProductLine.csv   5 product lines
  DimPLLine.csv        P&L statement layout (detail + subtotal rows)
  FactGL.csv           general ledger amounts (signed: revenue +, expense -)
  FactVolume.csv       kg produced/sold by entity x product line
  FactHeadcount.csv    month-end FTE by cost centre

Deliberate variance "stories" are baked into the actuals so the report has
findings to surface. See docs/DATA_DICTIONARY.md.

Run:  python3 generate_data.py
"""

import numpy as np
import pandas as pd
from pathlib import Path
from datetime import date

rng = np.random.default_rng(20260822)
OUT = str(Path(__file__).resolve().parent.parent / "data")

# ----------------------------------------------------------------------------
# 1. TIMELINE
# ----------------------------------------------------------------------------
START = date(2023, 4, 1)
END = date(2027, 3, 31)
LAST_ACTUAL = pd.Timestamp("2026-06-30")     # actuals closed through Jun-2026
FORECAST_FY_START = pd.Timestamp("2026-04-01")

dates = pd.date_range(START, END, freq="D")


def fiscal_year(ts):
    """FY starts 1 April; FY2024 = Apr-2023 .. Mar-2024."""
    return ts.year + 1 if ts.month >= 4 else ts.year


def fiscal_period(ts):
    return ts.month - 3 if ts.month >= 4 else ts.month + 9


dim_date = pd.DataFrame({"Date": dates})
dim_date["DateKey"] = dim_date["Date"].dt.strftime("%Y%m%d").astype(int)
dim_date["Year"] = dim_date["Date"].dt.year
dim_date["Quarter"] = "Q" + dim_date["Date"].dt.quarter.astype(str)
dim_date["MonthNo"] = dim_date["Date"].dt.month
dim_date["MonthName"] = dim_date["Date"].dt.strftime("%b")
dim_date["MonthYear"] = dim_date["Date"].dt.strftime("%b %Y")
dim_date["MonthYearSort"] = dim_date["Date"].dt.year * 100 + dim_date["Date"].dt.month
dim_date["MonthStart"] = dim_date["Date"].values.astype("datetime64[M]")
dim_date["MonthEnd"] = dim_date["MonthStart"] + pd.offsets.MonthEnd(0)
dim_date["FiscalYear"] = dim_date["Date"].apply(fiscal_year)
dim_date["FiscalYearLabel"] = "FY" + dim_date["FiscalYear"].astype(str)
dim_date["FiscalPeriod"] = dim_date["Date"].apply(fiscal_period)
dim_date["FiscalQuarter"] = "FQ" + ((dim_date["FiscalPeriod"] - 1) // 3 + 1).astype(str)
dim_date["FiscalYearQuarter"] = dim_date["FiscalYearLabel"] + " " + dim_date["FiscalQuarter"]
dim_date["FiscalYearPeriodSort"] = dim_date["FiscalYear"] * 100 + dim_date["FiscalPeriod"]
dim_date["IsClosedPeriod"] = dim_date["Date"] <= LAST_ACTUAL
dim_date["DayOfMonth"] = dim_date["Date"].dt.day
dim_date["IsMonthEnd"] = dim_date["Date"] == dim_date["MonthEnd"]

months = pd.date_range(START, END, freq="MS")

# ----------------------------------------------------------------------------
# 2. DIMENSIONS
# ----------------------------------------------------------------------------
entities = [
    (1, "E-BRA", "Brampton",  "ON", "Ontario",          "Primary Processing",  43.68, -79.77),
    (2, "E-CAL", "Calgary",   "AB", "Prairies",         "Primary Processing",  51.05, -114.07),
    (3, "E-MTL", "Montreal",  "QC", "Quebec",           "Further Processing",  45.50, -73.57),
    (4, "E-VAN", "Vancouver", "BC", "Western Canada",   "Further Processing",  49.28, -123.12),
    (5, "E-WPG", "Winnipeg",  "MB", "Prairies",         "Distribution Centre", 49.90, -97.14),
]
dim_entity = pd.DataFrame(entities, columns=[
    "EntityKey", "EntityCode", "EntityName", "Province", "Region",
    "SiteType", "Latitude", "Longitude"])

product_lines = [
    (1, "Fresh Poultry",   "Protein",        1,  7.10, 3.35),
    (2, "Frozen Protein",  "Protein",        2,  8.40, 3.85),
    (3, "Ready Meals",     "Prepared Foods", 3, 11.20, 4.60),
    (4, "Deli & Sliced",   "Prepared Foods", 4, 14.20, 6.10),
    (5, "Foodservice Bulk","Foodservice",    5,  5.95, 3.60),
]
dim_pl = pd.DataFrame(product_lines, columns=[
    "ProductLineKey", "ProductLineName", "Category", "EntityKey",
    "BasePricePerKg", "BaseMaterialCostPerKg"])

business_units = {
    1: "Protein Processing",
    2: "Prepared Meals",
    3: "Foodservice Distribution",
    4: "Corporate",
}

# CostCenterKey, Code, Name, Function, EntityKey, BU, Manager
cost_centers = [
    (1,  "CC1000", "Brampton Production",          "Production",   1, 1, "A. Whitfield"),
    (2,  "CC1010", "Brampton Maintenance",         "Production",   1, 1, "R. Okonkwo"),
    (3,  "CC1020", "Brampton Quality & Food Safety","Production",  1, 1, "M. Tremblay"),
    (4,  "CC1100", "Calgary Production",           "Production",   2, 1, "D. Sandhu"),
    (5,  "CC1110", "Calgary Maintenance",          "Production",   2, 1, "P. Nowak"),
    (6,  "CC1200", "Montreal Production",          "Production",   3, 2, "L. Gagnon"),
    (7,  "CC1210", "Montreal Quality & Food Safety","Production",  3, 2, "S. Beaulieu"),
    (8,  "CC1300", "Vancouver Production",         "Production",   4, 2, "J. Kaur"),
    (9,  "CC1310", "Vancouver Co-Manufacturing",   "Production",   4, 2, "J. Kaur"),
    (10, "CC2000", "Retail Sales - Protein",       "Sales",        1, 1, "T. Ferreira"),
    (11, "CC2010", "Retail Sales - Prepared Meals","Sales",        3, 2, "N. Rossi"),
    (12, "CC2020", "Foodservice Sales",            "Sales",        5, 3, "K. Adeyemi"),
    (13, "CC2500", "Marketing",                    "Marketing",    1, 4, "H. Lindqvist"),
    (14, "CC3000", "Supply Chain & Logistics",     "Supply Chain", 5, 3, "B. Osei"),
    (15, "CC3010", "Procurement",                  "Supply Chain", 1, 4, "S. Dev"),
    (16, "CC4000", "Finance",                      "G&A",          1, 4, "C. Marchetti"),
    (17, "CC4010", "Human Resources",              "G&A",          1, 4, "V. Ramaswamy"),
    (18, "CC4020", "Information Technology",       "G&A",          1, 4, "E. Novak"),
    (19, "CC4030", "Executive & Legal",            "G&A",          1, 4, "G. Thibault"),
    (20, "CC5000", "Product Development",          "R&D",          3, 2, "A. Haddad"),
    (21, "CC1400", "Winnipeg Repack & Distribution","Production",   5, 3, "F. Delacroix"),
]
dim_cc = pd.DataFrame(cost_centers, columns=[
    "CostCenterKey", "CostCenterCode", "CostCenterName", "Function",
    "EntityKey", "BusinessUnitKey", "CostCenterManager"])
dim_cc["BusinessUnit"] = dim_cc["BusinessUnitKey"].map(business_units)
dim_cc["IsOverhead"] = dim_cc["Function"].isin(["G&A", "Marketing", "R&D"])
dim_cc = dim_cc.merge(dim_entity[["EntityKey", "EntityName"]], on="EntityKey", how="left")

# Chart of accounts: key, code, name, category, subcategory, sort, sign
accounts = [
    # ---- Revenue (natural sign +1) --------------------------------------
    (1,  "4000", "Gross Product Sales",            "Revenue", "Gross Sales",        10,  1),
    (2,  "4010", "Trade Promotions & Rebates",     "Revenue", "Revenue Deductions", 20, -1),
    (3,  "4020", "Customer Returns & Allowances",  "Revenue", "Revenue Deductions", 30, -1),
    (4,  "4030", "Freight Recovery Revenue",       "Revenue", "Other Revenue",      40,  1),
    (5,  "4040", "Co-Manufacturing Revenue",       "Revenue", "Other Revenue",      50,  1),
    # ---- COGS (natural sign -1) -----------------------------------------
    (6,  "5000", "Raw Material - Protein",         "COGS", "Materials",            110, -1),
    (7,  "5010", "Raw Material - Ingredients",     "COGS", "Materials",            120, -1),
    (8,  "5020", "Packaging Materials",            "COGS", "Materials",            130, -1),
    (9,  "5030", "Direct Labour",                  "COGS", "Conversion",           140, -1),
    (10, "5040", "Manufacturing Overhead - Utilities",  "COGS", "Conversion",      150, -1),
    (11, "5050", "Manufacturing Overhead - Maintenance","COGS", "Conversion",      160, -1),
    (12, "5060", "Plant Supplies & Consumables",   "COGS", "Conversion",           170, -1),
    (13, "5070", "Inbound Freight",                "COGS", "Logistics",            180, -1),
    (14, "5080", "Inventory Write-offs & Yield Loss","COGS", "Losses",             190, -1),
    (15, "5090", "Co-Packer Fees",                 "COGS", "Conversion",           200, -1),
    # ---- Operating expenses ---------------------------------------------
    (16, "6000", "Salaries & Wages - SG&A",        "Operating Expenses", "People",        310, -1),
    (17, "6010", "Employee Benefits",              "Operating Expenses", "People",        320, -1),
    (18, "6020", "Payroll Taxes",                  "Operating Expenses", "People",        330, -1),
    (19, "6100", "Trade Marketing",                "Operating Expenses", "Marketing",     340, -1),
    (20, "6110", "Digital & Brand Marketing",      "Operating Expenses", "Marketing",     350, -1),
    (21, "6120", "Market Research",                "Operating Expenses", "Marketing",     360, -1),
    (22, "6200", "Outbound Freight & Distribution","Operating Expenses", "Distribution",  370, -1),
    (23, "6210", "Warehousing & 3PL",              "Operating Expenses", "Distribution",  380, -1),
    (24, "6300", "Travel & Entertainment",         "Operating Expenses", "Discretionary", 390, -1),
    (25, "6310", "Professional Fees",              "Operating Expenses", "Discretionary", 400, -1),
    (26, "6320", "IT & Software Licences",         "Operating Expenses", "Technology",    410, -1),
    (27, "6330", "Insurance",                      "Operating Expenses", "Facilities",    420, -1),
    (28, "6340", "Facilities & Occupancy",         "Operating Expenses", "Facilities",    430, -1),
    (29, "6350", "Telecom & Utilities - Office",   "Operating Expenses", "Facilities",    440, -1),
    (30, "6360", "Training & Recruitment",         "Operating Expenses", "People",        450, -1),
    (31, "6370", "Office Supplies & Other",        "Operating Expenses", "Discretionary", 460, -1),
    (32, "6400", "Research & Development",         "Operating Expenses", "Innovation",    470, -1),
    (33, "6500", "Bad Debt Expense",               "Operating Expenses", "Discretionary", 480, -1),
    # ---- Below the line ---------------------------------------------------
    (34, "7000", "Depreciation",                   "Depreciation & Amortisation", "D&A",  510, -1),
    (35, "7010", "Amortisation - Intangibles",     "Depreciation & Amortisation", "D&A",  520, -1),
    (36, "7100", "Interest Expense",               "Other Income & Expense", "Financing",  610, -1),
    (37, "7110", "Interest Income",                "Other Income & Expense", "Financing",  620,  1),
    (38, "7200", "FX Gain / (Loss)",               "Other Income & Expense", "Non-operating", 630, 1),
    (39, "7300", "Restructuring & One-Time Charges","Other Income & Expense","Non-operating",640, -1),
    (40, "7900", "Income Tax Expense",             "Tax", "Tax",                          710, -1),
]
dim_account = pd.DataFrame(accounts, columns=[
    "AccountKey", "AccountCode", "AccountName", "AccountCategory",
    "AccountSubCategory", "AccountSort", "NaturalSign"])
dim_account["IsExpense"] = dim_account["NaturalSign"] == -1
dim_account["AccountDisplay"] = dim_account["AccountCode"] + " " + dim_account["AccountName"]
dim_account["IsAboveEBITDA"] = ~dim_account["AccountCategory"].isin(
    ["Depreciation & Amortisation", "Other Income & Expense", "Tax"])

scenarios = [
    (1, "Actual",   "ACT", 1, "Posted general ledger actuals"),
    (2, "Budget",   "BUD", 2, "Annual operating plan approved before FY start"),
    (3, "Forecast", "FCT", 3, "Latest full-year re-forecast (actual YTD + outlook)"),
]
dim_scenario = pd.DataFrame(scenarios, columns=[
    "ScenarioKey", "ScenarioName", "ScenarioCode", "ScenarioSort", "ScenarioDescription"])

# P&L statement layout -------------------------------------------------------
pl_lines = [
    (1,  "Gross Product Sales",        "Detail",   10, 0, "Net Revenue"),
    (2,  "Revenue Deductions",         "Detail",   20, 0, "Net Revenue"),
    (3,  "Other Revenue",              "Detail",   30, 0, "Net Revenue"),
    (4,  "Net Revenue",                "Subtotal", 40, 1, ""),
    (5,  "Materials",                  "Detail",   50, 0, "Cost of Goods Sold"),
    (6,  "Conversion",                 "Detail",   60, 0, "Cost of Goods Sold"),
    (7,  "Logistics & Losses",         "Detail",   70, 0, "Cost of Goods Sold"),
    (8,  "Cost of Goods Sold",         "Subtotal", 80, 1, ""),
    (9,  "Gross Profit",               "Subtotal", 90, 2, ""),
    (10, "People Costs",               "Detail",  100, 0, "Operating Expenses"),
    (11, "Marketing",                  "Detail",  110, 0, "Operating Expenses"),
    (12, "Distribution",               "Detail",  120, 0, "Operating Expenses"),
    (13, "Other Operating Expenses",   "Detail",  130, 0, "Operating Expenses"),
    (14, "Operating Expenses",         "Subtotal",140, 1, ""),
    (15, "EBITDA",                     "Subtotal",150, 2, ""),
    (16, "Depreciation & Amortisation","Detail",  160, 0, ""),
    (17, "EBIT",                       "Subtotal",170, 2, ""),
    (18, "Other Income & Expense",     "Detail",  180, 0, ""),
    (19, "Profit Before Tax",          "Subtotal",190, 2, ""),
    (20, "Income Tax Expense",         "Detail",  200, 0, ""),
    (21, "Net Income",                 "Subtotal",210, 3, ""),
]
dim_plline = pd.DataFrame(pl_lines, columns=[
    "PLLineKey", "PLLineName", "PLLineType", "PLLineSort", "PLLineLevel", "RollsUpTo"])

# account -> P&L detail line
subcat_to_line = {
    "Gross Sales": 1, "Revenue Deductions": 2, "Other Revenue": 3,
    "Materials": 5, "Conversion": 6, "Logistics": 7, "Losses": 7,
    "People": 10, "Marketing": 11, "Distribution": 12,
    "Discretionary": 13, "Technology": 13, "Facilities": 13, "Innovation": 13,
    "D&A": 16, "Financing": 18, "Non-operating": 18, "Tax": 20,
}
dim_account["PLLineKey"] = dim_account["AccountSubCategory"].map(subcat_to_line)
assert dim_account["PLLineKey"].notna().all(), "unmapped account sub-category"
dim_account["PLLineKey"] = dim_account["PLLineKey"].astype(int)

# ----------------------------------------------------------------------------
# 3. DRIVERS
# ----------------------------------------------------------------------------
SEASON = {1: 0.90, 2: 0.88, 3: 0.97, 4: 0.98, 5: 1.02, 6: 1.06,
          7: 1.07, 8: 1.03, 9: 1.01, 10: 1.05, 11: 1.12, 12: 0.91}
_sm = np.mean(list(SEASON.values()))
SEASON = {k: v / _sm for k, v in SEASON.items()}

BASE_VOLUME = {1: 1_450_000, 2: 980_000, 3: 620_000, 4: 310_000, 5: 1_120_000}

ACT_VOL_GROWTH = {2024: 1.000, 2025: 1.045, 2026: 1.030, 2027: 1.050}
BUD_VOL_GROWTH = {2024: 1.000, 2025: 1.050, 2026: 1.060, 2027: 1.045}   # plan was optimistic
PRICE_INFL     = {2024: 1.000, 2025: 1.028, 2026: 1.035, 2027: 1.025}
BUD_PRICE_INFL = {2024: 1.000, 2025: 1.025, 2026: 1.030, 2027: 1.028}
COST_INFL      = {2024: 1.000, 2025: 1.030, 2026: 1.038, 2027: 1.020}
BUD_COST_INFL  = {2024: 1.000, 2025: 1.028, 2026: 1.030, 2027: 1.030}
OPEX_INFL      = {2024: 1.000, 2025: 1.035, 2026: 1.040, 2027: 1.030}
BUD_OPEX_INFL  = {2024: 1.000, 2025: 1.030, 2026: 1.032, 2027: 1.028}


# small persistent execution drift on actuals, so no year lands exactly on plan
ACT_DRIFT = {
    2024: {"4": 0.994, "5": 1.008, "6": 1.021},
    2025: {"4": 1.006, "5": 1.011, "6": 0.987},
    2026: {"4": 1.000, "5": 1.000, "6": 1.000},   # FY26 variance comes from the stories
    2027: {"4": 1.003, "5": 0.996, "6": 0.994},
}


def cum(d, fy):
    """Cumulative factor from FY2024 baseline."""
    f = 1.0
    for y in range(2024, fy + 1):
        f *= d[y]
    return f


def protein_shock(ts):
    """FY2026 H2 global protein price spike, easing through FY2027 Q1."""
    shocks = {
        (2025, 7): 1.024, (2025, 8): 1.043, (2025, 9): 1.061, (2025, 10): 1.072,
        (2025, 11): 1.078, (2025, 12): 1.068, (2026, 1): 1.054, (2026, 2): 1.041,
        (2026, 3): 1.029, (2026, 4): 1.019, (2026, 5): 1.011, (2026, 6): 1.005,
    }
    return shocks.get((ts.year, ts.month), 1.0)


# ----------------------------------------------------------------------------
# 4. VOLUME FACT
# ----------------------------------------------------------------------------
vol_rows = []
for ts in months:
    fy = fiscal_year(ts)
    season = SEASON[ts.month]
    for _, p in dim_pl.iterrows():
        plk = int(p.ProductLineKey)
        base = BASE_VOLUME[plk] * season

        # actual
        v_act = None
        if ts <= LAST_ACTUAL:
            v_act = base * cum(ACT_VOL_GROWTH, fy) * rng.normal(1.0, 0.035)
            if plk == 3 and fy == 2026:            # Ready Meals listing win
                v_act *= 1.09
            if plk == 5 and ts >= pd.Timestamp("2025-10-01"):   # foodservice softness
                v_act *= 0.955
            vol_rows.append((ts, plk, int(p.EntityKey), 1, round(v_act)))

        # budget (all 48 months)
        vb = base * cum(BUD_VOL_GROWTH, fy)
        vol_rows.append((ts, plk, int(p.EntityKey), 2, round(vb)))

        # forecast: FY2027 only — actual for closed months, outlook thereafter
        if ts >= FORECAST_FY_START:
            vf = v_act if v_act is not None else base * cum(ACT_VOL_GROWTH, fy) * 1.012
            vol_rows.append((ts, plk, int(p.EntityKey), 3, round(vf)))

fact_volume = pd.DataFrame(vol_rows, columns=[
    "MonthStart", "ProductLineKey", "EntityKey", "ScenarioKey", "VolumeKg"])
fact_volume["DateKey"] = fact_volume["MonthStart"].dt.strftime("%Y%m01").astype(int)

vol_lookup = fact_volume.set_index(
    ["MonthStart", "ProductLineKey", "ScenarioKey"])["VolumeKg"].to_dict()


def vol(ts, plk, scen):
    return vol_lookup.get((ts, plk, scen), 0)


# ----------------------------------------------------------------------------
# 5. GL FACT
# ----------------------------------------------------------------------------
# monthly opex bases (FY2024, CAD) by cost centre code -> {account code: amount}
OPEX_BASE = {
    "CC2000": {"6000": 160_800, "6010": 28_100, "6020": 14_500, "6300": 18_600, "6360": 3_800, "6370": 2_500},
    "CC2010": {"6000": 117_600, "6010": 20_600, "6020": 10_600, "6300": 14_700, "6360": 3_100, "6370": 2_000},
    "CC2020": {"6000": 103_800, "6010": 18_200, "6020": 9_400, "6300": 16_700, "6360": 2_800, "6370": 1_900},
    "CC2500": {"6000": 72_600, "6010": 12_700, "6020": 6_500, "6120": 22_800, "6300": 5_900, "6370": 1_600},
    "CC3000": {"6000": 128_400, "6010": 22_500, "6020": 11_600, "6300": 5_300, "6360": 3_100, "6370": 2_300},
    "CC3010": {"6000": 79_200, "6010": 13_900, "6020": 7_100, "6300": 7_400, "6360": 2_300, "6370": 1_300},
    "CC4000": {"6000": 112_200, "6010": 19_600, "6020": 10_100, "6300": 4_600, "6310": 34_800, "6330": 24_600, "6360": 2_500, "6370": 2_300, "6500": 13_200},
    "CC4010": {"6000": 74_400, "6010": 13_000, "6020": 6_700, "6300": 3_200, "6360": 20_400, "6370": 1_700},
    "CC4020": {"6000": 129_600, "6010": 22_700, "6020": 11_600, "6320": 100_800, "6350": 15_600, "6300": 3_700, "6370": 1_900},
    "CC4030": {"6000": 204_600, "6010": 35_800, "6020": 18_400, "6300": 20_400, "6310": 44_400, "6340": 127_200, "6370": 3_400},
    "CC5000": {"6000": 94_800, "6010": 16_600, "6020": 8_500, "6400": 57_600, "6300": 4_100, "6370": 1_700},
}

# production cost centres: conversion cost bases by entity
CONVERSION_BASE = {
    "CC1000": {"5030": 1_180_000, "5040": 268_000, "5060": 96_000},
    "CC1010": {"5050": 214_000, "5060": 41_000},
    "CC1020": {"5030": 148_000, "5060": 22_000},
    "CC1100": {"5030": 812_000, "5040": 224_000, "5060": 71_000},
    "CC1110": {"5050": 186_000, "5060": 33_000},
    "CC1200": {"5030": 596_000, "5040": 141_000, "5060": 54_000},
    "CC1210": {"5030": 112_000, "5060": 18_000},
    "CC1300": {"5030": 287_000, "5040": 74_000, "5060": 29_000},
    "CC1310": {"5030": 96_000, "5040": 31_000},
    "CC1400": {"5030": 214_000, "5040": 48_000, "5060": 26_000},
}

# which product line each production cost centre carries material cost for
CC_TO_PL = {"CC1000": 1, "CC1010": 1, "CC1020": 1,
            "CC1100": 2, "CC1110": 2,
            "CC1200": 3, "CC1210": 3,
            "CC1300": 4, "CC1310": 4,
            "CC1400": 5}
MATERIAL_CC = {"CC1000": 1, "CC1100": 2, "CC1200": 3, "CC1300": 4, "CC1400": 5}
SALES_CC_PL = {"CC2000": [1, 2], "CC2010": [3, 4], "CC2020": [5]}

acct_key = dict(zip(dim_account.AccountCode, dim_account.AccountKey))
cc_key = dict(zip(dim_cc.CostCenterCode, dim_cc.CostCenterKey))
cc_entity = dict(zip(dim_cc.CostCenterCode, dim_cc.EntityKey))
price_base = dict(zip(dim_pl.ProductLineKey, dim_pl.BasePricePerKg))
matcost_base = dict(zip(dim_pl.ProductLineKey, dim_pl.BaseMaterialCostPerKg))
pl_entity = dict(zip(dim_pl.ProductLineKey, dim_pl.EntityKey))

rows = []
DRIFT = {}          # set per month by build()


def add(ts, cc, code, amount, scen, entity=None):
    """entity defaults to the cost centre's site; revenue is posted to the
    PRODUCING site instead, so entity-level P&L stays coherent."""
    if amount == 0:
        return
    amount *= DRIFT.get(code[0], 1.0)
    rows.append((int(ts.strftime("%Y%m01")), acct_key[code], cc_key[cc],
                 entity if entity is not None else cc_entity[cc],
                 scen, round(float(amount), 2)))


def build(scen, ts):
    """Emit all GL rows for one month under one scenario."""
    global DRIFT
    fy = fiscal_year(ts)
    is_fct = scen == 3
    # Actual and Forecast share the same driver mechanics (the re-forecast is built
    # from observed run-rates); Budget uses the naive pre-year plan assumptions.
    use_actual_drivers = scen in (1, 3)
    if scen == 1:
        noise = lambda s=0.02: rng.normal(1.0, s)          # noqa: E731
    elif is_fct:
        noise = lambda s=0.02: rng.normal(1.0, s * 0.25)   # noqa: E731
    else:
        noise = lambda s=0.0: 1.0                          # noqa: E731

    DRIFT = ACT_DRIFT[fy] if scen == 1 else {}
    price_f = cum(PRICE_INFL if use_actual_drivers else BUD_PRICE_INFL, fy)
    cost_f = cum(COST_INFL if use_actual_drivers else BUD_COST_INFL, fy)
    opex_f = cum(OPEX_INFL if use_actual_drivers else BUD_OPEX_INFL, fy)
    vscen = 1 if scen == 1 else (2 if scen == 2 else 3)

    # ---------------- revenue (sales cost centres) -------------------------
    total_gross = 0.0
    for cc, pls in SALES_CC_PL.items():
        promo_rate = 0.085
        if use_actual_drivers and cc == "CC2010" and fy >= 2026:
            promo_rate = 0.112                 # over-invested in promo to hold share
        elif not use_actual_drivers and cc == "CC2010":
            promo_rate = 0.088
        for plk in pls:
            ent = pl_entity[plk]
            v = vol(ts, plk, vscen)
            p = price_base[plk] * price_f
            if use_actual_drivers and plk in (3, 4) and fy >= 2026:
                p *= 0.982                     # price/mix erosion in Prepared Meals
            gross = v * p * noise(0.018)
            total_gross += gross
            add(ts, cc, "4000", gross, scen, ent)
            add(ts, cc, "4010", -gross * promo_rate * noise(0.05), scen, ent)
            add(ts, cc, "4020", -gross * 0.0122 * noise(0.08), scen, ent)
            add(ts, cc, "4030", gross * 0.0151 * noise(0.05), scen, ent)

    # co-manufacturing revenue ramps from Oct-2025 (budgeted from FY2027)
    if use_actual_drivers:
        if ts >= pd.Timestamp("2025-10-01"):
            ramp = min(1.0, (ts.to_period("M") - pd.Period("2025-10", "M")).n / 9 + 0.25)
            add(ts, "CC1310", "4040", 1_240_000 * ramp * SEASON[ts.month] * noise(0.06), scen)
    else:
        if fy >= 2027:
            add(ts, "CC1310", "4040", 1_240_000 * SEASON[ts.month] * 1.05, scen)
        elif ts >= pd.Timestamp("2025-10-01"):
            add(ts, "CC1310", "4040", 1_240_000 * 0.55 * SEASON[ts.month], scen)

    # ---------------- materials -------------------------------------------
    for cc, plk in MATERIAL_CC.items():
        v = vol(ts, plk, vscen)
        unit = matcost_base[plk] * cost_f
        if use_actual_drivers:
            unit *= protein_shock(ts)
        mat = v * unit * noise(0.02)
        add(ts, cc, "5000", -mat, scen)
        if plk != 5:                                   # PL5 is bought finished for resale
            add(ts, cc, "5010", -mat * 0.120 * noise(0.03), scen)
        pack_rate = 0.30 if plk != 5 else 0.12
        add(ts, cc, "5020", -v * pack_rate * cost_f * noise(0.03), scen)
        add(ts, cc, "5080", -mat * (0.0112 if not use_actual_drivers else 0.0128) * noise(0.15), scen)
        add(ts, "CC3000", "5070", -mat * 0.0178 * noise(0.06), scen, pl_entity[plk])

    # co-packer fees at Vancouver co-man, tied to co-man revenue
    if use_actual_drivers and ts >= pd.Timestamp("2025-10-01"):
        ramp = min(1.0, (ts.to_period("M") - pd.Period("2025-10", "M")).n / 9 + 0.25)
        add(ts, "CC1310", "5090", -1_240_000 * ramp * SEASON[ts.month] * 0.61 * noise(0.05), scen)
    elif not use_actual_drivers and fy >= 2027:
        add(ts, "CC1310", "5090", -1_240_000 * SEASON[ts.month] * 1.05 * 0.58, scen)

    # ---------------- conversion costs -------------------------------------
    for cc, accts in CONVERSION_BASE.items():
        plk = CC_TO_PL[cc]
        v_ratio = vol(ts, plk, vscen) / (BASE_VOLUME[plk] * SEASON[ts.month]) if BASE_VOLUME[plk] else 1
        semi_var = 0.55 + 0.45 * v_ratio       # 45% variable with volume
        for code, base in accts.items():
            if base == 0:
                continue
            amt = base * SEASON[ts.month] * opex_f * semi_var * noise(0.035)
            # Calgary maintenance & utilities overrun story (FY2026)
            if use_actual_drivers and cc in ("CC1100", "CC1110") and fy == 2026 and code in ("5040", "5050"):
                amt *= 1.19
            if use_actual_drivers and cc in ("CC1100", "CC1110") and fy == 2027 and code in ("5040", "5050"):
                amt *= 1.09
            add(ts, cc, code, -amt, scen)

    # ---------------- operating expenses -----------------------------------
    for cc, accts in OPEX_BASE.items():
        for code, base in accts.items():
            if base == 0:
                continue
            amt = base * opex_f * noise(0.04)
            if code in ("6300", "6360", "6370", "6120"):
                amt *= SEASON[ts.month]
            # open-role savings in H1 FY2026 that unwind in H2
            if use_actual_drivers and code in ("6000", "6010", "6020") and fy == 2026:
                amt *= 0.945 if ts.month in (4, 5, 6, 7, 8, 9) else 1.035
            add(ts, cc, code, -amt, scen)

    # marketing spend scales with gross sales
    mk_rate_trade = 0.0138
    mk_rate_brand = 0.0091
    if use_actual_drivers and fy >= 2026:
        mk_rate_brand = 0.0106
    add(ts, "CC2500", "6100", -total_gross * mk_rate_trade * noise(0.06), scen)
    add(ts, "CC2500", "6110", -total_gross * mk_rate_brand * noise(0.07), scen)

    # distribution scales with volume; 3PL renegotiation lands Apr-2026
    tot_v = sum(vol(ts, k, vscen) for k in BASE_VOLUME)
    freight_rate = 0.175 * opex_f
    wh_rate = 0.085 * opex_f
    if use_actual_drivers and ts >= pd.Timestamp("2026-04-01"):
        freight_rate *= 0.912                 # renegotiated carrier contract
        wh_rate *= 0.945
    add(ts, "CC3000", "6200", -tot_v * freight_rate * noise(0.05), scen)
    add(ts, "CC3000", "6210", -tot_v * wh_rate * noise(0.04), scen)

    # ---------------- below the line ---------------------------------------
    dep = 742_000 * (1.0 + 0.03 * (fy - 2024))
    if ts >= pd.Timestamp("2025-10-01"):
        dep += 61_000                          # co-man line capitalised
    add(ts, "CC4000", "7000", -dep * noise(0.01), scen)
    add(ts, "CC4000", "7010", -88_000 * noise(0.01), scen)
    add(ts, "CC4000", "7100", -196_000 * (1.0 + 0.06 * (fy - 2024)) * noise(0.02), scen)
    add(ts, "CC4000", "7110", 21_000 * noise(0.10), scen)
    if use_actual_drivers:
        add(ts, "CC4000", "7200", rng.normal(0, 78_000), scen)
    if use_actual_drivers and ts in (pd.Timestamp("2025-11-01"), pd.Timestamp("2025-12-01")):
        add(ts, "CC4000", "7300", -2_450_000 if ts.month == 11 else -910_000, scen)
    if is_fct and ts == pd.Timestamp("2026-11-01"):
        add(ts, "CC4000", "7300", -320_000, scen)


for ts in months:
    if ts <= LAST_ACTUAL:
        build(1, ts)
    build(2, ts)

# Forecast = actuals for months already closed + a re-forecast for open months
closed_fcst_keys = {int(ts.strftime("%Y%m01")) for ts in months
                    if FORECAST_FY_START <= ts <= LAST_ACTUAL}
rows.extend([(r[0], r[1], r[2], r[3], 3, r[5]) for r in list(rows)
             if r[4] == 1 and r[0] in closed_fcst_keys])
for ts in months:
    if ts > LAST_ACTUAL:
        build(3, ts)

fact_gl = pd.DataFrame(rows, columns=[
    "DateKey", "AccountKey", "CostCenterKey", "EntityKey", "ScenarioKey", "Amount"])

# tax at 26.5% of pre-tax income, posted to Finance, monthly
sign_map = dict(zip(dim_account.AccountKey, dim_account.AccountCategory))
pretax = (fact_gl[fact_gl.AccountKey != 40]
          .groupby(["DateKey", "ScenarioKey"], as_index=False)["Amount"].sum())
tax_rows = []
for _, r in pretax.iterrows():
    tax = -r.Amount * 0.265                 # expense (negative) when profitable
    tax_rows.append((int(r.DateKey), 40, cc_key["CC4000"], cc_entity["CC4000"],
                     int(r.ScenarioKey), round(float(tax), 2)))
fact_gl = pd.concat([fact_gl, pd.DataFrame(tax_rows, columns=fact_gl.columns)],
                    ignore_index=True)

# ----------------------------------------------------------------------------
# 6. HEADCOUNT FACT
# ----------------------------------------------------------------------------
HC_BASE = {"CC1000": 268, "CC1010": 34, "CC1020": 26, "CC1100": 191, "CC1110": 29,
           "CC1200": 142, "CC1210": 19, "CC1300": 71, "CC1310": 24, "CC2000": 31,
           "CC2010": 22, "CC2020": 19, "CC2500": 12, "CC3000": 46, "CC3010": 14,
           "CC4000": 21, "CC4010": 12, "CC4020": 24, "CC4030": 11, "CC5000": 17,
           "CC1400": 58}
hc_rows = []
for ts in months:
    fy = fiscal_year(ts)
    for cc, base in HC_BASE.items():
        grow = 1.0 + 0.018 * (fy - 2024)
        b = base * grow
        if ts <= LAST_ACTUAL:
            a = b * (0.955 if fy == 2026 and ts.month in (4, 5, 6, 7, 8, 9) else 1.0)
            hc_rows.append((int(ts.strftime("%Y%m01")), cc_key[cc], 1, round(a)))
        hc_rows.append((int(ts.strftime("%Y%m01")), cc_key[cc], 2, round(b)))
        if ts >= FORECAST_FY_START:
            hcf = a if ts <= LAST_ACTUAL else b * 0.99
            hc_rows.append((int(ts.strftime("%Y%m01")), cc_key[cc], 3, round(hcf)))
fact_hc = pd.DataFrame(hc_rows, columns=["DateKey", "CostCenterKey", "ScenarioKey", "Headcount"])

# ----------------------------------------------------------------------------
# 7. WRITE
# ----------------------------------------------------------------------------
fact_volume = fact_volume[["DateKey", "EntityKey", "ProductLineKey", "ScenarioKey", "VolumeKg"]]

out = {
    "DimDate": dim_date.drop(columns=["MonthStart", "MonthEnd"]).assign(
        MonthStartDate=dim_date["MonthStart"], MonthEndDate=dim_date["MonthEnd"]),
    "DimAccount": dim_account,
    "DimCostCenter": dim_cc,
    "DimEntity": dim_entity,
    "DimProductLine": dim_pl,
    "DimScenario": dim_scenario,
    "DimPLLine": dim_plline.fillna(""),
    "FactGL": fact_gl,
    "FactVolume": fact_volume,
    "FactHeadcount": fact_hc,
}
for name, df in out.items():
    df.to_csv(f"{OUT}/{name}.csv", index=False)
    print(f"{name:24s} {len(df):>8,} rows  {df.shape[1]:>2} cols")

print("\nGL rows by scenario:")
print(fact_gl.merge(dim_scenario, on="ScenarioKey").groupby("ScenarioName").size())
