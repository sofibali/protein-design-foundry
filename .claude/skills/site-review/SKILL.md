---
name: site-review
description: Review the foundry site for what the checkers cannot see - how a page actually renders, whether a project explains itself, whether a protocol still matches its STAR Methods, and prose creeping back into data files. Use when asked to review, audit or sanity-check the site, after a run of page or data changes, or on a schedule.
---

# Reviewing the site

`check_data.py`, `check_templates.py` and `check_audit.py` verify the data, the
links and the six counts. CI rebuilds and fails on any diff. **None of them
looks at a rendered page**, and CLAUDE.md records what that has cost: in one
day on the live site, summary tags eaten by kramdown, two links dead on a slug
rule, a grid overflowing sideways on a phone, text sitting 24px on top of a
button, four figures unreachable without a mouse, and a dark-theme token
defined in one block and not the other. Every one passed both checkers.

This review is the pass that would have caught them.

## Start here, every time

```
python3 scripts/check_data.py
python3 scripts/check_templates.py
python3 scripts/check_audit.py
python3 scripts/build_pages.py
python3 scripts/build_search_index.py
git status --short
```

If a checker fails, or the rebuild produces a diff, **stop and report that**.
Reviewing a tree that does not build is noise, and a diff here means somebody
committed a generated file that disagrees with its source.

Then read `reference/site-audit.md`. It is the standing picture and the six
ceilings come from it; a review that re-derives it from scratch wastes a turn.

## The five passes

### 1. The rendered page

`file://` and `127.0.0.1` do not work - the browser runs on the
reader's computer, not the host. Push first, poll the live URL with `curl` for a string you just
added, then look:

- `https://sofibali.github.io/protein-design-foundry/` (Jekyll side)
- `.../static/pages/foundry.html`, `blueprint.html`, `workflows.html`,
  `intake.html` (built side)

Three things to check that nothing else can:

**Both themes.** The site carries a manual `data-theme` override as well as
the OS preference, and the two are separate CSS blocks that have already
drifted once. Set `document.documentElement.setAttribute('data-theme','dark')`
and read the computed colours back, rather than trusting that the blocks match.

**Phone width.** Constrain the page's own wrapper and read the layout engine
back. The trap is that a constrained container fires no viewport media
queries, so a block with a breakpoint reports as broken when it is fine. Close
it by walking `document.styleSheets`, taking every `@media` whose max-width is
at or above the width being tested, and re-inserting its rules
unconditionally - about eight lines, and it turns a constrained container into
a simulated viewport.

**Keyboard and disclosure.** Every figure and every `<summary>` reachable
without a mouse, and a visible focus ring on each. The cart tiles are SVG
`<g role=button>`, which get no ring at all in Safari.

### 2. Does each project explain itself

Read every `_projects/*.md` against the skeleton in `site-audit.md` §5.4:
what, why (a falsifiable hypothesis), how, what comes back, what is not
solved. Report which parts are missing and which pages have drifted into a
shape of their own.

**Do not invent a hypothesis.** The claim a campaign is testing is the lead's
to state. Say that it is missing; do not supply a plausible one.

### 3. Protocol against STAR Methods

`reference/protocols/` holds fifteen STAR Methods documents and
`00-citation-audit.md`, whose DOIs were resolved live against Crossref. The
`workflows:` entries in `_data/protocols.yml` hold the steps. **Nothing links
them**, so the two drift silently: a step edited in the data file leaves the
method details describing a protocol that no longer exists.

For each of the fifteen, check that the steps still match the method details,
and report drift per protocol. This is the pass with the least visible
symptoms and the worst consequence, because a method document that is quietly
wrong is worse than none.

### 4. Prose creep

`check_audit.py` gives the count. This pass gives the addresses: which fields
went over, and where each belongs - the page that renders it, or `reference/`.
A field of 28 words or more in `_data/` is prose, and prose in a data file is
not editable as prose, not reviewable as a diff, and arrives on the page as a
wall.

### 5. Numbers and their sources

CLAUDE.md: every figure needs a referent, and vendor figures come from vendor
documentation, published figures from the paper, everything else is modelled
and says so. Spot-check anything that changed since the last review for a
`# Source:` comment, a `note:`, a `(modelled)` marker, or a long form in
`reference/`. A citation belongs in the data file or the front matter, never
inline on a page.

## What not to do

- **Do not fix across lanes.** CLAUDE.md's table says who owns what. A finding
  in another lane is a message to that lane, not an edit.
- **Do not re-raise settled decisions.** Phase 2 crystallography is hidden and
  stays hidden. The cost model and the decisions register are off the public
  site by instruction. Names are dropped and dates kept. `CONTACT` on the
  intake page stays empty until a role address exists. Each of these has been
  asked and answered more than once; asking again is the failure the
  one-front-door rule exists to stop.
- **Do not raise a ceiling** in `scripts/audit-baseline.yml`. Lowering one is
  ordinary work; raising one is a scope decision and belongs to the lead.
- **Do not rewrite working prose into different working prose.** If a page is
  wrong, change the wrong part.

## Reporting

Report in the session, findings first, each one naming the file and the lane
that owns it. Anything that is a standing fact rather than a one-off goes into
`reference/site-audit.md` under a dated heading, so the next review starts
from it instead of rediscovering it.

If the review found nothing, say so plainly and say what was checked. A review
that always finds something is not a review.
