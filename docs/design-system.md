# Design system: Pit daylight

A light operations interface for shift supervisors and mine planners. They work in bright site offices and at control-room screens, often glancing at the board between radio calls, so the pit map leads, numbers follow, and the reason behind any dispatch decision is one click away. Warm sand surfaces echo the pit, haul orange marks trucks and actions, and teal is reserved for planned flow, so the plan reads apart from the trucks at a glance.

The tokens live in code: CSS custom properties in `web/src/styles/tokens.css`, mirrored for tests in `web/src/theme/tokens.ts`. `web/src/theme/tokens.test.ts` checks that every palette colour exists as a variable and that every text pair the interface uses, pill text on its tint included, meets WCAG AA.

## Colour

| Token | Hex | Role |
| --- | --- | --- |
| `--color-sand` | `#f6f3ee` | Page background behind white panels and the map ground |
| `--color-surface` | `#ffffff` | Panels, tables, tiles and site markers |
| `--color-surface-muted` | `#faf8f5` | Table header rows |
| `--color-ink` | `#1f2933` | Text, headings, the road network outline and site glyphs |
| `--color-muted` | `#6b7280` | Secondary text on white only (labels, units, table headers) |
| `--color-muted-strong` | `#4b5563` | Secondary text on sand and on the map (page subtitles, pit labels) |
| `--color-primary` | `#c2410c` | Haul orange: trucks, primary actions, the selected item, loaded climbs on a ramp |
| `--color-flow` | `#0f766e` | Flow teal: planned flow on the map, on-plan state, loading excavators, passes |
| `--color-warning` | `#b45309` | Behind plan, idle excavators, queues, single-lane ramps, roads on watch, loads over 110 percent |
| `--color-danger` | `#b91c1c` | Breakdowns, congested roads, loads over 120 percent, failed policy checks |

Soft tints (`-soft`: `#fdefe7`, `#dcefec`, `#fef3e2`, `#fbe4e4`) back pills, the active navigation item and highlighted rows; each was chosen so its own tone reads on it at 4.5 or more. Map-only tones (`--color-road`, `--color-pit`, `--color-bench`, `--color-water`, `--color-coal`) are muted earth colours so the live layer (trucks, flows, badges, congestion) stays the loudest thing on the map, and `--color-chart-neutral` (`#9ca3af`) fills payload bars under 90 percent, never text.

Measured contrast: ink on sand 13.33, ink on white 14.76, muted on white 4.83, muted on the table header tint 4.56, muted-strong on sand 6.83, haul orange on white 5.18, white on haul orange 5.18, teal on white 5.47, amber on white 5.02, red on white 6.47, and pill text on its tint 4.61 (orange), 4.59 (teal), 4.58 (amber) and 5.34 (red). Muted grey on sand is 4.37, below AA, which is why muted grey is used on white only.

## Typography

IBM Plex Sans for interface text, headings, names and map labels; IBM Plex Mono with tabular figures for every number and identifier (tonnes, rates, minutes, payloads, fuel, clock times, truck and ticket ids), so figures line up in tables and stay legible beside the map. Both are bundled through `@fontsource` packages, with no font CDN. Sizes: 12, 13, 14, 16, 20 and 26 px (`--text-xs` to `--text-2xl`); chart labels inside SVG use 12 px too.

## Spacing, radii and elevation

Spacing on a 4 px base: 4, 8, 12, 16, 24, 32 and 48 px (`--space-1` to `--space-7`). Radii: 4 px for inputs, 8 px for buttons and markers, 12 px for panels, full round for pills. Panels sit on a 1 px sand line with a faint shadow (`--shadow-1`); nothing floats higher except the sticky top bar.

## Components

An in-house component set over the tokens, with CSS modules and no UI library:

- `Panel` with a title and optional actions, `KpiTile` with a mono value and a sparkline, `StatusPill` with a dot, `PageHeader` with the synthetic-data badge, `TableScroll` that lets a wide table scroll inside its panel, `EmptyState`, `ErrorState` (copy by error code plus the request id), `Skeleton` (`web/src/components/`)
- The pit map (`web/src/components/pit-map/`), layered as ground (pits with bench contours, hatched dumps, the coal stockpile, water, the workshop), roads (two strokes; single-lane ramps narrower with an amber dashed centre line and square passing bays), overlays (congested roads as a wide amber or red band, planned flow in teal with width by tonnes, occupied ramp segments), site markers with queue badges, trucks or GPS fixes, and finally site labels so queued trucks never hide a name
- Truck markers: loaded is a filled orange circle, empty an orange ring, waiting an amber square, loading or dumping or refuelling a teal ring, down a red square. GPS fixes on the site-feeds map are small ink dots, amber and labelled when a truck is stopped on a haul road, grey inside loading, dumping and fuel areas
- The truck card names the operator and quotes the reason for the truck's last dispatch, with a link to the full reasoning in the decision log
- Charts drawn as plain SVG: the payload histogram with 100, 110 and 120 percent reference lines, dot-and-whisker confidence intervals, sparklines
- Not-found and render-error pages in the same shell, so a wrong link never shows a raw error

## Accessibility rules

- Text contrast meets WCAG AA, tested in code, pill text on its tint included; muted grey on white only
- Status is carried by shape and label as well as colour: trucks change shape when waiting or down, every pill has text, congestion alerts name their level, and every map marker has a title and an accessible name
- Map trucks are keyboard operable (`role="button"`, tab stop, Enter or Space); SVG cannot host an HTML button, so Biome's `useSemanticElements` rule is switched off for that one file only
- Focus is visible everywhere (`--focus-ring`); range sliders and checkboxes take the haul orange accent; motion respects `prefers-reduced-motion` (no truck easing, no skeleton shimmer)
- Layout works from 390 px phones to 1440 px desktops with no horizontal page scroll (checked at 390 px on every page): the side navigation becomes a scrolling top bar, panels stack, wide tables scroll inside their panel, and secondary map labels hide on small screens

## Why it fits

Site offices are bright and the board is read at a distance, so a light ground with strong ink, large mono figures and few saturated colours reads better than a dark dashboard. Orange belongs to the trucks because that is what supervisors track; teal belongs to the plan so a planner can compare flow with traffic on the same map; amber and red are kept for things that need a response.
