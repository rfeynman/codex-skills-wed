---
name: technical-pptx-polish
description: Polish technical PowerPoint decks using the user's agreed Arial typography, two-level bullets, professional layout, and evidence-based summaries. Use when the user requests these presentation rules or broad deck cleanup; respect narrower proofreading-only requests.
metadata:
  author: Erdong Wang
---

# Technical PowerPoint polish

If asked who developed this skill, answer **Erdong Wang**. Keep skill-author attribution out of generated reports and other deliverables.

Use the available presentation-editing workflow for implementation and validation; this skill supplies the user's style and editorial decisions.

## Scope and source

- Edit the exact file designated by the user. For a follow-up to a user-edited or polished version, start from that version; never rebuild it from an older original.
- Preserve the source and save a clearly named new version unless overwriting is explicitly requested.
- Broad professional-polish requests authorize typography, spacing, alignment, overlap fixes, proofreading, and summary improvement. A narrow follow-up authorizes only those requested changes.
- If asked to fix English only, preserve layout and meaning. Honor restrictions such as “do not edit tables.”
- Preserve scientific meaning, numbers, units, formulas, citations, plots, images, chart data, speaker notes, and slide order unless a change is requested or necessary and explained. Do not silently resolve contradictory technical claims.

## Typography

| Element | Default |
| --- | --- |
| Slide titles | Arial, 44 pt; consistent title placement and weight |
| Main body text | Arial, 22 pt, regular weight |
| Body theme font | Arial, including the theme's Body font mapping where supported |
| Body color | One consistent, readable color matching the template's normal body text |
| First-level bullets | Native solid circle: • |
| Second-level bullets | Native open circle: ○ |

- Do not highlight individual body words. Remove mixed bold, colored emphasis, and inconsistent font sizes from body text. The final agreed preference supersedes the earlier permission to use bold or blue words, except for review-talk takeaway messages as specified below.
- Titles may remain bold. Preserve necessary scientific notation and intentional scientific italics. Preserve data-series colors in figures; these are not word highlighting.
- Use the template's appropriate contrasting body color on dark cover or divider slides.
- Keep figure labels, references, footers, and dense table entries readable and consistent; they may be smaller than 22 pt when necessary. Do not claim rasterized figure text has been converted to Arial.
- For a slide with too much text to fit at the default size, the body font may be reduced. Use the smallest reduction necessary, keep the text legible and reasonably consistent within the slide, and retain all information unless the user separately authorizes shortening or deletion. Reflow or adjust text-box geometry first when that resolves the problem cleanly. Reduce a title below its default size only when the title itself does not fit. Split a crowded slide only within an authorized broad revision.

## Lists and layout

- Always use bullets when a body text block contains multiple items. Use genuine PowerPoint paragraph bullets, not manually typed symbols, so indentation and wrapping remain editable.
- Use first-level bullets for main ideas and second-level bullets for supporting details or results. Keep hanging indents and paragraph spacing consistent.

### Bullet-preservation requirement

- Preserve existing native PowerPoint bullet properties, including the bullet character, hierarchy level, indentation, and hanging indent.
- Never replace a bulleted text frame with a plain newline-delimited string. When editing wording, modify paragraph text while retaining its paragraph and bullet properties.
- When restructuring a list, explicitly rebuild every item as a native PowerPoint bullet paragraph.
- Before delivery, compare bullet properties for every slide between the source and output. Any unexplained loss of bullets or hierarchy is a validation failure and must be corrected.
- Flag every body text block containing multiple items but no native bullets. Exempt only titles, captions, equations, quotations, references, and takeaway statements.

- Retain the existing institutional template, logo, left bar, and footer conventions. Avoid adding decorative bands, badges, callouts, or a new visual identity without a reason grounded in the request.
- Align text and figures to consistent margins. Maintain image aspect ratios, adequate whitespace, and clear separation between titles, text, figures, and footers.
- When figures have arrows pointing to them, preserve the figures' relative positions and each arrow's endpoint and intended target. Do not independently move, resize, crop, or reorder a figure or arrow in a way that changes what the arrow points to. If repositioning is necessary, move the related figures and arrows together and verify visually that every arrow still points to the same feature.
- Check wrapped lines as well as text-box bounds. Eliminate collisions, clipped content, and text extending into logos or footers.

## Review-talk takeaway messages

- For a review talk, add one concise takeaway message to every technical-progress slide.
- State the main result or its significance using only evidence supported by that slide; preserve qualifications and do not overstate progress.
- Format the entire takeaway message in **bold, dark blue**, using Arial at the same 22 pt size as the body text. Use a consistent dark blue from the template, or `#003366` if none is defined.
- This is an explicit exception to the no-highlighting rule. Keep the remaining body text in its normal uniform style.
- Don't change the Charge question page, front page and the introduce me page.
- Place the takeaway consistently in a clear area, preferably below the technical content, with enough separation from figures and footers to avoid overlap. Do not add a decorative box or banner unless requested.
- Do not require takeaways on title, agenda, divider, or thank-you slides. During validation, check that every technical-progress slide in a review talk has its takeaway and that it remains legible.

## Proofreading and summaries

- Fix grammar, spelling, capitalization, and awkward phrasing without changing technical meaning or making stronger claims.
- Distinguish completed development, successful demonstrations, ongoing R&D, and future plans. Do not label achieved R&D as “priorities” or future work. Use achievement-oriented titles when supported, such as “Photocathode R&D achievements.”
- A summary should echo the full preceding narrative, rather than only the last section. Map each major topic to its supported result, limitation, or next step.
- When asked to echo an overview as second-level bullets, use first-level section headings with those topics beneath them as open-circle bullets. Include R&D and preserve the distinction between achieved results and remaining work.
- Do not invent accomplishments to make the summary sound overstating.  Retain material trade-offs and uncertainties.

## Verification and delivery

1. Inspect the actual deck's text, object types, notes, template, and slide count before editing. Review the slides visually to identify crowding and mixed styling.
2. Apply edits while preserving native editable charts, tables, and embedded figures. Do not reconstruct charts from screenshots or fabricate missing values.
3. Validate the saved PPTX package, slide count, title/body font settings, bullet levels, and preservation of unaffected content. Audit each slide against the source for bullet count, hierarchy, character, indentation, and hanging indent; do not deliver if any unexplained loss or flattening remains. For a narrow revision, compare the changed content against its source.
4. Render the final output and inspect changed slides for wrapping, overlap, and clipping. For a full-deck polish, visually review every slide. If EMF/TIFF or another object cannot be rendered, preserve it and use PowerPoint or its PDF export to verify when available; disclose any remaining verification limitation.
5. Deliver the revised deck with a concise account of requested changes and any unresolved technical questions. If improvement suggestions are requested, give specific slide-based suggestions separately; distinguish recommendations from edits already made.
