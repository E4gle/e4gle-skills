---
name: md-to-pdf
description: >-
  Convert a Markdown file into a polished, presentable HTML document and PDF —
  a print-ready, leadership-grade artifact you can share or hand off. Use this
  whenever someone wants a Markdown doc (report, roadmap, spec, proposal,
  brief, meeting notes, analysis) turned into something shareable, presentable,
  printable, or "nice-looking" — phrasings like "make this md presentable",
  "turn this into a PDF", "make a polished/shareable version of this doc",
  "export this report to PDF", "I need to send this to a client/exec", or
  "generate a deck/handout from this markdown". Prefer this over hand-writing
  HTML each time: it applies a consistent, professionally-designed theme and
  renders to PDF deterministically. Triggers even when the user names a PDF or
  "presentable document" without saying "markdown", as long as the source is a
  .md file.
---

# md-to-pdf

Turn a Markdown file into a refined HTML document and a print-ready PDF, using a
bundled theme grounded in real design-system practice (IBM Carbon, Stripe,
Notion). The goal: a document that looks deliberately *designed* and credible to
a leadership/client audience — not a default Markdown export.

## When to use

Any time the deliverable is "a Markdown file, but make it look good and
shareable." Reports, roadmaps, specs, proposals, briefs, analyses, meeting
recaps. If the user wants a PDF or a "presentable" / "polished" / "shareable"
version of something that exists as `.md`, this is the tool.

## How it works

One script does the whole pipeline deterministically:

```
markdown ──(pandoc)──▶ HTML fragment ──(theme.css)──▶ styled .html ──(headless Chrome)──▶ .pdf ──▶ verify
```

The design is **not** re-invented per run — it lives in `assets/theme.css`, so
every document comes out consistent. Your job is to run the script, then **look
at the result and refine**, not to hand-author HTML.

## Process

1. **Run the script** on the source Markdown:

   ```bash
   python md-to-pdf/scripts/md_to_pdf.py path/to/doc.md
   ```

   Outputs `doc.html` and `doc.pdf` next to the source. Useful flags:
   - `--accent "#1d4ed8"` — set the brand accent color (the one hue that
     carries the document: masthead rule, callout borders, links). Pick
     something credible; avoid cliché purple-on-white.
   - `--title "Q3 Review"` — overrides the `<title>` (defaults to the first H1).
   - `--page a4` — A4 instead of US Letter.
   - `--html-only` — skip the PDF (e.g., if Chrome isn't available).
   - `--out /path/report.pdf` — explicit PDF path.

2. **Verify the result.** The script reports the page count and file size. Open
   the PDF (or screenshot the HTML with headless Chrome) and actually look at
   it before declaring done — check that tables aren't overflowing, headings
   break sensibly across pages, and the accent reads well. This matters;
   `superpowers:verification-before-completion` applies.

   Quick screenshot check:
   ```bash
   "<chrome>" --headless --disable-gpu --screenshot=/tmp/preview.png \
     --window-size=1100,1600 --virtual-time-budget=8000 doc.html
   ```

3. **Refine if needed.** Most adjustments are either the source Markdown
   (structure, wording, splitting a giant table) or a one-line theme tweak.
   Re-run the script after any change — it's fast.

## Making the source Markdown render well

The theme rewards well-structured Markdown. Guidance worth following — and worth
telling the user if their source is messy:

- **First `# H1` becomes the document title** (with an accent masthead rule).
  The paragraph right after it reads as a lede — make it `*italic*` for a
  subtitle feel.
- **Use `>` blockquotes for callouts** — they render as a left-accent-bordered
  panel. Great for a "retarget note", a key caveat, or an executive takeaway.
  One or two per page maximum; overuse kills the effect.
- **Tables are first-class** — headers render as uppercase small-caps labels,
  rows get clean separators, and the header **repeats on every page** of a long
  table. Keep columns lean; very wide tables (6+ text-heavy columns) get cramped
  on portrait Letter — consider `--page a4`, fewer columns, or splitting.
- **Fenced code blocks** render on a dark panel; inline `code` gets a subtle
  chip. Don't put 200-char lines in code blocks — they force horizontal scroll
  that clips in PDF.
- **`---` horizontal rules** separate major sections cleanly.

## Customizing the look

- **Accent color** is the main lever — `--accent`. It threads through the
  masthead rule, callout borders, links, and `strong` emphasis.
- **Deeper changes** (fonts, type scale, table style) live in
  `assets/theme.css`, which is heavily commented. The theme already encodes the
  research: a 12/14/16/20/24/30/40 type scale, body `line-height: 1.5`, ~65ch
  measure on prose, a 3-tier text-color hierarchy, and **background-alternation
  instead of shadows** (shadows render poorly in PDF). Read
  `references/design-notes.md` before changing these — the values are
  deliberate, not arbitrary.
- Keep to **≤2 typefaces** and **one accent**. The fastest way to make a
  document look generic is to add a second accent color or a third font.

## Dependencies

- **pandoc** (`brew install pandoc`) — Markdown → HTML.
- **Google Chrome / Chromium** — HTML → PDF (headless). The script auto-detects
  it on macOS/Linux; set `CHROME_PATH` to override. If Chrome is missing, run
  with `--html-only` and the user can Print-to-PDF from a browser.

## Reference files

| File | When to read |
|------|--------------|
| `assets/theme.css` | Before changing fonts, colors, spacing, or table style — it's commented with the rationale. |
| `references/design-notes.md` | The grounded design principles (type scale, measure, color, hierarchy, print CSS) behind the theme. Read when deciding *whether* a tweak is a good idea. |
| `scripts/md_to_pdf.py` | The pipeline. Read if a render fails or you need to extend behavior (e.g., new flag). |
