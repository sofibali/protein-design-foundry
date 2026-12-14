---
key: ambistore
title: AmbiStore D
standfirst: Controlled ambient storage, and the reason a plate library can sit on the system for weeks without displacing anything in flight.
specs:
  - {label: Capacity, value: "216 standard + 50 deep-well positions"}
  - {label: Allocation, value: "9 standard stackers + 5 deep-well"}
  - {label: Access, value: "Random-access carousel, up to six transfer nests"}
  - {label: Retrieval time, value: As little as 12 s to present a plate}
  # Generalised 2026-12-13 to match cart 5's role: and note: in
  # _data/protocols.yml, which say the same thing. Two sources for one fact
  # disagreeing is how the palette shipped wrong once already.
  - {label: Holds, value: "Trays, bulk reagent, Echo source plates, assay plates in flight"}
  - {label: Chassis range, value: "Specified down to −20 °C, though configured here for ambient"}
unknown:
  - Setpoint and stability (± °C) as configured are still unconfirmed
  - Whether a −20 °C configuration is available after install or only at order time
---


Random access is the specification that matters here, not capacity. A rotating
plate library is read in no particular order: the plate that needs looking at
today is whichever one was set down seven days ago, and a carousel that returns
any plate in about twelve seconds suits that exactly. A sequential stacker
would not.

The 216 standard positions were sized for 100–150 rotating plates plus bulk,
and the 50 deep-well positions hold bulk reagent stocks. That split is settled.

<details markdown="1">
<summary markdown="span">The frozen storage footnote</summary>

The system has no frozen storage, which is a real limit — competent cells and
enzyme stocks arrive cold on the day and the coldest position on the rack is
the [4 °C store]({{ '/inventory/steristore-cold/' | relative_url }}).

Worth knowing, though: this chassis is specified down to −20 °C. Frozen
storage is a configuration question rather than a new instrument, if it is
ever wanted. Nobody should plan around that until it is confirmed in writing,
but it is a cheaper conversation than it sounds.

</details>
