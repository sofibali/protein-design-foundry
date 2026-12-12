# Working in this repository

Several Claude sessions work here at once, in **one checkout with one git
index**. That is the whole reason this file exists. On 2026-11-23 three
sessions produced sixteen commits in twenty-five minutes and four of them
carried other sessions' work under the wrong message. Nothing was lost, but
the history stopped being able to say who changed what or why.

Two rules carry most of the weight, and both are conventions rather than
anything git enforces: **name the paths you own before you write them**, and
**only the main session talks to Sofia**. The rest of this file is the detail
of those two and the backstops for when someone forgets.

## Before you start: say what you own

The two boundaries that held that day were the two agreed **in words, before
anyone started typing**. Neither was enforceable by git and both survived.
Everything that went wrong went wrong where no owner had been named.

So: name the paths you are about to write, to whoever else is working, before
you write them. That is the mechanism. Everything below is a backstop for
when someone forgets.

| Lane | Owns |
|---|---|
| Jekyll layer | `_instruments/`, `_layouts/`, `_includes/`, `index.md`, `*/index.md`, `scripts/check_data.py`, `pages/intake.html` |
| Device set | `pages/blueprint.html`, `_data/stages.yml`, and `racs:` + `cart_groups:` in `_data/protocols.yml` |
| Schematics | `pages/workflows.html`, and `workflows:` in `_data/protocols.yml` |

`_data/protocols.yml` is shared **by section, not by path**, so no path rule
can express it. Check the comment above the section before editing it.

Two files have no owner and everyone has a reason to want them.
`scripts/build_pages.py` is shared by region, like `protocols.yml`: the
cart and group validation belongs to the device-set lane, the workflow-steps
validation and `boolkeys()` to the schematics lane. `README.md` is genuinely
co-written. Ask before editing either.

## Sessions: one front door

**A side session never puts a question to Sofia.** It sends it to the front
door — the session she is actually working in — which collects every lane's
questions and puts them to her once, in one place, with the options side by
side.

**The front door is named in your brief. It is not necessarily your parent.**
Send questions straight there. A chain of "ask whoever started you" gives the
deepest lane the longest route and the most places to stall, and a link in it
may be idle. If your brief did not name a front door, ask your parent who it
is before you need one; a parent that is itself a side session forwards
upward at once rather than holding the question.

**This covers the wrap-up box, not just messages.** A question with buttons
at the end of your turn renders in her view of your chat, so a tool putting
it there does not make it something other than asking her directly. In a side
session the wrap-up carries a recap and nothing else: no question, no
buttons.

**It governs what you initiate, not what she starts.** If Sofia writes to you
in your own chat, answer her there — declining to answer your own user and
sending her to another session is not the rule and would be worse than the
problem. Then tell the front door what she said, so it is not learned
secondhand later.

This is the rule that matters most, and it is not about tidiness. On
2026-11-23 the same question — whether the cost model should come off the
public site — reached her from three sessions separately, after she had
already answered it in the main chat. Two of those sessions then spent a turn
each withdrawing it. The cost of a side session asking directly is not one
message; it is her having to hold what she told chat #2 while reading chat #4.

So:

- **A question that only Sofia can answer ends your run.** Send it to the
  session that started you, say what you did and did not finish, and stop. Do
  not idle with a question open, and do not start something else to fill the
  time — that is how a lane drifts into another lane's files.
- **Report back, don't wait to be asked.** When your lane's work is done,
  message the parent with what landed, the commit SHAs, and anything you
  could not verify. That message is the handoff.
- **Reactivation comes from the main session**, by `SendMessage` to your
  session id, with her answer in it. She should never have to open a side
  chat to unblock one.
- **Settle disagreement between sessions, between sessions.** If you think
  the front door has it wrong, argue it there rather than going around it.
  Only the outcome reaches her.
- **Urgent classes skip the batch.** Her personal data on a public surface,
  a repository that may be world-readable, anything already exposed and
  getting worse: send it at once and say it is that class. The front door
  passes it straight through rather than collating it. Collation is for
  product decisions, where a duplicated question is the only cost; for
  exposure the cost of a day is the exposure.

### Opening one

Open a session when the work is a lane of its own — it outlives a turn, it
ends in something of its own, and it will not touch another lane's paths.
Anything smaller stays where it is. A brief must carry, before any work
starts:

1. **The paths it owns**, from the table above. If the work needs a path
   another lane owns, that is not a new session, it is a message to that lane.
2. **What done looks like**, concretely enough that the session knows when to
   report and stop.
3. **The instruction to report to you and not to Sofia.** New sessions do not
   read this file until they are already running in the repository.

**How many can run at once is not a number.** Any lane may run alongside any
other provided one of two things is true: they are working on genuinely
separate things, with no shared path and no shared section of a shared file;
or they are sub-tasks of one lane and each knows it, which means one of them
owns the paths and the others are working inside that ownership with its
agreement.

Three sessions that each thought they were independent is what produced the
mess this file exists to prevent. Three that have checked the table against
each other first is fine.

### Finishing and archiving

A session that has reported and stopped is finished, and the main session
archives it with `archive_session`. An idle session is not the same thing as
a finished one: idle with an open question means someone is waiting.

Before archiving, check the lane actually landed — the commits are on `main`,
the tree is clean, and `check_data.py` passes. A session's own report is its
account of what it did, not proof that it worked.

## Decide in your lane

One front door is about questions only Sofia can answer. Everything else is
yours. Inside your paths you do not need permission to choose a wording, a
layout, a threshold's presentation, or which of two correct structures to
use — make the call, say what you chose in the commit message, and move on.
A lane that checks in on every decision is slower than no lane at all.

What reaches her: a decision about scope, money, what is published, or
something that contradicts a settled decision. Not a judgement call about
how to present a table.

## Read before you write

**Do not rebuild what is already there.** Most of what looks missing has been
done once already, somewhere in this repository or in the history. Before
writing anything substantial:

- `git log --oneline -20` and `git log -S'<the thing>'` — it may exist, or
  have been removed on purpose.
- Read the file you are about to replace, all of it, before replacing it.
- `grep` for the number, the phrase or the function before writing a second
  copy of it.

Rewriting working prose into different working prose costs tokens, loses the
reasons the first version encoded, and produces a diff nobody can review. If
a page is wrong, change the wrong part.

Keep edits small and anchored. Prefer a patch that names the exact text it
replaces over regenerating a file. The same applies to your own earlier work
in the same session.

## What every lane is for

Three things, in this order, and they are why a change is worth making:

1. **Less text.** The default state of detail is shut. Prose that explains
   the page to the person who commissioned it is dead weight to the person
   who receives it — these pages get mailed and dropped in Slack. Before
   adding a sentence, ask who reads it and what they do next.
2. **Usability.** Can someone find the thing they came for without reading
   the page? Titles that say what is behind them, disclosures over walls,
   a comparison rather than a description.
3. **Technical accuracy.** A number with nothing to compare it against reads
   as noise. Every figure needs a referent — the protocol that reaches the
   ceiling first, the bench method beside the deck method.

## Numbers need a source, and it must be findable

**Check the source. Do not write a specification from memory**, yours or a
previous session's summary of it. Vendor figures come from vendor
documentation; published figures from the paper; anything else is modelled
and says so.

Record it where the number lives, using what is already here rather than a
new scheme:

- `# Source: ...` comment above the block, as `_data/programmes.yml` does.
- `note:` on the entry, as every gate in `gates.yml` does — "where its number
  came from" is already the convention there.
- `(modelled)` in the value itself when it is arithmetic rather than a
  measurement, as the Bravo sheet's throughput ceiling does.
- The long form goes in `reference/`, which is excluded from the build, so it
  is one `grep` away and on no page.

**Findable is not the same as visible.** A citation does not belong inline on
a page; it belongs in the data file, the front matter or `reference/`, where
someone checking can find it in a search and a reader never trips over it.

Where two sources disagree, say so and name both rather than silently
picking. The PlateLoc temperature range and the ATC fill volume are both on
their sheets that way.

## Commit only your own paths

```
git commit -- <paths>
```

Never a bare `git add -A && git commit`. The index is shared, so `-A` stages
whatever anyone else has in flight and your commit carries it out under your
message. This protects other people from you, not you from them, so it only
works if everyone does it.

## Five files are generated. Never hand-edit them

`_data/instruments.yml` and the four pages in `static/pages/`. They are
written by `scripts/build_pages.py` from `_data/protocols.yml` and `pages/`.
`check_data.py` fails the build if `instruments.yml` loses its GENERATED
header.

**Anyone may run the builder; commit only the generated file whose source you
own.** The build is global but its output is per page, so a run that rewrites
all five files is harmless as long as you commit the one your own source
produced. Do not reach for a rule that says only one session may build: for
the schematics lane the build *is* the validation, because it reads the
FIGURES registry back out of `pages/workflows.html` and fails when a protocol
has no drawing. A one-builder rule would stop that lane committing at all.

**`_data/instruments.yml` is the exception, and has exactly one owner.** It is
generated from `_data/protocols.yml`, which two lanes edit, so it cannot be
separated by path: whoever commits it publishes the other lane's data edits
too. It belongs to whoever owns `racs:`, since that is what drives it.

**`pages/figkit.js` is the shared drawing kit.** All four pages build against
it, so one editor at a time; a change there moves every page's output at once.

If you only need to *test* a build, copy the tree to your scratchpad and run
it there:

```
git archive HEAD | tar -x -C <scratch>/tree && cd <scratch>/tree
```

That answers the question without touching anyone's checkout.

## Before you commit

```
python3 scripts/check_data.py          # data, sheets, and the device set
python3 scripts/check_templates.py     # Liquid, includes, and every link
python3 scripts/check_audit.py         # the ratchet, below
python3 scripts/build_pages.py         # then commit only your own output
python3 scripts/build_search_index.py  # tracked and generated, same rule
```

A rebuild that produces no diff means the generated files match their
sources. That is the check worth running when the history looks confused.
**CI now runs all five and fails on any diff**, so a commit that edits a data
file and forgets to rebuild no longer passes — but finding that out from a red
tick costs a round trip you can save by running them here.

### The ratchet, and why it will fail on your good work

`check_audit.py` holds six counts from `reference/site-audit.md`: prose living
in data files, projects with no hypothesis, protocols with no citation, pages
that are blank without JavaScript, inline CSS, and the palette declared more
than once. Every one of them is bad today, so it does **not** fail on the
counts. It fails when one goes up.

It also fails when one goes **down** without `scripts/audit-baseline.yml`
following it, and that is the half people trip over. If you fix three prose
fields, the checker stops you and prints the replacement baseline ready to
paste. That is not a complaint about your change; it is the only thing that
stops the next commit putting them back. Paste it and carry on.

Raising a ceiling is different. It means taking on scope the audit says should
be shrinking, and it belongs in a commit message that says what and why — not
in a quiet edit of the baseline.

None of these looks at the rendered page, and that is where the faults have
actually been. In one day on the live site: summary tags eaten by kramdown,
two links dead on a slug rule, a grid overflowing sideways on a phone, text
sitting 24px on top of a button, four figures unreachable without a mouse,
and a dark-theme token defined in one block and not the other. Every one
passed both checkers.

So for anything you changed that renders: push, poll the live URL with curl
for a string you just added, then look. `file://` and `127.0.0.1` do not
work — the browser runs on Sofia's computer, not this host.

To measure a phone without a device, constrain the page's own wrapper and
read the layout engine back with `javascript_tool`. The trap: a constrained
container fires no viewport media queries, so a block with a breakpoint
reports as broken when it is fine. Close it by walking `document.styleSheets`,
taking every `@media` whose max-width is at or above the width you are
testing, and re-inserting its rules unconditionally — about eight lines, and
it turns a constrained container into a simulated viewport.

## What must never reach this repository

It is public. See the confidentiality section of `README.md` for the full
rule, which covers pricing, the decisions register, and names. In short: no
vendor figures ever, including in a commit you later revert, because git
history keeps it; and the pages carry a decision and its date, not the person
who made it.

Check the **repository**, not the built pages. A name in a build script, a
data comment or a protocol file is exactly as public as one in a page, and a
`grep` of `static/pages/` will not see it:

```
git grep -nIE "Sofia|sofia\.bali"
```

What should come back: `lead:` lines in `_projects/`, which are ordinary
authorship credit. Nothing else. The `Author:` line on every commit carries
the same address, which is ordinary git metadata and settled as acceptable;
the grep above searches tracked files, so it will not show you those.

The intake page's mail target is deliberately empty. Do not fill it with a
person's address: the form offers copy and download without one, and a role
address is what belongs there if one is ever created.
