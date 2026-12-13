#!/usr/bin/env python3
"""Validate the data files and project front matter.

Jekyll renders an empty row for a key that does not resolve, so a typo in
`exercises:` disappears silently. This catches that, plus the handful of other
things that quietly rot in a data-driven site. Runs without a Ruby toolchain.

    python3 scripts/check_data.py
"""
import collections
import datetime
import pathlib
import re
import sys

try:
    import yaml
except ImportError:
    sys.exit("pyyaml is missing: pip install pyyaml")

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROBLEMS = []
NOTES = []

PROJECT_STATUSES = {"proposed", "running", "blocked", "complete"}
INSTRUMENT_STATUSES = {"quoted", "phase2", "gap"}


def fail(where, msg):
    PROBLEMS.append(f"{where}: {msg}")


def note(where, msg):
    """Worth seeing, but not worth failing a build over."""
    NOTES.append(f"{where}: {msg}")


def front_matter(path):
    text = path.read_text()
    if not text.startswith("---"):
        fail(path.name, "no YAML front matter")
        return None, ""
    _, fm, body = text.split("---", 2)
    return yaml.safe_load(fm), body


# ---------------------------------------------------------------------------
# _data/consumables.yml
#
# 3,400 lines that no checker has ever read. It is the largest data file in
# the repository and the one with the loosest schema - 112 distinct keys, most
# of them specific to one category - so a required-key list could not say much
# about it. These are the invariants that do hold, and the one that has
# already cost us a day elsewhere.
#
# The comma trap first, because it is the reason this exists. An unquoted
# comma inside a flow mapping ends the value and turns the rest of the
# sentence into a THIRD key with a null value. `yaml.safe_load` succeeds, the
# page renders, and the clause is gone. _instruments/ catches it by whitelist,
# because a spec row is exactly `{label, value}` and anything else is the
# trap. That will not work here. What works instead is the shape of the key:
# a real key in this file is snake_case with no spaces, and a truncated
# sentence never is.
# ---------------------------------------------------------------------------

class StrictLoader(yaml.SafeLoader):
    """yaml.safe_load takes the last of two identical keys and says nothing.

    Same failure class as the comma trap and just as quiet: in a hand-edited
    file of this size a second `status:` four lines above the real one wins,
    every checker below reads the surviving value, and the page renders. The
    only way to see it is to refuse it at parse time.
    """

    duplicates = []

    def construct_mapping(self, node, deep=False):
        seen = set()
        for k, _ in node.value:
            key = self.construct_object(k, deep=deep)
            if key in seen:
                StrictLoader.duplicates.append(
                    (self.name, k.start_mark.line + 1, key))
            seen.add(key)
        return super().construct_mapping(node, deep)


StrictLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
    StrictLoader.construct_mapping)


def check_duplicate_keys():
    for path in sorted((ROOT / "_data").glob("*.yml")):
        StrictLoader.duplicates = []
        try:
            yaml.load(path.read_text(), StrictLoader)
        except yaml.YAMLError as exc:
            fail(path.name, f"will not parse: {exc}")
            continue
        for _, line, key in StrictLoader.duplicates:
            fail(f"_data/{path.name}:{line}",
                 f"duplicate key {key!r} - YAML keeps the last one and "
                 f"discards the other silently")


CONSUMABLE_STATUSES = {"confirmed", "proposed", "unverified", "gap",
                       "to_build", "stated"}

# The statuses that claim a vendor page, and so must carry the number off it.
CONSUMABLE_SOURCED = {"confirmed", "proposed"}

# The three appendices are not consumable categories: they are durable kit
# and bench stock that the protocols lean on. `counts:` totals them
# separately and so does this.
APPENDICES = ("tools", "equipment", "bench_consumables")

USED_BY_KEYS = {"protocol", "per_use", "unit", "basis", "note"}
NEEDED_FOR_KEYS = {"protocol", "why"}

KEY_SHAPE = re.compile(r"[a-z][a-z0-9_]*")


def key_shapes(node, where, path=""):
    """Every mapping key in the tree is snake_case, or it is the comma trap."""
    if isinstance(node, dict):
        for k, v in node.items():
            at = f"{path}/{k}"
            if not isinstance(k, str) or not KEY_SHAPE.fullmatch(k):
                fail(where, f"{path or '(root)'} has a key that is not "
                            f"snake_case: {k!r} (value {v!r}). This is the "
                            f"flow-mapping comma trap - quote the value that "
                            f"contains the comma")
            key_shapes(v, where, at)
    elif isinstance(node, list):
        for n, v in enumerate(node):
            key_shapes(v, where, f"{path}[{n}]")


def check_consumables(workflow_ids):
    path = ROOT / "_data/consumables.yml"
    if not path.exists():
        fail("consumables.yml", "is missing")
        return
    data = yaml.safe_load(path.read_text())

    key_shapes(data, "consumables.yml")

    sections = [k for k in data if k not in ("meta", "counts")]
    core = [k for k in sections if k not in APPENDICES]
    seen_ids = {}
    tally = collections.Counter()

    for section in sections:
        rows = data[section]
        if not isinstance(rows, list):
            fail("consumables.yml", f"{section} is not a list of items")
            continue
        categories = set()
        for item in rows:
            if not isinstance(item, dict):
                fail(section, f"entry is not a mapping: {item!r:.60}")
                continue
            iid = item.get("id")
            where = f"{section}/{iid or '?'}"

            for required in ("id", "name", "category", "status", "checked", "note"):
                if required not in item:
                    fail(where, f"missing {required}")
            if iid in seen_ids:
                fail(where, f"duplicate id, already used in {seen_ids[iid]}")
            seen_ids[iid] = section
            categories.add(item.get("category"))

            status = item.get("status")
            if status not in CONSUMABLE_STATUSES:
                fail(where, f"unknown status {status!r}")
            if section not in APPENDICES:
                tally[status] += 1

            # "A guessed catalogue number is worse than a blank, because it
            # looks checked" - the file's own header. Both directions of that
            # rule hold today and both are worth holding.
            if status in CONSUMABLE_SOURCED and not item.get("cat"):
                fail(where, f"status {status!r} but no cat: - a status that "
                            f"claims a vendor page needs the number off it")
            if status not in CONSUMABLE_SOURCED and item.get("cat"):
                fail(where, f"status {status!r} but carries cat: "
                            f"{item['cat']!r} - an unverified number reads as "
                            f"a checked one. Move it to cat_candidates:")

            # `pack:` is joined on arithmetically by the budget builder in
            # the internal repo - packs needed is units needed over this. A
            # string here does not fail anything, it just silently drops the
            # line out of the costed block, which is how a priced lid came to
            # contribute nothing.
            pack = item.get("pack")
            if pack is not None and not isinstance(pack, (int, float)):
                fail(where, f"pack: {pack!r} is not a number - a pack size is "
                            f"counted in whatever the vendor sells by, and "
                            f"prose here drops the line out of the cost model")

            checked = item.get("checked")
            if checked is not None and not isinstance(checked, datetime.date):
                fail(where, f"checked: {checked!r} is not a date - an "
                            f"unquoted YYYY-MM-DD, so it sorts and compares")

            # Two keys cross-reference a workflow, and neither has ever
            # been checked against one. `used_by` is the usage model the
            # budget joins on; `needed_for` is prose except where it is a
            # {protocol, why} mapping, and then it is a reference too.
            for u in item.get("needed_for") or []:
                if not isinstance(u, dict):
                    continue
                proto = u.get("protocol")
                if proto is not None and str(proto) not in workflow_ids:
                    fail(where, f"needed_for names protocol {proto!r}, which "
                                f"is not a workflow in _data/protocols.yml")
                for k in u:
                    if k not in NEEDED_FOR_KEYS:
                        fail(where, f"needed_for entry has a stray key {k!r}")

            for u in item.get("used_by") or []:
                if not isinstance(u, dict):
                    fail(where, f"used_by entry is not a mapping: {u!r:.40}")
                    continue
                proto = u.get("protocol")
                if proto is not None and str(proto) not in workflow_ids:
                    fail(where, f"used_by names protocol {proto!r}, which is "
                                f"not a workflow in _data/protocols.yml")
                for k in u:
                    if k not in USED_BY_KEYS:
                        fail(where, f"used_by entry has a stray key {k!r}")
                for required in ("protocol", "per_use", "unit", "basis"):
                    if required not in u:
                        fail(where, f"used_by for {proto!r} has no {required}")

        if len(categories) > 1:
            fail(section, f"mixed category: values {sorted(map(str, categories))} - "
                          f"a section is one category")

    # `counts:` is a summary of the file written by hand inside the file, so
    # it rots the moment anyone adds a row. It is worth keeping only if it is
    # checked; otherwise it is a confident wrong number on a public page.
    counts = data.get("counts") or {}
    expected = {"items": sum(len(data[s]) for s in core)}
    for s in APPENDICES:
        expected[s] = len(data.get(s) or [])
    for status in sorted(CONSUMABLE_STATUSES):
        # A status nothing uses needs no line, but a line that is there is
        # checked - so removing the last `to_build` row does not leave a
        # stale 3 behind.
        if tally[status] or status in counts:
            expected[status] = tally[status]
    for k, want in expected.items():
        got = counts.get(k)
        if got is None:
            fail("consumables.yml counts", f"has no {k}: (should be {want})")
        elif got != want:
            fail("consumables.yml counts", f"{k}: {got}, but the file holds {want}")

    return len(seen_ids), len(core)


def main():
    instruments = yaml.safe_load((ROOT / "_data/instruments.yml").read_text())

    rac_ids = {r["id"] for r in instruments["racs"]}
    keys = set()

    for i in instruments["instruments"]:
        key = i.get("key")
        if not key:
            fail("instruments.yml", f"entry with no key: {i.get('name')}")
            continue
        if key in keys:
            fail("instruments.yml", f"duplicate key {key!r}")
        keys.add(key)
        if i["status"] not in INSTRUMENT_STATUSES:
            fail(key, f"unknown status {i['status']!r}")
        if i["status"] == "quoted":
            if i.get("rac") not in rac_ids:
                fail(key, f"rac {i.get('rac')!r} is not a defined cart")
            if not i.get("role"):
                fail(key, "quoted instrument with no role")

    # A cart that is installed must carry something. A phase2 cart is a
    # position the layout reserves, so it is allowed to be empty - that is
    # what reserving it means.
    placed = [i["rac"] for i in instruments["instruments"] if i["status"] == "quoted"]
    reserved = {r["id"] for r in instruments["racs"] if r.get("status") == "phase2"}
    for r in instruments["racs"]:
        if r["id"] not in placed and r["id"] not in reserved:
            fail("instruments.yml", f"cart {r['id']} is installed but has no instrument on it")

    # instruments.yml is generated. If someone edits it by hand the next build
    # silently reverts them, so say so rather than let them find out later.
    head = (ROOT / "_data/instruments.yml").read_text(errors="replace")[:200]
    if "GENERATED" not in head:
        fail("instruments.yml", "missing its GENERATED header - it is written by "
                                "scripts/build_pages.py from _data/protocols.yml")

    # The decisions register lives in the internal repo: a public list of what
    # is unsettled reads as a list of what the facility cannot do. Nothing here
    # should reintroduce it.
    if (ROOT / "_data/decisions.yml").exists():
        fail("decisions.yml", "is back in the public repo - it belongs in "
                              "protein-design-foundry-internal")

    # This repository is public, and the rule is that a page carries a
    # decision and its date, not the person who made it. Twice in one week a
    # session put the lead's first name into a source comment - once in a
    # data file, once in a script block that gets inlined into a served page -
    # and both times every check passed and the name went live. CLAUDE.md
    # documents the grep that would have caught it; nothing ran it. This does.
    #
    # The one allowed use is the `lead:` line in a project's front matter,
    # which is ordinary authorship credit, plus CLAUDE.md itself, which is
    # instructions for sessions rather than a page and which the lead has
    # asked to keep as it is. Git author metadata is settled as acceptable
    # and is not in tracked content, so this never sees it.
    #
    # The patterns are assembled rather than written out, so that adding this
    # check does not itself put another copy of the name in the repository.
    needles = ["".join(["Sof", "ia"]), "".join(["sofia", ".bali@"])]
    allowed_whole_file = {"CLAUDE.md"}
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT).as_posix()
        if rel.startswith((".git/", "_site/", "vendor/", ".jekyll-cache/")):
            continue
        if rel in allowed_whole_file:
            continue
        try:
            text = path.read_text()
        except (UnicodeDecodeError, OSError):
            continue
        for n, line in enumerate(text.split("\n"), 1):
            if not any(x in line for x in needles):
                continue
            # the allowed case: `lead: <name>` in a project's front matter
            if rel.startswith("_projects/") and line.strip().startswith("lead:"):
                continue
            fail(f"{rel}:{n}",
                 "names a person in a public repository - carry the decision "
                 "and its date instead. If this is genuine authorship credit, "
                 "it belongs on a `lead:` line in _projects/")

    # `cites:` on a workflow, against the citation audit.
    #
    # Lane note: this file belongs to the Jekyll layer. This block is the one
    # exception and it was agreed in words before it was written - priority 3
    # of reference/site-audit.md assigns the cites: validation to the
    # schematics lane, which owns `workflows:` in protocols.yml, and the
    # Jekyll lane confirmed it. Nothing else in this file was touched. A
    # later change to the cites: rules belongs to whoever owns `workflows:`;
    # the rest of the file does not.
    #
    # reference/protocols/00-citation-audit.md resolved every DOI it asserts
    # live against the Crossref REST API on 2026-11-23 and states that nothing
    # in it is cited from memory. That standard is only worth anything if the
    # data file cannot drift away from it, so every doi: under workflows:
    # must appear in the audit - the same pointer check `programme:` gets
    # against programmes.yml, for the same reason: a citation nobody verified
    # is worse than no citation, because it reads as though somebody did.
    #
    # It does not check the other direction. The audit holds candidate
    # citations it deliberately does not adopt, so a DOI in the audit and not
    # in the data is the normal case, not a fault.
    # Matched as substrings of the audit rather than by pulling DOIs out of it
    # with a pattern: Hanahan 1983 is 10.1016/s0022-2836(83)80284-8 and the
    # brackets inside it end any regex that also has to stop at the bracket
    # closing a markdown link. Asking whether the audit contains this string
    # is the question anyway.
    audit = ROOT / "reference/protocols/00-citation-audit.md"
    audit_text = audit.read_text().lower() if audit.exists() else None
    if audit_text is None:
        fail("_data/protocols.yml", "reference/protocols/00-citation-audit.md is "
                                    "gone, so cites: cannot be checked against it")

    protos = yaml.safe_load((ROOT / "_data/protocols.yml").read_text())
    for w in protos.get("workflows") or []:
        wid = w.get("id")
        cites = w.get("cites")
        if not cites:
            fail("_data/protocols.yml", f"workflow {wid!r} has no cites: - a protocol "
                                        f"with no published source says so, it does "
                                        f"not leave the key off")
            continue
        extra = set(cites) - {"derives_from", "components", "no_protocol_source"}
        if extra:
            fail("_data/protocols.yml",
                 f"workflow {wid!r}: cites: has {', '.join(sorted(extra))}, which is "
                 f"neither derives_from:, components: nor no_protocol_source:")
        for key in ("derives_from", "components"):
            if not isinstance(cites.get(key), list):
                fail("_data/protocols.yml",
                     f"workflow {wid!r}: cites.{key} must be a list, empty if the "
                     f"audit found nothing")
        # An empty derives_from: is only a statement that somebody looked if it
        # is paired with the reason. This is the half the audit asked for.
        derives = cites.get("derives_from") or []
        if bool(derives) == bool(cites.get("no_protocol_source")):
            fail("_data/protocols.yml",
                 f"workflow {wid!r}: cites: needs exactly one of a non-empty "
                 f"derives_from: or a no_protocol_source: line saying what the "
                 f"protocol is instead")
        for entry in derives + (cites.get("components") or []):
            if not isinstance(entry, dict):
                fail("_data/protocols.yml", f"workflow {wid!r}: a cites: entry is not "
                                            f"a mapping")
                continue
            for required in ("cite", "doi"):
                if not entry.get(required):
                    fail("_data/protocols.yml",
                         f"workflow {wid!r}: a cites: entry has no {required}:")
            doi = str(entry.get("doi") or "").lower()
            if audit_text is not None and doi and doi not in audit_text:
                fail("_data/protocols.yml",
                     f"workflow {wid!r}: doi {entry.get('doi')!r} is not in "
                     f"reference/protocols/00-citation-audit.md. Verify it there "
                     f"first - this file does not hold unverified citations")
        for entry in cites.get("components") or []:
            if isinstance(entry, dict) and not entry.get("for"):
                fail("_data/protocols.yml",
                     f"workflow {wid!r}: a component citation has no for:, so it does "
                     f"not say which reagent or step it is the source of")

    # The five archetypes in programmes.yml and the five worked examples in
    # _projects/ were disjoint sets until 2026-12-07, so neither page could
    # show the other - although the comment on the `enzymes` entry already
    # said "_projects/ and the route table point at it". `programme:` is that
    # pointer, and it is checked here the same way `exercises:` is: a typo in
    # it would otherwise just mean a project quietly belongs to nothing.
    progs = yaml.safe_load((ROOT / "_data/programmes.yml").read_text())
    programme_ids = {str(p["id"]) for p in progs.get("programmes") or []}

    projects = sorted((ROOT / "_projects").glob("*.md"))
    if not projects:
        fail("_projects", "no project files")
    for path in projects:
        fm, body = front_matter(path)
        if fm is None:
            continue
        for required in ("title", "summary", "status", "lead", "programme"):
            if not fm.get(required):
                fail(path.name, f"missing {required}")
        if fm.get("status") not in PROJECT_STATUSES:
            fail(path.name, f"unknown status {fm.get('status')!r}")
        prog = fm.get("programme")
        if prog is not None and prog not in programme_ids:
            fail(path.name, f"programme {prog!r}, which is not an id in "
                            f"_data/programmes.yml ({', '.join(sorted(programme_ids))})")
        for k in fm.get("exercises", []):
            if k not in keys:
                fail(path.name, f"exercises {k!r}, which is not an instrument key")
        if len(body.strip()) < 200:
            fail(path.name, "almost no prose; a project page needs to say something")

    sheets = sorted((ROOT / "_instruments").glob("*.md"))
    documented = set()
    for path in sheets:
        fm, body = front_matter(path)
        if fm is None:
            continue
        key = fm.get("key")
        if key not in keys:
            fail(path.name, f"key {key!r}, which is not in instruments.yml")
            continue
        if key in documented:
            fail(path.name, f"second spec sheet for {key!r}")
        documented.add(key)
        if path.stem != key:
            fail(path.name, f"filename does not match key {key!r}, so the URL will not")
        if not fm.get("standfirst"):
            fail(path.name, "no standfirst, so the page opens on a bare heading")
        specs = fm.get("specs") or []
        if len(specs) < 3:
            fail(path.name, "fewer than three specs; this is a specification page")
        for s in specs:
            if not s.get("label") or s.get("value") in (None, ""):
                fail(path.name, f"spec row with an empty side: {s!r}")
            # `{label: Seal stock, value: Roll-fed, so a long run does not need
            # a film change}` is a flow mapping, so YAML reads the clause after
            # the second comma as a THIRD key with a null value and the spec
            # table silently loses it. label and value both survive, which is
            # why the check above waves it through. Any other key is that trap.
            for k, v in s.items():
                if k not in ("label", "value"):
                    fail(path.name, f"spec row has a stray key {k!r} "
                                    f"(value {v!r}) - this is the flow-mapping "
                                    f"comma trap: quote the value")
        if len(body.strip()) < 400:
            fail(path.name, "almost no prose; the table alone is a datasheet, not a page")

    for i in instruments["instruments"]:
        if i["status"] == "quoted" and i["key"] not in documented:
            note(i["key"], "quoted instrument with no spec sheet")

    check_duplicate_keys()
    protocols = yaml.safe_load((ROOT / "_data/protocols.yml").read_text())
    workflow_ids = {str(w["id"]) for w in protocols.get("workflows") or []}
    consumables = check_consumables(workflow_ids)

    # the device set, the gates and the workflows, checked against each other
    # by the same code that builds the pages
    try:
        sys.path.insert(0, str(ROOT / "scripts"))
        import build_pages
        g, st, pr, pg = build_pages.load()
        build_pages.check(g, st, pr, pg)
    except SystemExit:
        fail("build_pages.check", "the device set, gates and workflows disagree - "
                                  "run python3 scripts/build_pages.py for the detail")
    except Exception as exc:                      # a missing file, a YAML error
        fail("build_pages.check", f"could not run: {exc}")

    line = (f"{len(keys)} instruments on {len(rac_ids)} carts, "
            f"{len(projects)} projects, {len(sheets)} spec sheets")
    if consumables:
        line += f", {consumables[0]} consumable lines in {consumables[1]} categories"
    print(line)
    if NOTES:
        print(f"\n{len(NOTES)} note(s):")
        for n in NOTES:
            print("  -", n)
    if PROBLEMS:
        print(f"\n{len(PROBLEMS)} problem(s):")
        for p in PROBLEMS:
            print("  !", p)
        return 1
    print("clean")
    return 0


if __name__ == "__main__":
    sys.exit(main())
