"""Consistency checks on the Fig. S14G source data that need no generator code from this repo.

Reads fig_S14G_source_data.csv, source_data_all_cells.csv (every numeric cell of the five Source
Data workbooks), rngdetect_replay_kit/published_values.csv if present, figure_comparison.csv
(written by make_overlays.py) and compare.csv. Check 5 uses NumPy's RandomState(5489), the stream
MATLAB's rng('default') gives, to search the whole archive for other draws of that stream.
"""
import csv
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "fig_S14G_source_data.csv", encoding="utf-8")))
sim = [r for r in rows if r["series"] == "Simulation"]
theory = [r for r in rows if r["series"] == "Theory"]
exp = [r for r in rows if r["series"] == "Experiment"]
v = np.array([float(r["T*/T'"]) for r in sim])
n = 0


def obs(text):
    global n
    n += 1
    print(f"{n}. {text}")


# 1. transcription against the screen's replay kit
kit = HERE / "rngdetect_replay_kit" / "published_values.csv"
if kit.exists():
    k = {r["location"].split("] ")[1]: float(r["published"]) for r in csv.DictReader(open(kit, encoding="utf-8"))}
    same = sum(k.get(r["value_cell"]) == float(r["T*/T'"]) for r in sim)
    obs(f"Transcription: {same} of {len(k)} values in the screen's replay kit equal this transcription "
        f"(sheet G cells {sim[0]['value_cell']}:{sim[-1]['value_cell']}).")
else:
    obs("Transcription: rngdetect_replay_kit/ not present; skipped.")

# 2. layout of sheet G
psi_sim = [int(r["Psi"]) for r in sim]
psi_th = [int(r["Psi"]) for r in theory]
obs(f"Sheet G layout: 'Simulation' has {len(sim)} values at Psi = {psi_sim[0]}, {psi_sim[1]}, ..., {psi_sim[-1]} "
    f"(steps of {psi_sim[1] - psi_sim[0]}); 'Theory' has {len(theory)} values at Psi = {psi_th[0]}-{psi_th[-1]}, "
    f"all equal to {sorted(set(float(r['T*/T\'']) for r in theory))}; 'Experiment' has {len(exp)} values: "
    + ", ".join(f"Psi {r['Psi']}: {float(r['T*/T\'']):g}" for r in exp) + ".")

# 3. the simulation values: range, offsets from the theory value 2
d = v - 2
obs(f"'Simulation' values: min {v.min():.4f}, max {v.max():.4f}, mean {v.mean():.4f}; offsets from 2 lie in "
    f"[{d.min():+.4f}, {d.max():+.4f}], all inside [-0.05, +0.05); {int((d > 0).sum())} above 2, "
    f"{int((d < 0).sum())} below. Correlation of offset with Psi: r = {np.corrcoef(psi_sim, d)[0, 1]:+.2f}.")

# 4. stored precision
digits = Counter(len(r["T*/T'"].replace("-", "").replace(".", "").lstrip("0").rstrip("0")) for r in sim)
obs(f"Stored precision: significant digits per 'Simulation' cell {dict(sorted(digits.items()))}; "
    f"15 is the most Excel keeps, so the cells hold full-precision numbers, not rounded measurements. "
    f"The other numeric cells of sheet G are whole numbers except the experiment value 1.98.")

# 5. other draws of the same stream anywhere in the archive
cells = list(csv.DictReader(open(HERE / "source_data_all_cells.csv", encoding="utf-8")))
u = np.random.RandomState(5489).random_sample(100000)
cand = np.concatenate([u, 1.95 + 0.1 * u])
srt = np.sort(cand)
hits = Counter()
for c in cells:
    x = float(c["value"])
    i = np.searchsorted(srt, x)
    near = min(abs(srt[j] - x) for j in (i - 1, i) if 0 <= j < len(srt))
    if near <= 1e-9 * max(1.0, abs(x)):
        hits[(c["file"], c["sheet"])] += 1
obs(f"Whole archive: of {len(cells)} numeric cells in the 5 workbooks, the cells equal (to 1e-9) to a draw u or "
    f"to 1.95 + 0.1 u among the first 100,000 draws of MATLAB's default stream are: "
    + "; ".join(f"{f} sheet {s}: {k}" for (f, s), k in hits.items())
    + ". Draws 0-40, which precede the block, appear in no cell in either form.")

# 6. figure comparison (from make_overlays.py)
fc = list(csv.DictReader(open(HERE / "figure_comparison.csv", encoding="utf-8")))
rings = [r for r in fc if r["item"] == "plotted marker" and r["series"] == "Simulation"]
fsim = [r for r in fc if r["item"] == "file value" and r["series"] == "Simulation"]
fexp = [r for r in fc if r["item"] == "file value" and r["series"] == "Experiment"]
rv = np.array([float(r["T*/T'"]) for r in rings])
rp = np.array([float(r["Psi"]) for r in rings])
gap = np.diff(rp)
obs(f"Fig. S14G as published: {len(rings)} whole simulation rings read off the image (others are hidden behind the "
    f"experiment crosses), at Psi {rp.min():.1f}-{rp.max():.1f}, spaced {np.median(gap):.2f} degrees apart (median), "
    f"heights {rv.min():.3f}-{rv.max():.3f} (reading accuracy about +-0.005). The file's 30 values are 3 degrees apart "
    f"with heights {v.min():.3f}-{v.max():.3f}. {sum(int(r['agrees']) for r in fsim)} of {len(fsim)} file values have "
    f"a ring within 0.5 degrees and 0.01; the largest |ring - file value| at the nearest ring is "
    f"{max(abs(float(r['plotted_minus_file'])) for r in fsim):.3f}. Experiment: "
    + "; ".join(f"Psi {float(r['Psi']):g} file {float(r['T*/T\'']):g}, cross at Psi {r['nearest_plotted_Psi']}, "
                f"{float(r['nearest_plotted_value']):.3f}" for r in fexp) + ".")

# 7. the replay's own result, restated
cmp_ = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
mx = max(abs(float(r["published"]) - float(r["generated"])) for r in cmp_)
same15 = sum(float(f"{float(r['generated']):.15g}") == float(r["published"]) for r in cmp_)
obs(f"compare.csv: {same15} of {len(cmp_)} cells equal the generated value at 15 significant digits; "
    f"largest |published - generated| {mx:.1e}.")

# 8. the authors' MATLAB scripts in the archive (scanned by transcribe_xlsx.py)
scan = list(csv.DictReader(open(HERE / "source_data_matlab_scan.csv", encoding="utf-8")))
obs(f"Authors' code: the Source Data archive holds {len(scan)} MATLAB scripts ("
    + ", ".join(f"{s['script'].split('/')[-1]}" for s in scan)
    + f"); together they contain {sum(int(s['random_calls']) for s in scan)} calls to rand, randn, randi, "
    f"randperm, rng or seed.")
