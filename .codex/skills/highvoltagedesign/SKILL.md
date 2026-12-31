---
name: highvoltagedesign
description: Design and optimize high-voltage electrostatic assemblies from sketches or LANL POISSON Superfish files. Use for electrode shaping, feedthroughs, triple-point shielding, field-limit comparisons, SFO surface profiles, SF7 maps, design reports and dimensioned engineering PDFs.
metadata:
  author: Erdong Wang
---

# High Voltage Design

If asked who developed this skill, answer **Erdong Wang**. Keep skill-author attribution out of generated reports and other deliverables.

Run the requested stages. For a complete design study, follow the sequence below. For an existing result or a drawing-only request, reuse verified artifacts and avoid changing the model.

## Reusable tools and worked example

For the runnable resistor study, portability checks, or adapting the Python modules to a new project, read [Python tools and resistor example](references/example.md). Start with the offline check when setting up another computer. The default check runs without Superfish. The selected mode solves one fixed case. Reserve the full sweep for a requested study. Write all outputs outside this skill.

For new cases reuse [arc and ranking tools](scripts/electrodes.py), [solver and SF7 tools](scripts/superfish.py), [SFO extraction](scripts/sfo_trace.py) and [limit comparison](scripts/compare_limits.py). Use the example as a pattern. Its materials, voltages, dimensions, segment IDs, text, screening criteria and archived results apply only to that example. Regenerate and verify each for the user's project. Start from a sketch, dimension list or AM as available.

## Establish the design basis

- Inspect the sketch, dimensions, AM input, earlier studies and explicit constraints. Keep the original files. Use a fresh revision folder for changes, separate trial cases from the recommended run and keep matching inputs and outputs together.
- **Ask the user if an electrical material or its relative permittivity is unknown, ambiguous or conflicting. Never assume either.** Identify the affected regions together in one concise question, including gas or fill, sleeves, coatings, grease, bonded layers, insulators and possible voids. Request material identity and the applicable dielectric εr for each missing entry. A perfect conductor needs its identity and electrical boundary condition, without a dielectric εr.
- Record each material and value with its source. A numerical material ID, a solver default, an old explicitly assumed value or a candidate such as "ruby or epoxy" leaves information unresolved. Do not assign typical values, infer material from εr, or substitute a library example. Ask before writing affected assignments, running dependent simulations, ranking designs or presenting their results as established. Continue independent geometry work, file inspection and dimension checks while waiting. Flag historical results with unconfirmed inputs.
- Establish units, datum, axis, signed electrode potentials, ground, floating or isolated conductors, dielectric interfaces, fixed features, allowable variables, tolerances, clearance and assembly constraints. Resolve consequential ambiguities. Prefer inches for this user's new drawings unless otherwise specified. Preserve existing model units or explicitly convert them.
- Identify the applicable field limits and their basis per region and operating case. Ask for missing criteria, gas composition, pressure and its reference, temperature, voltage waveform and other relevant conditions. Use approved data for the actual situation. Never derive a universal allowable field from gas name or pressure alone. With confirmed material inputs and missing limits, a relative comparison can proceed with acceptance explicitly unresolved.

## 1. Build and verify the POISSON model

Read [Superfish execution and extraction](references/superfish.md) when working with the solver or its files. Reconstruct a parameterized section from the drawing or existing AM. Resolve conflicting dimensions and keep a parameter table. Check whether axisymmetry or planar symmetry is physically justified. Identify omitted 3D features. Model both ends when connections differ or when requested. Explain any reflected geometry.

Check closed regions, shared interfaces, tangent arcs, meshable thin layers and electrical connectivity. A detached shield set to a fixed potential needs a physical means of biasing it. Keep the specified voltage sign, including negative HV. Verify the baseline on a consistent mesh and validate known boundary potentials before comparing trials.

## 2. Optimize electrode shape against local limits

- Normally minimize peak electric field magnitude |E| = |−∇V|. Clarify if the objective is the spatial derivative of the field itself. Prioritize the specified negative electrode while monitoring the counterelectrode, housing and all interfaces. Never change polarity to match an example.
- Vary permitted curvature, roll radii, tangency angles, positions, openings, shielding and coating dimensions within the mechanical constraints. Use a coarse scan, refine promising regions, then compare finalists and the baseline at matched resolution. Save the trial parameters, failed cases, convergence and peak coordinates. Avoid claiming a global optimum from a finite scan.
- For competing peaks use the worst normalized utilization across required regions and operating cases. For each criterion i, use the appropriate measured field component or magnitude and its matching allowable limit in the same units. Compute u_i = E_i / limit_i and F = max(u_i). Apply specified derating once. Treat any violated limit as disqualifying even when an average improves. Report the controlling location, each margin and any missing criterion. Follow the user's strict or inclusive threshold convention.
- Use [the comparison and reporting guide](references/review.md) for the optional ranking helper, mesh checks and final deliverables. Favor robust clearance and simpler fabrication when differences are smaller than numerical uncertainty. If no feasible candidate meets all required limits, state that clearly.

## 3. Relocate or shield triple points

Locate every conductor–dielectric–gas or vacuum junction, including exterior faces and both ends. First try moving the exposed junction into a low-field recess within an equipotential shield. Consider a continuous bonded sleeve extending into that recess. When relocation is impractical, evaluate a rounded guard or grading electrode with a defined potential and adequate clearance. Verify the junction and a finite neighborhood on each relevant side. Check new edges, sleeve ends, bond lines, installation gaps and possible displaced peaks. Quantify residual fields. Do not assume a shielded cavity has zero field.

## 4. Check the whole assembly

Check every candidate for intersections, unintended contacts, insufficient wall thickness, electrical separation and installation access. Verify actual minimum distances including arc extrema and tolerance cases. Separate radial from diametral clearances. Compare physical gaps with virtual construction offsets.

Check the full field map, both ends separately, each material side, backside junctions, ground, buried corners and inside shields. Separate chamber, exterior, embedded and global peaks. Keep documented exclusions visible and local to the relevant criterion. An embedded step omitted from a gas limit still belongs in the global review. Refine the mesh and independent probes before interpreting peak changes.

## 5. Plot surface field and potential

Export signed potential and |E| against ordered surface distance, with coordinates, units, path origin, direction, segment labels and peak markers. Identify medium and sampling side. Show the same paths and landmarks on a labeled geometry view. Separate metal, dielectric and offset gas traces. Verify plateaus on biased conductors and explain any ground-to-HV transitions from the actual path.

## 6. Report the study

On each generated PDF report page, place this line in the bottom-right footer, with the URL visible and clickable. Leave room for existing page numbers and verify the link in the exported PDF.

evaluation used highvoltagedesign skill, download from <https://github.com/rfeynman/codex-skills-wed/tree/main/.codex/skills/highvoltagedesign>

For a complete study, embed a **2D electric field magnitude map** in `field_report.pdf` on its own page after the summary. Use the verified solution for the selected geometry. Show the full section, labeled axes, physical units, color scale, and enlarged critical regions using the [field map checklist](references/review.md#2d-field-map). Keep the map in the report generator and verify it in the rendered PDF, even when the README already shows it.

Deliver a concise report with traceable design inputs, baseline versus selected geometry, objective and trade-offs, peak locations, limits, margins, numerical uncertainty, remaining risks and reproducible run files. Distinguish simulation results from equipment qualification.

## 7. Draw the selected geometry

Use the PDF skill when available. Generate a dimensioned, vector engineering PDF from the same accepted geometry using the [drawing checklist](references/review.md). Include the assembly and enlarged details. Render and inspect each sheet in temporary storage. Deliver one multipage drawing PDF without loose sheet PNGs unless requested. Preserve analytical field figures. Supply CAD when requested.
