#!/usr/bin/env python3
"""A ratchet over the findings in reference/site-audit.md.

The audit of 2026-12-11 counted six things that are wrong today and will stay
wrong for a while: prose living in data files, projects with no hypothesis,
protocols with no citation, built pages that are blank without JavaScript,
inline CSS, and the palette declared in more than one place.

None of them can be fixed in one commit, so this does not fail on the counts.
It fails when a count **goes up**. Today's numbers are frozen in
`scripts/audit-baseline.yml` and every one of them is a ceiling: a change may
leave a number where it is or lower it, never raise it.

It also fails when a count goes DOWN, which is deliberate and is the half that
makes it a ratchet rather than a speed limit. An improvement that is not
written into the baseline is an improvement the next commit is free to undo.
The failure message prints the replacement baseline ready to paste, so paying
for it costs one edit.

Run it the same way as the other two:

    python3 scripts/check_audit.py

Lane note: the counts cross every lane, so nobody owns this file alone. Raising
a ceiling is a decision about scope and belongs in a commit message that says
why, not in a quiet edit of the baseline.
"""

import pathlib
import re
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASELINE = ROOT / "scripts" / "audit-baseline.yml"

# A value of this many words or more is prose, not data. 28 is not a law; it is
# where the audit drew the line, chosen because every field above it in
# protocols.yml reads as a paragraph and nothing below it does.
PROSE_WORDS = 28

# Where the palette is allowed to be declared. The built pages are deliberately
# self-contained, so they each carry a copy today; that is the count this
# metric exists to drive down.
TOKEN_FILES = sorted(
    [*(ROOT / "pages").glob("*.html"),
     ROOT / "static" / "css" / "main.css",
     ROOT / "static" / "search.html"]
)


def strings(node):
    """Every string value anywhere in a parsed YAML document."""
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for value in node.values():
            yield from strings(value)
    elif isinstance(node, list):
        for value in node:
            yield from strings(value)


def front_matter(path):
    text = path.read_text(encoding="utf-8")
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}
    return yaml.safe_load(parts[1]) or {}


def measure():
    counts = {}

    # 1. Prose in data files. instruments.yml is generated from protocols.yml,
    #    so counting it as well would charge the same words twice.
    prose = 0
    for path in sorted((ROOT / "_data").glob("*.yml")):
        if path.name == "instruments.yml":
            continue
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        prose += sum(1 for s in strings(doc) if len(s.split()) >= PROSE_WORDS)
    counts["data_prose_fields"] = prose

    # 2. Projects with no stated hypothesis.
    counts["projects_without_hypothesis"] = sum(
        1 for p in sorted((ROOT / "_projects").glob("*.md"))
        if not front_matter(p).get("hypothesis")
    )

    # 3. Protocols with nothing connecting them to reference/protocols/.
    protocols = yaml.safe_load(
        (ROOT / "_data" / "protocols.yml").read_text(encoding="utf-8"))
    counts["workflows_without_cites"] = sum(
        1 for w in protocols.get("workflows", []) if not w.get("cites")
    )

    # 4. Built pages that render nothing without JavaScript.
    counts["pages_without_noscript"] = sum(
        1 for p in sorted((ROOT / "pages").glob("*.html"))
        if "<noscript" not in p.read_text(encoding="utf-8")
    )

    # 5. Lines of CSS inlined into page templates rather than shared.
    inline = 0
    for path in sorted((ROOT / "pages").glob("*.html")):
        for block in re.findall(r"(?is)<style>(.*?)</style>",
                                path.read_text(encoding="utf-8")):
            inline += block.count("\n")
    counts["inline_css_lines"] = inline

    # 6. Files that declare the palette rather than referring to it.
    counts["token_declaration_sites"] = sum(
        1 for path in TOKEN_FILES
        if path.exists() and "--accent:#" in path.read_text(encoding="utf-8")
    )

    return counts


def main():
    counts = measure()
    baseline = yaml.safe_load(BASELINE.read_text(encoding="utf-8"))
    ceilings = baseline["ceilings"]

    worse, better = [], []
    width = max(len(k) for k in counts)
    for key in sorted(counts):
        now, was = counts[key], ceilings.get(key)
        if was is None:
            worse.append(f"{key} is not in the baseline at all")
            mark = "NEW"
        elif now > was:
            worse.append(f"{key}: {was} -> {now}")
            mark = "WORSE"
        elif now < was:
            better.append(f"{key}: {was} -> {now}")
            mark = "better"
        else:
            mark = "held"
        print(f"  {key:<{width}}  {now:>5}  (ceiling {was})  {mark}")

    if not worse and not better:
        print("clean")
        return 0

    if worse:
        print("\nThese went the wrong way:")
        for line in worse:
            print(f"  {line}")
        print("\nreference/site-audit.md says what each one is and why it "
              "matters. Lower it, or raise the ceiling in a commit that says "
              "why.")

    if better:
        print("\nThese improved, so the ceiling has to come down with them "
              "or the next commit may undo it:")
        for line in better:
            print(f"  {line}")
        print("\nReplace the ceilings block in scripts/audit-baseline.yml "
              "with:\n")
        print("ceilings:")
        for key in sorted(counts):
            print(f"  {key}: {counts[key]}")

    return 1


if __name__ == "__main__":
    sys.exit(main())
