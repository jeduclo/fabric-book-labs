"""Synthetic data for the Fabric book labs: Lakeshore Trading Co. (fictional).

Column layouts follow the ones used in The Definitive Guide to Microsoft Fabric,
so the book's steps work on this data. Every value is invented.
Run:  python generator/generate.py      (needs numpy and pandas)
Same seed -> same data.
"""
import io, json, zipfile
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 20261229
ROOT = Path(__file__).resolve().parents[1] / "data"
rng = np.random.default_rng(SEED)
VALID_FROM = "2024-01-01 00:00:00"

FIRST = "Amara Ben Chloe Daniel Elise Farid Grace Hugo Imani Jonas Keiko Liam Maya Noah Olivia Pierre Quinn Rosa Samir Tessa Umar Vera Wei Xavier Yara Zane".split()
LAST = "Adeyemi Bouchard Campbell Desai Evans Fournier Gagnon Haddad Ito Johnson Kowalski Leblanc Moreau Nguyen Okafor Patel Quesnel Roy Singh Tremblay Usman Varga Wong Young Zhang".split()

CITIES = {
    "Ontario": ("Central", ["Toronto", "Ottawa", "Hamilton", "London", "Kingston", "Windsor", "Sudbury", "Barrie", "Guelph", "Thunder Bay"]),
    "Quebec": ("East", ["Montreal", "Quebec City", "Laval", "Gatineau", "Sherbrooke", "Trois-Rivieres", "Saguenay", "Levis"]),
    "British Columbia": ("West", ["Vancouver", "Victoria", "Kelowna", "Surrey", "Burnaby", "Nanaimo", "Kamloops"]),
    "Alberta": ("Prairies", ["Calgary", "Edmonton", "Red Deer", "Lethbridge", "Medicine Hat"]),
    "Manitoba": ("Prairies", ["Winnipeg", "Brandon"]),
    "Saskatchewan": ("Prairies", ["Saskatoon", "Regina"]),
    "Nova Scotia": ("Atlantic", ["Halifax", "Sydney", "Truro"]),
    "New Brunswick": ("Atlantic", ["Moncton", "Fredericton", "Saint John"]),
}
PRODUCTS = {  # type: (brand, low price, high price, chilled)
    "Canvas tent": ("Northpine", 140, 420, False), "Sleeping bag": ("Northpine", 60, 220, False),
    "Trail backpack": ("Northpine", 55, 190, False), "Camp stove": ("Emberline", 45, 160, False),
    "Enamel mug": ("Emberline", 9, 18, False), "Steel bottle": ("Emberline", 16, 42, False),
    "Rain jacket": ("Harbourcoat", 70, 240, False), "Wool socks": ("Harbourcoat", 11, 28, False),
    "Fleece hat": ("Harbourcoat", 14, 32, False), "Paddle": ("Stillwater", 40, 150, False),
    "Dry bag": ("Stillwater", 18, 70, False), "Trail mix (chilled)": ("Stillwater", 5, 14, True),
}
COLORS = ["Blue", "Green", "Red", "Grey", "Black", "Orange"]


def name(n):
    return [f"{FIRST[a]} {LAST[b]}" for a, b in zip(rng.integers(0, len(FIRST), n), rng.integers(0, len(LAST), n))]


def dims():
    rows = [(0, 0, "Unknown", "Unknown", "Unknown", "Unknown", "Unknown", "Unknown", "Unknown", "", 0)]
    k = 1
    for prov, (terr, cities) in CITIES.items():
        for c in cities:
            rows.append((k, 5000 + k, c, prov, "Canada", "North America", terr, "Americas", "Northern America", "", int(rng.integers(20, 900)) * 1000))
            k += 1
    city = pd.DataFrame(rows, columns="CityKey CityID City StateProvince Country Continent SalesTerritory Region SubRegion Location LatestRecordedPopulation".split())

    d = pd.date_range("2025-01-01", "2025-12-31")
    fm = (d.month + 1) % 12 + 1                      # fiscal year starts in November
    fy = d.year + (d.month >= 11)
    date = pd.DataFrame({"Date": d.strftime("%Y-%m-%d 00:00:00"), "DayNumber": d.day, "Day": d.day.astype(str), "MonthName": d.month_name(),
        "ShortMonthName": d.strftime("%b"), "CYMonthNumber": d.month, "CYMonthLabel": "CY2025-" + d.strftime("%b"), "CYYear": d.year, "CYYearLabel": "CY2025",
        "FYMonthNumber": fm, "FYMonthLabel": [f"FY{y}-{m}" for y, m in zip(fy, d.strftime("%b"))], "FYYear": fy, "FYYearLabel": [f"FY{y}" for y in fy],
        "WeekNumber": d.isocalendar().week.values})

    n = 400
    groups = ["Lakeside Outfitters", "Trailhead Co-op", "Independent"]
    g = rng.choice(groups, n, p=[.3, .25, .45])
    cn = [f"{x} #{i:03d}" if x != "Independent" else f"{LAST[i % len(LAST)]} Sports #{i:03d}" for i, x in enumerate(g, 1)]
    cust = pd.DataFrame({"CustomerKey": range(1, n + 1), "CustomerID": range(1001, 1001 + n), "Customer": cn,
        "BillToCustomer": [f"{x} (Head Office)" if x != "Independent" else c for x, c in zip(g, cn)],
        "Category": rng.choice(["Outdoor Shop", "Gift Shop", "Supermarket", "School"], n, p=[.5, .2, .2, .1]), "BuyingGroup": g,
        "PrimaryContact": name(n), "PostalCode": [f"X{a}X {b}X{c}" for a, b, c in rng.integers(0, 10, (n, 3))]})
    cust = pd.concat([pd.DataFrame([[0, 0, "Unknown", "N/A", "N/A", "N/A", "N/A", "N/A"]], columns=cust.columns), cust])

    e = 30
    en = [f"{FIRST[i % len(FIRST)]} {LAST[(i * 7) % len(LAST)]}" for i in range(e)]
    emp = pd.DataFrame({"EmployeeKey": range(1, e + 1), "EmployeeID": range(201, 201 + e), "EmployeeName": en, "PreferredName": [x.split()[0] for x in en],
        "IsSalesPerson": [i < 12 for i in range(e)], "Photo": ""})
    emp = pd.concat([pd.DataFrame([[0, 0, "Unknown", "Unknown", False, ""]], columns=emp.columns), emp])

    r = [(0, 0, "Unknown", "N/A", "N/A", "N/A", "N/A", "N/A", 0, 0, False, "", 0.0, 0.0, 0.0, 0.0, "")]
    k = 1
    for p, (brand, lo, hi, chilled) in PRODUCTS.items():
        for c in COLORS:
            for s in ("Standard", "Large"):
                price = round(float(rng.uniform(lo, hi)), 2)
                r.append((k, 300 + k, f"{p} - {c} ({s})", c, "Each", "Carton", brand, s, int(rng.integers(2, 21)), int(rng.choice([6, 12, 24])), chilled,
                          f"99{k:010d}", 5.0 if chilled else 13.0, price, round(price * 1.45, 2), round(float(rng.uniform(.1, 6)), 2), ""))
                k += 1
    item = pd.DataFrame(r, columns="StockItemKey StockItemID StockItem Color SellingPackage BuyingPackage Brand Size LeadTimeDays QuantityPerOuter IsChillerStock Barcode TaxRate UnitPrice RecommendedRetailPrice WeightPerUnit Photo".split())
    for df in (city, cust, emp, item):
        df["ValidFrom"], df["ValidTo"], df["LineageKey"] = VALID_FROM, "", 1
    return city, date, cust, emp, item


def money(df):
    q, p, t = df.Quantity.to_numpy(), (df.UnitPrice * 100).round().astype("int64").to_numpy(), df.TaxRate.to_numpy()
    ex = q * p
    tax = np.floor(ex * t / 100 + .5).astype("int64")
    df["TotalExcludingTax"], df["TaxAmount"] = ex / 100, tax / 100
    df["Profit"] = np.floor(ex * df["_m"] + .5) / 100
    df["TotalIncludingTax"] = (ex + tax) / 100
    df["TotalDryItems"], df["TotalChillerItems"] = np.where(df["_c"], 0, q), np.where(df["_c"], q, 0)
    return df


def facts(city, cust, emp, item):
    days = pd.date_range("2025-01-01", "2025-12-31")
    w = np.array([.7, .7, .85, 1, 1.25, 1.4, 1.45, 1.3, 1, .95, 1.15, 1.5])[days.month - 1] * np.where(days.dayofweek >= 5, .4, 1)
    inv = 90_000
    di = np.sort(rng.choice(len(days), inv, p=w / w.sum()))
    lines = rng.integers(1, 6, inv)
    ix = np.repeat(np.arange(inv), lines)
    n = len(ix)
    ck, cty, sp = rng.integers(1, 401, inv), rng.integers(1, len(city), inv), rng.integers(1, 13, inv)
    pop = rng.dirichlet(np.ones(len(item) - 1) * 1.5)
    s = rng.choice(np.arange(1, len(item)), n, p=pop)
    it = item.set_index("StockItemKey").loc[s]
    f = pd.DataFrame({"SaleKey": np.arange(1, n + 1), "CityKey": cty[ix], "CustomerKey": ck[ix], "BillToCustomerKey": ck[ix], "StockItemKey": s,
        "InvoiceDateKey": days[di[ix]], "DeliveryDateKey": days[di[ix]] + pd.to_timedelta(rng.integers(1, 6, inv)[ix], "D"), "SalespersonKey": sp[ix],
        "WWIInvoiceID": 70_001 + ix, "Description": it.StockItem.values, "Package": "Each",
        "Quantity": rng.choice([1, 2, 3, 4, 6, 12, 24], n, p=[.22, .22, .15, .13, .14, .1, .04]), "UnitPrice": it.UnitPrice.values, "TaxRate": it.TaxRate.values,
        "_c": it.IsChillerStock.values.astype(bool), "_m": rng.uniform(.18, .42, n)})
    return money(f)


COLS = "SaleKey CityKey CustomerKey BillToCustomerKey StockItemKey InvoiceDateKey DeliveryDateKey SalespersonKey WWIInvoiceID Description Package Quantity UnitPrice TaxRate TotalExcludingTax TaxAmount Profit TotalIncludingTax TotalDryItems TotalChillerItems LineageKey".split()


def fact_csv(df):
    x = df.copy()
    x["LineageKey"] = 1
    x["CityKey"] = x.CityKey.astype("Int64")
    for c in ("InvoiceDateKey", "DeliveryDateKey"):
        x[c] = x[c].dt.strftime("%Y-%m-%d 00:00:00")
    return x[COLS].to_csv(index=False, float_format="%.2f", lineterminator="\n")


def main():
    for s in ("ch02", "ch03", "ch04"):
        (ROOT / s).mkdir(parents=True, exist_ok=True)
    city, date, cust, emp, item = dims()
    final = facts(city, cust, emp, item)
    m = final.InvoiceDateKey.dt.month

    # January-November as first exported: some October/November lines carry quantities corrected later.
    full = final[m <= 11].copy()
    oct_nov = full.index[full.InvoiceDateKey.dt.month >= 10]
    wrong = rng.choice(oct_nov, 1500, replace=False)
    full.loc[wrong, "Quantity"] += 5
    full = money(full)
    full["CityKey"] = full.CityKey.astype("Int64")
    blank = rng.choice(full.index[full.InvoiceDateKey.dt.month <= 9], 90, replace=False)
    full.loc[blank, "CityKey"] = pd.NA                       # defect 1: missing city
    dup = full.loc[rng.choice(full.index[full.InvoiceDateKey.dt.month <= 9], 150, replace=False)]
    raw = pd.concat([full, dup]).sort_values("SaleKey", kind="stable")   # defect 2: repeated lines
    inc = final[m >= 10]                                     # corrected Oct-Nov plus new December

    z = ROOT / "ch03" / "lakeshore-sample-dataset.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        def put(path, text):
            zf.writestr(zipfile.ZipInfo("csv/" + path, (2026, 1, 2, 0, 0, 0)), text, zipfile.ZIP_DEFLATED)
        for nm, df in {"city": city, "date": date, "customer": cust, "employee": emp, "stock_item": item}.items():
            put(f"full/dimension_{nm}/dimension_{nm}.csv", df.to_csv(index=False, lineterminator="\n"))
        for mo, part in raw.groupby(raw.InvoiceDateKey.dt.month):
            put(f"full/fact_sale/fact_sale_2025_{mo:02d}.csv", fact_csv(part))
        for mo, part in inc.groupby(inc.InvoiceDateKey.dt.month):
            put(f"incremental/fact_sale_1y_incremental/fact_sale_2025_{mo:02d}.csv", fact_csv(part))

    # Chapters 2 and 3 (first use case): one flat export
    o = 12_000
    od = np.sort(rng.integers(0, 1096, o))
    ln = rng.integers(1, 5, o)
    ox = np.repeat(np.arange(o), ln)
    people = list(dict.fromkeys(name(900)))
    who = rng.integers(0, len(people), o)
    si = item[(item.StockItemKey > 0) & (item.Size == "Standard")].reset_index(drop=True)
    pick = rng.integers(0, len(si), len(ox))
    q = rng.choice([1, 2, 3, 4], len(ox), p=[.6, .25, .1, .05])
    pr = si.UnitPrice.values[pick]
    sales = pd.DataFrame({"SalesOrderNumber": [f"SO{50001 + i}" for i in ox], "SalesOrderLineNumber": np.concatenate([np.arange(1, a + 1) for a in ln]),
        "OrderDate": (pd.Timestamp("2023-01-01") + pd.to_timedelta(od[ox], "D")).strftime("%Y-%m-%d"), "CustomerName": [people[w] for w in who[ox]],
        "EmailAddress": [people[w].lower().replace(" ", ".") + "@example.com" for w in who[ox]], "Item": si.StockItem.values[pick], "Quantity": q,
        "UnitPrice": pr, "TaxAmount": np.round(q * pr * si.TaxRate.values[pick] / 100, 4)})
    sales.to_csv(ROOT / "ch02" / "sales.csv", index=False, lineterminator="\n")

    # Chapter 4: loyalty cards and churn, two tables for each of two schemas
    ids = rng.permutation(np.arange(1001, 1401))
    exp4 = {}
    for i, (nm, col) in enumerate({"a1_loyalty_card": "Loyalty_card", "a2_loyalty_card": "Loyalty_card", "b3_loyalty_churn": "Churned", "c4_loyalty_churn": "Churned"}.items()):
        t = pd.DataFrame({"Region": ["East", "West", "East", "West"][i], "Customer_ID": np.sort(ids[(i % 2) * 200:(i % 2) * 200 + 200]),
                          col: rng.choice(["yes", "no"], 200, p=[.55, .45] if i < 2 else [.2, .8])})
        t.to_csv(ROOT / "ch04" / f"{nm}.csv", index=False, lineterminator="\n")
        exp4[nm] = {"rows": 200, "yes": int((t[col] == "yes").sum())}

    clean = full.copy()
    clean["CityKey"] = clean.CityKey.fillna(0)
    after = pd.concat([clean[clean.InvoiceDateKey.dt.month <= 9], inc])
    tot = lambda d: {"rows": len(d), "quantity": int(d.Quantity.sum()), "total_excl_tax": round(float(d.TotalExcludingTax.sum()), 2), "tax": round(float(d.TaxAmount.sum()), 2)}
    corrected = int(full.index[full.InvoiceDateKey.dt.month >= 10].size)
    rev = (sales.Quantity * sales.UnitPrice)
    exp = {"ch02_sales": {"rows": len(sales), "orders": int(sales.SalesOrderNumber.nunique()), "items": int(sales.Item.nunique()), "quantity": int(sales.Quantity.sum()), "revenue": round(float(rev.sum()), 2),
             "quantity_by_year": sales.groupby(sales.OrderDate.str[:4]).Quantity.sum().astype(int).to_dict(),
             "top3_by_revenue": rev.groupby(sales.Item).sum().round(2).nlargest(3).to_dict(), "top3_by_quantity": sales.groupby("Item").Quantity.sum().nlargest(3).astype(int).to_dict(),
             "max_lines_per_order": int(sales.groupby("SalesOrderNumber").size().max())},
           "ch03": {"dims": {"city": len(city), "date": len(date), "customer": len(cust), "employee": len(emp), "stock_item": len(item)},
             "raw_full_rows": len(raw), "duplicate_rows": 150, "blank_city": int(raw.CityKey.isna().sum()), "blank_city_after_dedupe": 90, "silver_after_full": tot(clean),
             "incremental_rows": len(inc), "incremental_matched": corrected, "incremental_inserted": int((inc.InvoiceDateKey.dt.month == 12).sum()), "lines_really_corrected": 1500,
             "sample_corrected_salekey": int(full.loc[min(wrong), "SaleKey"]), "sample_qty_before_after": [int(full.loc[min(wrong), "Quantity"]), int(final.loc[min(wrong), "Quantity"])],
             "silver_after_merge": tot(after), "rows_by_month_after_merge": after.groupby(after.InvoiceDateKey.dt.month).size().to_dict()},
           "ch04": exp4}
    (ROOT / "expected.json").write_text(json.dumps(exp, indent=2))
    print(json.dumps(exp, indent=2))


if __name__ == "__main__":
    main()
