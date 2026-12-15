# Reproducing data in "Moiré effect enables versatile design of topological defects in nematic liquid crystals" with a random number generator

**Summary**

- All 30 "Simulation" values of the normalized period T\*/T′ in the source data for Supplementary Fig. S14G (file `Fig S14G-I.xlsx`, sheet `G`, cells D2:AG2) equal draws 41-70 of MATLAB's default random stream (`rng('default')`, Mersenne Twister seed 5489), mapped as `1.95 + 0.1 * rand`. That is the theory value 2 plus an offset spread uniformly over ±0.05. Every cell agrees to all 15 significant digits that Excel stores.
- The workbook labels the row "Simulation", beside a "Theory" row that is 2 at every angle and three "Experiment" values. The Supplementary Information's caption calls panel G "The change of normalized period T∗/T′ over rotation angle Ψ". Neither the paper nor the Supplementary Information says these values were generated or perturbed. The Supplementary Information says "We did not add quasi-thermal noise in the simulations."
- The published Fig. S14G does not plot these 30 values. Its simulation rings are about 2° apart; the 37 that are not hidden behind experiment crosses sit at heights 1.997-2.022. The file's values are 3° apart and spread over 1.962-2.046.
- The authors' seven MATLAB plotting scripts in the same Source Data archive contain no `rand`, `randn`, `rng` or seed call (check 8). Draws 0-40 of the stream appear in no cell of the archive.

## Paper

Xinyu Wang, Jinghua Jiang, Juan Chen, Zhawure Asilehan, Wentao Tang, Chenhui Peng, Rui Zhang. "Moiré effect enables versatile design of topological defects in nematic liquid crystals". *Nature Communications* 15, 1655 (2024). DOI: [10.1038/s41467-024-45529-z](https://doi.org/10.1038/s41467-024-45529-z). Europe PMC: [PMC10897219](https://europepmc.org/article/PMC/PMC10897219).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Download the article's Source Data file `41467_2024_45529_MOESM18_ESM.zip` from the "Source data" link of the article page at <https://doi.org/10.1038/s41467-024-45529-z> (or from Europe PMC, [PMC10897219](https://europepmc.org/article/PMC/PMC10897219), under Supplementary materials). Unzip it and open `moire pattern data for publication/SI data/Fig S14G-I.xlsx`, sheet `G`. The 30 values are row 2 (label "T\*/T'" in C2), cells D2:AG2, under the Ψ values 1, 4, …, 88 in D1:AG1. `fig_S14G_source_data.csv` in this repository is a transcription of every filled cell of sheet G (Simulation, Theory and Experiment rows), so you can check it against the original.
2. **Get the code.**

   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2024-PMC10897219-10.1038--s41467-024-45529-z-moire-period-simulation.git
   cd Nature-Communications-2024-PMC10897219-10.1038--s41467-024-45529-z-moire-period-simulation
   ```

3. **Install.** Python 3, then:

   ```
   pip install -r requirements.txt
   ```

   The replay uses NumPy's legacy `RandomState(5489)`, whose `random_sample()` doubles are the same numbers as MATLAB's `rand` after `rng('default')`. Its stream has not changed between NumPy versions. `replay.m` runs the same recipe in MATLAB or GNU Octave.
4. **Run the replay.**

   ```
   python replay.py
   ```

   It prints:

   ```
   Fig. S14G source data, sheet G, row 2 (Simulation, T*/T'), cells D2:AG2
   MATLAB rng('default') = NumPy RandomState(5489); draws 41-70; value = 1.95 + 0.1 * u
   first values  published: 1.9881558457093, 2.0265516788149, 2.02951999011371
                 generated: 1.9881558457093, 2.0265516788149, 2.02951999011371
   largest |published - generated|: 4.9e-15

   30 of 30 cells reproduced (equal at Excel's 15 significant digits).
   ```

   Success is the last line `30 of 30 cells reproduced` and exit status 0. It writes `compare.csv` with the published value, the generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** In a fresh MATLAB session:

   ```matlab
   rng('default');
   r = rand(1, 71);
   fprintf('%.15g\n', 1.95 + 0.1 * r(42:45));
   ```

   (In GNU Octave, replace the first line with `rand('state', load('mt19937_seed5489_state.txt'));` from this repository. In Python: `u = numpy.random.RandomState(5489).random_sample(71)`, then print `1.95 + 0.1 * u[41:45]`.) It prints the following; each line equals a published cell:

   | printed | published cell (sheet `G`) |
   |---|---|
   | 1.9881558457093 | D2 (Ψ = 1) |
   | 2.0265516788149 | E2 (Ψ = 4) |
   | 2.02951999011371 | F2 (Ψ = 7) |
   | 1.96868726045544 | G2 (Ψ = 10) |

6. **The other language.** `octave --no-gui replay.m` (or `replay` in MATLAB) ends with `30 of 30 cells reproduced in MATLAB/Octave (equal at 15 significant digits).`

## Dataset

The Source Data archive (`41467_2024_45529_MOESM18_ESM.zip`) holds five workbooks and seven MATLAB plotting scripts. Sheet `G` of `Fig S14G-I.xlsx` (its cell A1 reads "Figure S14H") has three blocks: "Simulation" (Ψ = 1, 4, …, 88; T\*/T′ in D2:AG2), "Theory" (Ψ = 1-90; T\*/T′ = 2 throughout) and "Experiment" (Ψ = 30, 43, 62; T\*/T′ = 2, 1.98, 2).

What the paper says:

- Supplementary Information, Fig. S14 caption: "Defect structure at different Ψ (H/L = 0.1). … (G) The change of normalized period T∗/T′ over rotation angle Ψ. … Source data are provided as a Source Data file."
- Supplementary Information, section 2.3: "In the 1D sinusoidal splay-bend pattern, defect periodicity T and T∗, as well as tilting angle ω in simulations and experiments can also be explained by the isotropic moiré. An example of H/L = 0.1 is shown in Fig. S14."
- Results: the cusp-like and sinusoidal patterns "both can produce the moiré period" and the tilting angle "in terms of defect geometries and optical patterns" (citing Fig. 3H, I, Fig. S14 and Movie S10).
- Results, on the simulation method: "Our simulation is a numerical solver of the Ginzburg−Landau equation based on the Landau−de Gennes free energy functional".
- Supplementary Information, section 5.2.2: "We did not add quasi-thermal noise in the simulations." Section 5.2.1 (system size): "We do not apply noise during the simulation but use different ansatzes to account for the effect of thermal noise."
- Data availability: "Source data used to make the plots in main figures and Supplementary Figs. are provided with this paper." Code availability: "Codes used to make the plots in main figures and Supplementary Figs. are provided with this paper."

The one random element the Supplementary Information describes is an initial perturbation "uniformly distributed in [−10−10, 10−10]" added to the director before an electric field is applied (section 4.2, Fig. S26). That perturbation is ten orders of magnitude smaller than the ±0.05 spread here and belongs to another figure. In the peer review file, Fig. S14 appears in the authors' reply to a reviewer who asked how the loops change with growing Ψ, as an addition to the revised Supplementary Information.

## Finding

```matlab
% Fig. S14G source data, sheet G, row 2: "Simulation" T*/T' at Psi = 1 to 88 in steps of 3
rng('default');                      % MATLAB's default generator: Mersenne Twister, seed 5489
earlier = rand(1, 41);               % draws 0-40: not found anywhere in the source data
psi = 1:3:88;                        % sheet G, cells D1:AG1 (30 angles)
T_ratio = 1.95 + 0.1 * rand(1, 30);  % cells D2:AG2: 2 plus a uniform offset in [-0.05, 0.05)
disp([psi; T_ratio]');
```

- **Distribution.** Uniform on [1.95, 2.05), centred on the "Theory" value 2. `2 + 0.1*(rand - 0.5)` gives the same doubles.
- **Stream positions.** Draws 41-70 (0-based) in cell order D2 to AG2. The 41 earlier draws are not in any cell of the archive (check 5). They may have been used for something else in the same session.
- **Precision.** 28 cells store 15 significant digits and 2 store 14 (a trailing zero dropped). This is Excel's limit for a full-precision double, as when values are pasted from MATLAB's `format long g`.
- **Disclosure.** Neither the article nor the Supplementary Information says the simulation values of Fig. S14G were generated, perturbed or randomised.

Running and checking it: see "How to reproduce".

## Published vs generated values

From `compare.csv` (generated values shown at 15 significant digits, as Excel stores them):

| cell | Ψ (°) | draw | published | generated |
|---|---|---|---|---|
| D2 | 1 | 41 | 1.9881558457093 | 1.9881558457093 |
| E2 | 4 | 42 | 2.0265516788149 | 2.0265516788149 |
| F2 | 7 | 43 | 2.02951999011371 | 2.02951999011371 |
| G2 | 10 | 44 | 1.96868726045544 | 1.96868726045544 |
| H2 | 13 | 45 | 1.99897643957882 | 1.99897643957882 |
| … | … | … | … | … |
| AE2 | 82 | 68 | 1.96492940055591 | 1.96492940055591 |
| AF2 | 85 | 69 | 1.97575082541237 | 1.97575082541237 |
| AG2 | 88 | 70 | 2.03407172559837 | 2.03407172559837 |

All 30 rows are in `compare.csv`. The largest |published − generated| is 4.9e-15.

## Figure S14G compared with the source data

Fig. S14 is one raster image in the Supplementary Information PDF (page 20). `make_overlays.py` crops panel G at full resolution and calibrates both axes from the panel's own tick marks (0 and 4 on T\*/T′, 0 and 80 on Ψ). The other ticks fall within 1.5 px of that scale, about ±0.005 in T\*/T′. It finds each published red ring and blue cross from the colours of its pixels. Pairing: a file value and a plotted marker agree if they are within 0.5° and ±0.01. Per-marker numbers are in `figure_comparison.csv`.

| series | plotted markers (read off the image) | file values | agree (±0.5°, ±0.01) |
|---|---|---|---|
| Simulation | 37 whole rings (others hidden behind the crosses), Ψ 3.4-89.0, median spacing 2.01°, heights 1.997-2.022 | 30, Ψ 1-88 every 3°, values 1.962-2.046 | 3 of 30 |
| Experiment | 3 crosses at Ψ 30.5, 43.5, 63.4; heights 2.010, 1.980, 1.980 | 3 (2, 1.98, 2 at Ψ 30, 43, 62) | 1 of 3 |

- **Simulation.** The figure does not plot the file's 30 values. Its rings lie on a 2° grid, not the file's 3° grid. They are spread over 0.025 rather than the file's 0.084: about 2.006 for Ψ up to 49°, 2.015 for Ψ 52-72°, 2.015-2.022 for Ψ 75-79°, then down to 1.997 by Ψ = 89° (`figure_comparison.csv`). At the nearest ring, file values differ by up to 0.051 (check 6). The 3 agreements are file values that happen to sit near a ring.
- **Experiment.** The Ψ = 43 cross matches its file value (1.98). The Ψ = 30 cross is 0.010 higher than the file's 2. The third cross is drawn at Ψ ≈ 63.4 and 1.980, where the file has Ψ 62 and 2.
- **Theory.** The black line sits at 1.996 on the same calibration, within reading accuracy of the file's constant 2.

## Figure overlays

Red dashes mark the file's "Simulation" values (all reproduced by the generator). Blue dashes mark its "Experiment" values, and the dotted blue line its "Theory" value. All are drawn in the panel's own tick calibration over the published Fig. S14G. The second image shows the same heights on a magnified axis, beside the ring and cross heights read off the image.

![Fig. S14G: published, and with the source data values drawn on top](overlays/figure_S14G_overlay.png)

Fig. S14G of Wang et al. 2024 (CC BY 4.0), with the source data values drawn on top.

![Fig. S14G: published ring heights and the source data values on a magnified axis](overlays/figure_S14G_heights.png)

Heights read from Fig. S14G of Wang et al. 2024 (CC BY 4.0), with the source data values.

## Supporting observations (`python checks.py`)

1. **Transcription.** The 30 values of the screen's replay kit equal this repository's transcription.
2. **Layout.** "Simulation" has 30 values at Ψ = 1, 4, …, 88. "Theory" has 90 values at Ψ = 1-90, all exactly 2. "Experiment" is 2, 1.98, 2 at Ψ = 30, 43, 62.
3. **Spread.** The simulation values run from 1.9619 to 2.0460 (mean 2.0022), 16 above 2 and 14 below. Every offset from 2 lies inside [−0.05, +0.05), with no trend in Ψ (r = −0.04).
4. **Precision.** 28 cells carry 15 significant digits and 2 carry 14. The other numeric cells of sheet G are whole numbers, except the experiment value 1.98.
5. **Whole archive.** Of 2,719 numeric cells in the five workbooks, only these 30 equal a draw `u`, or `1.95 + 0.1 u`, among the first 100,000 draws of MATLAB's default stream (to 1e-9). Draws 0-40 appear nowhere.
6. **Figure.** See the section above: 37 rings at 1.997-2.022 about 2° apart, against file values of 1.962-2.046 3° apart. 3 of 30 agree within ±0.01, and the largest gap at the nearest ring is 0.051.
7. **Replay.** 30 of 30 cells in `compare.csv` equal the generated value at 15 significant digits.
8. **Authors' code.** The archive's 7 MATLAB scripts (Fig. 2D-E, 3J-K and 5G-H theory curves; Fig. S2A/C, S9, S10A, S15A) contain 0 calls to `rand`, `randn`, `randi`, `randperm`, `rng` or `seed` (`source_data_matlab_scan.csv`).

## Not explained

- **Draws 0-40.** What the 41 draws before the block were used for is unknown. They match no value in the Source Data archive (check 5).
- **The published figure.** Fig. S14G plots a different, flatter simulation series on a 2° grid. No numbers for it are in the Source Data, and its relation to the file's row is unknown. The Ψ = 62 experiment cross is drawn at about 63.4°.
- **Other source-data rows.** A CPU `rngdetect` screen of the 44 numeric rows of the other four workbooks (Fig. 2, 3, 5, S25, S26, S34), saved under `screen/`, tested 90 sequences and found no match (the order-free `--deep` pass on CPU stopped at its 600 s limit, also with no match; saved as `screen/other_source_data_rows_deep_timeout/`). Sheets H and I of `Fig S14G-I.xlsx` were in the original screen (19 rows, one hit: this row).

## Open checks

- Whether the authors' simulation output for Fig. S14G (the T\* and T′ measured from the Q-tensor runs at H/L = 0.1) exists, and how it compares with the plotted rings.
- The other sheets of the Source Data were not compared with their published figures.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

## Technical notes

- MATLAB's `rand` after `rng('default')` and NumPy's `RandomState(5489).random_sample` build each double from the same two 32-bit Mersenne Twister outputs, so the streams are identical.
- Octave's `rng('default')` does not set this state, so `replay.m` loads `mt19937_seed5489_state.txt` (the 624 state words of `RandomState(5489)`, then a final `1`, Octave's position word).
- A cell counts as reproduced when the generated double, rounded to 15 significant digits, equals the stored cell exactly. `make_overlays.py` and `transcribe_xlsx.py` need the downloads in `sources/` (not published). Their outputs (`figure_comparison.csv`, `overlays/`, the three transcription CSVs) are committed.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2024_45529_MOESM18_ESM.zip, Fig S14G-I.xlsx [G] D2:AG2 | `np.random.seed(5489)`, then `1.95 + 0.1 * np.random.random_sample(71)` | `rng('default')`, then `1.95 + 0.1 * rand(71, 1)` | 41–70 | 30 of 30 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `fig_S14G_source_data.csv` | every filled cell of sheet `G` of `Fig S14G-I.xlsx` (Simulation, Theory, Experiment) |
| `source_data_all_cells.csv` | every numeric cell of the five Source Data workbooks (for check 5) |
| `source_data_matlab_scan.csv` | the archive's seven MATLAB scripts: lines and counts of random-number calls (check 8) |
| `transcribe_xlsx.py` | writes the three CSVs above from the downloaded archive |
| `replay.py` | regenerates the 30 values with NumPy and compares every cell; writes `compare.csv`; exits non-zero on any mismatch |
| `replay.m`, `mt19937_seed5489_state.txt` | the same in MATLAB / GNU Octave |
| `compare.csv` | cell, Ψ, draw, published, generated (exact double) and diff |
| `checks.py` | the supporting observations |
| `make_overlays.py`, `overlays/`, `figure_comparison.csv` | the comparison with the published Fig. S14G |
| `screen/` | the `rngdetect` screen of the other source-data rows: input CSV and result |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Acknowledgements). "R.Z. acknowledges the Hong Kong Research Grants Council grant no. 26302320. C.P. acknowledges National Natural Science Foundation of China Grant no. 62375254. J.J. acknowledges National Natural Science Foundation of China Grant no. 62305323."
