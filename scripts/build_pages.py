#!/usr/bin/env python3
"""Build the self-contained pages, and the site data they share.

    python3 scripts/build_pages.py

      static/pages/foundry.html     the loop and the gates
      static/pages/workflows.html   every workflow as a deck sequence
      static/pages/blueprint.html   the RAC system blueprint
      static/pages/intake.html      propose a campaign, with its pipeline
      _data/instruments.yml         GENERATED - do not edit by hand

Reads _data/gates.yml, _data/stages.yml and _data/protocols.yml, checks them
against each other, then inlines the data and every images/* file as a data
URI so each page works on its own: email it, drop it in Slack, open it
offline.

_data/protocols.yml is the single source for the device set. The Jekyll
site's _data/instruments.yml is generated from it here, so the carts on the
blueprint and the carts in the inventory table cannot drift apart.

Pattern borrowed from gcorrey/ginkgo-crystal, with the data generated from
YAML and checked, rather than hand-maintained as JS.
"""
import base64, json, re, sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "pages"
OUTDIR = ROOT / "static" / "pages"
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".svg": "image/svg+xml"}

STATUSES = ("draft", "planned", "piloted", "validated", "retired")
WF_STATUSES = ("ready", "limited", "build", "offline")
WHERES = ("compute", "rac", "offrac")

# How an instrument is allowed to be claimed by a workflow.
#   deck        it acts on the plate, so it belongs in an ordered deck: chain
#   store       it holds the plate between steps -> holds:
#   consumable  it feeds the deck rather than touching a plate -> holds:
#   virtual     not an instrument; the chain leaves the rack here -> deck:
# Nine of the nineteen devices are storage or logistics. Before this existed,
# the only way to put them on the map was to invent a workflow step for them,
# which would have made the page lie about what the machine does. The rule is
# that every instrument is still claimed by a real workflow - just in the
# field that matches what it actually does.
KINDS = {"deck": "deck", "store": "holds", "consumable": "holds", "virtual": "deck"}
COST_KEYS = ("bravo", "echo", "reader")
RAC_STATUSES = ("installed", "phase2")

# Decided 2026-11-20: hide all phase 2 crystallography from the pages. The data
# stays in _data/ and is still checked - phase 2 carts, the phase 2 entries in
# future.yml and the phase 2 programme are simply not bundled into any page.
#
# Putting it back is this line AND four drawings. The CART FIGURES entries
# for imaging, ambient2, handler2 and sealer2 were taken out of
# pages/blueprint.html to satisfy the guard in check(), so setting this True
# on its own fails the build naming all four. Lift them back first:
#     git show ed3d02f:pages/blueprint.html
# README.md, "Phase 2 is hidden", says the same thing at more length.
SHOW_PHASE2 = False


def worked_examples():
    """Group _projects/ by the `programme:` key, for the landing page.

    The five archetypes and the five worked examples were disjoint sets until
    2026-12-07: programmes.yml described a kind of campaign and _projects/
    described a real one, and neither page could show the other. `programme:`
    is the join, check_data.py holds it against the ids here, and this turns
    it into something a reader sees.

    Only the title, the status and the URL cross over. A project page is the
    place for the rest of it, and this is a card on a landing page.
    """
    out = {}
    for path in sorted((ROOT / "_projects").glob("*.md")):
        text = path.read_text()
        if not text.startswith("---"):
            continue
        fm = yaml.safe_load(text.split("---", 2)[1]) or {}
        pid = fm.get("programme")
        if not pid:
            continue
        out.setdefault(str(pid), []).append({
            "title": fm.get("title"),
            "status": fm.get("status"),
            "url": f"/projects/{path.stem}/",
        })
    return out


def load():
    data = ROOT / "_data"
    gates = {g["id"]: g for g in yaml.safe_load((data / "gates.yml").read_text())["gates"]}
    stages = yaml.safe_load((data / "stages.yml").read_text())
    protos = yaml.safe_load((data / "protocols.yml").read_text())
    progs = yaml.safe_load((data / "programmes.yml").read_text())
    return gates, stages, protos, progs


def nulls(obj, path=""):
    """Every key in these files whose value parsed as null.

    Always the same bug, and this project has now hit it four times: an
    unquoted comma inside a YAML flow mapping. `{note: a, b}` is not a note
    reading "a, b" — it is {note: "a", "b": None}, so the text ships silently
    truncated at the first comma and the rest becomes a key nobody reads.
    Nothing in these files is legitimately null, so any null is that bug.
    """
    if isinstance(obj, dict):
        for k, v in obj.items():
            here = f"{path}.{k}" if path else str(k)
            if v is None:
                yield path or "(root)", str(k)
            yield from nulls(v, here)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from nulls(v, f"{path}[{i}]")


def boolkeys(obj, path=""):
    """Every key in these files that YAML turned into a boolean.

    The comma trap's cousin, and this project hit it on 2026-11-21 writing the
    step procedures. YAML 1.1 reads `on`, `off`, `yes`, `no`, `y` and `n` as
    booleans, so a step written `- on: echo` parses as {True: "echo"} and the
    page reads `step.on` as undefined. Nothing here wants a boolean key, so
    any boolean key is that bug. Quote the key, or pick another word.
    """
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(k, bool):
                yield path or "(root)", k, v
            yield from boolkeys(v, f"{path}.{k}" if path else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from boolkeys(v, f"{path}[{i}]")


def figures(page, marker, keys):
    """What a page can draw, read back out of the page itself.

    The figures are drawing code, so they live in the pages rather than in the
    YAML. This reads a registry between its markers so the build can still
    check that every protocol, and every cart, has one.
    """
    src = (PAGES / page).read_text(encoding="utf-8")
    m = re.search(r"// %s START(.*?)// %s END" % (marker, marker), src, re.S)
    if not m:
        sys.exit(f"pages/{page} has no {marker} block - it has nothing to draw with")
    block = m.group(1)
    # a registry key: quoted, at the top level of its object literal
    ids = set(re.findall(r"^ {0,2}'([^']+)':", block, re.M))
    shapes = {k: len(re.findall(r"^    %s:" % k, block, re.M)) for k in keys}
    return ids, shapes


def check(gates, stages, protos, progs):
    """Fail the build rather than ship pages that disagree with each other."""
    errs = []

    # --- the YAML flow-mapping comma trap, before anything else is checked ---
    for label, blob in (("gates.yml", {"gates": gates}),
                        ("data/stages.yml", stages),
                        ("data/protocols.yml", protos),
                        ("data/programmes.yml", progs)):
        for where, key in nulls(blob):
            errs.append(f"{label}: {where} has a null-valued key — quote the value. "
                        f"An unquoted comma in a flow mapping split it, and the text "
                        f"after the comma became this key: {key[:70]!r}")
        for where, key, val in boolkeys(blob):
            errs.append(f"{label}: {where} has the key {key} — YAML read an unquoted "
                        f"on/off/yes/no as a boolean. Quote the key or rename it. "
                        f"Its value is {str(val)[:60]!r}")

    # --- stages against gates ---
    used = set()
    staged = set()
    for st in stages["stages"]:
        for gid in st["gates"]:
            used.add(gid)
            if gid not in gates:
                errs.append(f"stage {st['id']!r} references unknown gate {gid!r}")
        if st["where"] not in WHERES:
            errs.append(f"stage {st['id']!r} has unknown where {st['where']!r}")
        for p in st["protocols"]:
            staged.add(p["id"])
            if p["status"] not in STATUSES:
                errs.append(f"{p['id']}: bad status {p['status']!r}")
    for gid in gates:
        if gid not in used:
            errs.append(f"gate {gid!r} belongs to no stage")
    for gid, g in gates.items():
        for k in ("name", "pass", "fail", "ambiguous", "by"):
            if not g.get(k):
                errs.append(f"gate {gid!r} is missing {k!r}")

    # --- workflows against instruments, phases, gates and the protocol files ---
    insts = {i["id"] for i in protos["instruments"]}
    kind = {}
    for i in protos["instruments"]:
        k = i.get("kind")
        if k not in KINDS:
            errs.append(f"instrument {i['id']!r}: kind must be one of {', '.join(KINDS)}, not {k!r}")
        if not i.get("role"):
            errs.append(f"instrument {i['id']!r} is missing a role")
        # every device carries its own numbers. A device nobody can size is a
        # device nobody can plan against, so a thin entry fails the build.
        if k != "virtual" and len((i.get("spec") or "").split()) < 25:
            errs.append(f"instrument {i['id']!r}: spec must carry the device's actual "
                        f"figures — formats, capacity, range, throughput — not a phrase")
        kind[i["id"]] = k

    rates = protos.get("rates") or {}
    for k in ("day_min", "bravo_96", "bravo_384", "echo_pl", "read_trf", "read_lum"):
        if not rates.get(k):
            errs.append(f"rates is missing {k!r} — every cost: below is quoted against it")
    if not rates.get("ceilings"):
        errs.append("rates lists no ceilings — the throughput ceiling has to be on the page")

    phases = {p["id"] for p in protos["phases"]}
    touched = set()
    held = set()
    seen = set()
    for w in protos["workflows"]:
        wid = w["id"]
        if wid in seen:
            errs.append(f"workflow {wid!r} is defined twice")
        seen.add(wid)
        if w["status"] not in WF_STATUSES:
            errs.append(f"workflow {wid!r}: bad status {w['status']!r}")
        if w["phase"] not in phases:
            errs.append(f"workflow {wid!r}: unknown phase {w['phase']!r}")
        if not w["deck"]:
            errs.append(f"workflow {wid!r}: empty deck sequence")
        for d in w["deck"]:
            touched.add(d)
            if d not in insts:
                errs.append(f"workflow {wid!r}: unknown instrument {d!r}")
            elif KINDS.get(kind[d]) != "deck":
                errs.append(f"workflow {wid!r}: {d!r} is a {kind[d]}, so it belongs in holds:, "
                            f"not in the deck chain — it does not act on the plate")
        for h in w.get("holds", []):
            held.add(h)
            if h not in insts:
                errs.append(f"workflow {wid!r}: unknown instrument {h!r} in holds")
            elif KINDS.get(kind[h]) != "holds":
                errs.append(f"workflow {wid!r}: {h!r} acts on the plate, so it belongs in the "
                            f"deck chain, not in holds:")
            elif h in w["deck"]:
                errs.append(f"workflow {wid!r}: {h!r} is in both deck and holds")

        # what this workflow costs the day, and does the cost match the deck
        c = w.get("cost") or {}
        for k in COST_KEYS:
            if k not in c or not isinstance(c[k], int) or c[k] < 0:
                errs.append(f"workflow {wid!r}: cost.{k} must be whole minutes, 0 or more")
        if not c.get("binds"):
            errs.append(f"workflow {wid!r}: cost.binds must name what actually limits this workflow")
        uses_bravo = bool({"bravo", "bioshake"} & set(w["deck"]))
        for k, on_deck in (("bravo", uses_bravo),
                           ("echo", "echo" in w["deck"]),
                           ("reader", "pherastar" in w["deck"])):
            if on_deck and not c.get(k):
                errs.append(f"workflow {wid!r}: its deck uses the {k}, so cost.{k} cannot be 0")
            if not on_deck and c.get(k):
                errs.append(f"workflow {wid!r}: cost.{k} is {c[k]} but the {k} is not in its deck")
        for gid in w.get("gates", []):
            if gid not in gates:
                errs.append(f"workflow {wid!r}: unknown gate {gid!r}")
        # summary: is the line the card opens on, above Input and Output.
        # It was optional until 2026-12-13 and five of fifteen went without -
        # the whole assay block, on the argument that input, output and
        # formats already said what the assay was. They did not say it in one
        # sentence, which is the only job this field has, so all fifteen
        # carry one now and it is required here.
        for k in ("name", "sub", "gives", "scale", "time", "summary"):
            if not w.get(k):
                errs.append(f"workflow {wid!r} is missing {k!r}")
        # every workflow states, in one plain line each, what it takes and
        # what it hands back. These are the headers on the card: Input and
        # Output, not "what goes in" and "what comes back".
        for k in ("input", "output"):
            v = w.get(k)
            if not v or not isinstance(v, str) or len(v.split()) < 4:
                errs.append(f"workflow {wid!r}: {k}: must name in plain words what the "
                            f"protocol takes or hands back")
        # every workflow states what goes into it
        if not w.get("inputs"):
            errs.append(f"workflow {wid!r} lists no inputs")
        for x in w.get("inputs", []):
            if not x.get("item") or not x.get("spec"):
                errs.append(f"workflow {wid!r}: an input is missing item or spec")
        # --- the procedure, STAR Methods style ---
        # Each step is the same operation said twice: hand: is what it is at
        # the bench, deck: is what it becomes on the rack. at: names the
        # machines, so the deck chain, the drawing and the written procedure
        # cannot drift apart. A machine in one and not the other means one of
        # them is lying.
        steps = w.get("steps") or []
        if len(steps) < 3:
            errs.append(f"workflow {wid!r}: steps: must carry the procedure, at least "
                        f"three steps — the card has no prose fallback")
        ran_on = set()
        for n, s_ in enumerate(steps, 1):
            for k, why in (("step", "the step has no name"),
                           ("hand", "no bench side, so there is nothing to compare against"),
                           ("deck", "no deck side, so the comparison says nothing")):
                if not (s_.get(k) or "").strip():
                    errs.append(f"workflow {wid!r} step {n}: no {k}: — {why}")
            a = s_.get("at")
            if isinstance(a, str):
                errs.append(f"workflow {wid!r} step {n}: at: is a list of machines, "
                            f"not {a!r} on its own — write at: [{a!r}]")
                a = [a]
            for one in a or []:
                ran_on.add(one)
                if one not in insts:
                    errs.append(f"workflow {wid!r} step {n}: unknown instrument {one!r}")
                elif one != "offline" and one not in w["deck"] and one not in w.get("holds", []):
                    errs.append(f"workflow {wid!r} step {n}: runs at {one!r}, which is in "
                                f"neither this workflow's deck chain nor its holds")
        for d in sorted(set(w["deck"]) - ran_on):
            errs.append(f"workflow {wid!r}: {d!r} is in the deck chain but no step runs on "
                        f"it — the procedure has to account for every machine the cost "
                        f"model charges for")
        # a named protocol has to be a real file AND be on a stage
        pid = w.get("protocol")
        if pid:
            if not (ROOT / "protocols" / f"{pid}.md").exists():
                errs.append(f"workflow {wid!r}: no protocols/{pid}.md")
            if pid not in staged:
                errs.append(f"workflow {wid!r}: protocol {pid!r} is on no stage")
    for i in sorted(insts - touched - held):
        where = "deck chain" if KINDS.get(kind.get(i)) == "deck" else "workflow's holds: list"
        errs.append(f"instrument {i!r} appears in no {where} — it would render as a dead chip")

    # --- the citations reach the page ---
    # cites: is carried in the blob whether or not anything renders it, and a
    # citation nobody can see is the state the audit of 2026-12-11 found and
    # asked to end. The panel renders it behind a shut disclosure, which is
    # the whole visibility it should have; this is the check that the
    # disclosure is still there, since deleting the renderer would leave the
    # data valid, the build green and the page back where it started.
    panel = (PAGES / "workflows.html").read_text(encoding="utf-8")
    for needed in ("w.cites", "derives_from", "no_protocol_source", "components"):
        if needed not in panel:
            errs.append(f"pages/workflows.html no longer reads {needed!r}, so the "
                        f"citations in protocols.yml render nowhere")

    # --- every protocol is drawn ---
    # The planner page carries two panels per protocol: a schematic of what
    # physically happens, and a sketch of the readout. They live in the page
    # because they are drawing code, but a protocol added to the YAML with no
    # figure would render as a card with a hole in it, so the build checks the
    # registry here rather than letting the page fall back silently.
    #
    # A withheld workflow is the one case where the registry is deliberately
    # short. withhold() thins the payload and runs after this check, which is
    # what lets 4.11 keep its data; but FIGURES is in the page rather than the
    # payload, so a drawing left here would ship whichever way the payload is
    # filtered - and 4.11's drawing carried "crystal hits in this block of 80"
    # and a caption about diffraction. So the drawing goes where the data
    # stays, and this is the one place in check() that has to know it.
    drawn, shapes = figures("workflows.html", "FIGURES", ("s", "o", "oc"))
    expected = {w["id"] for w in protos["workflows"]} - set(WITHHELD_WORKFLOWS)
    for wid in sorted(expected - drawn):
        errs.append(f"workflow {wid!r} has no figure - add a '{wid}' entry to the FIGURES "
                    f"block in pages/workflows.html, with s:, o: and oc:")
    for wid in sorted(drawn & set(WITHHELD_WORKFLOWS)):
        errs.append(f"pages/workflows.html still draws a figure for {wid!r}, which is "
                    f"withheld. The drawing is in the page and ships even when the "
                    f"workflow does not - remove the FIGURES entry and its oc: caption")
    for wid in sorted(drawn - expected - set(WITHHELD_WORKFLOWS)):
        errs.append(f"pages/workflows.html draws a figure for {wid!r}, which is not a workflow")
    for key, n in sorted(shapes.items()):
        if n != len(drawn):
            errs.append(f"the FIGURES block has {len(drawn)} protocols but {n} {key!r} keys - "
                        f"every protocol needs a schematic (s:), a sample output (o:) and "
                        f"its caption (oc:)")

    # Every cart is drawn too, on the blueprint: what the unit operation does
    # to a plate, as against the elevation, which is how the cart is built.
    cdrawn, cshapes = figures("blueprint.html", "CART FIGURES", ("s",))
    cart_ids = {r["id"] for r in protos.get("racs", [])}
    shown = {r["id"] for r in protos.get("racs", [])
             if SHOW_PHASE2 or r["status"] == "installed"}
    for rid in sorted(shown - cdrawn):
        errs.append(f"cart {rid!r} has no figure - add a '{rid}' entry to the CART FIGURES "
                    f"block in pages/blueprint.html")
    for rid in sorted(cdrawn - cart_ids):
        errs.append(f"pages/blueprint.html draws a figure for {rid!r}, which is not a cart")
    if cshapes["s"] != len(cdrawn):
        errs.append(f"the CART FIGURES block has {len(cdrawn)} carts but "
                    f"{cshapes['s']} s: keys")
    if not SHOW_PHASE2 and (cdrawn - shown):
        errs.append(f"pages/blueprint.html still draws {sorted(cdrawn - shown)}, which "
                    f"phase 2 hiding takes off the page - drop the figure or set SHOW_PHASE2")

    # --- the carts, against the instruments ---
    # The capability map and the floor plan have to describe the same machine.
    # Every real instrument sits on exactly one cart; a device that is on one
    # and not the other is precisely how the device set drifted before.
    # The groups the blueprint sorts the carts into. One per cart, and no
    # group may go empty, because an empty heading on the page reads as a
    # capability we have lost rather than one we never grouped.
    groups = {g["id"] for g in protos.get("cart_groups", [])}
    if not groups:
        errs.append("data/protocols.yml has no cart_groups")
    for g in protos.get("cart_groups", []):
        for k in ("id", "label", "note"):
            if not g.get(k):
                errs.append(f"cart group {g.get('id', '?')!r} is missing {k!r}")
    used = {r["group"] for r in protos.get("racs", [])
            if r.get("group") and (SHOW_PHASE2 or r["status"] == "installed")}
    for g in sorted(groups - used):
        errs.append(f"cart group {g!r} holds no cart that the page shows - "
                    f"drop it from cart_groups or give it a cart")

    on_cart, seen_rac = {}, set()
    for r in protos.get("racs", []):
        rid = r["id"]
        if rid in seen_rac:
            errs.append(f"cart {rid!r} is defined twice")
        seen_rac.add(rid)
        if r["status"] not in RAC_STATUSES:
            errs.append(f"cart {rid!r}: bad status {r['status']!r}")
        for k in ("unitop", "note", "n", "group"):
            if not r.get(k):
                errs.append(f"cart {rid!r} is missing {k!r}")
        if r.get("group") and r["group"] not in groups:
            errs.append(f"cart {rid!r}: unknown group {r['group']!r} - "
                        f"it must be one of {sorted(groups)}")
        for i in r["instruments"]:
            if i not in insts:
                errs.append(f"cart {rid!r}: unknown instrument {i!r}")
            elif kind.get(i) == "virtual":
                errs.append(f"cart {rid!r}: {i!r} is virtual — it is not on the floor")
            elif i in on_cart:
                errs.append(f"instrument {i!r} is on two carts: {on_cart[i]!r} and {rid!r}")
            else:
                on_cart[i] = rid
        if r["status"] == "installed" and not r["instruments"]:
            errs.append(f"cart {rid!r} is installed but holds no instrument")
        if r["status"] == "phase2" and r["instruments"]:
            errs.append(f"cart {rid!r} is phase 2, so its instruments are not quoted yet")
    for i in sorted(insts):
        if kind.get(i) != "virtual" and i not in on_cart:
            errs.append(f"instrument {i!r} is on the capability map but on no cart — "
                        f"add it to racs: in data/protocols.yml")

    # --- routes: a day is a chain, and each link has to exist ---
    for r in protos.get("routes", []):
        for k in ("id", "name", "sub"):
            if not r.get(k):
                errs.append(f"route {r.get('id', '?')!r} is missing {k!r}")
        if len(r.get("steps", [])) < 2:
            errs.append(f"route {r.get('id', '?')!r}: a route needs at least two steps")
        for s in r.get("steps", []):
            if s not in seen:
                errs.append(f"route {r['id']!r}: unknown workflow {s!r}")

    # --- every loop step and every protocol is drawn, and says which drawing ---
    glyphs, _ = figures("figkit.js", "STEP GLYPHS", ())
    for w in protos["workflows"]:
        d = w.get("draw")
        if not d:
            errs.append(f"workflow {w['id']!r} has no draw: - the proposal page draws the "
                        f"pipeline it puts this protocol in")
        elif d not in glyphs:
            errs.append(f"workflow {w['id']!r} draws {d!r}, which is not in the STEP GLYPHS "
                        f"block in pages/figkit.js ({', '.join(sorted(glyphs))})")
    for lp in protos["loops"]:
        for st in lp.get("steps", []):
            d = st.get("draw")
            if not d:
                errs.append(f"loop {lp['id']!r}: step {st.get('label')!r} has no draw: - "
                            f"every step on the loop is drawn, so it has to name its glyph")
            elif d not in glyphs:
                errs.append(f"loop {lp['id']!r}: step {st.get('label')!r} draws {d!r}, which is "
                            f"not in the LOOP GLYPHS block in pages/workflows.html "
                            f"({', '.join(sorted(glyphs))})")
    # NOT `used`: that name already holds the gates the stages reference, and
    # check() returns its length as the gate count.
    drawn_with = {st.get("draw") for lp in protos["loops"] for st in lp.get("steps", [])}
    drawn_with |= {w.get("draw") for w in protos["workflows"]}
    for g in sorted(glyphs - drawn_with):
        errs.append(f"pages/figkit.js draws a step glyph {g!r} that nothing uses")

    # --- loops ---
    seen = set()
    for lp in protos["loops"]:
        lid = lp["id"]
        if lid in seen:
            errs.append(f"loop {lid!r} is defined twice")
        seen.add(lid)
        for k in ("name", "closes", "returns"):
            if not lp.get(k):
                errs.append(f"loop {lid!r} is missing {k!r}")
        if len(lp.get("steps", [])) < 3:
            errs.append(f"loop {lid!r}: a loop needs at least three steps")
        for st in lp.get("steps", []):
            if st["where"] not in WHERES:
                errs.append(f"loop {lid!r}: step {st['label']!r} has unknown where {st['where']!r}")
        # a loop that never touches the rack does not belong on this page
        if not any(st["where"] == "rac" for st in lp.get("steps", [])):
            errs.append(f"loop {lid!r}: no step runs on the rack")

    # --- the intake blueprint needs a short name per workflow ---
    for w in protos["workflows"]:
        sh = w.get("short")
        if not sh:
            errs.append(f"workflow {w['id']!r}: no short: - the intake blueprint "
                        f"has nothing to label the step with")
        elif len(sh) > 28:
            errs.append(f"workflow {w['id']!r}: short: is {len(sh)} chars, max 28 "
                        f"- it has to fit the blueprint column: {sh!r}")
    for r in protos.get("routes", []):
        for sid in r["steps"]:
            if sid not in {w["id"] for w in protos["workflows"]}:
                errs.append(f"route {r['id']!r}: step {sid!r} is not a workflow")

    # --- the user-facing blocks ---
    fit = stages.get("fit")
    if not fit:
        errs.append("stages.yml has no fit block - the landing page cannot ask "
                    "what the project is")
    else:
        if len(fit.get("asks", [])) < 2:
            errs.append("fit needs at least two questions")
        for c in fit.get("asks", []):
            for k in ("id", "q", "sub", "why"):
                if not c.get(k):
                    errs.append(f"fit question {c.get('id', '?')!r} is missing {k!r}")
        lv = (fit.get("scale") or {}).get("levels") or []
        if not lv:
            errs.append("fit states no risk levels, so the ratings on the "
                        "programmes mean nothing to a reader")
        for l in lv:
            for k in ("id", "name", "say"):
                if not l.get(k):
                    errs.append(f"risk level {l.get('id', '?')!r} is missing {k!r}")
            # A level with no worked example is an adjective. The examples are
            # what let a reader place their own target on the scale.
            if len(l.get("eg", [])) < 2:
                errs.append(f"risk level {l.get('id', '?')!r} gives fewer than "
                            f"two example targets, so a reader cannot place theirs")

    # The guidance block is NO LONGER ON ANY PAGE (2026-12-02): it was four
    # items of advice at the foot of the proposal page restating four of that
    # page's own form fields, and it was the longest thing on the page. The
    # data is kept because the advice in it is real and was not written twice
    # anywhere else; it is simply not shipped. So this no longer requires the
    # block - it only checks it if someone keeps it.
    gd = stages.get("guidance")
    if gd:
        for c in gd.get("items", []):
            for k in ("id", "t", "v", "do"):
                if not c.get(k):
                    errs.append(f"guidance item {c.get('id', '?')!r} is missing {k!r}")
        if not gd.get("scope"):
            errs.append("guidance has no scope - it reads as applying to every "
                        "loop when it is about binder campaigns")
    for key in ("provide", "returns", "limits"):
        blk = stages.get(key)
        if not blk or not blk.get("items"):
            errs.append(f"stages.yml {key!r} block is missing or empty")
            continue
        for it in blk["items"]:
            # A YAML flow mapping splits on an unquoted comma, so
            # {k: a, v: b, c} silently parses 'c' as a key and drops the rest.
            # Truncated copy shipped that way once already. Catch it here.
            if key == "limits":
                if not isinstance(it, str):
                    errs.append(f"{key}: item should be a plain string, got {it!r}")
            elif set(it) != {"k", "v"}:
                errs.append(f"{key}: item has keys {sorted(it)}, expected k and v only "
                            f"- an unquoted comma in a flow mapping? {it!r}")
            elif not str(it["v"]).rstrip().endswith((".", "?", "!")):
                errs.append(f"{key}: value looks truncated (no end punctuation): {it['v']!r}")

    # --- the programmes on the landing page ---
    # Each one claims a loop and sometimes a route. A programme pointing at a
    # loop that does not exist is a landing page promising work the machine
    # has no shape for, which is the one thing this page must not do.
    loop_ids = {lp["id"] for lp in protos["loops"]}
    route_ids = {r["id"] for r in protos.get("routes", [])}
    wf_ids = {w["id"] for w in protos["workflows"]}
    if not progs.get("lede"):
        errs.append("programmes.yml has no lede")
    seen_pr = set()
    for p in progs.get("programmes", []):
        pid = p.get("id", "?")
        if pid in seen_pr:
            errs.append(f"programme {pid!r} is defined twice")
        seen_pr.add(pid)
        for k in ("id", "name", "sub", "status", "problem", "strategy", "bring", "back"):
            if not p.get(k):
                errs.append(f"programme {pid!r} is missing {k!r}")
        if not p.get("areas"):
            errs.append(f"programme {pid!r} names no areas")
        if p.get("loop") not in loop_ids:
            errs.append(f"programme {pid!r}: unknown loop {p.get('loop')!r}")
        if p.get("route") and p["route"] not in route_ids:
            errs.append(f"programme {pid!r}: unknown route {p['route']!r}")
        for gid in p.get("gates", []):
            if gid not in gates:
                errs.append(f"programme {pid!r}: unknown gate {gid!r}")
        # Deliberately no risk level here. A tier rates a TARGET - how well
        # characterised it is, how large, how ordered - and a project style
        # holds targets of every difficulty, so a single level against a
        # whole style would be rating the method instead, which is a
        # different thing and not what the 19 November session asked for.
        if p.get("risk"):
            errs.append(f"programme {pid!r} carries a risk level. Risk is a "
                        f"property of a target, not of a style of work: the "
                        f"same binder campaign is low risk against a "
                        f"well-characterised domain and high against a "
                        f"disordered assembly. The scale is in stages.yml.")
    if len(seen_pr) < 2:
        errs.append("programmes.yml lists fewer than two programmes")

    if errs:
        print("Build failed:", file=sys.stderr)
        for e in errs:
            print("  -", e, file=sys.stderr)
        sys.exit(1)
    return len(used)


def pipeline(protos):
    """The slice of the deck the intake blueprint assembles a route from.

    intake.html used to carry a hand-copied table of ids, gates and minutes.
    It matched, but only because it was checked by hand; nothing stopped a
    cost edit here from leaving the proposal page quoting last month's day.
    This is that table, derived, so the two cannot disagree.
    """
    ph = {p["id"]: p["c"] for p in protos["phases"]}
    return {
        "day": protos["rates"]["day_min"],
        "workflows": {w["id"]: {"n": w["short"],
                                "g": w.get("gates", []),
                                "c": sum(w["cost"][k] for k in COST_KEYS),
                                "d": w["draw"],
                                "p": ph[w["phase"]]}
                      for w in protos["workflows"]},
        "routes": {r["id"]: r["steps"] for r in protos["routes"]},
        # What the deck can HOLD, as against how fast it moves things. A
        # proposal hits a plate count long before it hits a minute count, so
        # the intake page checks a proposed step against these before it
        # costs anything. Both come straight off _data/protocols.yml, so the
        # page cannot quote a capacity the device set does not have.
        "capacity": protos["rates"].get("capacity", []),
        "ceilings": protos["rates"].get("ceilings", []),
    }


# Workflows that are withheld from the pages. 4.11 Crystallisation screening
# went on 2026-12-13: crystallography is phase 2 and the decision is that
# nothing about it reaches the public pages beyond the future-capabilities
# blurb in _data/future.yml.
#
# WITHHELD, NOT DELETED, and the difference matters in three places. The entry
# keeps its cites:, which check_data.py now requires of every workflow and
# which check_audit.py counts - strip the citations and the ratchet goes 0 to
# 1 and reports WORSE, which only a ceiling raise would clear. The entry keeps
# its FIGURES block in pages/workflows.html, which check() counts against the
# workflow list. And the entry keeps phase: structure, so the structure phase
# still has a member at validation time.
#
# Which is why this runs AFTER check() rather than at load: everything is
# validated whole, and only the payload is thinned. Removing a workflow from
# the data instead would trip all three guards at once.
WITHHELD_WORKFLOWS = ("4.11",)

# The structure loop is pick hits -> scale up -> crystallise -> diffract ->
# compare to model, which is crystallography end to end. Its only programme,
# Structural biology, is already phase 2 and already hidden, so withholding
# the loop leaves nothing on the pages pointing at it.
WITHHELD_LOOPS = ("structure",)

# Gap entries from _data/future.yml that are withheld with it. The limits page
# renders every status: gap entry by name and note, so a gap that exists only
# for crystallography is a crystallography string on a public page.
# drop_setter is one: sitting-drop setting has no use outside 4.11. The entry
# stays in future.yml, which is the record of what the machine cannot do; it
# is simply not merged into the generated inventory.
WITHHELD_FUTURE = ("drop_setter",)


def withhold(protos):
    """Drop withheld workflows from the pages' view of the data.

    Filtering in a card renderer would not be enough. bundle() ships the whole
    parsed structure as JSON, so a withheld workflow's steps, inputs and
    citations would still be in the served HTML for anyone who opened the
    source. hide_phase2's docstring sets the standard - hiding means not
    shipped, not merely not displayed - and this holds to it.
    """
    protos = dict(protos)
    protos["workflows"] = [w for w in protos["workflows"]
                           if w["id"] not in WITHHELD_WORKFLOWS]
    if "loops" in protos:
        protos["loops"] = [l for l in protos["loops"]
                           if l["id"] not in WITHHELD_LOOPS]
    return protos


STAR_DIR = ROOT / "reference" / "protocols"


# Markdown's table extension emits a plain row of <td>, which is right for a
# wide screen and useless on a phone: three columns of which SOURCE is almost
# always empty (catalogue numbers are deliberately omitted from these
# documents) and NOTES carries whole sentences. Stacking the rows needs two
# things the generator does not give us, so they are added here, once, at
# build time rather than guessed at in CSS:
#
#   data-label   the column heading, so a stacked cell can say what it is.
#                Not on the first cell, which is the row's own name, and not
#                on an empty one, which disappears entirely.
#   class="sec"  a section row - bold first cell, every other cell empty -
#                which is a heading rather than an entry and must not be
#                drawn as a card. Both halves of that test matter: an
#                ordinary row that happens to have nothing in SOURCE and
#                NOTES is not a section, and would read very oddly as one.
#
# Neither changes how the table looks on a wide screen.
_TABLE = re.compile(r"<table>.*?</table>", re.S)
_TH = re.compile(r"<th[^>]*>(.*?)</th>", re.S)
_TR = re.compile(r"<tr>(.*?)</tr>", re.S)
_TD = re.compile(r"<td[^>]*>(.*?)</td>", re.S)


def stack_labels(html):
    """Label each body cell with its column, and mark the section rows."""
    def table(m):
        head, sep, body = m.group(0).partition("</thead>")
        if not sep:
            return m.group(0)
        labels = [re.sub(r"<[^>]+>", "", t).strip() for t in _TH.findall(head)]

        def row(rm):
            cells = _TD.findall(rm.group(1))
            if not cells:
                return rm.group(0)
            out = []
            # A label is only worth printing when there is something to tell
            # the line apart from. Most rows here carry a name and one note,
            # and stamping NOTES on every one of them is a word that says
            # nothing on a screen that has no room for it.
            filled = [c for c in cells[1:] if c.strip()]
            for i, c in enumerate(cells):
                lab = labels[i] if i < len(labels) else ""
                if i == 0 or not c.strip() or not lab or len(filled) < 2:
                    out.append("<td>%s</td>" % c)
                else:
                    out.append('<td data-label="%s">%s</td>'
                               % (lab.replace("&", "&amp;").replace('"', "&quot;"), c))
            sec = (cells[0].startswith("<strong>")
                   and not any(c.strip() for c in cells[1:]))
            return "<tr%s>\n%s\n</tr>" % (' class="sec"' if sec else "",
                                           "\n".join(out))

        return head + sep + _TR.sub(row, body)

    return _TABLE.sub(table, html)


def star_methods(protos):
    """Attach each workflow's STAR Methods document to its card.

    Fifteen of these were written in November, in proper five-section form
    with a citation audit behind them, and they have sat in a directory
    _config.yml excludes from the build - so no reader has ever seen one.
    They go behind a second disclosure INSIDE the step-by-step panel, two
    clicks down, because on fourteen cards the full text is most of the page
    and the site's habit is shut by default.

    Withheld workflows cannot leak this way. withhold() has already taken
    them out of the list before this runs, so 4.11's document is never read,
    rather than being read and then filtered.

    Every workflow must have one. A protocol that reaches a reader without
    its method is the gap this closes, so a missing file fails the build
    instead of quietly shipping a card with nothing behind the disclosure.
    """
    import markdown

    md = markdown.Markdown(extensions=["tables", "sane_lists"],
                           output_format="html5")
    for w in protos["workflows"]:
        src = STAR_DIR / ("%s.md" % w["id"])
        if not src.exists():
            sys.exit("%s: no STAR Methods at %s"
                     % (w["id"], src.relative_to(ROOT)))
        body = src.read_text(encoding="utf-8")
        # The H1 repeats the card's own title, which is already on screen.
        body = re.sub(r"\A#[^\n]*\n", "", body)
        md.reset()
        html = md.convert(body)
        # The card labels its own sections with h4, so the document's
        # headings sit one level under them rather than competing with them.
        for a, b in (("h3", "h6"), ("h2", "h5")):
            html = html.replace("<%s>" % a, "<%s>" % b)
            html = html.replace("</%s>" % a, "</%s>" % b)
        w["star"] = stack_labels(html)
    return protos


def hide_phase2(protos, progs):
    """The pages' view of the data, with everything phase 2 left out.

    These pages are mailed and dropped in Slack, so hiding has to mean not
    shipped rather than not displayed: a reader who opens the source should
    not find the reserved carts in it either.
    """
    protos = dict(protos)
    protos["racs"] = [r for r in protos["racs"] if r["status"] == "installed"]
    progs = dict(progs)
    progs["programmes"] = [p for p in progs["programmes"]
                           if str(p.get("status", "")).replace(" ", "") != "phase2"]
    return protos, progs


def derive(protos):
    """Turn each workflow's machine-time cost into a share of the day.

    Computed here rather than written into the YAML so the two can never
    drift: edit a cost and the page's day-share follows on the next build.
    """
    # what runs through each cart - the thing a static blueprint image cannot do
    for r in protos.get("racs", []):
        mine = set(r["instruments"])
        r["runs"] = [w["id"] for w in protos["workflows"]
                     if mine & (set(w["deck"]) | set(w.get("holds", [])))]

    day = protos["rates"]["day_min"]
    for w in protos["workflows"]:
        c = w["cost"]
        worst = max(c[k] for k in COST_KEYS)
        c["worst"] = worst
        c["runs"] = (day // worst) if worst else None
        c["share"] = round(100 * worst / day, 1) if worst else 0.0
    return protos


def embed_images(text):
    used = []

    def repl(m):
        rel = m.group(1)
        path = ROOT / rel
        if not path.exists():
            sys.exit(f"Missing image referenced in a page: {rel}")
        used.append(rel)
        return f"data:{MIME[path.suffix.lower()]};base64," + \
            base64.b64encode(path.read_bytes()).decode("ascii")

    return re.sub(r"(images/[\w.\-]+\.(?:png|jpe?g|svg))", repl, text), used


def site_url():
    """The site's own address, from _config.yml.

    These pages are built to be self-contained - opened from the file system,
    mailed, dropped in Slack - so a root-relative "/inventory/echo/" would
    resolve against whatever host the file is sitting on, and on the site
    itself would miss the project baseurl entirely. Anything pointing back at
    the site has to be absolute, and this is where that address comes from.
    """
    cfg = yaml.safe_load((ROOT / "_config.yml").read_text(encoding="utf-8"))
    return (cfg.get("url", "") + cfg.get("baseurl", "")).rstrip("/")


def sheet_specs():
    """The structured spec rows from _instruments/*.md, keyed by instrument id.

    Each sheet already carries a `specs:` list of {label, value} - that is what
    the inventory pages render as a table, and it is the same fact in a shape a
    table can use. The blueprint's own `spec:` string stays as the one-paragraph
    summary; these rows are what the cart detail opens into, so the reader gets
    a table instead of a wall of prose.

    A sheet is optional. An instrument with none keeps its paragraph and shows
    no table, which is what `offline` does.
    """
    site = site_url()
    out = {}
    for path in sorted((ROOT / "_instruments").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        if not text.startswith("---"):
            continue
        _, fm, _ = text.split("---", 2)
        front = yaml.safe_load(fm) or {}
        key, rows = front.get("key"), front.get("specs") or []
        if not key:
            continue
        clean = []
        for row in rows:
            # The flow-mapping comma trap puts a third, null-valued key on the
            # row and drops the text after the comma. check_data.py fails the
            # build on it; refuse to render one here too rather than publish a
            # half sentence.
            stray = [k for k in row if k not in ("label", "value")]
            if stray:
                sys.exit(f"{path.name}: spec row {row!r} has stray key(s) "
                         f"{stray} - quote the value")
            clean.append({"label": str(row["label"]), "value": str(row["value"])})
        out[key] = {"rows": clean, "url": site + "/inventory/%s/" % key}
    return out


# The four pages are a path, not a ring. Every page used to link to every
# other one, which gives a reader twelve edges, no sense of where they are and
# no way to tell they have seen everything - the endless loop. This is the
# order instead: what the place does, what it runs, what it runs on, how to
# ask for it.
#
# The strip below is the ONLY way between these pages. It used to be followed
# by a "Next: X" panel at the foot, which linked to a page the strip was
# already linking to from the same screen - so foundry.html carried three
# links to workflows.html and every page carried a doubled one. {{NEXT}} now
# renders a way back to the Jekyll site instead, which is a destination the
# strip does not carry and which three of the four pages had no link to at
# all.
#
# These labels are half of a pair: the `nav:` block in _config.yml names the
# same four pages for the Jekyll side of the site. Rename a page in both, or
# it has two names depending on where you came from.
PATH = [
    # Tab labels are page names, not descriptions of what a page argues.
    # They have been "What happens here", then "What the foundry is for" -
    # both of which read as a question somebody was asked rather than as a
    # place you can go. A tab bar is wayfinding: four nouns. The descriptive
    # version of each still exists as the page's own h1 and subtitle, which
    # is where a sentence belongs.
    ("foundry.html",   "Home",
     "the goals, the machine, and the kinds of project it takes"),
    ("workflows.html", "Protocols",  "what it runs, and what each step decides"),
    # The file keeps its name: renaming it breaks every link into it and
    # the permalink check. The tab is what a reader sees, and what they
    # are looking for on it is a machine, which is also now where the
    # instrument index lives.
    ("blueprint.html", "Instruments", "every machine, and the cart it rides in"),
    # "Contribute" was a verb with no object: it reads as a donate button
    # and says nothing about what is being asked for. The tab, the h1 and
    # the _config.yml nav entry all say "Propose a project" now.
    ("intake.html",    "Propose a project", "put a project to the foundry"),
]
# The tab bar, and its twin.
#
# THIS MARKUP AND CSS ARE DUPLICATED in static/css/main.css and
# _layouts/default.html, which clothe the Jekyll half of the site. These four
# pages are standalone files - they are mailed and opened off a disk - so they
# cannot share a stylesheet with Jekyll, and the only way the bar looks like
# one bar is for someone to change both. If you touch either, touch the other.
#
# It replaced two systems at once: a seven-link header on the Jekyll pages and
# a numbered step strip here. Four tabs, the current one marked, nothing else.
# Capabilities, projects and the inventory are not tabs; they are reached from
# the landing page and from the link at the foot of every page.
TABCSS = """<style>
  .topbar{max-width:1150px;margin:0 auto;padding:16px 16px 0}
  .brand{text-decoration:none;color:inherit;display:block;font-size:16px;
        font-weight:600;letter-spacing:-.01em}
  .brand span{display:block;color:var(--ink-dim);font-size:12.5px;font-weight:400}
  .tabs{display:flex;flex-wrap:wrap;border-bottom:1px solid var(--rule);margin:14px 0 0}
  .tabs a,.tabs span{padding:10px 14px;font-size:13.5px;color:var(--ink-dim);
        text-decoration:none;border-bottom:2px solid transparent;margin-bottom:-1px;
        white-space:nowrap}
  .tabs a:hover{color:var(--ink)}
  .tabs [aria-current="page"]{color:var(--accent);border-bottom-color:var(--accent);
        font-weight:600}
  .tabs a:focus-visible{outline:2px solid var(--accent);outline-offset:-3px;border-radius:3px}
  .tabs a:first-child,.tabs span:first-child{padding-left:0}
  .next{margin:40px 0 0;font-size:13px}
  .next a{color:var(--ink-dim);text-decoration:none;border-bottom:1px solid var(--rule)}
  .next a:hover{color:var(--ink);border-bottom-color:var(--ink)}
  /* The back-link is a standalone target, not a link inside a sentence, so
     WCAG 2.5.8's inline exception does not cover it. Measured at 16px tall
     before this; the padding takes it past the 24px minimum. */
  .next a{display:inline-block;padding:4px 2px;min-height:24px}
  .skip{position:absolute;left:-9999px}
  .skip:focus{left:8px;top:8px;z-index:50;position:fixed;background:var(--surface);
        color:var(--ink);border:1px solid var(--accent);border-radius:7px;
        padding:9px 13px;font-size:13px}
</style>"""


def pathbar(page):
    """The tab bar: four tabs, the current one marked and not a link."""
    out = [TABCSS,
           '<div class="topbar">',
           '<a class="brand" href="foundry.html">Protein Design Foundry'
           '<span>An automated protein design facility at UCSF Mission Bay.</span></a>',
           '<nav class="tabs" aria-label="Sections">']
    for href, label, _ in PATH:
        if href == page:
            out.append(f'<span aria-current="page">{label}</span>')
        else:
            out.append(f'<a href="{href}">{label}</a>')
    out.append('</nav></div>')
    return "\n".join(out)


def nextstep(page):
    """The one link off the tab set: the three pages that are not tabs."""
    return ('<div class="next">'
            '<a href="{{SITE}}/">&larr; Capabilities, projects and inventory</a>'
            '</div>')


def check_ids(page, html):
    """Every getElementById in the page must name an element the page has.

    Neither checker looks at a rendered page, and this is the fault that gets
    through: delete a section from the markup, leave the line that fills it in
    the script, and the whole script dies at that line with a TypeError. Every
    section after it renders blank. It happened on 2026-11-30 - the landing
    page went out with three empty headings and no styling - and it is cheap
    to catch here, because both halves are in the same file.
    """
    ids = set(re.findall(r'\bid="([a-zA-Z0-9_-]+)"', html))
    missing = sorted(set(re.findall(r"getElementById\('([^']+)'\)", html)) - ids)
    if missing:
        sys.exit(f"{page}: the script fills elements the page does not have: "
                 f"{', '.join(missing)}")


def check_css_braces(page, html):
    """The inline stylesheet has to close every block it opens.

    Same day, same cause: a regex that replaced the palette ran past the end
    of the print block and took its closing brace with it, so every rule after
    it was swallowed and all four pages rendered unstyled.
    """
    for m in re.finditer(r'<style>(.*?)</style>', html, re.S):
        depth = 0
        for ch in m.group(1):
            if ch == '{':
                depth += 1
            elif ch == '}':
                depth -= 1
            if depth < 0:
                sys.exit(f"{page}: a stylesheet closes a block it never opened")
        if depth:
            sys.exit(f"{page}: a stylesheet leaves {depth} block(s) unclosed")


def bundle(page, src_tag, var, payload):
    """Inline one data blob into one page and write it to dist/."""
    blob = json.dumps(payload, indent=1, sort_keys=False)
    (PAGES / src_tag).write_text(f"window.{var} = {blob};\n", encoding="utf-8")

    html = (PAGES / page).read_text(encoding="utf-8")

    # {{PATH}} and {{NEXT}} put the same four-step path on every page, so a
    # reader always knows where they are and has one way onward. {{SITE}} is
    # how a built page points back at the Jekyll site it belongs to. All three
    # are defined once, here.
    html = html.replace("{{PATH}}", pathbar(page))
    html = html.replace("{{NEXT}}", nextstep(page))
    html = html.replace("{{SITE}}", site_url())
    for ph in ("{{PATH}}", "{{NEXT}}"):
        if ph in html:
            sys.exit(f"{page}: {ph} survived substitution")

    tag = f'<script src="{src_tag}"></script>'
    if tag not in html:
        sys.exit(f"Expected {tag} in {page}")
    html = html.replace(tag, f"<script>\nwindow.{var} = {blob};\n</script>")

    # the shared drawing kit, inlined wherever a page asks for it. It is one
    # file so the protocol panels and the cart panels cannot drift into two
    # different hands.
    kit_tag = '<script src="figkit.js"></script>'
    if kit_tag in html:
        html = html.replace(kit_tag, "<script>\n%s</script>"
                            % (PAGES / "figkit.js").read_text(encoding="utf-8"))

    check_ids(page, html)
    check_css_braces(page, html)

    leftover = re.findall(r'<script src="([^"]+)"', html)
    if leftover:
        sys.exit(f"{page}: unbundled external scripts remain: {leftover}")

    html, images = embed_images(html)
    OUTDIR.mkdir(parents=True, exist_ok=True)
    out = OUTDIR / page
    out.write_text(html, encoding="utf-8")
    print(f"Wrote {out.relative_to(ROOT)} ({out.stat().st_size/1e3:.0f} KB)")
    return images


# Jekyll reads _data/instruments.yml natively and the site's includes and
# layouts query it by key. Rather than maintain a second device list, write it
# from protocols.yml on every build. The shape below is the one the templates
# already expect: racs [{id, name}] and instruments [{key, name, vendor, rac,
# status, role, note}].
def write_inventory(protos):
    racs, insts, on_cart = [], [], {}
    for r in protos["racs"]:
        racs.append({"id": r["n"], "name": r["unitop"], "classes": list(r["class"]),
                     "status": r["status"], "io": bool(r["io"])})
        for i in r["instruments"]:
            on_cart[i] = r
    for i in protos["instruments"]:
        if i["kind"] == "virtual":
            continue
        cart = on_cart.get(i["id"])
        insts.append({"key": i["id"], "name": i["label"], "vendor": i.get("vendor", ""),
                      "rac": cart["n"] if cart else None,
                      "status": "quoted" if cart and cart["status"] == "installed" else "phase2",
                      "role": i["role"], "note": " ".join(i["spec"].split())})
    # carts the layout reserves, and capabilities the system does not have.
    # Hand-maintained in _data/future.yml because protocols.yml describes the
    # machine as quoted and should not have to carry an absence.
    fut = ROOT / "_data" / "future.yml"
    if fut.exists():
        later = (yaml.safe_load(fut.read_text()) or {}).get("future", [])
        if not SHOW_PHASE2:
            later = [i for i in later if i.get("status") != "phase2"]
        later = [i for i in later if i.get("key") not in WITHHELD_FUTURE]
        insts += later

    racs.sort(key=lambda r: r["id"])
    insts.sort(key=lambda i: (i["rac"] or 99, i["key"]))
    (ROOT / "_data" / "instruments.yml").write_text(
        "# GENERATED by scripts/build_pages.py from _data/protocols.yml.\n"
        "# Do not edit by hand - edit protocols.yml and re-run the script.\n"
        "# protocols.yml is the single source for the device set; this file\n"
        "# exists because Jekyll reads _data/ natively and the site's includes\n"
        "# and layouts query instruments by key.\n\n"
        + yaml.safe_dump({"racs": racs, "instruments": insts},
                         sort_keys=False, allow_unicode=True, width=100),
        encoding="utf-8")
    return len(racs), len(insts)


def main():
    gates, stages, protos, progs = load()
    n = check(gates, stages, protos, progs)

    # Every gate carries a note saying where its threshold came from - who
    # decided it, when, and what the alternative was. That record belongs in
    # _data/gates.yml, which is the point of it. It does not belong inside a
    # public page: no page renders it, and these pages are mailed, so it was
    # shipping thousands of words of internal reasoning, names and dates for
    # nothing. Checked against gates.yml, not stripped from it.
    gates = {gid: {k: v for k, v in g.items() if k != "note"}
             for gid, g in gates.items()}
    # withhold() comes BEFORE derive(), not after. derive() computes each
    # cart's runs: list from the workflow list, so filtering afterwards left
    # "4.11" in the runs: arrays of the Echo and the AmbiStore - shipped in
    # the payload, on the live page, after everything else had been cleaned
    # out. Anything derived from the workflow list has to be derived from the
    # list the pages actually get.
    protos = withhold(protos)
    # after withhold(), so a withheld protocol's method is never even read
    protos = star_methods(protos)
    protos = derive(protos)
    if not SHOW_PHASE2:
        protos, progs = hide_phase2(protos, progs)

    # The landing page answers "can the foundry take my project". It needs the
    # programmes, the loops each one runs, and the gates those loops decide at
    # — but not the limits block, which moved to the capability page where a
    # reader is already looking at what the deck does.
    loop = dict(stages)
    loop.pop("limits", None)
    # The binder guidance is on no page at all now (2026-12-02). It left the
    # landing page on 2026-11-20 because four preconditions under "can the
    # foundry take your project" read as entry requirements, and it left the
    # proposal page because that page already ASKS all four as form fields,
    # so the advice was a second copy of its own questions.
    loop.pop("guidance", None)
    # The "can the foundry take your project" band came off the landing page
    # on 2026-11-23, when the page was rebuilt to four sections and to be read
    # in a minute. These three blocks were its content; they stay in
    # stages.yml, but shipping them into a page that does not render them
    # would mail several thousand words of unread text with every link.
    for dead in ("fit", "provide", "returns"):
        loop.pop(dead, None)
    # The per-stage "still being settled" lists come off the landing page on
    # 2026-11-23 as well. They are the densest prose left on it, and the
    # figures in them - the retrieval-PCR plate arithmetic for a 1,152-design
    # set, among others - are exactly the planned numbers this page is meant
    # not to carry. They stay in stages.yml, where the engineering questions
    # belong and where pages/tracker.html already reads them.
    loop["stages"] = [{k: v for k, v in st.items() if k != "open"}
                      for st in loop["stages"]]
    loop["gates"] = gates
    # Each programme carries its own worked examples, so a card can say that a
    # campaign of this kind is already running instead of leaving a reader to
    # find that out on another page. Attached after hide_phase2, so a hidden
    # programme takes its projects out of the bundle with it rather than
    # shipping their titles to a page that does not draw them.
    examples = worked_examples()
    progs = dict(progs)
    progs["programmes"] = [dict(p, projects=examples.get(str(p["id"]), []))
                           for p in progs["programmes"]]
    loop["programmes"] = progs
    # Two figures the landing band shows are computed here rather than typed
    # into stages.yml, so the page cannot drift from the data: the cart count
    # is whatever racs: holds after phase 2 is dropped, and the decision count
    # is whatever gates.yml holds. `headline.items[].count` names which one.
    # Section 1's figure table is counted here, so no row of it is typed into
    # stages.yml and none can drift. The instrument count is what the site's
    # inventory shows (non-virtual devices on carts that are being installed);
    # the gap count is _data/future.yml's record of what the device set will
    # not cover, which is a real figure and belongs beside the others.
    on_cart = {i for r in protos["racs"] for i in r["instruments"]}
    quoted = sum(1 for i in protos["instruments"]
                 if i["kind"] != "virtual" and i["id"] in on_cart)
    fut = ROOT / "_data" / "future.yml"
    gaps = sum(1 for i in (yaml.safe_load(fut.read_text()) or {}).get("future", [])
               if i.get("status") == "gap") if fut.exists() else 0
    loop["counts"] = {"carts": len(protos["racs"]), "gates": len(gates),
                      "instruments": quoted, "gaps": gaps}
    # How many protocols are drawn in each experimental type. Counted off
    # workflows: rather than written into stages.yml, so the figure beside a
    # category cannot disagree with the protocols the site actually holds.
    for ph in protos["phases"]:
        loop["counts"]["phase_" + ph["id"]] = sum(
            1 for w in protos["workflows"] if w["phase"] == ph["id"])
    # The built pages are self-contained - mailed, opened off a disk - so a
    # link back to the Jekyll site has to be absolute. {{SITE}} is substituted
    # into the HTML before the payload is inlined, so it cannot be used inside
    # the data; the address goes in as a value instead.
    loop["site"] = site_url()
    loop["loops"] = protos["loops"]
    loop["routes"] = protos.get("routes", [])
    loop["wf"] = {w["id"]: {"name": w["name"], "short": w["short"],
                            "phase": w["phase"], "gates": w.get("gates", [])}
                  for w in protos["workflows"]}
    loop["phases"] = protos["phases"]
    imgs = bundle("foundry.html", "data.js", "FOUNDRY", loop)

    # The campaign planner needs each gate's three outcomes, because what a
    # campaign is, is the chain those outcomes pick out.
    wfdata = dict(protos)
    wfdata["gates"] = gates
    wfdata["limits"] = stages["limits"]
    imgs += bundle("workflows.html", "protocols.js", "PROTOCOLS", wfdata)
    sheets = sheet_specs()
    imgs += bundle("blueprint.html", "blueprint.js", "BLUEPRINT", {
        "title": "UCSF Protein Design Foundry",
        "subtitle": "RAC system blueprint",
        "racs": protos["racs"],
        "groups": protos["cart_groups"],
        "instruments": [dict(i, **sheets.get(i["id"], {}))
                        for i in protos["instruments"]],
        "workflows": [{"id": w["id"], "name": w["name"], "phase": w["phase"]}
                      for w in protos["workflows"]],
        "phases": protos["phases"],
    })

    pipe = pipeline(protos)
    imgs += bundle("intake.html", "pipeline.js", "PIPE", pipe)

    nr, ni = write_inventory(protos)
    print(f"Wrote _data/instruments.yml ({nr} carts, {ni} instruments)")

    print(f"  {len(stages['stages'])} stages, {n} gates, "
          f"{sum(len(s['protocols']) for s in stages['stages'])} protocols")
    print(f"  {len(protos.get('routes', []))} costed routes")
    rs = protos["racs"]
    print(f"  {len(rs)} carts on the pages" if SHOW_PHASE2 else
          f"  {len(rs)} carts on the pages, phase 2 hidden")
    print(f"  {len(protos['workflows'])} workflows across "
          f"{len(protos['instruments'])} instruments, {len(protos['loops'])} loops, "
          f"{sum(len(w['inputs']) for w in protos['workflows'])} inputs")
    worst = max(protos["workflows"], key=lambda w: w["cost"]["worst"])
    print(f"  most expensive workflow: {worst['id']} at {worst['cost']['worst']} min "
          f"({worst['cost']['share']}% of a 20 h day)")
    if imgs:
        print(f"  embedded {len(set(imgs))} images")


if __name__ == "__main__":
    main()
