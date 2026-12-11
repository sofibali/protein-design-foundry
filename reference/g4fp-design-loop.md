# Sources behind the G4FP design loop

_Written 2026-12-11, for the "What the design side proposes" section of
`_projects/g4fp.md`. `reference/` is excluded from the build, which is where
citations belong — the page names public tools and carries no links._

Nothing here is a campaign number. The project page states method classes and
published results only, per the standing instruction to start from the design
literature rather than from our own rounds.

---

## Generation

**RFdiffusion3.** Institute for Protein Design release, December 2025 —
<https://www.ipd.uw.edu/2025/12/rfdiffusion3-now-available>. Preprint, "De novo
Design of All-atom Biomolecular Interactions with RFdiffusion3",
<https://pubmed.ncbi.nlm.nih.gov/41000976/>.

Two claims cross over to the page, and only two:

- It generates structures **in the context of ligands, nucleic acids and other
  non-protein atoms**. That is the real argument for the generator change here.
  A quadruplex is a nucleic acid, and a generator that cannot condition on one
  is designing against an absence.
- **~10× faster than RFdiffusion2**, per the IPD release. The page carries the
  ratio, not a wall-clock figure, because the referent is the previous version
  and not our hardware.

**RFdiffusion2**, for the comparison —
<https://www.ipd.uw.edu/2025/04/introducing-rfdiffusion2> and
<https://www.ipd.uw.edu/2025/12/rfdiffusion2-efficient-enzymes-from-prompts>.
Enzyme backbones from a description of the chemistry; 41 of 41 on a Nature
Methods benchmark against 16 for the previous best tool. Not on the page — it
is here so the 10× has something to be 10× of.

### On the next generation

The brief for this section named a model after RFdiffusion3. **It is not on the
page, deliberately.** A search on 2026-12-11 found no preprint, no release note
and no project page for it — the only trace was a single social-media post.
CLAUDE.md is explicit that a specification is checked against vendor or
published documentation and never written from memory, and a named model with
performance claims attached is a specification.

So the page names RFdiffusion3, which is documented, and describes the stage as
"RFdiffusion-class" so that the sentence survives the next release. **When a
preprint appears, the generate row is a one-line change.**

## Sequence design

**ProteinMPNN** for sequence onto a fixed backbone, and **LigandMPNN** where a
small molecule sits in the pocket — the ligand-aware variant is the one that
sees the chromophore. Used this way (docking, then LigandMPNN for sequence)
in the published small-molecule binder work, e.g.
<https://pmc.ncbi.nlm.nih.gov/articles/PMC11542606>.

## Two-state scoring

**SwitchCraft**, "A Programmatic Framework for Designing State-Switching
Proteins" — <https://arxiv.org/abs/2605.31236>, ICML 2026
(<https://icml.cc/virtual/2026/poster/63230>).

The closest published analogue to what this project needs. It co-folds one
sequence against **each state's molecular context** and uses a loss that
maximises the difference between the two states' predicted distance
distributions, rather than aggregating two independent predictions. It then
inserts a circularly permuted fluorescent protein at the region of largest
backbone-angle change. Both of those ideas are on the page.

**DynamicMPNN** preprint, on OpenReview —
<https://openreview.net/pdf/216b8c55679f1fd4b41237f763ebb5d1eb40256a.pdf>.
Source for the sentence that existing multi-state approaches rely on **post-hoc
aggregation of single-state predictions, with poor experimental success**, and
that ProteinMPNN-based multistate design (Praetorius et al., 2023) needed a
large candidate pool for a few validated designs.

## The AlphaFold3 caveat — and how far it was narrowed

**"Structure Prediction of Alternate Frame Folding Systems with AlphaFold3"**,
J. Chem. Inf. Model. 2025, 65(15), 8229–8237. DOI
[10.1021/acs.jcim.5c00906](https://doi.org/10.1021/acs.jcim.5c00906), PMID
40785361, <https://pmc.ncbi.nlm.nih.gov/articles/PMC12344692>. CIC bioGUNE and
Ikerbasque. CC-BY-NC-ND 4.0, full text read 2026-12-11.

**The first draft of the page overstated this and was cut back.** The sentence
that was nearly published — that a structure predictor cannot reliably see the
equilibrium between two conformations — is *not* what the paper supports. The
paper says in its own discussion that the limited availability of accurate
population data "prevents us from drawing general conclusions", and its second
test system, a calbindin Ca²⁺ switch, came out in the intended geometry in over
80% of models. Recording that here because the overclaim is the attractive
version and will be attractive again.

What the paper does support, and what the page now says:

- On seven alternate-frame-folding GFP constructs, the N-bound population was
  **predicted at ≤1% up to loop6 against 50%, 58%, 65% and 80% measured** for
  loops 1, 2, 4 and 6. Only loop14 was not underestimated.
- The dominant failure mode is a model with **both alternative strands inserted
  into the barrel at once**, with large clashes. Their results heading:
  "AlphaFold3 Predicts Overlapping Insertion of the Alternative Strands with
  Large Clashes".
- Conclusions, verbatim: AF3 predictions of alternative conformations in
  engineered GFPs are "less responsive to modifications of the multiple sequence
  alignment and generally do not match experimentally determined populations"
  than AlphaFold2's, and AF2's higher MSA responsiveness makes it "a more
  suitable tool for predicting the conformations of alternate frame folding
  systems".
- MSA column masking and template removal have "a weaker and inconsistent
  effect on AF3 populations" — demonstrated for these GFPs.
- The authors' own caveat, which the page keeps because it is the part that
  actually bears on a design campaign: "These limitations are not an inherent
  deficiency of AF3, which is designed to map natural protein sequences."

That last line is why this belongs on a de novo design page at all. The
predictor is built to map natural sequences; a designed switch is not one. The
page says that and stops there.

**Not carried over:** the architectural explanation (AF3 de-emphasises the MSA
and replaces the evoformer with a pairformer, so MSA manipulation and templates
are expected to be less effective). The authors state it as an expectation and
an explanation, not a tested result, and the page has no room for a mechanism
that is itself a hypothesis.

## Still open against this page

- `_data/programmes.yml` gives `enzymes` the `loop: binder`, and this project
  carries `programme: enzymes`. **The loop rendered for G4FP on the landing page
  is therefore a binder campaign loop**, which is the wrong shape for a sensor.
  Three of the five programmes share that one loop and only three loops exist
  in the file. Not fixed here — `programmes.yml` belongs to another lane.
- Nothing on the page states the reporter chemistry or the binding module, and
  that is deliberate: those are unpublished design choices, not capability
  claims.
