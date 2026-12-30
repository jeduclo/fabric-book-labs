"""Data for chapters 5 to 11. Run generate.py first; it shares the same company and keys."""
import json, math
from pathlib import Path
import numpy as np
import pandas as pd
import generate as g

ROOT = g.ROOT


def w(df, path, **k):
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(p, index=False, lineterminator="\n", **k)


def ch05(cust, emp, item, city):
    c = cust[cust.CustomerKey > 0].drop(columns=["ValidFrom", "ValidTo", "LineageKey"])
    n = c.shape[1]
    (ROOT / "ch05").mkdir(exist_ok=True)
    head = "Customer Key,Customer ID,Customer,Bill To Customer,Category,Buying Group,Primary Contact,Postal Code"
    body = c.to_csv(index=False, header=False, lineterminator="\n").splitlines()
    body.insert(150, "," * (n - 1)); body.insert(300, "," * (n - 1))
    # junk first line, real header second, blank third: the shape the book cleans in Power Query
    (ROOT / "ch05/DimCustomer.csv").write_text("\n".join(["," * (n - 1), head, "," * (n - 1)] + body) + "\n")
    new = c.head(25).copy()
    new["CustomerKey"] = range(401, 426); new["CustomerID"] = range(1401, 1426)
    new["Customer"] = [f"Portage Outdoors #{i}" for i in range(401, 426)]
    new["BillToCustomer"] = new.Customer; new["BuyingGroup"] = "Independent"
    new.columns = head.split(",")
    w(new, "ch05/New_customers.csv")
    w(emp[emp.EmployeeKey > 0].drop(columns=["Photo", "ValidTo"]), "ch05/DimEmployee.csv")
    w(item[item.StockItemKey > 0].drop(columns=["Photo", "ValidTo", "ValidFrom", "LineageKey"]), "ch05/DimStockItem.csv")
    w(city[city.CityKey > 0].drop(columns=["ValidTo", "Location"]), "ch05/DimCity.csv")
    return {"dim_customer": 425, "dim_employee": 30, "salespeople": 12, "dim_stockitem": 144, "chilled_items": int(item.IsChillerStock.sum()), "dim_city": 40}


def ch06(item):
    rng = np.random.default_rng(606)
    days = pd.date_range("2026-01-05", periods=5)
    price = item.set_index("StockItemKey").UnitPrice
    live, files, oid = [], {d: [] for d in days}, 900001
    for d in days:
        for _ in range(400):
            late = rng.random() < .03
            od = d - pd.Timedelta(days=int(rng.integers(3, 6)) if late else 0) + pd.Timedelta(minutes=int(rng.integers(480, 1200)))
            cu, ch = int(rng.integers(1, 401)), str(rng.choice(["web", "phone", "store"]))
            for ln in range(1, int(rng.integers(1, 4)) + 1):
                s = int(rng.integers(1, 145))
                files[d].append(dict(order_id=oid, line_no=ln, order_ts=od, updated_at=d + pd.Timedelta(hours=21), customer_id=cu, stock_item_id=s,
                                     quantity=int(rng.integers(1, 9)), unit_price=float(price[s]), status="OPEN", channel=ch))
            oid += 1
    first = {d: list(files[d]) for d in days}
    for i, d in enumerate(days[:-1]):                         # changed later: status or quantity
        for j in rng.choice(len(first[d]), 60, replace=False):
            r = dict(first[d][j]); nd = days[int(rng.integers(i + 1, 5))]
            r.update(updated_at=nd + pd.Timedelta(hours=21), status=str(rng.choice(["SHIPPED", "CANCELLED"], p=[.8, .2])), quantity=r["quantity"] + int(rng.integers(0, 3)))
            files[nd].append(r); r["_chg"] = 1; first[d][j]["_chg"] = 1
    stale = first[days[0]][next(k for k, r in enumerate(first[days[0]]) if r.get("_chg"))]
    files[days[4]].append(dict(stale))                       # old version sent again on the last day
    out = {}
    for d in days:
        rows = files[d]
        clean = [k for k, r in enumerate(rows) if not r.get("_chg")]
        pick = rng.choice(clean, 24, replace=False)
        for k in pick[:8]: rows[k]["quantity"] = -rows[k]["quantity"]
        for k in pick[8:14]: rows[k]["stock_item_id"] = 9999
        for k in pick[14:24]: rows[k]["customer_id"] = None
        rows += [dict(rows[k]) for k in rng.choice(clean, 12, replace=False)]
        df = pd.DataFrame(rows).drop(columns="_chg", errors="ignore")
        o = df.copy()
        o["customer_id"] = o.customer_id.astype("Int64")
        alt = rng.random(len(o)) < .15
        o["order_ts"] = np.where(alt, df.order_ts.dt.strftime("%d/%m/%Y %H:%M"), df.order_ts.dt.strftime("%Y-%m-%d %H:%M:%S"))
        o["updated_at"] = df.updated_at.dt.strftime("%Y-%m-%d %H:%M:%S")
        o["unit_price"] = [f"{p:.2f}".replace(".", ",") if x < .1 else f"{p:.2f}" for p, x in zip(df.unit_price, rng.random(len(o)))]
        w(o, f"ch06/orders_{d:%Y%m%d}.csv")
        out[d] = df
    # expected result of the rules in the lab
    tgt, rej, exp = {}, 0, {"by_day": {}}
    for d, df in out.items():
        s = df.sort_values("updated_at").drop_duplicates(["order_id", "line_no"], keep="last")
        bad = (s.quantity <= 0) | (s.stock_item_id > 144)
        rej += int(bad.sum()); ins = upd = 0
        for r in s[~bad].to_dict("records"):
            k = (r["order_id"], r["line_no"])
            r["is_late"] = r["order_ts"].normalize() < d - pd.Timedelta(days=2)
            if k not in tgt: tgt[k] = r; ins += 1
            elif r["updated_at"] > tgt[k]["updated_at"]: r["is_late"] = tgt[k]["is_late"]; tgt[k] = r; upd += 1
        exp["by_day"][f"{d:%Y%m%d}"] = {"raw": len(df), "after_dedupe": len(s), "rejected": int(bad.sum()), "inserted": ins, "updated": upd}
    t = pd.DataFrame(tgt.values())
    exp.update(target_rows=len(t), rejected_rows=rej, late_lines=int(t.is_late.sum()), missing_customer=int(t.customer_id.isna().sum()),
               amount=round(float((t.quantity * t.unit_price).sum()), 2), amount_not_cancelled=round(float((t.quantity * t.unit_price)[t.status != "CANCELLED"].sum()), 2),
               status=t.status.value_counts().to_dict())
    return exp


def ch08():
    rng = np.random.default_rng(808)
    t0 = pd.Timestamp("2026-01-12"); rows = []
    for s in range(1, 21):
        cold = s <= 8
        base = 3.0 if cold else 19.0
        t = pd.date_range(t0, periods=1440, freq="min")
        temp = base + .8 * np.sin(np.arange(1440) / 1440 * 2 * math.pi + s) + rng.normal(0, .25, 1440)
        if s == 3: temp[600:645] += 6
        if s == 7: temp[1000:1012] += 7
        rows.append(pd.DataFrame({"event_id": [f"S{s:02d}-{i:05d}" for i in range(1440)], "sensor_id": f"S{s:02d}", "store": f"Store {(s - 1) % 5 + 1}", "zone": "cold" if cold else "dry",
                                  "event_time": t, "temperature": temp.round(2), "humidity": rng.normal(45, 4, 1440).round(1)}))
    d = pd.concat(rows, ignore_index=True)
    off = d[(d.sensor_id == "S12") & (d.event_time >= t0 + pd.Timedelta(hours=14)) & (d.event_time < t0 + pd.Timedelta(hours=15))].index
    d = d.drop(off)                                             # S12 silent for one hour
    raw = pd.concat([d, d.sample(300, random_state=8)]).sample(frac=1, random_state=9)
    o = raw.copy(); o["event_time"] = o.event_time.dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    w(o, "ch08/sensor_history.csv")
    hot = d[(d.zone == "cold") & (d.temperature > 6)]
    w5 = d[d.zone == "cold"].groupby(["sensor_id", pd.Grouper(key="event_time", freq="5min")]).temperature.mean()
    c = d[d.zone == "cold"].copy(); c["b"] = c.event_time.dt.floor("5min")
    hop = pd.concat([c.assign(ws=c.b), c.assign(ws=c.b - pd.Timedelta(minutes=5))]).groupby(["sensor_id", "ws"]).temperature.mean()
    return {"hopping_10_5_over_6": int((hop > 6).sum()), "alerts_with_repeats": int(((raw.zone == "cold") & (raw.temperature > 6)).sum()), "raw": len(raw), "distinct": len(d), "sensors": 20, "cold_over_6": len(hot), "over_by_sensor": hot.groupby("sensor_id").size().to_dict(),
            "first_last": {k: [str(v.event_time.min()), str(v.event_time.max())] for k, v in hot.groupby("sensor_id")}, "five_min_windows_avg_over_6": int((w5 > 6).sum()),
            "five_min_by_sensor": w5[w5 > 6].groupby("sensor_id").size().to_dict(), "avg_cold": round(float(d[d.zone == "cold"].temperature.mean()), 2), "avg_dry": round(float(d[d.zone == "dry"].temperature.mean()), 2)}


def ch09(sales, city, emp):
    rng = np.random.default_rng(909)
    terr = ["Atlantic", "Central", "East", "Prairies", "West"]
    b = [(e, t) for e in range(1, 13) for t in sorted(rng.choice(terr, int(rng.integers(1, 4)), replace=False))]
    b = pd.DataFrame(b, columns=["EmployeeKey", "SalesTerritory"]); w(b, "ch09/employee_territory.csv")
    s = sales.merge(city[["CityKey", "SalesTerritory"]], on="CityKey")
    m = s.groupby(["SalesTerritory", s.InvoiceDateKey.dt.month]).TotalExcludingTax.sum().reset_index(name="a")
    m = m[m.SalesTerritory != "Unknown"]
    tg = pd.DataFrame({"SalesTerritory": m.SalesTerritory, "MonthStart": [f"2025-{x:02d}-01" for x in m.InvoiceDateKey], "TargetAmount": (m.a * rng.uniform(.9, 1.1, len(m)) / 1000).round() * 1000})
    w(tg, "ch09/targets.csv", float_format="%.0f")
    by = s.groupby("SalesTerritory").TotalExcludingTax.sum()
    e1 = b.groupby("EmployeeKey").SalesTerritory.apply(list)
    mt = s.groupby(s.InvoiceDateKey.dt.month).TotalExcludingTax.sum()
    return {"bridge_rows": len(b), "target_rows": len(tg), "target_total": float(tg.TargetAmount.sum()), "attainment": round(float(by.drop("Unknown").sum() / tg.TargetAmount.sum()), 4),
            "employee_territories": {int(k): v for k, v in e1.items()}, "territory_sales": by.round(2).to_dict(), "sales_in_covered_territories": {int(k): round(float(by[v].sum()), 2) for k, v in e1.items()},
            "ytd_june": round(float(mt[:6].sum()), 2), "june": round(float(mt[6]), 2), "may": round(float(mt[5]), 2), "june_mom": round(float(mt[6] / mt[5] - 1), 4), "q3": round(float(mt[7:9].sum()), 2),
            "invoices": int(s.WWIInvoiceID.nunique()), "avg_invoice": round(float(s.TotalExcludingTax.sum() / s.WWIInvoiceID.nunique()), 2), "large_invoices_over_5000": int((s.groupby("WWIInvoiceID").TotalExcludingTax.sum() > 5000).sum()),
            "qty_ge_12_sales": round(float(s[s.Quantity >= 12].TotalExcludingTax.sum()), 2)}


def ch11(item):
    rng = np.random.default_rng(1111)
    good = ["Love this {p}. It held up through a week of rain.", "The {p} is light, solid and worth the price.", "Great {p}, I bought a second one for my sister.", "Le {p} est excellent, je le recommande.", "Fast delivery and the {p} works perfectly."]
    bad = ["The {p} broke on the first trip. Very disappointed.", "Poor quality {p}, the seams came apart.", "I want a refund for this {p}. It arrived damaged.", "Le {p} est arrive casse, je suis tres decu.", "The {p} is much worse than the photos. Avoid it."]
    mid = ["The {p} is a medium size and comes in a carton.", "I received the {p} on Tuesday.", "This {p} is for my brother. He has not used it yet."]
    r = []
    for i in range(1, 301):
        lab = str(rng.choice(["positive", "negative", "neutral"], p=[.5, .33, .17])); k = int(rng.integers(1, 145))
        p = item.StockItem.iloc[k].split(" - ")[0].lower()
        r.append((i, k, 1000 + int(rng.integers(1, 401)), str(rng.choice({"positive": good, "negative": bad, "neutral": mid}[lab])).format(p=p), lab))
    rv = pd.DataFrame(r, columns=["ReviewID", "StockItemKey", "CustomerID", "ReviewText", "TrueLabel"]); w(rv, "ch11/product_reviews.csv")
    n = 4000
    d = pd.DataFrame({"MemberID": range(1, n + 1), "TenureMonths": rng.integers(1, 73, n), "OrdersLast12M": rng.poisson(5, n), "AvgBasket": rng.gamma(4, 30, n).round(2), "SupportTickets": rng.poisson(.8, n),
                      "DaysSinceLastOrder": rng.integers(1, 366, n), "EmailOptIn": rng.integers(0, 2, n)})
    z = -1.1 - .03 * d.TenureMonths - .25 * d.OrdersLast12M + .7 * d.SupportTickets + .009 * d.DaysSinceLastOrder - .5 * d.EmailOptIn
    d["Churned"] = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int); w(d, "ch11/member_churn.csv")
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.decomposition import TruncatedSVD
    from sklearn.preprocessing import normalize
    desc = {"Canvas tent": "waterproof shelter for sleeping outdoors with family camping in rain", "Sleeping bag": "warm bed for sleeping outdoors on cold camping nights", "Trail backpack": "bag to carry gear while hiking long trail days",
            "Camp stove": "burner for cooking hot meals while camping outdoors", "Enamel mug": "cup for hot coffee and tea at camp", "Steel bottle": "bottle keeps water cold and tea hot while hiking",
            "Rain jacket": "waterproof coat keeps you dry hiking in rain", "Wool socks": "warm socks keep feet dry on cold hiking days", "Fleece hat": "warm hat for cold winter days", "Paddle": "light paddle for canoe and kayak on water",
            "Dry bag": "waterproof bag keeps gear dry in canoe and kayak", "Trail mix (chilled)": "snack food with nuts and fruit for hiking energy"}
    q = {"something to keep me dry in the rain": None, "cook a hot meal outdoors": None, "gear for a canoe trip on water": None}
    tf = TfidfVectorizer(stop_words="english"); X = tf.fit_transform(desc.values()); sv = TruncatedSVD(10, random_state=1).fit(X)
    V = normalize(sv.transform(X)); Q = normalize(sv.transform(tf.transform(q)))
    vec = lambda v: "[" + ",".join(f"{x:.5f}" for x in v) + "]"
    sql = ["-- Lab 11.5: run in a SQL database in Fabric (not in a warehouse)", "CREATE TABLE dbo.ProductVectors (ProductID int NOT NULL PRIMARY KEY, Product varchar(50) NOT NULL, Description varchar(200) NOT NULL, Embedding vector(10) NOT NULL);",
           "CREATE TABLE dbo.QuestionVectors (QuestionID int NOT NULL PRIMARY KEY, Question varchar(200) NOT NULL, Embedding vector(10) NOT NULL);", "GO"]
    for i, (p, t) in enumerate(desc.items(), 1): sql.append(f"INSERT INTO dbo.ProductVectors VALUES ({i}, '{p}', '{t}', CAST('{vec(V[i-1])}' AS vector(10)));")
    for i, t in enumerate(q, 1): sql.append(f"INSERT INTO dbo.QuestionVectors VALUES ({i}, '{t}', CAST('{vec(Q[i-1])}' AS vector(10)));")
    sql += ["GO", "SELECT q.Question, x.Product, x.Distance", "FROM dbo.QuestionVectors AS q", "CROSS APPLY (SELECT TOP 2 p.Product, VECTOR_DISTANCE('cosine', q.Embedding, p.Embedding) AS Distance",
            "             FROM dbo.ProductVectors AS p ORDER BY Distance) AS x", "ORDER BY q.QuestionID, x.Distance;"]
    (ROOT.parent / "sql").mkdir(exist_ok=True)
    (ROOT.parent / "sql/C11_vectors.sql").write_text("\n".join(sql) + "\n")
    names = list(desc)
    return {"reviews": len(rv), "labels": rv.TrueLabel.value_counts().to_dict(), "members": n, "churned": int(d.Churned.sum()),
            "vector_top2": {t: [(names[k], round(float(1 - (V @ Q[i])[k]), 3)) for k in np.argsort(-(V @ Q[i]))[:2]] for i, t in enumerate(q)}}


if __name__ == "__main__":
    g.rng = np.random.default_rng(g.SEED)
    city, date, cust, emp, item = g.dims()
    final = g.facts(city, cust, emp, item)
    # same blank cities as the silver table, read back from the published zip
    import zipfile, io
    with zipfile.ZipFile(ROOT / "ch03/lakeshore-sample-dataset.zip") as z:
        full = pd.concat([pd.read_csv(io.BytesIO(z.read(n)), usecols=["SaleKey", "CityKey"]) for n in z.namelist() if "full/fact_sale/" in n])
    final.loc[final.SaleKey.isin(full[full.CityKey.isna()].SaleKey), "CityKey"] = 0
    exp = json.loads((ROOT / "expected.json").read_text())
    exp.update(ch05=ch05(cust, emp, item, city), ch06=ch06(item), ch08=ch08(), ch09=ch09(final, city, emp), ch11=ch11(item))
    (ROOT / "expected.json").write_text(json.dumps(exp, indent=2, default=str))
    print(json.dumps({k: exp[k] for k in ("ch05", "ch06", "ch08", "ch09", "ch11")}, indent=1, default=str))
    final[["SaleKey", "CityKey", "CustomerKey", "StockItemKey", "SalespersonKey", "InvoiceDateKey", "WWIInvoiceID", "Quantity", "UnitPrice", "TotalExcludingTax", "TaxAmount", "Profit"]].to_parquet("/tmp/sales.parquet") if Path("/tmp").exists() else None
