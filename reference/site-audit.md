# Site audit, 2026-12-11

_Five dimensions, asked for in these words: coding practices, visual design,
clarity, protocol detail, and whether a project can be understood. Everything
below is measured against the repository as of `6bb8bcb`, not impression. The
commands are given so any figure can be re-run._

**The headline is not what the brief assumed.** The landing pages are not
long — they are nearly empty. `index.md` is 103 words, `projects/index.md` 78,
`inventory/index.md` 56. The text that feels like too much is held in
`_data/`, rendered into the page by JavaScript at read time, and it is 8,373
words in `protocols.yml` alone. And the protocol detail asked for in point 4
already exists, in full, in `reference/protocols/` — fifteen STAR Methods
files and a citation audit with DOIs verified live against Crossref. That
directory is excluded from the build, so none of it has ever reached a reader.

So the two biggest wins are not writing. They are **publishing work that is
already done** and **moving prose out of data files into pages**.

---

## 1. Coding practices

### 1.1 There are no tests, and the one invariant that matters is unenforced

2,219 lines of Python across five scripts, `build_pages.py` alone 1,093 lines.
No test file exists anywhere in the repository:

```
git ls-files | grep -iE 'test|spec'      # returns nothing
```

`check_data.py` and `check_templates.py` are data validators, not tests of the
code that writes the pages.

The gap that bites: **CI never runs the builder.** `.github/workflows/` runs
the two checkers and stops. The repository tracks five generated files, and
CLAUDE.md states the invariant plainly — "a rebuild that produces no diff
means the generated files match their sources" — but nothing checks it. A
commit that edits `_data/protocols.yml` and forgets to rebuild passes CI,
and the live page then disagrees with the data for as long as nobody notices.

**Fix, and it is four lines:** add `python3 scripts/build_pages.py` followed by
`git diff --exit-code` to the workflow. That converts the convention into a
check, and it is the single highest-value change in this document.

### 1.2 The design tokens are declared eight times

```
static/css/main.css          146 lines   the shared stylesheet
pages/workflows.html         449 lines   inline
pages/intake.html            338 lines   inline
pages/blueprint.html         259 lines   inline
pages/foundry.html           190 lines   inline
pages/tracker.html           102 lines   inline
pages/maps.html               36 lines   inline
static/search.html                       its own copy again
```

1,374 lines of inline CSS against 146 shared. `--accent` is defined in all of
them, and the `prefers-color-scheme:dark` block is written out seven separate
times. CLAUDE.md already lists "a dark-theme token defined in one block and
not the other" among the faults that shipped live while both checkers passed —
that is this, and it will recur.

The built pages are deliberately self-contained, so they cannot simply link
the stylesheet. But `build_pages.py` already inlines `figkit.js` into every
page that asks for it. **The same mechanism should inline one token block**,
from one file, so the palette has a single definition. This is a build change,
not a design change, and nothing on any page would move.

### 1.3 Two tracked directories are invisible by configuration

`_config.yml` excludes `protocols/` and `reference/` with the same reason —
"no front matter yet". Between them they hold 17 protocol documents and 15
other reference files. `reference/` is correctly excluded; it is working
notes. `protocols/` holding two finished protocol documents is a different
case and is covered under point 4 below.

---

## 2. Visual design

### 2.1 There is no design system, there are seven of them

Each built page carries its own stylesheet and its own spacing, type scale and
component shapes. The Jekyll pages use `main.css`, which shares the tokens by
coincidence of copying rather than by reference. Nothing enforces that a card
on the blueprint looks like a card on the landing page.

What is consistent is the drawing: `figkit.js` is shared, which is why the
cart and protocol figures hold together. The lesson is already in the
repository — the parts drawn from a shared kit look like one site, the parts
styled per page do not.

### 2.2 Nothing on the site is drawn except instruments

Fifteen workflow figures and fifteen cart figures, all of hardware. Zero
figures of science. No project page carries a drawing of any kind, which is
the subject of point 5.

### 2.3 What is good, and worth protecting

The contrast work is genuine and documented — `main.css` carries measured
ratios for every token pair and names the one pair that fails and where it is
therefore not used. The focus-ring handling in `foundry.html` records that
SVG `<g role=button>` gets no ring in Safari and fixes it. The print rule that
expands `<details>` before printing exists because these pages get printed for
meetings. This is better than most sites of this size, and none of it should
be lost in any restyle.

---

## 3. Clarity of the site

### 3.1 Every built page is blank without JavaScript

Visible words in the served HTML, with script, style and SVG stripped:

| Page | Words |
|---|---|
| `static/pages/foundry.html` | 28 |
| `static/pages/blueprint.html` | 39 |
| `static/pages/workflows.html` | 70 |
| `static/pages/intake.html` | 449 |

The landing page is 54 KB and contains twenty-eight words of text. Everything
a reader sees — the title, the lede, every campaign card, every blueprint
panel — is written into the DOM at read time from an inlined JSON blob. There
is **no `<noscript>` anywhere in the repository**.

Three consequences, in order of how much they cost:

1. **A link to this site is a blank page to anything that does not run
   JavaScript.** That includes most link unfurlers, several corporate mail
   gateways, and reader modes. The `og:` card added on 2026-12-11 is currently
   the only thing a Slack paste can see.
2. **Search engines index almost nothing.** Google executes JS but
   inconsistently and late; everything else does not.
3. **The site's own search index is built separately** by
   `build_search_index.py` precisely because the pages cannot be read, which
   is a workaround for this rather than a feature.

This is the most serious finding in the audit and it is invisible from inside
a browser with JavaScript on, which is why it has survived.

**The cheap fix is not a rewrite.** `build_pages.py` already has the data in
hand at build time. Emitting the first screen of each page as real HTML — the
title, the lede, the card headings — and letting JS take over from there,
would turn a 28-word page into a readable one without changing the
architecture.

### 3.2 The text is in the wrong place, which is why it feels long

| File | Prose words |
|---|---|
| `_data/consumables.yml` | 13,754 |
| `_data/protocols.yml` | 8,373 |
| `_data/gates.yml` | 2,714 |
| `_data/stages.yml` | 2,069 |
| `_data/instruments.yml` | 1,735 (generated) |
| `_data/programmes.yml` | 619 |

Against that, the five Jekyll pages a visitor actually lands on total **748
words between them**.

Forty-four fields in `protocols.yml` run over 28 words. The longest single
`spec` value is **117 words in one YAML string**. Twenty fields in
`stages.yml` are over 28 words, the longest 65. These are paragraphs living in
a data file, which means they are not editable as prose, not reviewable as a
diff, and they arrive on the page as a wall because nothing in a data file
suggests where a break belongs.

**The rule worth adopting:** a data file holds values, a page holds prose.
Anything over about 25 words is prose. That is roughly sixty fields to move,
and most of them belong on the page that renders them or in `reference/`.

### 3.3 `capabilities/index.md` is the one genuinely long landing page

511 words, five times the next. It is also the page that answers "could my
thing run here", so length is defensible — but it is the one page where the
brief's complaint lands squarely.

---

## 4. Protocol detail: the work exists and is not published

### 4.1 What is already written

`reference/protocols/` contains, today:

- **Fifteen STAR Methods documents**, one per workflow (`4.1`–`4.14`, `CF2H`),
  each in proper five-section STAR format: key resources table, resource
  availability, experimental model and subject details, method details,
  quantification and statistical analysis.
- **`00-citation-audit.md`**, 26 KB, which states its verification standard
  and holds to it: every DOI resolved live against the Crossref REST API on
  2026-11-23, every PMC/PubMed id against the NCBI converter, nothing cited
  from memory. It separates protocol source from component source, and labels
  candidate citations as candidates rather than adopting them silently.
- **`99-inventory.md`**, the consolidated first pass.

This is exactly what point 4 of the brief asks for. It is in a directory
`_config.yml` excludes from the build.

### 4.2 Why none of it reaches a reader

`_data/protocols.yml` carries **zero** citation keys:

```
grep -cE '^\s*(cite|citation|doi|source|reference):' _data/protocols.yml   # 0
```

A workflow entry has 24 keys — `id`, `name`, `steps`, `gates`, `time`,
`cost`, `scale` and so on — and not one of them is for a method or a
reference. A step has five: `step`, `at`, `deck`, `hand`, `t`. So there is no
field for the audit to connect to, and no slot on the rendered panel for it to
appear in.

### 4.3 What the fix actually is

Not research. A data-model change plus a render, in three parts:

1. **Add `cites:` to each workflow in `protocols.yml`**, a list of DOIs with a
   one-line role each, taken from the citation audit. The audit already
   separates "this protocol derives from" from "this reagent is"; keep those
   as two keys rather than one list, because collapsing them is exactly the
   error the audit was written to avoid.
2. **Publish the STAR Methods.** Either move `reference/protocols/*.md` into a
   built collection with front matter, or have `build_pages.py` attach each
   one to its workflow panel behind a disclosure. The second fits the site's
   "shut by default" habit better and adds no new page.
3. **Have `check_data.py` hold `cites:` against the audit**, the way it
   already holds `programme:` against `programmes.yml`, so a protocol cannot
   gain a citation that the audit has not verified.

**Lane note:** `workflows:` in `protocols.yml` belongs to the schematics lane.
This is a message to that lane, not a change to make from outside it.

---

## 5. Understanding a project

### 5.1 There is no shared skeleton

| Project | Words | Its own headings |
|---|---|---|
| `g4fp` | 618 | What the design side proposes; The part that is not solved |
| `crystallography` | 533 | Where the time goes; Drop volume is a throughput decision; The three things that are not solved |
| `parp14-binders` | 444 | What the run costs; The constraint nobody expects; Why arraying is the real problem |
| `md1-thermal` | 312 | Why the second arm matters; One domain, then the family |
| `maryl-substrates` | 290 | Why it belongs on the deck |

Five pages, five different shapes. Each is well written on its own terms and
none can be compared with another. A reader who has understood one has learned
nothing about how to read the next.

### 5.2 Nothing states a hypothesis

No project carries a `hypothesis:` key, and none of the bodies states one as a
claim that could be wrong. The closest any page comes is `g4fp`'s "the part
that is not solved", which is an admission rather than a hypothesis.

The front matter available today is `title`, `summary`, `programme`, `status`,
`lead`, `scale`, `exercises`, `tests`, `open`. `_layouts/project.html` renders
them in that order, then the body, then `open`. **`scale:` is missing from
`g4fp`** and present on the other four.

### 5.3 Nothing is drawn

Not one project page carries a figure. The site has thirty hardware drawings
and zero drawings of science. The brief asks for two per project — a
schematic of the hypothesis and a schematic of the execution — and neither
exists for any project.

This is the largest single piece of work in this audit and the one most worth
doing. It is also the one with a ready mechanism: `figkit.js` is a shared
drawing kit that already produces consistent figures across four pages, and
`scripts/make_mark.py` has just established the pattern of a generator that
writes an SVG into a page between markers.

### 5.4 The skeleton worth adopting

Front matter gains `hypothesis:` (one sentence, falsifiable), `outputs:` (what
comes back, as a list), and `figures:` (two keys naming the hypothesis and
execution drawings). The layout renders a fixed order:

> **What** — the existing `summary`
> **Why** — the hypothesis, as a claim
> **How** — the execution schematic, with `exercises` beneath it
> **What comes back** — `outputs`, with `tests` beneath it
> **What is not solved** — the existing `open`

The body then holds only what is specific to that project, which is where the
good writing already is. `check_data.py` holds the new keys the way it holds
the old ones, so a project cannot ship without a hypothesis.

---

## What I would do first

Ordered by value over effort, not by the numbering above.

1. **Add the builder to CI** (1.1). Four lines, closes a real hole.
2. **Server-render the first screen** of each built page (3.1). The site is
   currently unreadable to anything without JS, including most things that
   preview a link.
3. **Publish the STAR Methods and wire up `cites:`** (4.3). The work is done;
   this is plumbing. Schematics lane's call.
4. **Give projects one skeleton with a hypothesis** (5.4). Cheap, and it makes
   five pages comparable.
5. **Move prose out of the data files** (3.2). About sixty fields. Tedious,
   high value, and it is what the brief's "too much text" is actually about.
6. **One token block, inlined from one file** (1.2). Prevents a class of bug
   that has already shipped once.
7. **Draw the projects** (5.3). The biggest piece, and the one a reader would
   notice first.

Nothing here has been changed. This file is a survey, and the three lanes own
different parts of it.
