# Design notes — why the theme is the way it is

These are the principles baked into `assets/theme.css`. They're grounded in
production design systems (IBM Carbon, Stripe, Notion) and typography research,
sourced via the user's CandleKeep library. Read this before changing the theme —
the values are deliberate. The overarching test: **a document should look
engineered and credible to a leadership/client audience, not auto-generated.**

## Typography

- **Type scale — pick only from `12 / 14 / 16 / 20 / 24 / 30 / 36 / 40px`.** Don't
  invent in-between sizes. The theme uses 12 (caption/metadata), 14 (table body),
  16 (body), 18 (h4), 22 (h3), 28 (h2), 40 (h1).
- **≤ 2 typefaces.** Theme default: Fraunces (display serif, h1/h2) + Inter (body)
  + IBM Plex Mono (code). A single-font system (Inter throughout) is also valid
  and more neutral/technical. A third font is the fastest route to "generic."
- **Line-height by size:** body (14–18px) `1.5`; subheads (20–30px) `1.3–1.4`;
  headlines (36px+) `1.0–1.15`; captions (12px) `1.6–1.75`.
- **Measure (line length):** constrain prose to **~65ch** (`max-width: 68ch` on
  `p`/`li`). Tables and code may exceed this — dense data tolerates 80–100 cpl.
- **Weights:** body 400, labels/headings 600, titles 600–700. Never below 400 for
  visible text (light weights go illegible at small sizes). Counter-intuitive
  exception: at *display* sizes (36px+), a light/regular weight reads as
  *confident* — Stripe uses weight 300 headlines deliberately.
- **Letter-spacing:** large headings `-0.01em` to `-0.03em`; ALL-CAPS labels
  `+0.05em`; body default. The positive tracking on small uppercase table headers
  is what makes data look "engineered."

## Color

- **One accent + neutral greys + semantic colors.** The accent (1 hue) carries
  links, the masthead rule, and callout borders. Greys are warm-tinted (paper
  feel). Semantic = success/warning/error, each used sparingly.
- **Text contrast / hierarchy (3 tiers):** primary `#1a1d24` (titles, weight
  700), secondary `#5c636b` (weight 400), tertiary `#868d96` (captions). On
  paper, body text slightly lifted off pure black (`#33373d`) reads better than
  `#000`.
- **Semantic color is never the *only* signal.** ~8% of men have color-vision
  deficiency, and print may not reproduce hue reliably — always pair a colored
  cell with a label or icon (✓, P0, "Critical").
- **Accent borders beat boxes.** A `4px` left border on a callout/blockquote
  reads as deliberate; a full colored box reads as noisy. One or two per page.

## Hierarchy & spacing

- **Spacing scale:** `4 / 8 / 12 / 16 / 24 / 32 / 48 / 64px`. 16 = internal
  padding, 32 = between sections, 48–64 = between major parts.
- **Section-heading rhythm:** `margin-top` should be ~2–3× `margin-bottom`, so a
  heading visibly belongs to what *follows* it (theme: h2 = 48 top / 16 bottom).
  This single rule is the clearest "crafted vs. generated" tell.
- **Controlled density (Stripe principle):** dense data, generous chrome. Tables
  can be tight internally (10–12px cell padding) as long as they sit inside
  generous section margins.
- **Separation without borders:** prefer background-alternation (`#fff` vs
  `#f6f5f3`) and whitespace over lines and shadows. **Shadows render poorly in
  PDF** — the theme avoids them entirely on content containers.

## Tables

- Header row: `12px`, uppercase, weight 600, `0.05em` tracking, muted grey, on a
  light surface fill. Signals "structured data," not prose.
- Body rows: `14px`, `10–12px` padding, **one** separator mechanism
  (border-bottom *or* zebra, never both). Theme uses a `1px` whisper border.
- `thead { display: table-header-group; }` makes the **header repeat on every
  page** of a multi-page table — essential for long tables in PDF.
- `tr { break-inside: avoid; }` stops a row from splitting across a page break.

## Print CSS (the HTML→PDF mechanics)

- `@page { size: Letter; margin: 14mm 13mm; }` — page size + margins. A4 via the
  `--page a4` override.
- `print-color-adjust: exact` (+ `-webkit-` prefix) — **without this, Chrome
  drops background colors and accent fills when printing.** Critical.
- `break-inside: avoid` on rows, blockquotes, `pre`, images — keep blocks whole.
- `break-after: avoid` on headings — don't strand a heading at the bottom of a
  page.
- Fonts load via Google Fonts `@import`; Chrome fetches them at render time and
  **bakes them into the PDF**, so the PDF is self-contained even though the HTML
  references remote fonts. `--virtual-time-budget` gives them time to load before
  printing. Fallback font stacks keep the raw HTML readable offline.
- Slightly smaller type in `@media print` (body ~11px, tables ~10px) fits more
  on the page without hurting print legibility (print has no backlight).

## Source: CandleKeep

Grounded in *UI/UX Design Principles for AI Agents* (type scale, line-height,
measure, spacing, table specs, 3-tier hierarchy) and *Awesome Design.md* (IBM
Carbon / Stripe / Notion real-world values; the "dense data, generous chrome"
and light-weight-headline principles).
