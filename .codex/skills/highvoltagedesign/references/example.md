# Python tools and the resistor example

Open the [reference field report](../assets/reference/field_report.pdf) and [dimensioned drawing](../assets/reference/tank_dimensions.pdf) to see the expected outputs without running a solver. Both PDFs came from a selected-mode run on LANL 7.17. The comparison sweep was archived. The launcher never reads these PDFs as input.

## Run on another computer

Extract the single `highvoltagedesign` folder under `%USERPROFILE%\.codex\skills` or the user's configured Codex skills directory. The entry file should be `highvoltagedesign\SKILL.md`. Invoke `$highvoltagedesign` in Codex. To run the scripts directly, open PowerShell in the extracted folder. Use the same Python 3.10+ interpreter throughout. Substitute `py -3` for `python` if necessary. Use separate new output folders outside the skill.

```powershell
python -B scripts\run_example.py "$HOME\hv-check"
```

This offline check uses the standard library. It rebuilds the selected AM from `baseline.am` and `selected.json`, compares it to `selected.am`, checks arc tangency, dimensions and gaps, and ranks four archived finalists on two meshes. Inspect `geometry_check\tank.am`, `geometry_check\dimensions.json` and `historical_ranking.csv`. Candidate c has the lowest worst chamber SFO peak of these four, 195.13 kV/cm.

For live calculations use Windows with AUTOMESH, POISSON, SFO and SF7. The reference release is LANL 7.17. Use the folder containing the four EXEs. The scripts use Windows Arial and Segoe UI regular and bold. Install the plotting packages in a separate Python environment if needed.

```powershell
python -m venv "$HOME\hv-env"
$py = "$HOME\hv-env\Scripts\python.exe"
& $py -m pip install -r assets\resistor\requirements.txt
& $py -B scripts\run_example.py "$HOME\hv-selected" --mode selected --lanl "C:\LANL"
```

A working environment with Pillow, ReportLab and pypdf can skip the environment setup. The example was tested with Python 3.12, Pillow 13.0.0, ReportLab 4.4.9 and pypdf 6.21.4. The executable directory can also be set with `$env:SUPERFISH_HOME`. Use a short, writable local output path. Do not disable assertions. Solver binaries, fonts and Python distributions are supplied by the recipient.

**Selected mode** solves the 160-interval/in case and regenerates the maps, surface profiles and drawings. It uses archived comparisons for the remaining cases, including the 180 mesh, offset baseline and position plot. `source.txt`, the source column in `scan.csv` and the first report page distinguish local and archived values. Budget at least 0.5 GB of working space.

**Full mode** runs the predefined coarse, refinement, fine, matched, grid, shift and finalist jobs, including an extra baseline solve. Allow several GB of disk and substantially more time. One worker is the default. Increase `--workers` only if the machine has enough memory and the installation supports concurrent runs.

```powershell
& $py -B scripts\run_example.py "$HOME\hv-sweep" --mode full --lanl "C:\LANL"
```

The full study repeats the specified candidate lists. Review errors in `scan.csv` and the individual case logs. One fine trial failed AUTOMESH in the original 161-row history. Failed trials do not qualify for comparison. A missing finalist, changed winner or material change in the reference peak stops publication of the fixed example. Investigate the mesh, logs, paths and version before proceeding. Keep the output for diagnosis and use a fresh folder on retry.

## What to verify

The worked model is a 25 in axisymmetric tank with an 18.5 in centered resistor, two spherical shells of outer radius 2.475 in, wall 0.125 in and centers at z = 3.500 and 21.500 in. The stem radius is 0.125 in. Bonded sleeves add 0.125 in radially. The 0.510 in bore radius leaves 0.260 in radial clearance. The 0.140 in opening roll and 0.150 in return blend into the spherical wall. Each return leaves a 0.100 in gap to the resistor.

Confirmed **example-only** inputs are ideal grounded housing and ideal feedthroughs, stems, resistor and shells at +600 kV DC, generic sleeve dielectric with relative permittivity 4, end dielectrics 8.4 and air 1. The embedded step has no separate void or grease layer. The isolated shells require physical bias connections. No equipment qualification or pass/fail field limit is implied.

| Artifact in the run folder | Reference check |
|---|---|
| `recommended\tank.am`, `TANK.T35`, `TANK.SFO`, `tank.IN7`, `OUTSF7.TXT` | Matched calculation, 25 SF7 grids and 124 SFO segments on the example release |
| `field_report.pdf` | Seven pages. Page 2 includes the 2D field map with both ends and an enlarged upper end |
| `tank_dimensions.pdf` | Three 17 × 11 inch sheets at 100% scale. Inspect the companion DXF and arc schedule |
| `geometry_points.csv`, `geometry_paths.png`, `surfaces\`, `surface_profiles.zip` | Both ends, path origins, signed potential, field magnitude, gas offsets, Tablplot files |
| `scan.csv`, `ranking.csv` | 160 SFO chamber peak about 194.99 kV/cm near (0.670887, 23.8811) in. SF7 return peak about 195.17 kV/cm near (2.18270, 20.3371) in |

A chamber trace starts beside ground on the lower insulator. The metal path starts on the +600 kV terminal. Compare the correct material side. The embedded corner is tracked separately. The original 180 SF7 grid had invalid zeros in the gas, so the example uses only SFO for that mesh. Check the generated PDFs visually after automated validation.

## Adapt the modules

Use the `scripts` directory on the Python import path or copy the modules into a new project. The launcher copies them with the 16 adapted study scripts and `study.py` into the chosen output directory. The following shows the API for a different confirmed axisymmetric AM. Supply a validated mesh and target residual, a new folder, the input text, length unit and grid list.

```python
from pathlib import Path
from superfish import solve_case, write_grids, run, read_grids
from sfo_trace import parse

def analyze(folder, am_text, eps, unit, grids):
    d = Path(folder)
    residual = solve_case(d, am_text, eps)
    length, segments = parse(d / "case.SFO")
    if length != unit:
        raise ValueError("Check AM and SFO length units")
    write_grids(d / "case.IN7", grids)
    run(d, "sf7", "case.IN7", "case.T35")
    counts = [0] * len(grids)
    for i, r, z, er, ez, magnitude, voltage in read_grids(d / "OUTSF7.TXT", unit):
        counts[i] += 1
        # Accumulate region-specific peaks here after checking material and coverage.
    if counts != [(n+1)*(m+1) for *bounds,n,m in grids]:
        raise ValueError("Unexpected SF7 grid dimensions")
    return residual, segments, counts
```

- `electrodes.am_loop` takes a closed list of tangent arcs `(r0,z0,radius,start_deg,end_deg)` with sweeps up to 90 degrees. Pass `reflect_sum=H` for reflection about H/2. Check non-intersection, physical gaps, r ≥ 0 and connectivity separately.
- `electrodes.worst_cases` ranks candidates with complete matched meshes and same-unit nonnegative fields. See `assets/resistor/study.py`. For different limits use `compare_limits.py` and the [comparison guide](review.md).
- `superfish.write_grids` accepts `(rmin,zmin,rmax,zmax,nr,nz)` rectangles. `read_grids` streams zero-based rectangular axisymmetric grids in model length units, V/cm and V. Consume the whole stream. Check clipping, counts, unexpected zeros and convergence separately. `sfo_trace.parse` returns kV/cm and kV. See [SFO path selection](superfish.md#sfo-traces).
- For a new apparatus update the geometry, material assignments, region tests, grids, boundary paths, comparison data, labels, narrative, scales, constraints and validation together. The fixed example verifies its own AM and sample locations. Never reuse its archived values as new measurements.
