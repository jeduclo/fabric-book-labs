# Fabric book labs: Lakeshore Trading Co.

| Path | Used in | Contents |
| --- | --- | --- |
| `data/ch02/sales.csv` | Chapter 2, Chapter 3 part A | 29,957 order lines, 2023-2025 |
| `data/ch03/lakeshore-sample-dataset.zip` | Chapter 3 part B | 5 dimensions, 11 months of sales, 3-month incremental set |
| `data/ch04/*.csv` | Chapter 4 | 4 loyalty files for the schema lab |
| `data/expected.json` | All labs | Row counts and totals to check against |
| `notebooks/` | Chapter 3 | Five Fabric notebooks to import |
| `generator/generate.py` | Teacher | Rebuilds `data/` exactly (`pip install numpy pandas`) |

Planted defects in the Chapter 3 full load: 150 repeated lines, 90 lines with no city,
and 1,500 October-November quantities that the incremental set corrects.
