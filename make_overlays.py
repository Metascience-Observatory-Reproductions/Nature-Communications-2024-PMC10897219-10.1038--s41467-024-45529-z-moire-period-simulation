"""Draw the Fig. S14G source-data values on the published Fig. S14G and measure the plotted markers.

Fig. S14 is one raster image (6966 x 7592 px) on page 20 of the Supplementary Information
(sources/41467_2024_45529_MOESM1_ESM.pdf). Panel G is cropped from it at full resolution.

Calibration comes only from the panel's own tick marks (pixel centres of the 8-px tick strokes in
the full image, measured on the panel's right-hand and bottom axes):
  y: tick "0" at row 7276, tick "4" at row 5944  (333.0 px per unit)
  x: tick "0" at column 484.5, tick "80" at column 2035.5  (19.39 px per degree)
The intermediate ticks lie within 1.5 px of this linear scale (checked below), so heights read off
the image are accurate to about +-0.005.

The published red open circles ("Simulation") are found as rings of red pixels: for each ring the
top and bottom red edges give its centre height. The blue "Experiment" crosses are found the same
way from blue pixels. Writes
  figure_comparison.csv          one row per file value and per plotted marker, with the pairing
  overlays/figure_S14G_overlay.png  published panel | the same with the file's values drawn on it
  overlays/figure_S14G_heights.png  file values and plotted ring heights on a magnified y axis
"""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt   # noqa: E402
import numpy as np                # noqa: E402
import pymupdf                    # noqa: E402

HERE = Path(__file__).resolve().parent
SI = HERE / "sources" / "41467_2024_45529_MOESM1_ESM.pdf"

# ---- calibration from the tick marks (full-image pixel coordinates) -------------------------
Y_TICK_0, Y_TICK_4 = 7276.0, 5944.0     # rows of the "0" and "4" ticks of the T*/T' axis
X_TICK_0, X_TICK_80 = 484.5, 2035.5     # columns of the "0" and "80" ticks of the Psi axis
CROP = (0, 5830, 2270, 7590)            # panel G (left, top, right, bottom) in the full image
TOL_Y = 0.01                            # agreement tolerance in T*/T' units (2 x calibration accuracy)


def y_px(v):
    return Y_TICK_0 + (Y_TICK_4 - Y_TICK_0) * v / 4.0


def x_px(psi):
    return X_TICK_0 + (X_TICK_80 - X_TICK_0) * psi / 80.0


def y_val(py):
    return 4.0 * (py - Y_TICK_0) / (Y_TICK_4 - Y_TICK_0)


def x_val(px):
    return 80.0 * (px - X_TICK_0) / (X_TICK_80 - X_TICK_0)


# ---- the published image -----------------------------------------------------------------------
doc = pymupdf.open(SI)
page = doc[19]                                                   # printed page 18, "Figure S14"
assert "Figure S14" in page.get_text()
xref = max(page.get_images(full=True), key=lambda im: im[2] * im[3])[0]
pix = pymupdf.Pixmap(doc, xref)
img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3]
assert img.shape[:2] == (7592, 6966)
L, T, Rr, B = CROP
panel = img[T:B, L:Rr].astype(int)
R_, G_, B_ = panel[..., 0], panel[..., 1], panel[..., 2]

# tick check: the dark tick strokes just inside the right axis must sit on the calibrated rows
dark = (R_ < 100) & (G_ < 100) & (B_ < 100)
for v in range(5):
    row = int(round(y_px(v))) - T
    assert dark[row - 4:row + 5, 2222 - L:2234 - L].all(axis=1).any(), f"tick {v} off the calibration"
for v in (0, 20, 40, 60, 80):
    col = int(round(x_px(v))) - L
    assert dark[1540 - (T - 5714):1556 - (T - 5714), col - 3:col + 4].all(axis=0).any(), f"tick {v} off"

# ---- published simulation rings (red) --------------------------------------------------------
red = (R_ > 150) & (G_ < 120) & (B_ < 120) & (R_ - G_ > 80)
band0, band1 = int(y_px(2.25)) - T, int(y_px(1.75)) - T          # rows of T*/T' 2.25 .. 1.75
cols = []
for c in range(int(x_px(0)) + 6 - L, int(x_px(90)) - 6 - L):
    ys = np.nonzero(red[band0:band1, c])[0]
    cols.append((c, ys.min() + band0, ys.max() + band0) if len(ys) and ys.max() - ys.min() >= 14 else None)
rings, cur = [], []
for item in cols + [None]:
    if item:
        cur.append(item)
    elif cur:
        if len(cur) >= 24:                                       # a whole ring (about 30 px wide)
            xs = [c for c, _, _ in cur]
            top, bot = min(t for _, t, _ in cur), max(b for _, _, b in cur)
            rings.append({"x": (xs[0] + xs[-1]) / 2 + L, "y": (top + bot) / 2 + T})
        cur = []
for r in rings:
    r["Psi"], r["value"] = x_val(r["x"]), y_val(r["y"])

# ---- published experiment crosses (blue): centre of the horizontal and vertical bars ----------
blue = (B_ > 140) & (R_ < 120) & (B_ - R_ > 60)
crosses = []
for psi0 in (30, 43, 62):
    c0 = int(x_px(psi0)) - L
    win = blue[band0:band1, c0 - 70:c0 + 70]
    rr, cc = np.nonzero(win)
    hcount, vcount = np.bincount(rr), np.bincount(cc)
    hrow = np.nonzero(hcount >= 0.6 * hcount.max())[0].mean()    # the horizontal bar's centre row
    vcol = np.nonzero(vcount >= 0.6 * vcount.max())[0].mean()    # the vertical bar's centre column
    crosses.append({"x": vcol + c0 - 70 + L, "y": hrow + band0 + T})
for c in crosses:
    c["Psi"], c["value"] = x_val(c["x"]), y_val(c["y"])

# ---- the file's values ----------------------------------------------------------------------
data = list(csv.DictReader(open(HERE / "fig_S14G_source_data.csv", encoding="utf-8")))
reproduced = {r["sheet_cell"] for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8"))
              if r["diff"] == "0" or abs(float(r["diff"])) < 1e-14}
sim = [d for d in data if d["series"] == "Simulation"]
exp = [d for d in data if d["series"] == "Experiment"]

out = []
for d in sim + exp:
    psi, v = float(d["Psi"]), float(d["T*/T'"])
    marks = rings if d["series"] == "Simulation" else crosses
    near = min(marks, key=lambda m: abs(m["Psi"] - psi))
    agree = abs(near["Psi"] - psi) <= 0.5 and abs(near["value"] - v) <= TOL_Y
    out.append({"item": "file value", "series": d["series"], "cell": d["value_cell"], "Psi": psi,
                "T*/T'": round(v, 4), "nearest_plotted_Psi": round(near["Psi"], 2),
                "nearest_plotted_value": round(near["value"], 4),
                "plotted_minus_file": round(near["value"] - v, 4), "agrees": int(agree)})
for m, series in [(r, "Simulation") for r in rings] + [(c, "Experiment") for c in crosses]:
    vals = sim if series == "Simulation" else exp
    near = min(vals, key=lambda d: abs(float(d["Psi"]) - m["Psi"]))
    agree = abs(float(near["Psi"]) - m["Psi"]) <= 0.5 and abs(float(near["T*/T'"]) - m["value"]) <= TOL_Y
    out.append({"item": "plotted marker", "series": series, "cell": near["value_cell"],
                "Psi": round(m["Psi"], 2), "T*/T'": round(m["value"], 4),
                "nearest_plotted_Psi": "", "nearest_plotted_value": "",
                "plotted_minus_file": round(m["value"] - float(near["T*/T'"]), 4), "agrees": int(agree)})
with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

n_sim_ok = sum(o["agrees"] for o in out if o["item"] == "file value" and o["series"] == "Simulation")
n_exp_ok = sum(o["agrees"] for o in out if o["item"] == "file value" and o["series"] == "Experiment")
ring_vals = np.array([r["value"] for r in rings])
print(f"plotted simulation rings: {len(rings)} (Psi {min(r['Psi'] for r in rings):.1f}-"
      f"{max(r['Psi'] for r in rings):.1f}, T*/T' {ring_vals.min():.4f}-{ring_vals.max():.4f})")
print(f"file simulation values agreeing with a ring (+-0.5 deg, +-{TOL_Y}): {n_sim_ok} of {len(sim)}")
print(f"file experiment values agreeing with a cross: {n_exp_ok} of {len(exp)}")

# ---- overlay image ---------------------------------------------------------------------------
shown = panel.astype(np.uint8)
ext = [L, Rr, B, T]                                              # image drawn in full-image pixels
fig, axes = plt.subplots(1, 2, figsize=(15.6, 6.4), dpi=150)
for ax in axes:
    ax.imshow(shown, extent=ext, interpolation="lanczos")
    ax.set_xlim(L + 60, Rr)
    ax.set_ylim(B - 40, T + 40)
    ax.axis("off")
axes[0].set_title("Fig. S14G as published", fontsize=12)
ax = axes[1]
x0, x1 = x_px(-1.5), x_px(1.5)
first = True
for d in sim:
    psi, v = float(d["Psi"]), float(d["T*/T'"])
    col = "red" if d["value_cell"] in reproduced else "tab:blue"
    ax.plot([x_px(psi) - 13, x_px(psi) + 13], [y_px(v)] * 2, color=col, lw=2.2, solid_capstyle="butt",
            label="source-data 'Simulation' value (reproduced by MATLAB rng('default'); rand)" if first else None)
    first = False
for i, d in enumerate(exp):
    psi, v = float(d["Psi"]), float(d["T*/T'"])
    ax.plot([x_px(psi) - 22, x_px(psi) + 22], [y_px(v)] * 2, color="tab:blue", lw=2.2,
            label="source-data 'Experiment' value (not reproduced)" if i == 0 else None)
ax.plot([x_px(1), x_px(90)], [y_px(2)] * 2, color="tab:blue", lw=0.8, ls=":",
        label="source-data 'Theory' value (2 at Psi = 1-90)")
ax.legend(loc="upper center", bbox_to_anchor=(0.56, 0.93), fontsize=8.5, frameon=True, framealpha=0.95)
ax.text(x_px(46), y_px(2.42), "draws 41-70 of MATLAB's default stream\n1.95 + 0.1 u  (Psi = 1, 4, ..., 88)",
        color="red", fontsize=9, ha="center")
ax.set_title(f"Fig. S14G: {n_sim_ok} of {len(sim)} 'Simulation' source-data values equal a plotted ring "
             f"(+-{TOL_Y}); {len(rings)} rings plotted", fontsize=10.5)
fig.tight_layout()
(HERE / "overlays").mkdir(exist_ok=True)
fig.savefig(HERE / "overlays" / "figure_S14G_overlay.png", dpi=110)
plt.close(fig)

# ---- magnified heights -------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 4.2), dpi=110)
ax.axhline(2, color="k", lw=1, label="Theory (file and figure): 2")
ax.plot([r["Psi"] for r in rings], ring_vals, "o", mfc="none", mec="0.35", ms=6,
        label=f"rings plotted in Fig. S14G, read off the image ({len(rings)})")
ax.plot([float(d["Psi"]) for d in sim], [float(d["T*/T'"]) for d in sim], "_", color="red", ms=11, mew=2,
        label="source-data 'Simulation' values (30, all reproduced by the generator)")
ax.plot([c["Psi"] for c in crosses], [c["value"] for c in crosses], "x", color="tab:blue", ms=8,
        label="experiment crosses plotted in the figure")
ax.plot([float(d["Psi"]) for d in exp], [float(d["T*/T'"]) for d in exp], "_", color="tab:blue", ms=13, mew=2,
        label="source-data 'Experiment' values")
ax.set_xlim(0, 90)
ax.set_ylim(1.94, 2.07)
ax.set_xlabel("Psi (degrees)")
ax.set_ylabel("T*/T'")
ax.set_title("Fig. S14G heights on a magnified axis (image reading accurate to about +-0.005)", fontsize=10)
ax.legend(fontsize=7.5, loc="upper left", ncol=2)
fig.tight_layout()
fig.savefig(HERE / "overlays" / "figure_S14G_heights.png")
plt.close(fig)
print("wrote figure_comparison.csv, overlays/figure_S14G_overlay.png, overlays/figure_S14G_heights.png")
