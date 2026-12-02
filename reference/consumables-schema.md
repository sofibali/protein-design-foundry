# The consumables record: what a row is, and what it carries

_Written 2026-12-01. Governs `_data/consumables.yml`. The ordering rules
built on top of it are in `reference/consumables-ordering-rules.md`, and the
unpriced union of items it structures is `reference/protocols/99-inventory.md`._

This is the schema argument, not the data. If you disagree with a field, this
is the file to disagree with.

---

## What already exists, and what this adds

`reference/protocols/99-inventory.md` (2026-11-23) is the union of fifteen Key
Resources Tables: 95 items, 12 groups, deliberately no catalogue numbers and
no quantities. Its job was to make the **shape** of the need visible. It did
that, and it is not superseded — it is the prose account and the place the
per-protocol derivation is written down.

What it cannot do is be ordered from. It has no quantities, no pack sizes, no
lead times, and no way to answer "if we run 4.5 twice a week for a year, when
does the 2 mL bead bottle run out". This schema is the structure that makes
those questions answerable, and `consumables.yml` is the same 95 items plus
the catalogue data, under it.

## The record is one orderable line, not one use

The obvious alternative — one record per consumption event — was rejected.
Four binding protocols (4.8, 4.9, 4.10, 4.12) run 4.7's reagent spine with one
thing added. Under a per-use record the HTRF donor antibody appears five
times, is ordered five times by anyone reading down the file, and the fact
that **the format choice in 4.7 buys the reagent for all five** disappears
into a note. That fact is the single most useful thing the inventory knows.

So: **one record per thing you can put on a purchase order** — one vendor part
number, or one named slot that does not have a part number yet. Consumption is
a property of the record, carried as a list.

### The consequence: `used_by` is a list of objects, not a list of ids

The per-use quantity is not a property of the item. It is a property of the
*pairing* of item and protocol, and the protocols disagree:

- SPRI beads are **0.8×** in 4.2 (size selection, drops anything under ~200 bp)
  and **1.8×** in 4.13 (cleanup, twice per run). Same bottle, same bead,
  different ratio, different consumption per plate.
- A thermal foil seal is one per plate in 4.7, **four** per round in 4.3 and
  **four** per ladder in 4.10.
- Echo-qualified source plates are one per run in most protocols and one per
  *library* in 4.2.

A flat `per_use:` field would have to pick one of these and be wrong about the
rest. So each entry in `used_by` carries its own `per_use`, `unit` and
`basis`, and `basis` says what the quantity is *per*: a well, a plate, a run,
a reaction, or a round.

### `status` is a first-class field, because most rows are not confirmed

Four values, and the distinction between the last three is the point:

| `status` | means |
|---|---|
| `confirmed` | vendor and catalogue number read off the vendor's own page, with `source` and `checked` to prove it |
| `unverified` | the vendor is determined by the method but the part number is not checked, or two sources disagree. **No catalogue number is written.** |
| `gap` | the protocol does not name the consumable at all. The row exists to record that it does not. |
| `to_build` | does not exist yet and must be made or sourced before its protocol can run |

A `gap` row is the useful kind. "The lysis step does not name a buffer" is a
purchasing decision someone has to make; a plausible-looking catalogue number
in that slot is a decision silently made wrong.

## Common fields

Every record carries these. Nine of them are the minimum the brief set; the
rest are there because an order cannot be placed without them.

| Field | Why it is here |
|---|---|
| `id` | stable slug. Rows get re-sorted; the id is what a rule or a note points at |
| `name` | what it is |
| `category` | one of the thirteen below; selects the extra field set |
| `used_by[]` | `{protocol, per_use, unit, basis, note}` — see above |
| `format` | the footprint or presentation where one applies: plate format, roll, vial, bottle. Empty for a salt |
| `vendor` | who it comes from |
| `cat` | catalogue number. **Empty unless `status: confirmed`** |
| `pack` / `pack_unit` | what one purchase order line actually delivers |
| `storage` | `ambient`, `4C`, `-20C`, `-80C`. Drives both the cold-chain rule and the footprint rule |
| `shelf_life` | unopened, as the vendor states it |
| `lead_time` | `stock`, or days. Separates what you order against a run from what you order against a plan |
| `stocked` | whether it is a catalogue stock item or made to order. Not the same question as lead time: a made-to-order gene fragment has a short lead time and is never stocked |
| `status` | the four values above |
| `source` / `checked` | the URL and the date, per the `# Source:` convention in `_data/programmes.yml` |
| `note` | anything the fields cannot hold |

**No price field, and none is coming.** `README.md`'s confidentiality section
is unambiguous and git history is permanent. Cost belongs in
`protein-design-foundry-internal`. A catalogue number and a pack size are
enough to get a price from the vendor in one click, which is the point.

**`format` is not `category`.** A 384-well PCR plate and a 384-well assay
plate are both `labware` at 384; they are not interchangeable, and the thing
that distinguishes them is `instrument_qualified`, below.

## The thirteen categories, and why these

Derived from what the fifteen protocols actually consume, not from a supplier's
aisle layout. The test applied to each split: **do two items in the same
category get ordered by the same arithmetic?** Where the answer was no, the
category split.

### 1. `labware` — plates, deep-well blocks, lids, crystallisation trays

Extra fields: `wells`, `sbs` (ANSI/SBS footprint, bool), `working_volume`,
`material`, `optics` (clear / black / white / UV-transparent),
`surface` (non-binding, low-bind, sterile), `instrument_qualified[]`,
`lidded`, `slots` (storage positions one plate occupies).

`instrument_qualified` is the field that does the work. On this deck a plate is
chosen by what will accept it, and the constraints are hard: the Echo takes
Echo-qualified source plates and nothing else; the 384 ATC block takes 5–20 µL
and the three 96 blocks take 10–100 µL, so a 30 µL Golden Gate assembly
physically does not fit the 384 block; the Cytomat holds **22 standard or 14
deep-well** plates, so a deep-well block costs more than a standard one in the
only shaking position on the system. `slots` exists because of that last one.

### 2. `seal` — films and foils

Extra fields: `applicator` (`plateloc` / `a4s` / `manual`), `seal_temp`,
`optical` (can it be read through), `gas_permeable`, `plates_per_roll`,
`peelable`, `pierceable`.

Seals are not interchangeable and the failure modes are specific. A thermal
foil on a 20 h deep-well culture takes it anaerobic — which is why 4.4 uses
the a4s and the breathable roll, and why having two sealers means both types
stay resident with no roll change. CF2H is read **through** the seal, so it
needs an optically clear film, and whether the PlateLoc will apply one is
still unconfirmed. `plates_per_roll` is in the common-field spirit but belongs
here because a roll is the pack unit and 5,000 plates is a different ordering
problem from a box of 100 sheets.

### 3. `tip` — single-use disposable tips

Extra fields: `head` (`bravo_96lt` / `lynx` / `magniflex_pd`), `volume_range`,
`filtered`, `sterile`, `tips_per_rack`, `racks_per_case`.

Split from cassettes because the arithmetic is opposite: tips are consumed in
proportion to wells touched, so a 384 protocol on a 96 head costs four racks
where a 96 protocol costs one. The volume range is not a nicety — Agilent's
sterile filtered 250 µL tip tops out at 180 µL, so "the filtered version of
the same tip" changes what the protocol can pipette.

### 4. `instrument_consumable` — cassettes, peeler tape, anything whose rate the instrument sets

Extra fields: `instrument`, `reusable` (bool), `uses_per_unit`, `spares_held`.

The MultiFlo cassette is reusable and is replaced on wear; the XPeel tape is
consumed at one plate per peel, about 400 to a roll. Neither is driven by the
protocol's well count — they are driven by how often the instrument runs. They
do not belong with tips and they do not belong with seals.

### 5. `enzyme` — enzymes and enzyme master mixes

Extra fields: `activity`, `reaction_volume`, `glycerol` (bool),
`freeze_thaw`, `lot_sensitive`, `reactions_per_pack`.

`glycerol` is a deck constraint masquerading as a chemical property, and it is
why this is not just "reagents". BsaI-HFv2 and T4 ligase ship in glycerol, the
Echo will not transfer glycerol, and the consequence is that every glycerol
enzyme on this system must be delivered by a Magniflex positive-displacement
channel from the tube — which in turn means positive-displacement tips get
ordered, and that only happens if someone recorded `glycerol: true`.

### 6. `bead` — bead slurries

Extra fields: `slurry_pct`, `binding_capacity` + `capacity_unit`, `magnetic`,
`bead_size`, `chelator_tolerance`, `light_sensitive`, `lot_sensitive`.

Separate from `enzyme` because you buy a volume of slurry and spend a binding
capacity, so per-use is µL of slurry derived from µg of expected protein —
different arithmetic from units of activity per reaction. `chelator_tolerance`
is load-bearing: plain Ni-NTA strips in a cell-free reaction, and the whole
reason PureCube Ni-INDIGO or Pierce High-Capacity Ni-IMAC is specified is the
20 mM EDTA/DTT tolerance. `light_sensitive` exists for the AlphaScreen pair.

### 7. `detection` — labels, substrates, standards

Extra fields: `assay_points`, `points_basis` (the plate format the points are
quoted at), `lyophilised`, `reconstitution`, `stability_opened`,
`light_sensitive`, `role` (`donor` / `acceptor` / `substrate` / `standard`),
`tag_compatibility`.

Sold in assay points rather than volume, and the points are quoted at a format
— so a pack good for 5,000 points at 384 is 5,000 points at 1536 only if the
assay volume scales, which it does not always. `stability_opened` is here and
not in the common `shelf_life` because for a lyophilised cryptate the two
numbers are unrelated and the second one is the one that creates waste.
`tag_compatibility` reaches backwards into construct design: the donor
antibody's tag must match the tag on the target, and that is fixed at order
time, before any protein exists.

### 8. `chemical` — salts, solvents, antibiotics

Extra fields: `grade`, `mw`, `hazard_class`, `solvent`, `hygroscopic`,
`controlled` (bool).

`mw` is in the schema for one reason: every protocol states these as
molarities (Mg-glutamate at 8 and 16 mM, K-glutamate at 80 and 180 mM) and
every vendor sells them by mass. Without a molecular weight on the record the
per-use quantity cannot be computed at all, and someone does the conversion by
hand each time and eventually gets it wrong.

### 9. `medium` — media, agar, recovery broth

Extra fields: `prepared_or_powder`, `sterile`, `autoclave_required`,
`antibiotic`, `shelf_life_prepared`.

Split from `chemical` because the shelf life that matters is the one *after*
preparation, not the one on the powder tub, and because sterility is a yes/no
that changes what you buy. Teknova's ZYM-5052 kit is stable two months once the
salts go in; the powder is stable for years.

### 10. `biological` — competent cells, extracts

Extra fields: `genotype`, `aliquot_volume`, `spec` (efficiency or activity),
`cold_chain`, `single_thaw` (bool), `lot_reservable`, `biosafety`,
`made_in_house` (bool).

The category with the most ordering constraints and the fewest substitutions.
NEB's BL21(DE3) is specified at −80 °C and loses efficiency if it merely warms
without thawing; the coldest position on this system is the 4 °C SteriStore,
so competent cells are a delivered-on-the-day item and the record has to say
so. `single_thaw` is why the aliquot size is an ordering decision and not a
packaging detail.

### 11. `nucleic_acid` — made-to-order DNA

Extra fields: `length_range`, `delivery_format`, `yield`, `turnaround`,
`design_constraint`.

Every item in this category is made to order, so `stocked` is always false and
`lead_time` is the only number that matters. `design_constraint` carries what
has to be true at **order** time and cannot be fixed later: Golden Gate handles
designed in (4.13), subpool adapters that split one order into several
libraries (4.2), the overhang set taken from NEBridge GetSet and not from
intuition.

### 12. `protein_reagent` — targets, counter-targets, controls, standards

Extra fields: `tag`, `origin` (`in_house` / `vendor`), `conc_required`,
`freeze_thaw`, `exists` (bool).

Separate from `detection` because most of these are not bought. 4.8's hotspot
point-mutant is one extra construct per target and the only one of its three
controls that catches a wrong-face binder; CF2H's decoy designs are 4–6 per
plate. These are build items with a design cost, not catalogue lines, and
`exists` says which.

### 13. `library` — compound libraries and crystallisation screens

Extra fields: `members`, `plate_format`, `solvent`, `reformat_required`,
`freeze_thaw_budget`, `reusable`, `one_time`.

The only category that is bought once and spent slowly. A compound source
plate goes back into the AmbiStore between runs and is drawn from again, so
consumption is measured in freeze-thaw cycles rather than in volume, and the
purchase is closer to equipment than to reagent. Both members of this category
(4.11's sparse-matrix screens, 4.12's compound plates) are also gated on the
Echo 6XX rather than the 525 — the 525 cannot transfer DMSO — so neither can
be spent at all until that is settled.

### A fourteenth group that is not a category

`consumables.yml` ends with a one-entry `tools:` group holding NEBridge
GetSet. It is not a consumable and it is not one of the thirteen. It is there
because `99-inventory.md` has it and because it is a hard dependency on an
*order* — 4.2's overhang set is fixed when the oligo pool is ordered, and a
bad set is a reorder rather than a bench fix. A dependency that can invalidate
a purchase belongs next to the purchase.

## Where the data lives, and why

`_data/consumables.yml`. The two documents stay in `reference/`.

**The build tolerates it there, and that was checked rather than assumed.**
A copy of the tree at HEAD with the file placed at `_data/consumables.yml`
passes `scripts/check_data.py` clean, and every other `_data/*.yml` still
parses alongside it (2026-12-01, in a scratch copy made with
`git archive HEAD | tar -x`, per CLAUDE.md). Nothing globs `_data/`:
`build_pages.load()` reads `gates.yml`, `stages.yml`, `protocols.yml` and
`programmes.yml` by name, so this file is **not** bundled into any of the four
self-contained pages that get mailed and dropped in Slack. That was the one
thing worth checking before putting a 110 KB file in a directory Jekyll reads
natively.

**The argument for `reference/` instead, which did not win.** Nothing on any
page consumes this file, so `_data/` makes it look like a published surface
that happens to render nowhere — which is the state the nine gate notes were
in before `build_pages.py` started stripping them at bundle time. `reference/`
is excluded from the build and is where CLAUDE.md says the long form goes.
That argument is real but it is about appearance; the file is structured data
with a schema, not a research note, and `_data/` is where structured data in
this repository lives. The two prose documents are the long form and they are
in `reference/` where they belong.

If a page ever wants this, the include that renders it goes in the same commit
as the first line of Liquid that reads it — and at that point the
confidentiality rule bites properly, because a bundled data blob travels with
a mailed page whether or not anything on screen shows it.
