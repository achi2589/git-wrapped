# git-wrapped

**Turn any local Git repository into a gorgeous, shareable Year-in-Code HTML report in 1 second. Zero dependencies. 100% offline.**

[English](./README_EN.md) | [简体中文](./README.md)

![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue)
![Zero Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen)
![Offline](https://img.shields.io/badge/privacy-100%25%20offline-purple)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

<!-- Want a preview? Save a screenshot as assets/preview.png, then uncomment the line below. -->
<!-- ![git-wrapped annual report preview](./assets/preview.png) -->

## What it is

A single zero-dependency Python script (standard library only) that reads your local `git log`, analyzes it fully offline, and outputs a screenshot-ready annual coding summary. No network, no GitHub OAuth — it works on private or intranet repositories too.

## Features

- **Bilingual (中文 / EN)**: Reports are generated in **Chinese by default**; pass `--lang en` for English. Every label, month, weekday, and tooltip is localized.
- **Redesigned visuals**: Terminal-meets-editorial look — monospace display type, serif persona copy, acid-lime palette, staggered reveal and count-up animations. Responsive, and prints cleanly to PDF.
- **Contribution heatmap**: GitHub-style 52-week × 7-day grid where color intensity maps to daily commit volume.
- **Developer persona**: Auto-detects your rhythm from commit timing — Night Owl Architect / Weekend Warrior / Early Bird Builder / Steady Shipper.
- **Core metrics**: Total commits, net lines, lines added/removed, active days, commits per active day, longest streak, busiest month, and after-5 Fridays.
- **Charts**: Monthly rhythm, hour-of-day (0–23) distribution, top file types, most-edited files, and top contributors.

## Quick start

From this repo's directory, analyze any local Git repository:

```bash
# Chinese report (default)
python git_wrapped.py /path/to/repo --year 2026 -o report.html

# English report
python git_wrapped.py /path/to/repo --year 2026 --lang en -o report-en.html

# Run in place inside any repo (defaults to current dir)
cd /path/to/repo && python /path/to/git-wrapped/git_wrapped.py

# Only your own commits
python git_wrapped.py /path/to/repo --author "Your Name"
```

Open the generated HTML in a browser to view it, screenshot it, or export it with `Ctrl/Cmd + P`.

## Command-line options

| Flag | Description | Default |
| --- | --- | --- |
| `repo` | Path to a local Git repository (positional) | current dir |
| `--year` | Target year | current year |
| `--lang` | Report language: `zh` (中文) or `en` | `zh` |
| `--author` | Filter commits by author name/email | none |
| `-o, --output` | Output HTML file path | `git-wrapped-<year>.html` |

## Report contents & how metrics are computed

Everything comes from the target repo's `git log` for the chosen year (and optional `--author` filter); nothing external is used:

- **Total commits**: number of matching commits.
- **Lines added / removed**: summed from `git log --numstat` per commit. Binary or unmeasurable files count as 0.
- **Net lines**: added − removed.
- **Active days**: distinct calendar days that have commits.
- **Avg per active day**: total commits ÷ active days (1 decimal).
- **Longest streak**: the longest run of consecutive days with commits.
- **Busiest month / Monthly rhythm**: grouped by the month a commit occurred in.
- **Hour-of-day / heatmap**: bucketed by each commit's **authored time (with its own timezone)**. For cross-timezone teams this shows the local time at commit, not your viewing timezone.
- **Top file types / most-edited files / contributors**: ranked by number of edits, taking the top N for each.

## Running the tests

```bash
python test_git_wrapped.py
```

The standard-library test suite covers Git history parsing, year filtering, streaks, personas, bilingual rendering, the contribution heatmap, HTML escaping, empty reports, and CLI options.

## Privacy

The script only runs `git log` locally. It is fully offline, makes no network requests, and never uploads code or commit metadata.

## Origin & Credit

This project is derived from [chanceline-max/git-wrapped](https://github.com/chanceline-max/git-wrapped) (MIT). Main changes: bilingual output (Chinese by default), a redesigned visual, a new contribution heatmap, and extra annual metrics. The `LICENSE` retains both the upstream and this repository's copyright notices.

## License

This repository is distributed under the [MIT](./LICENSE) license, keeping the upstream copyright notice and permission text intact (MIT requires that the original copyright and license notice be included in redistributed copies).
