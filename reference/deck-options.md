# Deck positions, and what is allowed to occupy them

_Surveyed 2026-12-09 from vendor documentation. Sources at the foot of each
section. Nothing here is measured on our system — none of it exists yet._

A deck position is the one resource on a liquid handler that cannot be bought
later without taking something else off. We have counted carts, stacker
positions and plate formats. **We had not counted deck positions**, and the
two instruments that have a reconfigurable deck are the two the whole
pipetting load sits on.

Two findings came out of the survey and both are in the "What this changes"
section at the foot:

1. The Bravo has **exactly two** deck locations with through-deck access, and
   our two temperature nests want both of them.
2. The Lynx can do **on-deck magnetic bead purification to 2,200 µL**, which
   the Bravo's magnet accessory cannot do at any volume above 350 µL.

---

## The Bravo: nine locations, and two of them are special

Nine deck locations, **numbered 1–3 across the back row, 4–6 the middle row,
7–9 the front row**. The platform ships with nine platepads, one on each
location; a platepad is removed to fit an accessory in its place.

**Locations 4 and 6 are the only two with cutouts for through-deck access.**
That is the sentence to plan against. Everything tall, and everything that
drops something below the deck, competes for those two positions:

| Accessory | Constraint, in the guide's words |
|---|---|
| Peltier Thermal Station (CPAC Ultraflat) | "too tall to sit at deck level and must be installed in a deck cutout at deck location 4 or 6", and "requires the Bravo risers" |
| Trash / discard-lids below deck | "Bravo deck locations 4 and 6 have cutouts for through-deck access"; the 146 mm risers give the height for a receptacle underneath |
| Delid platepad | "Do not install another accessory at this deck location" — the only stated exclusivity rule in the guide |

### What our deck already holds

Four of the nine are spoken for before a single plate lands:

| # | What | Where it came from | Note |
|---|---|---|---|
| ? | Magnetic Bead Accessory | in the quote | **≤350 µL**, and its footprint is larger than a standard platepad in both x and y, so it is a layout constraint as well as a volume one |
| ? | ColdPlate, held at 4 °C | offered in the Q&A, **not yet confirmed in the quote** | QInstruments thermoblock, −20 to 99.9 °C, 12 K/min |
| ? | HeatPlate, held at 42 °C | same | the pair is what makes a 45 s heat shock possible; one block ramping 4 → 42 °C takes ~3 min |
| ? | BioShake | in the quote | QInstruments elm, 200–3,000 rpm, mounted as a deck position rather than a cart |

**The location numbers are question marks on purpose.** No document we hold
assigns our accessories to numbered positions — that is a layout Ginkgo
produces at integration, and it is worth asking for before it is fixed.

That leaves **five locations** for everything a protocol actually needs on
deck at once: tip boxes, a reagent reservoir, the source plate and the
destination plate. A two-plate protocol with one tip box and one reservoir
fills four of the five.

### What Agilent sells for the rest

From the Bravo User Guide's accessory list. **Part numbers are not here**: the
accessories catalogue, publication 5991-0369EN, refuses automated fetching and
both distributor mirrors are dead, so the names below are right and the
ordering numbers have to come from Agilent directly.

| Accessory | What it does |
|---|---|
| Alignment Station | positions 1536-well plates and ST tip boxes for tips-on; also takes 384 |
| Autofilling accessories | pump module plus auto-filling reservoir, tip wash station or open wash tray; optional weigh station |
| Barcode Reader | platepad with reader and mirror — installs **in place of a platepad at any location** |
| Filter Plate Holder | holds a filter plate while the vacuum station is assembled |
| Heating Shaking Station (Teleshake 95) | heating and mixing; Inheco STC or MTC control |
| Light Curtain (G5562A, G5563A) | pauses the run if someone reaches in |
| Magnetic Bead Accessory | separation to 350 µL |
| Manual Fill Reservoir | reagent to 96- and 384-tip heads, refilled by hand |
| Nested Rack Insert | stabilises a stack of nested tip boxes for tips-on |
| Orbital Shaking Station | mixing by orbital shaking |
| Peltier Thermal Station (CPAC Ultraflat) | Peltier control across a plate; Inheco STC or MTC |
| Thermal Station | fluid-filled block, chiller-fed |
| Vacuum Filtration Station | vacuum filtration of plate contents |
| Lid hotel / delid platepad | a platepad configured to accept one lid |

Heads are swapped, not stacked, so they cost no deck position: **96LT** (250 µL),
**96ST** (70 µL), **384ST** (70 µL), and the **96AM**, which takes AssayMAP
cartridges only. Pin tools are made on request. The guide says the ST 70 µL tip
is not compatible with 1536 while also listing 96ST and 384ST as reaching 1536;
that contradiction is the guide's, not ours, and it matters for the
[1536 route](capabilities.md) — **ask Agilent which it is**.

> Sources: Bravo User Guide, `Introduction.03.4` (deck numbering, nine
> platepads), `Accessories.07.02` (the accessory list),
> `Accessories.08.15` (Peltier cutout wording, risers), `Accessories.07.07`
> (cutouts at 4 and 6, 146 mm risers, delid exclusivity),
> `Accessories.08.09` (magnet footprint and 29.6 mm height),
> `Introduction.03.6` (heads), all at `automation.help.agilent.com`. The
> ColdPlate/HeatPlate specification is Ginkgo's Q&A and the QInstruments
> documentation behind it, recorded in the internal repo.

---

## The Lynx: thirty positions, and a purification tool nobody costed

**30 microplate positions, 900 mm of X travel, in 40.5 in of bench.** Every
position is an SBS footprint, and Lynx tip boxes are ANSI-standard containers
that sit on an ordinary position — **no dedicated tip racks or loaders**,
which is the difference from the Bravo's platepad-per-accessory model. The
deck is not described as having special positions at all. Dynamic Devices
publishes no deck-accessory catalogue; what the Lynx has instead of deck
accessories is **tools**.

### The Multi-Core Pipetting Arm, and the thing it changes

Tools exchange **on the fly inside a method, in about 45 seconds, with no
recalibration**. Alongside the pipetting heads the tool list carries a
positive-pressure adapter, pin tools, a 50 mL tube purification tool, a
nitrogen blowdown tool — and three **KS magnetic rod tools**:

| Tool | Per-well range | Stated for |
|---|---|---|
| 96KS | **20–2,200 µL**, 96 deepwell | RNA/DNA extraction, library-prep bead cleanup |
| 24KS | 50–15,000 µL, 24 deepwell | extraction, 2–4 mL cfDNA, midi |
| 24XL KS | 100–25,000 µL, 24 deepwell | cfDNA, midi, maxi |

All three list the LM900 among their compatible platforms. Dynamic Devices
calls this "automated on-deck purification".

**Set that against the Bravo's magnet, which stops at 350 µL.** A 96 deepwell
block at 1 mL per well — which is what the *E. coli* route grows in — cannot
be bead-purified on the Bravo at all. It can be on the Lynx.

### Pipetting tools

96VVP (96 ch, 1.5–1,250 µL), 24VVP (24 ch, 50–5,000 µL), fixed 8VVP, f4iz
(4 ch, independent Z), 24ST, 96ST, 384ST. VVP is per channel, not per head —
a MEMS pressure sensor in **each** channel, which is what makes normalising to
a target mass trustworthy rather than nominal.

### Gripping

One named product, the **Head Gripper Tool**: fingers configured onto the 96
or 384 head arms, so it mounts on the arm rather than taking a deck position.
It stacks and unstacks plates, lids and delids, moves magnetic and vacuum
separation devices, and discards empty tip boxes. **It is the Lynx's answer to
the delidding question** the a4S left open, and it costs no position.

> Sources: `dynamicdevices.com` — `/lynx-platform-deck-sizes/` (30 positions,
> 900 mm), `/technology/` (SBS positions, VVP sensors, Head Gripper Tool),
> `/multi-core-pipetting-arm-tools/` (tool list, KS rod ranges, 45 s exchange),
> `/lynx-certified-disposable-tips/` (ANSI boxes, no racks or loaders),
> `/maglynx-disposables/` (the PurePrep consumables below).

---

## The others have no deck to configure

| Instrument | Why not |
|---|---|
| Echo 655 | Source and destination only, and sources are plates — there is nothing to mount |
| MultiFlo | A bulk dispenser: reagent lines in, one plate position out |
| Magniflex | An OEM pipetting framework whose deck is whatever the integrator builds; variable 9–445 mm tip spacing means it reads tubes as well as plates, which is the point of it here |
| HiG 3, ATC, PlateLoc, XPeel | Single-purpose stations, not decks |

---

## What this changes

**1. The two cutouts are the constraint nobody had found.** Two Peltier nests
at fixed temperatures is settled design — it is the only way to get a 45 s
heat shock. If each needs a cutout, they take 4 and 6, and **nothing can be
discarded through the Bravo deck afterwards**, delidding included. Two things
are unestablished and both are cheap to ask: whether the QInstruments
ColdPlate/HeatPlate carry the same height constraint as Agilent's own station,
and whether a second Peltier can share a cutout with anything.

**2. The bead bottleneck has a second instrument.** `bravo.md` says bead
purification is ~60 min per 96-well plate and that a 14-plate round is a
14-hour serial step, about a quarter of the run. The Lynx's 96KS rod is a
second route for that work and reaches volumes the Bravo magnet cannot. **No
throughput figure is published for the KS tools**, so this is a capability
finding, not yet a scheduling one — ask Dynamic Devices for plates per hour
before any of it goes in a capacity model.

**3. A capability we do not stock the consumables for.** Magnetic rod
purification needs rod-format disposables: deepwell plate, tip comb, elution
plate. Dynamic Devices sells them as PurePrep — `MKS-96-DWP-1`,
`MKS-96-TCS-1`, `MKS-96-EP-1` in 96 format, and the 24-well equivalents. None
is in `_data/consumables.yml`, and the pages do not actually say the KS rods
require them, which is the first thing to confirm.

**4. The quoted deck is not the same as the sheets' deck.** The spec sheets
state the two temperature nests as present. The Q&A record says the
ColdPlate/HeatPlate modules were **offered and deferred**. Confirm they are in
the device set before the sheets keep asserting a capability that rests on
them.

## Questions this adds

| To | Question |
|---|---|
| Ginkgo / Agilent | The numbered deck map: which accessory sits at which of the nine locations |
| Ginkgo / Agilent | Do the QInstruments ColdPlate and HeatPlate need the 4/6 cutouts and the 146 mm risers, as Agilent's own Peltier station does? If so, what discards a lid? |
| Ginkgo | Are the ColdPlate and HeatPlate in the device set, or still deferred? |
| Agilent | Does the ST 70 µL tip reach 1536 or not — the guide says both |
| Agilent | Part numbers from catalogue 5991-0369EN, which is not fetchable |
| Dynamic Devices | Plates per hour for the 96KS rod tool, and whether it requires PurePrep disposables |
