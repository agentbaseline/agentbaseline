# Changelog

Every change to a control is recorded here, dated and attributed. Format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

Identifier rules are in [VERSIONING.md](VERSIONING.md): superseded, never renumbered,
never reused.

## [Unreleased]

### Added
- *Secure Business Agents: A Reference Architecture*, version 1 (21 December 2026), a third
  paper, on the agents a business runs in its own systems of record — CRM, ERP, HRIS, mail.
  Its source is `secure-business-agents/secure-business-agents.md`; its PDF is
  `/secure-business-agents.pdf`, 24 pages, listed under Artifacts after the software
  factory's. Its page, `/reference-architecture/secure-business-agents`, shows the paper's
  four security boundaries, its four maturity levels, Levels 0 to 3, and its six authors. The
  paper's three figures are redrawn in this repository's own figure system and held to
  `bin/check-figure`'s eleven geometry rules at print and at phone widths. Every author is
  confirmed in `secure-business-agents/contributors.yaml`; the consent gate refuses to print a
  cover otherwise. Comments go through an issue form of its own, which applies the
  `secure-business-agents` label. *(2026-12-21, Nick Tassone, Keycard)*
- *The Secure Software Factory: A Reference Architecture*, version 1 (13 October 2026), a
  second paper that applies the baseline to AI agents that write and ship code. Its source is
  `software-factory/software-factory.md`; its PDF is `/software-factory.pdf`, listed under
  Artifacts after the baseline's. Its page, `/reference-architecture`, shows the paper's four
  security boundaries in a drawing of its own, its three levels of autonomy with the paper's
  Figures 3 to 5, and its eight authors. Every page's utility bar links it, marked New until
  27 October; the homepage names it under the tenets and again in a section after the white
  paper. Comments go through an issue form that applies the
  `software-factory` label; CONTRIBUTING says how. *(2026-10-13, Matthew Creager, Keycard)*
- The community Slack is linked from the utility bar on every page and, on the homepage,
  from the review section, with the invite address in one place in `hugo.toml`.
  CONTRIBUTING and GOVERNANCE say what belongs in Slack and what belongs in an issue, and
  the vendored Phosphor icons carry their MIT notice. *(2026-09-21)*
- The brand assets are downloadable from the site — the wordmark as SVG and PNG, each for
  light and for dark grounds, the icon, and the animated wordmark for dark grounds. They are listed under Artifacts on every page, and on the
  homepage the wordmark's own right-click menu offers the same set plus copy-as-SVG. They
  are served under an `agent-baseline-` prefix, which is also what they save as: Vercel
  names a same-origin download after the served file, not the `download` attribute.
  `bin/build-brand` now writes the wordmark as real outlines, so it no longer needs the
  Figtree face to render. *(2026-09-18)*

### Changed
- `/reference-architecture` is a series rather than a single paper. It is now an index, and
  each paper has a child path: the software factory moves to
  `/reference-architecture/software-factory`, and the business agents paper sits beside it.
  Nothing redirects the old path — the index that now lives there is the point — so a link to
  it lands one click short of the software factory until it is repointed. The papers are
  listed in `params.refarchs.order` in `hugo.toml`, and the CI figure loop,
  `bin/check-figure`'s boxed-figure gate and `bin/sync-figure-partial` all read that list, so
  a fourth paper is a configuration change. Each page's prose moved into its own content front
  matter, so the two papers no longer share one hardcoded voice. Every page's utility bar
  links the index, named for the series and marked New until 4 January; the homepage's first
  screen names the newest paper only. *(2026-12-21, Nick Tassone, Keycard)*
- Comment on v1.0-draft closed on 30 September 2026, so the bar no longer shows a deadline,
  the pages' descriptions no longer ask for comment, and the homepage's review section says
  where the comments went: the issues. *(2026-10-13, Matthew Creager, Keycard)*
- The catalogue is rebuilt from Appendix A of the paper as it landed in this repository —
  the appendix declares itself the canonical naming and requirement set, and the body prose
  now agrees with it. 35 controls across the six outcomes: `CON` narrows to 4 controls,
  `AUT` grows to 9, `OBS` to 6, `VAL` becomes 4, and `RES` gains rug-pull protection
  (`RES-05`). Several identifiers were realigned in the process, which is permitted while
  every control is `draft`; the never-renumber promise binds at the v1.0 freeze. This closes
  the paper/Appendix A divergence previously listed under Known issues. *(2026-07-30)*
- Control identifiers are now **prefix-free** — `DIS-01`, not `ACP-DIS-01`. No project name
  appears inside an identifier. See [ADR-0001](docs/decisions/0001-prefix-free-control-ids.md).
  *(2026-07-27)*
