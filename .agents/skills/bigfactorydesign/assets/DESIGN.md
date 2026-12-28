# Selected system(s) + justification

- **IBM Carbon is primary.** This starter assumes scientists comparing measurements in a responsive web dashboard. Carbon’s productive typography fits information-dense panels and tabular readings. [Type sets](https://carbondesignsystem.com/elements/typography/type-sets/)
- Carbon’s fluid columns let the same analysis view adapt from a phone to a wide workstation. Fixed padding keeps text aligned as the tracks change. [2x Grid](https://carbondesignsystem.com/elements/2x-grid/overview/)
- **Ant Design is secondary for corner radii only.** Its component size roles supply a concrete radius scale where the cited Carbon foundations give none. Carbon takes precedence for every overlap, including columns, widths, spacing and type. [Ant foundation tokens](https://ant.design/docs/react/customize-theme/#design-token)

# Spacing scale (concrete values, e.g. 4px base → 4/8/12/16/24/32…)

Carbon’s geometric base is **8px**. Its spacing scale includes finer intervals for detail. The example in the section title is illustrative only. Use the following ordered mapping. [Carbon spacing](https://carbondesignsystem.com/elements/spacing/overview/)

| Token suffix | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| px equivalent | 2 | 4 | 8 | 12 | 16 | 24 | 32 | 40 | 48 | 64 | 80 | 96 | 160 |
| rem | .125 | .25 | .5 | .75 | 1 | 1.5 | 2 | 2.5 | 3 | 4 | 5 | 6 | 10 |

# Grid & breakpoints

Within each range, keep the column count fixed and let tracks expand. Use the table’s outer margin on the grid and padding on boxes. A gutterless grid groups closely related boxes. For separated boxes the full gutter is 32px. Account for padding when measuring the visible gap. Test each standard width. [Carbon breakpoints, gutters and sizing](https://carbondesignsystem.com/elements/2x-grid/overview/)

| Start | px | Columns | Outer margin (px) | Box padding (px) |
| --- | ---: | ---: | ---: | ---: |
| Small | 320 | 4 | 0 | 16 |
| Medium | 672 | 8 | 16 | 16 |
| Large | 1056 | 16 | 16 | 16 |
| X-Large | 1312 | 16 | 16 | 16 |
| Max | 1584 | 16 | 24 | 16 |

Use the fixed sizing steps 8, 16, 24, 32, 48, 64 and 80px for fixed dimensions. Use column spans for fluid dimensions. The stylesheet supplies responsive custom properties at the published thresholds. Import it once at the UI entry point. Additional width queries must match a named breakpoint exactly because native CSS media conditions cannot resolve custom properties.

# Alignment & visual hierarchy rules

Align peer boxes to common column edges. Start type at the inner padding edge. Use productive IBM Plex Sans roles with fixed headings across breakpoints. Pair a compact heading with compact body copy, and a standard heading with longer left-aligned text. Reserve labels for field names, captions and messages. [Grid alignment](https://carbondesignsystem.com/elements/2x-grid/overview/) · [Productive type specifications](https://carbondesignsystem.com/elements/typography/type-sets/)

| CSS role | Size / line height (px) | Weight | Tracking (px) |
| --- | --- | ---: | ---: |
| label-01 | 12 / 16 | 400 | .32 |
| body-compact-01 | 14 / 18 | 400 | .16 |
| body-01 | 14 / 20 | 400 | .16 |
| heading-compact-01 | 14 / 18 | 600 | .16 |
| heading-01 | 14 / 20 | 600 | .16 |
| heading-03 | 20 / 28 | 400 | 0 |
| heading-04 | 28 / 36 | 400 | 0 |
| heading-05 | 32 / 40 | 400 | 0 |

# Whitespace principles

Group related readings by proximity. Repeat the same spacing pattern for peers. Separate groups with more space and give important content room to stand out. Use spacing itself to delineate sections where it suffices. [Carbon, designing with space](https://carbondesignsystem.com/elements/spacing/overview/)

# Forbidden practices (no magic numbers, no arbitrary radius/font-size/spacing)

Project enforcement policy supplied by the user. Use approved tokens for spacing, corners, type sizes and component dimensions, including zero. Avoid literal values, custom overrides, numeric fallbacks, arbitrary utilities and arithmetic that creates an off-scale value. Intrinsic layout keywords and automatic track placement express behavior. Keep numeric thresholds centralized. Approve new values only after checking the selected sources and updating the map, stylesheet and validation policy together.

# Token map (list of CSS custom properties or Tailwind keys that must be used)

The names below are local CSS aliases. The values come from the linked tables above. Load `tokens.css` before component CSS. Run `python3 validate_design.py <UI file or directory> ...` from the project root after changes.

| Property family | Allowed CSS custom properties |
| --- | --- |
| Spacing | `--space-01` through `--space-13` in table order. `--zero` represents the grid’s absent margin or gutter. |
| Fixed dimensions | `--size-8`, `--size-16`, `--size-24`, `--size-32`, `--size-48`, `--size-64`, `--size-80`, `--zero` |
| Responsive grid | `--grid-columns`, `--grid-margin`, `--grid-padding`, `--grid-gutter`, `--grid-tracks` |
| Viewport thresholds | `--bp-sm`, `--bp-md`, `--bp-lg`, `--bp-xl`, `--bp-max` in grid table order |
| Type | `--font-family` and `--font-ROLE`, `--line-ROLE`, `--weight-ROLE`, `--tracking-ROLE` for every role in the type table. Use all four metrics together. |
| Corners | `--radius-xs` 2px, `--radius-sm` 4px, `--radius-base` 6px, `--radius-lg` 8px, `--radius-outer` 4px. Use the corresponding extra-small, small, base, large or outer role. [Ant radius tokens](https://ant.design/docs/react/customize-theme/#design-token) |
