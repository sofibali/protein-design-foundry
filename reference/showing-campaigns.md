# Showing what a campaign here would look like

_Surveyed 2026-12-07, before changing anything. Sources are `_data/programmes.yml`,
`pages/foundry.html`, `pages/intake.html`, `capabilities/index.md`,
`projects/index.md` and `_projects/*.md`._

The question a visitor arrives with is "could my thing run here, and what
would it cost me". **Four parts of the site each answer about a quarter of
that, and none of them points at the others.**

| Where | What it answers | What it does not |
|---|---|---|
| `foundry.html`, from `_data/programmes.yml` | Five campaign archetypes: the problem, the strategy, the loop, the route, what you hand over and get back | No scale, no time, no worked example |
| `capabilities/index.md` | Deck hours per route, and the ceiling per round | Fixed at 1,152 designs; keyed by route, not by programme |
| `pages/intake.html` | Sizes a proposed campaign in plates, then minutes; "describe a capability and see what runs it" | Does not start from a programme, so a visitor builds from scratch |
| `projects/index.md` + `_projects/` | Five real campaigns, each a claim about a capability | Not linked to the archetype each one is an instance of |

So the recommendation is **not to build a campaign builder.** One already
exists, spread across four pages, and it is better than a new one would be.
What is missing is the joins.

---

## The four joins, in order of what they buy

### 1. Project → programme. One key, and it is the biggest win

No file in `_projects/` carries a `programme:` key. The five archetypes and
the five worked examples are disjoint sets, which is why neither page can show
the other. `programmes.yml` already assumes the link exists — the comment on
the `enzymes` entry says "the id stays `enzymes` because `_projects/` and the
route table point at it" — but nothing does.

Adding `programme: binders` to `parp14-binders.md` and so on lets the
programme panel say *"a campaign of this kind is running: PARP14 binders"*
and lets the projects table group by kind. `check_data.py` can hold it the
same way it holds `exercises:`.

**Added 2026-12-07.** All five files carry the key and `check_data.py` holds
it against `programmes.yml`, the same way it holds `exercises:` against the
instrument keys. Nothing renders it yet - joins 2 to 4 below, and the panel
line this was meant to feed, are still unbuilt.

The mapping: parp14-binders → `binders`, md1-thermal → `family`, g4fp and
maryl-substrates → `enzymes`, crystallography → `structure`.

**The survey had maryl-substrates under `binders`, and that was wrong.** It is
not a binder campaign at all. Its own page says the ART domains are "skeletons
to be optimised", the readout is activity rather than binding, and the shape of
the run - a variant series, expressed together, compared against each other on
one instrument - is exactly what `enzymes` describes as "redesigned
specificity" and "substrate scope". The pull toward `ptm` is real, because
`ptm` names ADP-ribosylation and substrate generation among its areas, but
`ptm`'s strategy is a binder campaign against two linkages. maryl **supplies**
a `ptm` campaign; it **runs** as an `enzymes` one.

Which leaves `ptm` as the one programme with no worked example, while its page
says `taking proposals`. That is a gap in the evidence, not in the mapping.

### 2. Programme → scale. The number people actually want

A programme says what you bring and what comes back; it does not say what a
hundred designs costs in deck time. `capabilities/index.md` has exactly that
arithmetic, but at one fixed size (1,152 designs) and indexed by route rather
than by programme. Since every programme names its route, the two already
join — the table just has to be read per design and multiplied.

Cheapest version: put the route's per-design figure on the programme panel,
with the 1,152-design table as the referent. "Cell-free, 11.7 h for 1,152 —
yours at 240 designs is about 2.5 h on the deck."

### 3. Programme → intake. Three of five are open and nothing says so

`status: taking proposals` sits on `enzymes`, `family` and `ptm`, and it is
visible only to someone who has already clicked that programme's button on
the foundry page. The intake page is titled "Propose a project" and does not
mention programmes at all.

A visitor who is on the right page for their campaign cannot get from there to
the form, and a visitor on the form cannot see which kinds of campaign are
being taken. One link each way.

### 4. `structure` has no route, so its panel is a dead end

Deliberate and correctly commented — crystallisation is one protocol and a
route needs at least two steps — but the effect is that the one programme
aimed at people with a construct series shows no protocol chain and no "plan
it as a campaign" link. Either give it a two-step route, or say on the panel
why it has none. Silence reads as an omission.

---

## What I would not do

- **Not a new page.** Five archetypes, five projects and a sizing form is
  already more surface than the content needs; a sixth place to look would
  make the question harder, not easier.
- **Not speculative campaigns in `_projects/`.** That page's standfirst is
  "each project is a claim about a capability", and a possible campaign is not
  a claim. The archetypes in `programmes.yml` are where a potential campaign
  already belongs.
- **Not a calculator on the homepage.** The intake page's step table is the
  calculator and it is better than a toy one, because it makes the visitor
  state the two numbers a campaign is actually sized by.

## Open

- Whether a programme panel should carry its worked example inline, or only
  link to it. Inline is one more thing on a panel that is already long.
- Whether the per-design figure in join 2 is honest enough to publish given
  that the per-stage model behind the 1,152 figure is estimates, which
  `capabilities/index.md` says plainly. It may need the same sentence.
