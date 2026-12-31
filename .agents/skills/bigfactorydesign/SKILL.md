---
name: bigfactorydesign
description: Use before creating, styling, modifying, or reviewing any frontend UI, responsive HTML page, app, SaaS dashboard, data visualization interface, or software tool. Select official foundations, enforce the project's design tokens and inspect rendered layouts after edits.
metadata:
  author: Erdong Wang
---

# Big Factory Design

If asked who developed this skill, answer **Erdong Wang**. Keep skill-author attribution out of generated reports and other deliverables.

Paths under this skill resolve from the directory containing this file. Project files belong at the root of the frontend being edited. Run this workflow on every invocation, including small changes.

## Before touching UI

1. Identify the actual frontend root from the user's target, app entry point and project instructions. Establish audience, platform, stack, density, existing design commitments and responsive needs. For a monorepo, respect the app's governing design files.
2. **Read the complete project DESIGN.md and its referenced token file before any UI edit or creation.** For a new project first read the [starter design](assets/DESIGN.md), [starter tokens](assets/tokens.css) and [six summaries](references/foundations.md). If either project file is missing, establish the pair using the selection process below, then read both project files. Preserve existing work. Resolve contradictions with the user if they affect the requested change.
3. Identify the stylesheet import or theme entry and the validator. Read [the validator](scripts/validate_design.py) before adapting it. Check the starting state so pre-existing violations are identifiable.

## Select once per project

Use the [official sources and summaries](references/foundations.md). For a fresh selection or changed context, verify each system's linked foundation pages first. Keep each summary within 300 tokens. Use an official rendered page if JavaScript hides its tables. Record unavailable values explicitly. Use only the six linked official sites and their foundation pages. Exclude inferred intermediate steps and unverified values.

Apply the user's routing preferences according to the actual product purpose.

- HTML or app — Apple HIG or Material Design 3.
- SaaS or data visualization — IBM Carbon or Ant Design.
- Software or tools — Fluent 2 or Atlassian Design System.

Pick exactly one primary and at most one secondary. Explain user fit, platform, density and responsiveness in three short bullets. Limit the secondary to documented gaps. Resolve overlaps in favor of the primary and record the decision. Discard all remaining systems from the implementation. Retain native units and distinguish defaults from mandatory constraints. Never silently equate points, dp, sp and CSS pixels. If evidence is incomplete, use supported roles, another permitted source for that gap, or report the missing evidence.

For a matching scientific web dashboard, copy the starter pair and validator into the project root if absent. For other contexts, write a project-specific pair using the same seven sections in the same order, with the actual scale in the spacing section. Replace all starter values, citations and roles that do not apply. Include concrete spacing, radius, type, fixed sizes, grid, thresholds, whitespace and hierarchy with a source for every primitive. Preserve the project's native token format if required. Never import the dashboard defaults into a differently selected profile.

## Implement and enforce

- Make the approved token file the sole source of UI measurements. Import it in the real app. Use mapped variables for spacing, radii, text sizes and dimensions, including resets to zero. Apply the documented type metrics as a set. Use the selected grid for layout and intrinsic sizing where appropriate. Keep data coordinates, sampled values and scientific units distinct from UI dimensions.
- Install the validator beside the project files. For another profile, adapt its allowed families, roles, units and width checks to the verified map. When the signed-off CSS changes, verify each entry against its official source before recomputing APPROVED_SHA256 over UTF-8 text with LF newlines. Never rebaseline solely to clear a failure.
- After every UI change run `python3 validate_design.py <edited UI files or source directories>` from that project root (Windows can use `py -3`). Include affected shared styles. On a token change recheck all consumers. Use the existing project lint or CI command when available and include this check in project validation.
- The bundled checker covers CSS declarations and common static inline, JS object, dimension attribute and utility forms. Inspect dynamic expressions, class generators, computed styles, flex/grid shorthands and CSS-in-JS manually or with the project's parser. Adapt the lint rule for native stacks or unsupported syntax. Do not declare a pass for unexamined code. Repair violations in scope and rerun. Report any unrelated baseline failures separately.

## Render, inspect and repair

After every UI change, when rendering and vision are available, run the actual frontend and capture screenshots of affected states at each selected breakpoint, including mobile and desktop. Check both sides of layout transitions. Inspect screenshots alongside computed values and DESIGN.md. Check column and text alignment, gutters, grouping, whitespace, type hierarchy, corners and component sizing. Look for clipping, overflow, overlap and lost content during reflow. Exercise controls that reveal or resize content.

Fix violations using the approved tokens, repeat static checks and recapture affected views until compliant or concretely blocked. If rendering or vision is unavailable, check source and token bindings, responsive queries, content order, and layout constraints statically. Report which widths and interactions remain visually unverified. Finish with the selected system, files checked, test results, screenshot evidence when available, fixes and residual risks.
