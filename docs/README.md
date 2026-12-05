# Documentation index

Start here, then open only what the task needs. Historical material lives in
`docs/archive/` and is deliberately excluded from the default AI context.

## AI / agent entry points

| File | Use |
|---|---|
| [`AGENTS.md`](../AGENTS.md) | Single source of truth: commands, conventions, repo map |
| [`CLAUDE.md`](../CLAUDE.md) | Thin pointer to `AGENTS.md` |

## Current docs

| Doc | Covers | Read when |
|---|---|---|
| [`README.md`](../README.md) | Product overview, install, downloads | onboarding, features |
| [`ARCHITECTURE.md`](../ARCHITECTURE.md) | Layers, seams, domain model | changing structure |
| [`VISION.md`](../VISION.md) | Product vision and principles | product decisions |
| [`FEATURES.md`](FEATURES.md) | Feature catalog | checking coverage |
| [`DEV_PROCESS.md`](DEV_PROCESS.md) | Workflow, gates, coding rules | writing code |
| [`AUDIT_PROCESS.md`](AUDIT_PROCESS.md) | Audit methodology | auditing |
| [`RELEASE_PROCESS.md`](RELEASE_PROCESS.md) | Release checklist | releasing |
| [`BUILD_MACOS.md`](BUILD_MACOS.md) | macOS `.app` build, signing | packaging / macOS |
| [`REBUILD_PLAN.md`](REBUILD_PLAN.md) | v2 rebuild decisions and status | planning / scope |
| [`THEMES.md`](THEMES.md) | Theme plugin API | themes / UI |
| [`COMPETITORS.md`](COMPETITORS.md) | Competitive landscape | positioning |
| [`PERF_BASELINE.md`](PERF_BASELINE.md) | Performance baseline | perf work |
| [`ICON_DESIGN_BRIEF.md`](ICON_DESIGN_BRIEF.md), [`ICON_PACK_SPEC.md`](ICON_PACK_SPEC.md) | Historical icon briefs (superseded by HeroIcons) | icon history |
| [`connection_troubleshooting.md`](connection_troubleshooting.md) | Connection issues | support |
| [`bugs.md`](bugs.md) | Work log | bug history |
| [`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md) | Licenses | legal |
| [`CHANGELOG.md`](../CHANGELOG.md) | 3.1 full notes + 3.0/2.x index | release / history |
| [`ROADMAP.md`](../ROADMAP.md) | Compact roadmap | planning |
| [`FEATURES_BACKLOG.md`](../FEATURES_BACKLOG.md) | Compact backlog + open items | picking work |

## Archived (read only when a current doc links here)

- [`archive/README.md`](archive/README.md) — index with sizes and SHA-256.
- `archive/audits/` — historical audit reports.
- `archive/reports/` — UX/UI consolidation reports.
- `archive/notes/` — first-run issues, raw AI dumps, ideas.
- `archive/legacy/*.full.md` — full `CHANGELOG` / `ROADMAP` / `FEATURES_BACKLOG`,
  frozen at v3.1.2.

## Documentation tooling

| Task | Command |
|---|---|
| Context snapshot (repomix) | `bun run context` (lean: compressed, no tests; ≈183k tokens) |
| Full context snapshot | `bun run context:full` (all files, uncompressed; ≈660k tokens) |
| Structural search (ast-grep) | `bun run search -- -p '<pattern>' -l python` |
| Project rule scan | `bun run scan` |
| Outline / slice a doc | `bun run docs:slice -- <file> --list` |
| Compact Markdown tables | `bun run docs:tables -- docs/*.md --write` |
| SHA-256 duplicate check | `bun run docs:dupes` |
| Preview / apply archive moves | `bun run docs:archive:dry` / `bun run docs:archive` |
