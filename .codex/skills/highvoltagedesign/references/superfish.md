# LANL POISSON Superfish workflow

## Inputs and geometry

Locate the installed executables and manuals. Check the selected executable directory and its Docs folder. The Python runner accepts --lanl, then SUPERFISH_HOME, then the Windows fallback C:\LANL. Consult the local SFCODES, SFFILES, SFPOSTP and SFEXMPL documents and the installed Electrostatic examples for version-specific formats. Prefer a working electrostatic AM of the same problem class. Software examples establish syntax only.

1. Inventory all electrodes, shields, dielectric regions and surrounding media. Preserve specified epsilon values and voltage signs. If an electrical material or its εr is missing or uncertain, ask the user first. Do not fill the gap from the previous tank model or an example. An existing T35 can be inspected as a historical solution. Obtain its AM before claiming to reproduce or modify the input.
2. For an axisymmetric electrostatic AM in this installation, verify `KPROB=0`, `XJFACT=0`, `ICYLIN=1`, X = r ≥ 0 and Y = z. For inches use `CONV=2.54` and confirm the reported length unit. Check each outer boundary and the axis. Distinguish artificial domain edges from physical metal. Test sensitivity to nearby computational boundaries when relevant.
3. Build a single geometric definition for the mesh, path labels, drawing and checks. Use closed point lists and exact circular arcs where appropriate. In this AM convention an NT=2 arc runs from the previous point to (X0 + R cos θ, Y0 + R sin θ), with θ in degrees from +X toward +Y. Split long sweeps at intermediate angles, typically ≤90° per arc. Check center distances, sweep direction, tangent continuity and reflected angles. A radial center offset changes the maximum radius. Verify the maximum lies within the arc. Distinguish an offset revolved arc from a sphere centered on the axis.
4. For multiple dielectrics, check the installed `Electrostatic/Dielectrics/2EPSILON.am` example. The tested setup used MODE=-1, distinct MAT/MTID mappings with matching &MT entries, the surrounding region first, then dielectrics, then metal equipotentials with MAT=0, IBOUND=-1 and VOLTAGE in volts. Check the resolved assignments and conductor potentials. Region order affected shared interfaces in this project. Never change material data to fix a meshing problem.
5. Use matched mesh settings near small radii, dielectric boundaries and narrow gaps. Inspect resolved nodes around sharp features, material transitions and nominal contact edges. Compare analytical distances with mesh representation. Preserve the original input and document any corrections.

## Execute in a fresh case directory

The following PowerShell command order worked with LANL 7.17. Use the actual case stem, make the case folder the working directory, run each program to completion and check each result before continuing. For automated sweeps use a checked subprocess with a timeout and hidden Windows launch. Isolate each case because logs have shared filenames.

```powershell
& 'C:\LANL\AUTOMESH.EXE' case.am
& 'C:\LANL\POISSON.EXE' case.T35
& 'C:\LANL\SFO.EXE' case.T35
& 'C:\LANL\SF7.EXE' case.IN7 case.T35
```

- Check OUTAUT.TXT for failures and warnings, including 152 and 153. Do not rank invalid meshes. Confirm a fresh T35, final RESIDA, target EPSILA, iteration count and termination in OUTPOI.TXT. A small residual alone does not establish peak accuracy.
- Match the solved T35, case.SFO and OUTSF7.TXT to the intended input. Avoid stale output when changing a parameter. Archive logs and the exact IN7 with the recommendation.
- For an existing solved T35, copy it into a separate postprocessing folder. Run only the necessary postprocessors.

## SF7 grids

Write ASCII IN7 with a repeating three-line block, followed by a single End. Replace symbols with numbers in model units.

```text
Grid
r_min z_min r_max z_max
nr nz
Grid
r1 z1 r2 z2
n1 n2
End
```

Cover the model first, then refine around each relevant peak, both ends, small gaps and junction neighborhoods. Check the actual returned bounds, increments, units and expected (nr+1)(nz+1) rows per rectangular grid. SF7 can clip requested bounds. Classify samples by physical region and boundary side. Interior conductor or out-of-domain zeros can be placeholders. A denser SF7 grid interpolates the same solution. Re-mesh and solve again to establish numerical stability.

## SFO traces

Use the bundled Python 3.10+ helper from the skill directory with absolute case paths or adjust paths. Use a new output filename. First list segments, then choose the connected ordered IDs from the actual geometry. The two IDs below illustrate syntax only.

```text
python scripts/sfo_trace.py case.SFO --out segments.csv
python scripts/sfo_trace.py case.SFO --segments=2,3 --out path.csv
```

- Reads the axisymmetric K L R Z Er Ez |E| V table with explicit length units and V/cm, V headings. Keeps field components and signed voltage, converting to kV/cm and kV. Different formats require a reader matched to their headers.
- A negative ID reverses a segment, e.g. `--segments=-7,-6`. Use `--max-step` in model units to detect jumps. Joins require matching mesh indices, coordinates and fields. Split paths at mismatched sides. Retain one copy of identical shared endpoints. The helper sums mesh chords, so compare with analytical arc length or refine curved sections.
- Map segment IDs again after geometry or mesh changes. Separate the metal path from an insulator or sleeve path. Mark s = 0 with actual (r,z), show travel direction and record each transition. A path starting on the grounded edge of a dielectric can rise from 0 kV even when a separate metal feedthrough is at full HV. Check both profiles before interpreting it.
- At interfaces, SFO alone may not identify the desired medium. Use SF7 probes a documented distance into the chosen medium. Verify the offset stays within it and vary the offset and mesh. Report one-sided results separately. Use the same peak IDs on the annotated geometry, profiles, tables and report.
