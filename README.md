# e4gle-skills

A small, growing collection of open-source **agent skills** — self-contained
capabilities you can drop into Claude Code (or any agent that follows the
[skills convention](https://docs.claude.com/en/docs/claude-code/skills)) and
reuse across projects.

Each skill is a single directory with a `SKILL.md` entry point and whatever
scripts, assets, and references it needs. Skills are loaded on demand: the
agent reads `SKILL.md`, follows the process, and pulls in supporting files only
when required. Nothing is framework-specific — the scripts also run as plain
CLIs on their own.

Maintained by [E4gle](https://igalmalisov.com).

## Skills

| Skill | What it does |
|-------|--------------|
| [`md-to-pdf`](./md-to-pdf) | Turn a Markdown file into a polished, leadership-grade HTML document and a print-ready PDF, using a bundled design-system theme. |

## Using a skill

**As a Claude Code skill** — copy (or symlink) the skill directory into your
skills folder:

```bash
git clone https://github.com/E4gle/e4gle-skills.git
cp -R e4gle-skills/md-to-pdf ~/.claude/skills/md-to-pdf
```

Claude Code discovers it automatically; the skill activates when a request
matches its trigger.

**Standalone** — every skill's script runs on its own, no agent required:

```bash
python e4gle-skills/md-to-pdf/scripts/md_to_pdf.py report.md
```

## md-to-pdf

Converts a Markdown file into a refined `.html` and a print-ready `.pdf`. The
design isn't re-invented per run — it lives in `assets/theme.css`, a print-first
theme grounded in real design-system practice (IBM Carbon, Stripe, Notion), so
every document comes out consistent.

**Prerequisites:** [`pandoc`](https://pandoc.org/installing.html) (Markdown →
HTML) and Google Chrome / Chromium (HTML → PDF).

```bash
# basic
python md-to-pdf/scripts/md_to_pdf.py doc.md          # → doc.html + doc.pdf

# common flags
python md-to-pdf/scripts/md_to_pdf.py doc.md \
  --accent "#1d4ed8" \      # brand accent color (masthead, links, callouts)
  --title  "Q3 Review" \    # override the document <title>
  --page   a4               # A4 instead of US Letter

python md-to-pdf/scripts/md_to_pdf.py doc.md --html-only   # skip the PDF
python md-to-pdf/scripts/md_to_pdf.py doc.md --out /tmp/report.pdf
```

See [`md-to-pdf/SKILL.md`](./md-to-pdf/SKILL.md) for the full process and
[`md-to-pdf/references/design-notes.md`](./md-to-pdf/references/design-notes.md)
for the design rationale.

## Repository layout

```
e4gle-skills/
├── README.md
├── LICENSE
└── <skill-name>/
    ├── SKILL.md        # entry point: trigger + process
    ├── scripts/        # the deterministic, runnable part
    ├── assets/         # themes, templates, static files
    ├── references/     # design notes, deeper docs (read on demand)
    └── evals/          # example prompts the skill should satisfy
```

## Contributing

Issues and PRs welcome. A new skill is just a new top-level directory with a
`SKILL.md` and whatever it needs to do its job. Keep each skill self-contained
and runnable on its own.

## License

[MIT](./LICENSE) © Igal Malisov (E4gle)
