# Selection: liquid or plate

_Proposed 2026-12-07. Not yet a workflow in `_data/protocols.yml`. Sources are
`_data/protocols.yml` (workflows 4.1, 4.2, 4.4, 4.13, 4.14, CF2H and the
`racs:` capacities), `_instruments/a4s.md` and `reference/protocols/4.14.md`._

The deck has a pooled library (4.2) and it has eleven arrayed assays. It has
nothing in between. 4.2 ends at "a library in liquid culture, plus the
sequencing read that says what is in it", and every assay from 4.3 onward
wants one design per well. Closing that gap is what "selection" means here.

Three workflows already state the boundary in the same words, so it is settled
rather than open: 4.2 is "never plated for colonies", 4.4 takes "chemically
competent is fine; no colony picking either way", and 4.14 says "plating is in
scope **for titre and QC**… Colony picking is not — nothing returns a clone to
liquid."

So the real question is not liquid versus plate. It is **pool or array**, and
liquid versus plate only decides *how* you get back to an array once you have
chosen a pool.

---

## The three routes, and what each one costs on this deck

### A. Liquid selection — enrich the pool, read it by sequencing

The pool grows under a pressure that correlates with the phenotype; winners
take over; pooled NGS reads the shift in frequency. **No array, no picking, no
per-well identity.** The deck does this today: Cytomat shakes, MultiFlo feeds,
SteriStore holds, and the readout is the same off-deck NGS path 4.2 already
needs.

What it requires that the deck does not supply is a **growth-coupled
reporter**. There is no sorter on the system — no FACS, no MACS — so "liquid
selection" here can only mean survival or growth rate:

| Coupling | Construct | Readout |
|---|---|---|
| Two-hybrid, transcriptional | cI/RNAP fusion driving an antibiotic marker — the cellular twin of CF2H's `ci-cassette-cf2h` and `reporter-plasmid-cf2h` | survival on `selection-antibiotic-414` |
| Auxotrophy complementation | essential-gene knockout host, design supplies the function | growth in dropout medium |
| Proteolytic / stability | degron fusion to an antibiotic marker | survival, dose-titrated |

The honest limit: **binding affinity is not growth.** Each of these measures a
proxy, and the proxy has to be calibrated against 4.7 on known pairs before
any number from it is believed. CF2H already carries that calibration problem
in a cell-free form and is the cheaper place to solve it first.

### B. Plate selection — agar, colonies, a picker

Plate the pool, grow colonies, pick into a 96 or 384 array, and the whole
arrayed pipeline 4.4 → 4.7 applies unchanged. Clonality is effectively 100%
and the plate overhead is 1×.

Two things stand in the way, and only one of them is a protocol:

1. **No colony picker is in the device set.** This is a capital decision, not
   a method, and it is the entire content of the "nothing picks a colony" rule
   in three workflows.
2. **Nothing on the system handles lids** (`_instruments/a4s.md`). Agar plates
   carry lids; both sealers are thermal. Agar is already a partly manual
   format on this deck even for the titre plates 4.14 makes.

Worth noting in its favour: agar incubation is **static 37 °C**, which is the
SteriStore's 288 positions, not the Cytomat's 14. Plate selection is the only
route here that does not compete for the system's scarcest resource.

### C. Limiting dilution — a clonal array without a picker

Dilute the outgrown pool to under one cell per well, dispense with the
MultiFlo, incubate in the Cytomat, and every well that grows is probably
clonal. No new instrument. This is the route that looks like it should work,
so it is worth writing down why it mostly does not.

Poisson, λ = cells per well, into 96 deep-well blocks:

| λ | wells occupied | of those, monoclonal | monoclonal per block | blocks for 96 clones | blocks for 384 |
|---|---|---|---|---|---|
| 0.1 | 9.5% | 95.1% | 8.7 | 11.1 | 44.2 |
| 0.2 | 18.1% | 90.3% | 15.7 | 6.1 | 24.4 |
| 0.5 | 39.3% | 77.1% | 29.1 | 3.3 | 13.2 |
| 1.0 | 63.2% | 58.2% | 35.3 | 2.7 | 10.9 |

**The Cytomat has 14 deep-well positions in total, and they are the hard cap
on everything that grows.** A 384-member clonal array by limiting dilution is
13.2 blocks at λ = 0.5 — the entire shaking incubator, for one library, at 77%
clonality. 4.4 would have nowhere to run.

At 96 clones it is 3.3 blocks, a quarter of the Cytomat for a night, and that
is a real option. **Limiting dilution scales to about a hundred clones on this
deck and no further.**

(384-well shallow plates would relieve the position count — 116 monoclonal
wells per plate at λ = 0.5 — but 4.4 uses deep-well blocks for aeration, and
nothing here establishes that *E. coli* reaches usable density in a shallow
384 well. That is a bench question, not a modelling one.)

---

## What to do

**The pool is the expensive choice, and the deck is built to avoid it.** 4.1
arrays at the DNA stage with no cloning at all, and 4.13 assembles straight
into expression without a cell. Both end in one design per well with no
selection step of any kind. Where the design count fits in gene fragments,
neither liquid nor plate selection is needed and this whole page is moot.

Where it does not fit, in order of what this deck can actually do:

1. **Liquid selection with a growth-coupled reporter (A)** is the only route
   that scales past a few hundred, and it is the only one that needs no new
   hardware. It needs a construct built and a calibration run against 4.7.
2. **Limiting dilution (C)** for up to ~96 clones, when you need real clones
   and the number is small. Costs a quarter of the Cytomat for a night.
3. **Plate selection (B)** is the right answer for a few hundred clones and
   the deck cannot do it. If a colony picker is ever added, it also relieves
   the Cytomat, because agar incubates in the SteriStore.

## What is not settled

- **The NGS path.** 4.2 is already blocked on it ("in-lab Nanopore or a campus
  core"), and route A is blocked on the same decision. One choice unblocks
  both.
- **Which growth coupling.** The three in the table above are not equivalent;
  the two-hybrid one reuses CF2H's constructs and is the only one with
  anything already drawn.
- **Whether a selection proxy is allowed to produce a reported number at all,
  or only a shortlist that 4.7 then measures.** This is a scoring question,
  not a protocol one, and the campaign's answer should be the same as its
  answer for any other enrichment metric.
- **Shallow-384 culture density**, if limiting dilution is ever wanted above
  96 clones.
