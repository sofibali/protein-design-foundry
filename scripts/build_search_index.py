#!/usr/bin/env python3
"""Build the search index the site searches, from the files the site is made of.

    python3 scripts/build_search_index.py

      static/search-index.json    GENERATED - do not edit by hand

One JSON file, fetched by static/search.html and by the search block on the
proposal page. There is no backend here and never will be: GitHub Pages serves
static files, so the whole index goes to the browser and the matching happens
there.

Deliberately NOT part of scripts/build_pages.py. That script is shared by two
lanes region by region and is edited in both; this one reads its outputs and
writes a file nothing else touches, so it can be run by anybody at any time
without colliding.

What goes in, and where each kind comes from:

  protocol    _data/protocols.yml `workflows:` - 15 of them, with their steps,
              their gates and the instruments they bind
  instrument  _data/instruments.yml, which build_pages.py generates from
              protocols.yml and merges with _data/future.yml - 20, three of
              which are not on the floor and so have no page of their own
  capability  capabilities/*.md, body included, because "is there a size
              exclusion step" is answered by a sentence in the middle of
              limits.md and not by its title
  project     _projects/*.md

Every entry carries a `text` blob that is what gets matched, and a `url` that
is absolute from the server root (baseurl included) so the same index works
from static/search.html and from static/pages/intake.html, which sit at
different depths.
"""
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "static" / "search-index.json"

# Read from the builder rather than restated here, so one edit moves both.
sys.path.insert(0, str(ROOT / "scripts"))
from build_pages import WITHHELD_WORKFLOWS  # noqa: E402

# Each doc's matched text is capped so one long instrument sheet cannot make
# the index several hundred KB on its own. The cap is generous: nothing in the
# repository currently reaches it, and it is here so that it cannot.
TEXT_CAP = 6000


def site_root():
    """The site's own address, url + baseurl, exactly as build_pages.py does it.

    Absolute and not root-relative, for the reason site_url() in
    scripts/build_pages.py gives: the built pages are mailed and opened off a
    disk, so a result linking to "/inventory/echo/" would resolve against
    whatever host the file is sitting on. The two search surfaces also sit at
    different depths - static/search.html and static/pages/intake.html - so a
    relative link would have to be one thing in one and another in the other.
    One absolute address is right from everywhere.
    """
    cfg = yaml.safe_load((ROOT / "_config.yml").read_text(encoding="utf-8"))
    return (cfg.get("url", "") + cfg.get("baseurl", "")).rstrip("/")


def slug(stem):
    """Jekyll's :name permalink is the SLUG of the filename.

    steristore_cold.md is served at /inventory/steristore-cold/, and a link
    to the underscore form 404s. scripts/check_templates.py applies the same
    rule for the same reason; this is the second place it has to be right.
    """
    return stem.replace("_", "-")


def frontmatter(path):
    """(front matter dict, body) for a Jekyll page."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return {}, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}, text
    try:
        fm = yaml.safe_load(parts[1]) or {}
    except yaml.YAMLError as e:
        sys.exit(f"{path.relative_to(ROOT)}: front matter does not parse - {e}")
    return fm, parts[2]


def plain(md):
    """Markdown and Liquid down to the words a reader would search for.

    Not a Markdown parser and does not need to be: this output is never
    rendered, only matched and shown as a snippet, so the only requirement is
    that no markup leaks into a snippet and no word is lost.
    """
    s = md
    s = re.sub(r"\{%.*?%\}", " ", s, flags=re.S)        # liquid tags
    s = re.sub(r"\{\{.*?\}\}", " ", s, flags=re.S)      # liquid output
    s = re.sub(r"```.*?```", " ", s, flags=re.S)        # fenced code
    s = re.sub(r"<[^>]+>", " ", s)                      # html tags
    s = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", s)         # images
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)      # links keep their text
    s = re.sub(r"[`*_#>|]+", " ", s)                    # emphasis, headings, tables
    s = re.sub(r"&[a-z]+;", " ", s)                     # entities
    # A Markdown table's separator row is |---|---|---|, and taking the pipes
    # out leaves "--- --- --- ---" in the middle of every snippet cut from a
    # page that has a table in it. The capability pages are mostly tables.
    s = re.sub(r"(?:(?<=\s)|^)-{2,}(?=\s|$)", " ", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def join(*bits):
    """One searchable blob from whatever was passed, flattened and de-nulled."""
    out = []

    def walk(v):
        if v is None or isinstance(v, bool):
            return
        if isinstance(v, (str, int, float)):
            s = str(v).strip()
            if s:
                out.append(s)
        elif isinstance(v, dict):
            for x in v.values():
                walk(x)
        elif isinstance(v, (list, tuple)):
            for x in v:
                walk(x)

    walk(bits)
    return re.sub(r"\s+", " ", " ".join(out)).strip()[:TEXT_CAP]


def anchor(wf_id):
    """The per-protocol anchor, built to match pages/workflows.html exactly.

    The character class is spelled out rather than written `\\w` for two
    reasons, both found by review rather than by a test. Python's `\\w` is
    Unicode-aware and JavaScript's is ASCII-only, so the two would silently
    disagree the first time a protocol id carried a non-ASCII character;
    there are none today, which is precisely why nothing would have caught
    it. And the earlier version put this expression inside an f-string,
    where a backslash is a SyntaxError on Python 3.11 and below - CI pins
    3.12 so it ran, but it would have failed on an older interpreter for a
    reason that has nothing to do with search.
    """
    return "wf-" + re.sub(r"[^A-Za-z0-9_]+", "-", wf_id)


def protocols(base, protos, labels):
    """The 15 workflows, with the words their steps are written in.

    The url carries a per-protocol anchor. workflows.html renders every
    protocol from JS and reads location.hash as a ROUTE id, so #4.6 used to
    select the default route instead; it now also understands a wf- anchor,
    scrolls to that card and opens it. The slug is built the same way in both
    places - non-word runs become a dash - so 4.6 is wf-4-6 and CF2H is
    wf-CF2H. Change the slug here and in pages/workflows.html together.
    """
    docs = []
    for w in protos["workflows"]:
        # Withheld workflows are filtered out of the page payload by
        # build_pages.withhold(), so an index entry for one would link to an
        # anchor that is not on the page - worse than no hit, because the
        # search looks like it works and the page looks broken. Imported from
        # the builder so the two lists cannot drift apart. Added 2026-12-13
        # with the crystallography withdrawal.
        if w["id"] in WITHHELD_WORKFLOWS:
            continue
        binds = [labels.get(i, i) for i in (w.get("deck") or [])]
        holds = [labels.get(i, i) for i in (w.get("holds") or [])]
        gates = w.get("gates") or []
        steps = w.get("steps") or []
        meta = " · ".join(str(x) for x in [
            w["id"], w.get("status", ""), w.get("scale", ""), w.get("time", "")] if x)
        docs.append({
            "kind": "protocol",
            "id": "protocol:" + w["id"],
            "title": w["name"],
            "sub": w.get("sub", "") or w.get("gives", ""),
            "meta": meta,
            # The id leads the tags so that searching "4.6" ranks protocol 4.6
            # first. It is in the text either way, but so is "74.6 cm deep" on
            # the Echo sheet, and a substring match cannot tell those apart.
            "tags": [w["id"]] + binds + holds + gates,
            "url": f"{base}/static/pages/workflows.html#{anchor(w['id'])}",
            "text": join(w["id"], w["name"], w.get("short"), w.get("sub"),
                         w.get("gives"), w.get("input"), w.get("output"),
                         w.get("phase"), w.get("status"), w.get("scale"),
                         w.get("time"), gates, binds, holds,
                         [(s.get("step"), s.get("hand"), s.get("deck")) for s in steps],
                         (w.get("cost") or {}).get("binds")),
        })
    return docs


def instruments(base, inv, pages):
    """The 20 devices, as the inventory renders them.

    Read from the GENERATED _data/instruments.yml rather than from
    protocols.yml, so that a search result and the inventory table can never
    disagree about what is on the floor: that file is already the merge of
    protocols.yml and future.yml, and it is what the Jekyll side queries.
    Three of the twenty are not on the floor and have no page; they link to
    the inventory index, which is where they are listed.
    """
    docs = []
    for i in inv["instruments"]:
        key = i["key"]
        page = pages.get(key)
        url = f"{base}/inventory/{slug(key)}/" if page else f"{base}/inventory/"
        body = plain(page[1]) if page else ""
        fm = page[0] if page else {}
        rac = i.get("rac")
        meta = " · ".join(x for x in [
            i.get("vendor", ""),
            f"cart {rac}" if rac else "",
            "" if i.get("status") == "quoted" else i.get("status", "")] if x)
        docs.append({
            "kind": "instrument",
            "id": "instrument:" + key,
            "title": i["name"],
            "sub": i.get("role", ""),
            "meta": meta,
            "tags": [key] + ([i["vendor"]] if i.get("vendor") else []),
            "url": url,
            "text": join(i["name"], key, i.get("vendor"), i.get("role"),
                         i.get("note"), fm.get("title"), fm.get("standfirst"),
                         [(s.get("label"), s.get("value"))
                          for s in (fm.get("specs") or []) if isinstance(s, dict)],
                         fm.get("unknown"), body),
        })
    return docs


def capabilities(base):
    """capabilities/*.md, body and all.

    The body matters more here than anywhere else: what someone wants to know
    is whether the deck can do size exclusion, and the answer to that is a
    sentence in the middle of limits.md under a heading that says "Limits".
    """
    docs = []
    for p in sorted((ROOT / "capabilities").glob("*.md")):
        fm, body = frontmatter(p)
        url = (f"{base}/capabilities/" if p.name == "index.md"
               else f"{base}/capabilities/{slug(p.stem)}/")
        docs.append({
            "kind": "capability",
            "id": "capability:" + p.stem,
            "title": fm.get("title", p.stem),
            "sub": fm.get("standfirst", ""),
            "meta": "",
            "tags": [],
            "url": url,
            "text": join(fm.get("title"), fm.get("standfirst"), plain(body)),
        })
    return docs


def projects(base):
    """The foundational test projects.

    `lead:` is deliberately NOT read into the blob. It is ordinary authorship
    credit where it is, in _projects/, and the convention grep in CLAUDE.md
    expects a person's name to appear there and nowhere else. Copying it into
    a generated file would put a second class of hit in front of whoever runs
    that grep next, to make searching by lead work on a four-project list.
    """
    docs = []
    for p in sorted((ROOT / "_projects").glob("*.md")):
        fm, body = frontmatter(p)
        # Jekyll drops published: false from site.projects, so the page is not
        # built and the index must not point at it either - a search hit on a
        # URL that 404s is worse than no hit. Added 2026-12-13 for the
        # crystallography project; see its front matter for why.
        if fm.get("published") is False:
            continue
        docs.append({
            "kind": "project",
            "id": "project:" + p.stem,
            "title": fm.get("title", p.stem),
            "sub": fm.get("summary", ""),
            "meta": " · ".join(x for x in [fm.get("status", ""),
                                           fm.get("scale", "")] if x),
            "tags": list(fm.get("exercises") or []),
            "url": f"{base}/projects/{slug(p.stem)}/",
            "text": join(fm.get("title"), fm.get("summary"), fm.get("status"),
                         fm.get("scale"), fm.get("exercises"),
                         fm.get("tests"), plain(body)),
        })
    return docs


def main():
    base = site_root()
    protos = yaml.safe_load((ROOT / "_data" / "protocols.yml").read_text(encoding="utf-8"))
    inv = yaml.safe_load((ROOT / "_data" / "instruments.yml").read_text(encoding="utf-8"))
    labels = {i["id"]: i.get("label", i["id"]) for i in protos["instruments"]}
    pages = {p.stem: frontmatter(p) for p in (ROOT / "_instruments").glob("*.md")}

    docs = (protocols(base, protos, labels)
            + instruments(base, inv, pages)
            + capabilities(base)
            + projects(base))

    # An entry nothing can be matched against is an entry that will never be
    # returned, and a duplicate id would make two hits look like one. Both are
    # build faults rather than data faults, so they fail here.
    seen = set()
    for d in docs:
        if d["id"] in seen:
            sys.exit(f"duplicate index id: {d['id']}")
        seen.add(d["id"])
        if not d["text"]:
            sys.exit(f"{d['id']} has no searchable text")
        if not d["title"]:
            sys.exit(f"{d['id']} has no title")

    counts = {}
    for d in docs:
        counts[d["kind"]] = counts.get(d["kind"], 0) + 1

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(
        # No build date in here. It was never read by anything, and a
        # self-reported one lies: this file claimed 2026-11-30 while counting
        # four projects against five on disk. git says when a generated file
        # was last written, and git cannot be wrong about it. Dropping it also
        # makes the index byte-identical for a given tree, which is what lets
        # CI diff the build against what is committed.
        {"counts": counts, "docs": docs},
        ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1e3:.0f} KB)")
    print("  " + ", ".join(f"{v} {k}" for k, v in sorted(counts.items())))


if __name__ == "__main__":
    main()
