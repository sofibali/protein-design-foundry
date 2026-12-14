---
key: echo
title: Echo 655 acoustic liquid handler
standfirst: Tipless nanolitre transfer. The one instrument on the system that does something no person can match.
specs:
  - {label: Method, value: "Acoustic droplet ejection — no tips, no contact, no carryover"}
  - {label: Throughput, value: "~400 plates per 20-hour day at 384 format (modelled)"}
  - {label: Per plate, value: "~3 min"}
  - {label: Destination formats, value: "Up to 1536"}
  # Source: Beckman 600 Series documentation — 384PP 2.0 and LDV source plates
  # carry DMSO to 100%. Recorded here because it is the reason the compound
  # routes specify this instrument rather than a contact dispenser.
  - {label: DMSO, value: "To 100% from 384PP 2.0 and LDV source plates"}
  - {label: Source, value: "Plates only; no source tubes"}
unknown:
  - Which fluid classes are validated beyond the published set; viscous and high-salt sources are the ones in doubt
---


The Echo is the answer to the [Bravo's]({{ '/inventory/bravo/' | relative_url }})
4× penalty on 384-well plates. A 96-channel head fills a 384 plate in four
offset quadrant transfers; acoustic transfer does not care about density at
all, so 384 costs the same as 96 and 1536 is reachable.

That is why most workflows here are designed to put the Echo in the chain and
keep the Bravo out of it. It is not a preference about instruments. It is a
factor of ten on the system bottleneck.

<details markdown="1">
<summary markdown="span">What it is uniquely good at</summary>

**Dose–response.** The dilution series is built acoustically in the
destination plate. No serial pipetting, no tip-to-tip carryover, and
arbitrary non-linear spacing if the curve wants it.

**Compound transfer from DMSO.** Thousands of wells from DMSO stocks without
a tip touching any of them. This is the thing no person can match, and it is
why the compound routes are built around this instrument.

</details>


<details markdown="1">
<summary markdown="span">The fluid class problem</summary>

Acoustic dispensing works by matching a calibrated fluid class to the liquid
in the source well. Viscous and high-salt sources are where that breaks down:
they fall outside the published classes, and a source the instrument cannot
classify is a source it will not transfer.

Glycerol-based enzyme master mixes are refused outright, which is what the
[Magniflex]({{ '/inventory/magniflex/' | relative_url }}) is for.

</details>
