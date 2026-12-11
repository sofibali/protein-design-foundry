---
title: G4FP sensors
summary: "A designed reporter: a protein that answers with light instead of with a binding curve."
programme: enzymes
status: proposed
lead: Sofia Bali
exercises: [pherastar, bravo, echo]
tests:
  - Fluorescent readout development on the plate reader
  - Designing for the difference between two states rather than the quality of one
open:
  - Scoring two states against each other, rather than ranking either one
  - Whether a predictor built to map natural sequences can see a designed switch
---

Every other project here lands on the same two readouts, time-resolved FRET and
luminescence. A facility that only ever runs two assay formats will quietly
optimise itself around them, in scheduling, in reagent stocking and in which
plate types get validated.

This project exists to stop that. **On the bench it is deliberately thin** — the
useful output at this stage is a validated fluorescence workflow on the reader
and an honest account of what the format costs in dispenser and reader time
compared with the established routes. The design side is where the difficulty
is, and it is a harder computational problem than anything else on this list.

## What the design side proposes

A binder campaign asks a model one question: does this sequence fold, and does
it bind. **A sensor asks two, and neither answer means anything on its own** —
what is being designed is the difference between them. That changes every stage
of the loop, not just the scoring.

| Stage | What runs | Why this one |
|---|---|---|
| Generate | RFdiffusion-class backbone generation, currently RFdiffusion3 | it generates in the context of nucleic acids as well as ligands, which a quadruplex target needs, and is about **10× faster** than the version before it |
| Sequence | ProteinMPNN, or LigandMPNN where a chromophore sits in the pocket | the ligand-aware variant is the one that sees the small molecule |
| Co-fold | AlphaFold3-class prediction, **run once per state** | one sequence, each state with its own molecular context |
| Score | the difference between the two predictions | not the confidence of either |
| Filter | gates before anything is ordered | the expensive step is the build, not the compute |
| Build and measure | Echo, Bravo, PHERAstar | the fluorescence workflow above |
| Return | measured failures as well as hits | each round is designed from what the last one did |

### The part that is not solved

Scoring the difference is an open problem, and the published work says so.
Multi-state design has mostly aggregated single-state predictions after the
fact, with poor experimental success — earlier multistate work on this pattern
needed a large candidate pool for a handful of validated designs. The closest
published framework instead co-folds one sequence against each state's
molecular context and trains against the gap between the two predicted distance
distributions directly, then inserts a circularly permuted fluorescent protein
where the backbone angle change is largest.

The sharpest warning comes from the one published test of this on an engineered
fluorescent protein. Running AlphaFold3 on alternate-frame-folding GFP
constructs, the alternative conformation was **predicted at or below 1% against
50–80% measured**, and the common failure was a model with *both* alternative
strands inserted into the barrel at once. The authors are careful about why, and
their caution is the part that matters here: this is not an inherent deficiency
of the model, which is built to map natural sequences. **A designed switch is
not a natural sequence.**

That is the risk this project carries. It is also why the wet readout is the
point of the project rather than a confirmation step at the end of it.
