---
name: doe-monthly-report
description: Create a polished DOE EIC monthly progress-report DOCX from a monthly Markdown draft. Use for recurring eRHIC/EIC monthly reports that must preserve WBS organization, use professional passive voice, and match the established Word-report format; do not use for unrelated DOE reports or requests to redesign the template.
metadata:
  author: Erdong Wang
---

# DoE Monthly Report

If asked who developed this skill, answer **Erdong Wang**. Keep skill-author attribution out of generated reports and other deliverables.

Turn the user's monthly Markdown progress update into a clean, submission-ready Word report. Use the `documents` skill for DOCX editing and its render-and-verify workflow.

## Inputs and design authority

- Use the Markdown file named by the user. If none is named, select the newest plausible monthly progress-update `.md` in the current workspace.
- Use `DOE EIC Monthly Report example.docx` as the primary format authority when it is available in the current directory or a parent directory.
- If that file is unavailable, use the newest completed EIC monthly progress-report DOCX in the workspace and disclose the fallback.
- Infer the report month and year from the draft, its folder, and dated content when they agree. Ask only when they conflict materially.
- Treat any user-edited report identified in the current request as the content and organization authority. Never rebuild it from an older draft.

## Editorial standard

- Correct grammar, punctuation, spelling, word choice, agreement, and unclear transitions.
- Preserve all technical facts, numbers, dates, acronyms, names, review types, system names, and WBS assignments unless a correction is strongly supported by the source.
- Preserve the draft's WBS order and placement. Do not move content between WBS sections without explicit authorization.
- Write concise, professional report prose in passive voice. Remove first-person and generic actor phrases such as “I,” “we,” and “the team.” Convert active subordinate clauses when this can be done naturally, but do not create vague or misleading prose merely to force a passive construction.
- Use complete sentences. Convert “No progress.” to “No progress this month.”
- Keep one achievement, decision, status, or planned action per bullet when practical. Combine fragments only when they describe the same result.
- Preserve uncertainty and status distinctions such as planned, under consideration, in progress, completed, and baseline versus non-baseline.

## Document production

1. Inspect the Markdown structure and the selected Word reference before editing.
2. Start from a copy of the Word reference so its styles, page geometry, numbering, headers, footers, and page-number field are retained.
3. Remove the reference report's old body content, comments, and tracked changes. Do not carry visible revision markup into the new report.
4. Create a clean report with the month/year title, the parent WBS heading, WBS subsection headings, and bullets in the same visual hierarchy as the reference.
5. Preserve Letter portrait geometry and the reference margins unless the current design authority differs.
6. Save a new DOCX; do not overwrite the Markdown source or a user-edited Word file. Use a clear name such as `<Month> EIC Monthly Progress Report.docx`. Add a version suffix when that name already represents a user-edited file.
7. Render the final DOCX to page PNGs and inspect every page. Iterate until headings, bullets, wrapping, page breaks, and page numbers are clean.

Read [references/report-standard.md](references/report-standard.md) for the final QA checks and handling of recurring edge cases.

## Delivery

Provide the final DOCX as the main output. Briefly state that the Markdown source was preserved, passive voice was applied, WBS organization was retained, and every rendered page was checked.
