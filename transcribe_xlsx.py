"""Transcribe the paper's Source Data workbooks into CSV (needs the download in sources/).

The Source Data archive is 41467_2024_45529_MOESM18_ESM.zip, unzipped to sources/source_data/.
Writes
  fig_S14G_source_data.csv   every filled cell of sheet G of "Fig S14G-I.xlsx" (Fig. S14G), one row
                             per value: series, Psi cell, Psi, value cell, value (as stored)
  source_data_all_cells.csv  every numeric cell of the five workbooks (file, sheet, cell, value), for
                             checks.py's search of the whole archive
Formulas such as "=6000" are read as their number. The archive also holds an Office lock file
("~$Figure 2, 3, 5 ...xlsx"), which is not a workbook and is skipped.
"""
import csv
import glob
import os
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
ROOT = HERE / "sources" / "source_data" / "moire pattern data for publication"


def number(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return v
    if isinstance(v, str) and v.startswith("="):
        try:
            return float(v[1:])
        except ValueError:
            return None
    return None


# Fig. S14G: sheet G has three labelled blocks, each a Psi row and a T*/T' row below it
ws = openpyxl.load_workbook(ROOT / "SI data" / "Fig S14G-I.xlsx")["G"]
rows = []
for series, psi_row in (("Simulation", 1), ("Theory", 4), ("Experiment", 7)):
    assert ws.cell(psi_row, 2).value == series and ws.cell(psi_row + 1, 3).value == "T*/T'"
    col = 4
    while ws.cell(psi_row, col).value is not None:
        p, v = ws.cell(psi_row, col), ws.cell(psi_row + 1, col)
        rows.append({"series": series, "psi_cell": p.coordinate, "Psi": p.value,
                     "value_cell": v.coordinate, "T*/T'": repr(float(v.value))})
        col += 1
with open(HERE / "fig_S14G_source_data.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(rows[0]))
    w.writeheader()
    w.writerows(rows)

# every numeric cell of every workbook
cells = []
for fn in sorted(glob.glob(str(ROOT / "**" / "*.xlsx"), recursive=True)):
    name = os.path.basename(fn)
    if name.startswith("~$"):
        continue
    for sh in openpyxl.load_workbook(fn):
        for row in sh.iter_rows():
            for c in row:
                v = number(c.value)
                if v is not None:
                    cells.append({"file": name, "sheet": sh.title, "cell": c.coordinate, "value": repr(float(v))})
with open(HERE / "source_data_all_cells.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(cells[0]))
    w.writeheader()
    w.writerows(cells)
print(f"fig_S14G_source_data.csv: {len(rows)} values; source_data_all_cells.csv: {len(cells)} numeric cells")

# the authors' MATLAB scripts in the same archive: any random-number call?
import re  # noqa: E402
scan = []
for fn in sorted(glob.glob(str(ROOT / "**" / "*.m"), recursive=True)):
    text = open(fn, encoding="utf-8", errors="replace").read()
    calls = re.findall(r"\b(rand|randn|randi|randperm|rng|seed)\b", text)
    scan.append({"script": os.path.relpath(fn, ROOT), "lines": text.count("\n") + 1,
                 "random_calls": len(calls), "plot_calls": len(re.findall(r"\bplot\(", text))})
with open(HERE / "source_data_matlab_scan.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(scan[0]))
    w.writeheader()
    w.writerows(scan)
print(f"source_data_matlab_scan.csv: {len(scan)} MATLAB scripts, "
      f"{sum(s['random_calls'] for s in scan)} rand/randn/randi/randperm/rng/seed calls")
