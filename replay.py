"""Regenerate the "Simulation" row of Fig. S14G's source data (sheet G, cells D2:AG2) with NumPy.

MATLAB's default generator (a fresh session, or rng('default')) is the Mersenne Twister seeded with
5489; its rand() doubles are the same numbers as NumPy's legacy RandomState(5489).random_sample().
The 30 values are draws 41-70 of that stream (0-based), mapped to 1.95 + 0.1 * u, that is, the
theory value 2 plus an offset spread uniformly over [-0.05, 0.05).

A cell counts as reproduced when the generated value, rounded to the 15 significant digits that
Excel keeps, equals the stored cell exactly. Writes compare.csv and exits non-zero on any mismatch.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

rs = np.random.RandomState(5489)      # MATLAB: rng('default')
earlier = rs.random_sample(41)        # draws 0-40: not found anywhere in the source data
u = rs.random_sample(30)              # draws 41-70
generated = 1.95 + 0.1 * u            # MATLAB: 2 + 0.1*(rand(1,30) - 0.5) gives the same doubles

rows = [r for r in csv.DictReader(open(HERE / "fig_S14G_source_data.csv", encoding="utf-8"))
        if r["series"] == "Simulation"]
assert len(rows) == 30

out, ok = [], 0
for i, (r, g) in enumerate(zip(rows, generated)):
    pub = float(r["T*/T'"])
    g = float(g)
    hit = float(f"{g:.15g}") == pub
    ok += hit
    d = pub - g
    out.append({"sheet_cell": r["value_cell"], "Psi": r["Psi"], "draw": 41 + i,
                "published": r["T*/T'"], "generated": repr(g),
                "diff": "0" if d == 0 else f"{d:.2e}"})
with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print("Fig. S14G source data, sheet G, row 2 (Simulation, T*/T'), cells D2:AG2")
print("MATLAB rng('default') = NumPy RandomState(5489); draws 41-70; value = 1.95 + 0.1 * u")
print(f"first values  published: {', '.join(r['T*/T\''] for r in rows[:3])}")
print(f"              generated: {', '.join(f'{g:.15g}' for g in generated[:3])}")
print(f"largest |published - generated|: {max(abs(float(r['T*/T\'']) - g) for r, g in zip(rows, generated)):.1e}")
print(f"\n{ok} of {len(rows)} cells reproduced (equal at Excel's 15 significant digits).")
sys.exit(0 if ok == len(rows) else 1)
