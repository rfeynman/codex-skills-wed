# DOE EIC monthly report standard

Use this checklist after the report text has been edited.

## Format fidelity

- Preserve the design authority's page size, orientation, margins, base font, heading treatment, bullet indentation, and footer position.
- The established example uses Letter portrait pages, Times New Roman 12 pt body text, bold WBS headings, round bullets, justified bullet text, and centered page numbers.
- Retain one live `PAGE` field in the active footer. Remove duplicate footer fields or legacy page-number content controls.
- Keep section headings with the following content when practical. Avoid blank list items and nearly empty spillover pages.

## Language checks

- Search for `I`, `we`, `our`, `the team`, and noun-plus-active-verb constructions that remain from the draft.
- Passive voice must remain specific: name the system, document, design, review, or result that was acted upon.
- Check subordinate clauses as well as sentence openings. For example, revise “misalignments could affect efficiency” to “efficiency could be affected by misalignments.”
- Do not weaken technical meaning while changing voice. Preserve whether a result was measured, simulated, estimated, scheduled, proposed, or completed.

## Structural and package checks

- Confirm that every source WBS heading is present exactly once and in the same order.
- Confirm that no substantive source bullet was omitted and no content was assigned to a different WBS without authorization.
- Remove empty paragraphs that render as blank bullets.
- Confirm zero tracked insertions, tracked deletions, comments, and `trackRevisions` settings in the clean deliverable.
- Confirm the DOCX ZIP package has no errors.
- Confirm there is one active page-number field and that page numbers render once per page.
- Reopen or parse the final DOCX to confirm the intended paragraph, heading, and bullet counts are plausible.
- Render every page at readable resolution and inspect for clipping, overlaps, bad line wraps, isolated headings, inconsistent indentation, and excessive blank space caused by accidental breaks.

## Existing user edits

When the user has edited a prior output, treat that file as the source of truth. Apply only the requested wording or formatting change to that file, preserve its WBS reorganization, and save a separate version unless overwriting was explicitly requested.
