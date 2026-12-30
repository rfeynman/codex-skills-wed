# Comparing and documenting designs

## Limits and field uncertainty

Make one row for each operating condition, region, material side and field metric. Record units, source, waveform, electrode polarity, pressure basis and applied margin. Match magnitudes, normal or tangential components and the sampling definition to the limit. Keep volume-field, surface-flashover and junction criteria separate. If an applicable criterion is expressed in other quantities, evaluate it with its own approved method.

Use `scripts/compare_limits.py` for positive limits and nonnegative field magnitudes in kV/cm. Supply two CSVs with these headers.

- `limits.csv` uses `criterion,limit_kVcm`. List every required criterion once, even when a limit is unknown. Use distinct IDs for different conditions and sides.
- `peaks.csv` uses `case,criterion,peak_kVcm`. Supply at most one governing peak per candidate and criterion. Preserve coordinates, mesh, field source and side in additional columns or a companion table. Include a row with a blank value for a case with no valid samples.
- Leave unknown fields and limits blank. A missing result is never a zero. Include only candidates that have already passed geometry, material, voltage and numerical checks.

```text
python scripts/compare_limits.py limits.csv peaks.csv --out comparison.csv
```

Use `--strict` if equality violates a requirement. Review the missing and violations columns together. The helper withholds F for incomplete comparisons and preserves known violations. Confirm every design and every required criterion was included. It cannot detect cases omitted entirely or validate the physical basis of supplied values. Among complete cases that meet all constraints, minimize F. If no limits are defined, compare like-for-like field changes by location, including trade-offs. Do not infer acceptance.

Compare peak values and coordinates across successive meshes and one-sided probe spacings. Distinguish symmetry-related numerical scatter from actual asymmetry by comparing each end in local coordinates. Avoid folding ends together before checking them. Evaluate manufacturing ranges and placement sensitivity where available. If an isolated sharp-corner peak keeps growing, report its behavior. Use a verified physical radius or an agreed finite-distance metric when available. Do not silently smooth the corner, remove the peak or count it as a converged finite value.

## Deliverables

Keep a baseline, trial table with rejection reasons, and a clearly identified recommended folder with the AM, T35, SFO, IN7, solver logs, field grids and reproducible scripts as applicable. Use the user's revision and naming conventions. Keep review files easy to find.

### Report

1. State the design decision, governing locations, margins, unresolved questions and whether the ranking is relative.
2. List dimensions, fixed interfaces, electrical conditions, confirmed materials and εr with provenance, gas and pressure, boundary conditions and omitted features. Explain physical mounting and electrical bias of isolated parts.
3. Compare the original and recommended designs on consistent solver settings. Include a labeled field map with units, legend, contour scale and any saturation. Show geometry changes and sensitivity of competing peaks.
4. Tabulate location ID, part, medium, side, r, z, |E|, signed V, applicable limit, margin, mesh and SFO or SF7 method. Separate the chamber maximum from the overall sampled maximum. Include the position and neighborhood of every triple point.
5. Provide geometry figures highlighting evaluated paths, direction, origins and corresponding labels. Plot |E| and signed V on aligned axes versus surface distance. Export CSV and optionally Tablplot data. Use suitable units for weak residual fields. Explain material transitions and distinguish analytical boundary conditions from interpolated samples.
6. Summarize geometry and convergence checks, exclusions, robustness, outstanding engineering questions and reproduction steps. State what remains unverified.

### 2D field map

- Generate the map of |E| from the selected, converged solution. Use SF7 for Superfish and check the returned bounds, units, grid dimensions and coverage. Investigate unexpected zeros, missing samples and discontinuities in free space before plotting. Repeat the extraction or use a verified mesh for the same geometry and disclose its resolution. If no valid grid is available, report the missing map and the reason.
- Embed the full-domain map in the field report PDF itself. Use equal spatial scales, identify the axes and length units, and overlay the actual conductor and dielectric boundaries. Distinguish masked conductors from low-field space. Label the color bar with field units and mark clipping or saturation. Add contours and their levels if helpful.
- Enlarge critical regions when the full view cannot resolve them. Reuse the same color scale across views or explicitly label any changes. Match peak IDs to the surface plots and tables. Identify which values come from finer grids, offsets or boundary samples.
- Update the report source, page numbers, links and checks. Render the PDF, inspect the map and legend at reading size, and confirm the page contains the field graphic even when opened without the working folder.

### Dimensioned PDF drawing

- Use the verified final geometry as the source. For assemblies like the resistor tank, a landscape 17 × 11 inch sheet works well. Label units, datum, centerline, scale per view, revision, source case, drawing number and sheet count. Mark nominal review status when tolerances or specifications are missing.
- Show a full longitudinal section with both ends, overall lengths, end stations, diameters, wall thicknesses, center spacing, offsets, and minimum clearances. Identify top and bottom and label any mirror plane. Show distinct end details where connections differ.
- Enlarge electrode contours, tangent radii, arc centers and angles, rolled openings, return lips, bores, sleeve thickness, feedthrough shoulders, insulator seats and flange interfaces as applicable. Dimension actual closest approach and label theoretical construction distances separately. Distinguish radius from diameter and radial installation clearance from diametral clearance.
- Cross-check dimensions and endpoint coordinates numerically against the AM, including reflected ends, diameter factors, tangencies and closures. Render every page at review size, inspect clipped geometry, text collisions, leaders and legs of dimensions. Verify PDF page count, size and print scaling. Keep render previews temporary.
- For a requested CAD companion use model units at 1:1, separate part layers and true arcs where possible. Document coordinate mapping and verify contour closures after export.
