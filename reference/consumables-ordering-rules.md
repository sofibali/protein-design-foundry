# Ordering and planning rules, per category

_Written 2026-12-01. The rules the schema in `reference/consumables-schema.md`
exists to support, applied to `_data/consumables.yml`._

Every rule is marked **[confident]** or **[assumed]**. Confident means it
follows from a figure in this repository, from a vendor page cited in the data
file, or from a physical constraint of the device set. Assumed means it is a
planning default that nobody has tested, usually because **the system installs
April 2027 and nothing on this list has run**. Assumptions are the rows to
argue with first.

---

## The three constraints that cut across every category

**1. The off-deck cold chain is one of each.** [stated 2026-12-02]
Room 515 will have **one −20 °C freezer, one −80 °C freezer, one 4 °C fridge
and a 4 °C cold room**. This replaces what was the single biggest open item in
this document, and it splits the old rule in two rather than answering it.

**At 4 °C, order in bulk.** A cold room is effectively unlimited space at that
temperature, so the constraint that forced small packs never applied here.
Buffers, media, agar and antibiotic working stocks are limited by shelf life
alone.

**At −20 °C and −80 °C, the old default stands, and now for a stated reason
rather than an unknown one.** One unit each, shared across every campaign, is
the scarcest resource the foundry has. **The smallest pack that covers a
quarter's use** remains the default for anything frozen, and the argument is
no longer "we have not measured the room" but "there is exactly one shelf and
everyone is on it".

Two consequences worth stating. A single −80 °C is a single point of failure
for the in-house S30 extract, which cannot be reordered — split every batch
across more than one position, or accept that a failure costs a remake.
And the device set's own cold positions are unchanged and separate: the 4 °C
SteriStore, the 37 °C SteriStore at 288 standard positions, and the AmbiStore
at 216.

**2. The coldest position on the system is 4 °C.** [confident]
Nothing on the deck is colder. Every −20 °C and −80 °C item is therefore an
off-deck item that someone carries in, which means a run's worth is thawed and
staged by hand before the run and the rest stays in a freezer elsewhere. That
is an argument for **more, smaller aliquots** of everything frozen, and
against the usual economics of the large pack.

**3. There is no run rate.** [assumed]
Shelf-life-against-usage is the rule that turns a cold reagent ordered in bulk
into waste, and it cannot be computed without a campaigns-per-year figure.
The planning default used below is **one binder campaign a month, four plates
a round**, which is a placeholder chosen to be roughly the scale the deck cost
model implies, not a commitment. Every quantity in `consumables.yml` is
per-use for exactly this reason: multiply it yourself when the real number
exists.

---

## `labware`

**The instrument decides, not the price.** [confident]
Seven of the fifteen protocols can only use one plate: the Echo takes
Echo-qualified source plates; the 384 ATC block takes 5–20 µL and the three
96 blocks take 10–100 µL, so 4.13's 30 µL Golden Gate assembly fits only the
96 block; the crystallisation tray is lidded and never sealed because both
sealers are thermal and a 200 nL drop has no thermal mass. A cheaper plate
that does not carry the right qualification is not a substitute at any price.

**Deep-well blocks cost 1.57 standard positions each.** [confident]
The Cytomat holds 22 standard **or** 14 deep-well plates, and it is the only
shaking position on the system. Ordering deep-well blocks is therefore also a
decision about how many cultures can be in flight — 4.4's ceiling of 14
concurrent deep-well cultures is a labware consequence, not an instrument one.

**Order source plates by eleven, not by three.** [confident]
`99-inventory.md` found that eleven protocols need an Echo-qualified source
plate and only three say so. The Beckman 001-14555 ships 100 plates to a case
(10 per sleeve, 10 sleeves). One case is the right first order; a smaller one
is a false economy on the item most likely to be under-counted.

**Minimum order quantity rarely binds here.** [confident]
Plates ship in cases of 10 to 100 and a single campaign uses tens. The MOQ is
below the per-run requirement for every plate in the list except the
crystallisation tray, where SwissCI sells boxes of 100 against 4.11's 80-tray
worked example — one box covers it with room to spare.

**Single-use, with one exception.** [confident]
Every plate here is single-use. Crystallisation trays are the exception by
duration rather than by reuse: a tray occupies an AmbiStore position for
**weeks** while drops grow, so 4.11's real constraint is 216 ambient positions
against trays that do not leave, and that is a storage-footprint rule, not a
consumption one.

**Shelf life is not a labware concern.** [confident] Sterility and the
DNase/RNase-free certification are, and both are packaging-integrity
properties — order sealed, open as needed.

## `seal`

**Rolls last long enough that the roll is not the unit of planning.**
[confident] Agilent's peelable aluminium 24210-001 is 5,000 plates to a roll.
At the placeholder rate above that is years, and the real question is whether
the adhesive outlives the roll — which Agilent's selection guide does not
state. Treat an opened roll as good for one year. [assumed]

**Both seal types must stay resident, so both are standing stock.**
[confident] 4.4 needs a gas-permeable membrane off the a4s and would fail
under a thermal foil — a 20 h deep-well culture goes anaerobic. Two sealers
exist precisely so neither roll has to be changed mid-run. Running either roll
to empty costs a changeover in the middle of a protocol that cannot pause, so
**reorder at one roll remaining, not at empty.** [assumed]

**The optical seal is an open item, not an order.** [confident]
CF2H is read through its seal, so it needs an optically clear film. Agilent's
24212-001 Clear Permanent is clear and non-autofluorescent, but it is a
*permanent* seal and the repository has never confirmed PlateLoc compatibility
for CF2H's plate. Do not order against this until it is tested.

**MOQ does not bind. Lead time might.** [assumed] Seals are catalogue stock at
Agilent and at VWR/Avantor; nothing suggests an unusual lead time, but nothing
confirms one either.

## `tip`

**Consumption scales with wells touched, not with protocols run.**
[confident] The Bravo's 96-channel head takes four offset quadrant transfers
to fill a 384 plate — which is why CF2H's cold master mix step costs 32
minutes of the system bottleneck against 3 on the Echo, and why it also costs
four racks of tips where a 96-well protocol costs one. **Tip demand is a
function of the 96-into-384 steps, and those are enumerable:** 4.2's and
4.13's SPRI cleanups, 4.5's bind/wash/elute, 4.14's cell addition, CF2H's
master mix.

**Filtered is not free.** [confident] Agilent's sterile filtered 250 µL tip
(19477-022) has a 2.0–180 µL range against the unfiltered 19477-002's
2.0–250 µL. Switching to filtered tips silently removes the top 70 µL of the
pipetting range. Decide per protocol, not per lab policy.

**Order by the case and hold a case spare.** [assumed] 50 racks to a case,
96 tips to a rack. Running out of tips halts the Bravo, which is the system
bottleneck; a spare case is cheap insurance against that.

## `instrument_consumable`

**Rate is set by instrument hours, not by protocol.** [confident]
The XPeel tape is ~400 peels to a roll, and the peeler runs in 4.3 and 4.10.
The MultiFlo cassette is reusable and replaced on wear, not consumed. Neither
can be forecast from a campaign plan; both are forecast from a maintenance
schedule.

**Hold spares of every reusable fluid path.** [assumed]
The 1 µL MultiFlo cassette (Agilent 7170015) is named in 4.14 and covers
anything down to 1 µL a well. It is a single point of failure for every bulk
dispense in the facility, and it is an instrument part with an instrument
part's lead time. **One spare of each cassette type in use** is the rule.

**This is where a service contract substitutes for an inventory.** [assumed]
If the Ginkgo install includes consumable cover for the dispensers and the
peeler, several of these rows stop being purchasing decisions. Worth settling
with Ginkgo rather than stocking against.

## `enzyme`

**Shelf life is long; freeze-thaw is the real cost.** [confident]
NEB enzymes at −20 °C in 50% glycerol are stable for the dated shelf life, but
every thaw of the stock tube is a loss of activity that nothing measures. The
deck makes this worse: the Magniflex delivers glycerol enzyme **from the
tube**, so the stock tube is the working tube. **Aliquot on receipt** into
single-run volumes. [assumed]

**Lot reservation is worth it for the ligase and the BsaI, and nobody will
sell it to you.** [assumed] NEB does not offer lot reservation on catalogue
restriction enzymes in any public documentation. The practical substitute is
**one large lot bought at once** — R3733L (5,000 units) rather than repeated
R3733S — accepting the freeze-thaw cost in exchange for lot constancy across a
campaign. Whether lot-to-lot variation in BsaI-HFv2 is large enough to matter
for Golden Gate yield is **untested here**.

**`glycerol: true` is an ordering fact.** [confident]
It forces positive-displacement tips for the Magniflex into the order
alongside the enzyme, and it rules out the Echo for that transfer. Order the
tips with the enzyme or the enzyme arrives and cannot be moved.

**Master mixes are reaction-counted and that count is honest.** [confident]
Thermo's 12368010 is 100 reactions of Platinum SuperFi II at 2×. 4.13's
retrieval PCR is 30 µL at 384 — so one 100-reaction pack is **a quarter of one
384 plate**, and the 500-reaction 12368050 or the 5 × 500 12368250 is the
realistic unit. This is the clearest case in the whole inventory of a pack
size that looks adequate and is not.

**MOQ does not bind. Dry ice shipping does.** [confident] Thermo ships
12368010 on dry ice; NEB ships on ice. Both are routine, but both mean the
delivery has to be received by a person, which rules out ordering against an
unattended week.

## `bead`

**Per-use is derived from binding capacity, not from a volume someone picked.**
[confident] 4.5 produces **micrograms** per well and that is the figure the
bead volume should be sized against. IBA's MagStrep XT is a 5% suspension; its
stated Twin-Strep binding capacity differs between two of IBA's own pages
(42.5 µg/µL on the 2-4090-002 listing, 25.5 µg/µL on 2-5090-002). Both are
recorded in the data file. **Size the per-use volume against the lower
figure.**

**The catalogue number for the Strep beads is genuinely ambiguous.**
[confident] `_data/protocols.yml` carries `IBA 2-5090-002`. IBA's own product
page is at `2-4090-002` while its heading reads `2-5090-002`, and resellers
list the 2 mL size under both. This is exactly the case CLAUDE.md describes —
two sources disagree, so both are named and neither is silently picked. **Do
not place this order without confirming the number with IBA.**

**Chelator tolerance is not a preference.** [confident]
Plain Ni-NTA strips in a cell-free reaction. If the construct is His-tagged
the bead must be PureCube Ni-INDIGO (Cube Biotech 75225, tolerant to 20 mM
EDTA and 20 mM DTT) or Pierce High-Capacity Ni-IMAC. Substituting a cheaper
Ni-NTA bead does not degrade the result, it removes it.

**Beads are 4 °C items with a 12-month life, and that is the binding
constraint.** [confident] IBA states 12 months from shipping for the MagStrep
beads; AMPure XP is a 4 °C reagent per Beckman. At the placeholder run rate a
60 mL AMPure bottle (A63881) outlives its shelf life before it is spent —
**buy the 5 mL A63880 until a real run rate exists.** This is the canonical
"cold reagent ordered in bulk becomes waste" case in this inventory.

**Lot-to-lot variation matters and is partly controllable.** [assumed]
SPRI size-selection cut-offs are known to drift between lots, and 4.2 depends
on a 0.8× cut dropping everything under ~200 bp. **Hold one lot for the
duration of a library build** rather than re-ordering mid-campaign. Whether
Beckman will reserve a lot is unknown.

**Light sensitivity applies to one item only.** [confident] The AlphaScreen
donor/acceptor pair. If 4.7's format choice lands on Alpha, the storage rule
changes for that reagent alone.

## `detection`

**One format choice in 4.7 buys the reagent for five protocols.**
[confident] 4.8, 4.9, 4.10 and 4.12 all run 4.7's spine. The detection
reagents are therefore bought **once for five protocols**, and the per-use
figures in `consumables.yml` must be summed across all five before a pack size
is chosen. Buying per-protocol over-orders by roughly five-fold.

**Assay points are quoted at a format.** [confident]
Revvity's 61HI2TLA is 5,000 assay points. At 4.7's routine 384 that is
~13 plates; the same pack at 1536 is not 5,000 points unless the assay volume
scales down with the well, which for 4.12's compound screen it does. Record
the format with the count or the pack size is meaningless.

**The shelf life that matters is after reconstitution, not before.**
[confident] 61HI2TLA ships lyophilised, is stored at 2–8 °C, and is
reconstituted in 0.25 mL of water. The unopened expiry is lot-dated and
Revvity has extended it at least once (lot 20A expired 2025-03-30; lot 22A was
extended to 2027-08-31). The reconstituted vial does not get years. **Order
against the number of plates you will run within weeks of reconstituting.**
[assumed — Revvity's post-reconstitution figure is not in the data sheet
excerpt checked]

**The tag is fixed at construct-design time and the antibody must match.**
[confident] 61HI2TLA is anti-6His. The standing cassette in
`reference/constructs.md` carries Twin-Strep and split-GFP11, **not** a 6His
tag. Either the donor antibody changes or the construct does, and that
decision is made before any DNA is ordered. This is the most consequential
dependency in the whole inventory and it runs backwards from the assay to the
gene order.

**No lot reservation, and it matters here more than anywhere.** [assumed]
Cryptate conjugate lots vary in specific activity, and a campaign that
compares designs across months compares them across lots. The mitigation is
the same as for enzymes: one large lot, bought once, with the freeze-thaw and
shelf-life cost accepted.

**An expiry date is a hard stop, not a guideline.** [confident]
These are the only items in the inventory with lot-specific expiry dates
published per lot. Check the date on the certificate of analysis at receipt,
not at use.

## `chemical`

**Buy the pack that lasts, because almost nothing here goes off.**
[confident] Salts, imidazole and DMSO are ambient or 4 °C and stable for
years. This is the one category where the usual bulk economics apply without
a waste risk, and the limit is bench and shelf space rather than shelf life.

**Molarity to mass needs the molecular weight on the record.** [confident]
4.3 varies Mg-glutamate at 8 and 16 mM and K-glutamate at 80 and 180 mM across
a 16-condition DOE; CF2H sits at 15 mM and 100 mM. Every one of those is a
molarity and every vendor sells by mass. The `mw` field exists so the
conversion is done once.

**Glutamate stocks must transfer acoustically or the DOE does not run.**
[confident] 4.3's method says to check every stock transfers before the first
run and names glycerol as the usual reason one will not. This is a
**qualification step on a purchased chemical**, which is unusual and easy to
skip. Budget a plate of Echo transfer tests against each new stock.

**DMSO is the item with a real institutional constraint, and it is not a
hazard one.** [confident] It is the reason 4.11 and 4.12 need the Echo 6XX
rather than the 525. The 525 cannot transfer DMSO at all, so the entire
compound and crystallisation line is contingent on an instrument decision, not
a purchasing one.

**Antibiotics: Kan, and the concentration is not the default one.**
[confident] 4.2's backbone and 4.4's pET29b are both Kan — ampicillin
satellites over a long unattended outgrowth. Studier's ZYM-5052 paper
specifies kanamycin at **100 µg/mL** in high-phosphate autoinduction media
rather than the usual 30, which is a four-fold difference in consumption and
is the kind of thing that gets inherited wrong.

**Hazard class and institutional approval.** [assumed]
Nothing in this inventory is a controlled substance, select agent or
schedule-listed compound **as the protocols are written**. The qualifier
matters: 4.12 screens "a compound library in DMSO" and no library is named. A
commercial library can contain scheduled compounds, and that becomes a
registration question the moment a library is chosen. Record it then.

## `medium`

**The prepared shelf life is the one to plan against.** [confident]
Teknova's ZYM-5052 kit is two components combined aseptically and stable up to
**two months** once the salts are in. The powder is stable for far longer.
This is an argument for buying the kit and preparing in small batches rather
than preparing a term's worth.

**Agar plates are in scope and colony picking is not.** [confident]
4.14 plates a dilution series for titre and QC, lidded on the a4s. Nothing on
the system picks a colony, so **no step returns a clone from agar to liquid**
and plate consumption is bounded by the dilution series, not by the design
count. This caps a line item that would otherwise scale with the campaign.

**Sterility is a buy-or-make decision with a space cost.** [assumed]
Prepared sterile media shipped in bottles is convenient and occupies fridge
space the room may not have (see constraint 1). Powder plus an autoclave is
the opposite trade.

## `biological`

**This category is ordered against a date, not against a stock level.**
[confident] NEB's BL21(DE3) competent cells are stored at −80 °C, and NEB's
own protocol states that warming above −80 °C reduces efficiency **even
without thawing**. The coldest position on this system is 4 °C. So competent
cells are delivered cold on the day, staged, and used — they are not held in
inventory on the deck at all, and `_data/protocols.yml` already says so for
both 4.2 and 4.14.

**Single-thaw aliquots, so the aliquot size is the order decision.**
[confident] NEB sells C2527H as 20 × 0.05 mL and C2527I as 6 × 0.2 mL. The
format is not interchangeable by catalogue number, and a 96-well
transformation draws from a number of aliquots that depends entirely on which
one was bought. Pick the aliquot to match the plate, not the other way round.

**Transformation efficiency is a specification you can hold a lot to.**
[confident] NEB specifies 1–5 × 10⁷ cfu/µg pUC19 for C2527 and publishes a
lot-specific certificate of analysis. **This is the one item in the inventory
where lot reservation is both meaningful and achievable** — the spec is
published per lot, so a campaign can at minimum record which lot it used and
compare against the CoA. Whether NEB will reserve one is unknown. [assumed]

**The ΔRecBCD extract is a build, not a purchase.** [confident]
CF2H needs a BL21 Rosetta 2 ΔRecBCD homemade S30 extract, and the alternative
is commercial lysate plus GamS. The RecBCD deletion is what lets linear DNA
survive, which is the point of building it. Until it is built CF2H cannot run,
and that is a schedule item rather than an order.

**Biosafety: BSL-1 throughout, and the record should say so once.** [assumed]
Every strain named is a standard K-12-derived or B-derived laboratory *E. coli*
and there is no eukaryotic cell culture, no virus and no human material in any
of the fifteen protocols. A UCSF biosafety registration is still required for
recombinant DNA work, and the foundry will need one covering the facility
rather than per-protocol. **Confirm before the first order, not before the
first run** — registration lead time exceeds reagent lead time.

## `nucleic_acid`

**This is the category where lead time, not stock, governs.** [confident]
Nothing here is stocked; everything is synthesised to order. Gene fragments
and oligo pools arrive plated, which is what makes 4.1 "one addition per plate
rather than one per design". A campaign's DNA order is placed against the
**design round**, and the round cannot start earlier than the order.

**Order-time design constraints cannot be fixed later.** [confident]
Golden Gate handles must be designed in at order time for 4.13. 4.2's subpool
adapters are what split one order into several libraries, and the overhang set
comes from NEBridge GetSet rather than from intuition. 4.2's oligo pool has a
coding budget of ~75 aa at 20–350 nt. Get any of these wrong and the remedy is
a reorder and a round's delay, not a bench fix.

**Concentration arrives vendor-specific and 4.1 exists to remove that.**
[confident] IDT eBlocks resuspend at 10 ng/µL and Twist fragments at
0.5 ng/µL — a twenty-fold difference that the Echo's fixed-mass normalisation
in 4.1 erases. Either vendor works; mixing them within one plate is what the
normalisation step is for.

**No shelf life problem, and no cold-chain problem.** [confident]
Dried DNA is stable at ambient and the AmbiStore returns a source plate in
about 12 seconds. The storage rule for this category is that template plates
live on the deck, which is unusual and is why 4.1's last step is "keep the
source plate for the next protocol".

## `protein_reagent`

**Most of these are builds with a design cost, not catalogue lines.**
[confident] 4.8's hotspot point-mutant is one extra construct per target and
is the only one of its three controls that catches a wrong-face binder.
CF2H's decoys are 4–6 per plate and any decoy above threshold invalidates the
plate. 4.3 carries 8 positive-control wells on every plate forever so
plate-to-plate drift stays visible. None of these is ordered; all of them have
to exist before the protocol runs.

**Three items do not exist yet and all three are CF2H's.** [confident]
The pRM/OR3* sfGFP reporter plasmid, the CI(1–92)+GGSx5 cassette, and the
ΔRecBCD extract. CF2H's status in `_data/protocols.yml` is `build` for exactly
this reason.

**The target protein is the long pole and it is not in this inventory.**
[confident] Four binding protocols need "a tagged target" and 4.11 needs
"protein at ≥10 mg/mL from offline expression". Bead purification reaches
micrograms and the gap is not close. Where the milligram-scale protein comes
from is a facility question, not a purchasing one, and this document cannot
answer it.

**Aliquot and never re-freeze.** [assumed] Standard practice for purified
protein; nothing in the repository states it.

## `library`

**Bought once, spent in freeze-thaw cycles.** [confident]
The compound source plate returns to the AmbiStore between runs and is drawn
from again. Consumption is not volume — the Echo transfers nanolitres — it is
the number of times the plate is thawed and the DMSO takes up water. A
library's useful life is a cycle count, and nothing in this repository records
what that count is. [assumed]

**Nothing can be ordered until the Echo question is settled.** [confident]
Both items in this category need the Echo 6XX. The 525 cannot do DMSO, cannot
do 1536, and cannot do the drop volumes 4.11 needs. Ordering a compound
library against a 525 buys a library that cannot be transferred.

**Crystallisation screens are a deep-well block, and that is convenient.**
[confident] Hampton's HT screens ship as 1 mL 96-deep-well blocks — Index HT
(HR2-134) and JCSG Plus HT (HR2-150) are both in that format — which is one
reformatting step from an Echo source plate rather than a vial-by-vial
transfer. Buy HT block formats, not tube kits.

**This is the one category where the purchase looks like equipment.**
[assumed] A screening library is a multi-year asset with a storage footprint
and no consumption rate. It belongs in a capital conversation rather than a
reagent one, and probably in the internal repo's cost model rather than here.

---

## What this document is most likely to be wrong about

1. **The run rate.** Every shelf-life rule above is conditional on a
   placeholder. [assumed]
2. ~~**Freezer and fridge space in room 515.**~~ **Answered 2026-12-02**:
   one −20 °C, one −80 °C, one 4 °C fridge, one 4 °C cold room. What is still
   unknown is each unit's *capacity*, which decides how many quarters of
   frozen stock actually fit. The count was the blocking question; the volume
   is a sizing question. [stated]
3. **Lot reservation.** Asserted as unavailable for enzymes, beads and
   cryptates on the basis that no vendor publishes such a programme. Nobody
   has asked them. [assumed]
4. **Post-reconstitution stability of the HTRF donor.** The figure that drives
   the detection-reagent order size is not in the data sheet excerpt checked.
   [assumed]
5. **The IBA catalogue number.** Two of IBA's own pages disagree and the
   repository carries one of them. [confident that they disagree; unresolved]
