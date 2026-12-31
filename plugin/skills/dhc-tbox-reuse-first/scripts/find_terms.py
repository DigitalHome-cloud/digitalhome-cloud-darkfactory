#!/usr/bin/env python3
"""Find existing T-Box terms before drafting a new dhc: one (skill dhc-tbox-reuse-first).

Searches schema/tbox/Brick+extensions.ttl (Brick + REC + s223) and the DHC
T-Box (dhc-core.ttl, dhc-app-metadata.ttl) for classes, properties and
individuals whose local name, label or comment matches each keyword.

Deprecated terms are flagged with the replacement the baseline names
(brick:deprecationMitigationMessage / owl:deprecated), so a deprecated REC
class is never picked over its Brick successor.

    find_terms.py [--core DIR] [--kind class|property|any] [--limit N] KEYWORD...

    find_terms.py rack shelf "rack unit" hostname subnet dhcp "mac address"

DIR is repos/core (default: found from the current directory, or
../wt-core-inventory, or repos/core under the umbrella). Read-only.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

try:
    from rdflib import Graph, URIRef, RDF, RDFS, OWL
    from rdflib.namespace import SKOS
except ImportError:  # pragma: no cover
    sys.exit("rdflib is needed: pip install rdflib")

BRICK = "https://brickschema.org/schema/Brick#"
PREFIXES = {
    "https://brickschema.org/schema/Brick#": "brick:",
    "https://w3id.org/rec#": "rec:",
    "http://data.ashrae.org/standard223#": "s223:",
    "https://digitalhome.cloud/ontology#": "dhc:",
    "https://brickschema.org/schema/Brick/ref#": "ref:",
    "http://www.w3.org/2000/01/rdf-schema#": "rdfs:",
    "http://qudt.org/schema/qudt/": "qudt:",
}
CLASS_TYPES = {OWL.Class, RDFS.Class, URIRef("http://data.ashrae.org/standard223#Class")}
NOISE = ("https://brickschema.org/schema/BrickTag#", "https://brickschema.org/schema/BrickShape#")
# Words the baseline abbreviates or names differently (keyword word → also try).
SYNONYMS = {"unit": ["ru", "rus"], "units": ["ru", "rus"], "ip": ["ipaddress"], "mac": ["macaddress"],
            "wifi": ["wireless"], "lan": ["network", "ethernet"], "shelf": ["shelving", "rack"],
            "cabinet": ["rack", "enclosure"], "server": ["ict hardware"], "router": ["network router"]}
PROP_TYPES = {OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty, RDF.Property,
              OWL.AsymmetricProperty, OWL.SymmetricProperty, OWL.TransitiveProperty,
              URIRef(BRICK + "Relationship")}
DEFINITION = URIRef("http://www.w3.org/2004/02/skos/core#definition")
MITIGATION = URIRef(BRICK + "deprecationMitigationMessage")
S223_RELATIONS = {URIRef("http://data.ashrae.org/standard223#Relation"),
                  URIRef("http://data.ashrae.org/standard223#SymmetricRelation"),
                  URIRef("http://data.ashrae.org/standard223#RelationWithInverse")}


def short(u: str) -> str:
    for ns, p in PREFIXES.items():
        if u.startswith(ns):
            return p + u[len(ns):]
    return u


def find_core(arg: str | None) -> Path:
    cands = [Path(arg)] if arg else []
    here = Path.cwd()
    cands += [here, here / "repos/core", here.parent / "wt-core-inventory", here.parent.parent / "repos/core"]
    for c in cands:
        if (c / "schema/tbox/Brick+extensions.ttl").exists():
            return c
    sys.exit("No repos/core found (schema/tbox/Brick+extensions.ttl); pass --core.")


def load(core: Path) -> tuple[Graph, set[str]]:
    g = Graph()
    g.parse(core / "schema/tbox/Brick+extensions.ttl", format="turtle")
    dhc_subjects: set[str] = set()
    for f in ("dhc-core.ttl", "dhc-app-metadata.ttl"):
        p = core / "schema/tbox" / f
        if p.exists():
            d = Graph().parse(p, format="turtle")
            dhc_subjects |= {str(s) for s in d.subjects() if isinstance(s, URIRef)}
            g += d
    return g, dhc_subjects


def kind_of(g: Graph, s: URIRef) -> str:
    types = set(g.objects(s, RDF.type))
    if types & CLASS_TYPES:
        return "class"
    if types & PROP_TYPES or types & S223_RELATIONS:
        return "property"
    if types:
        return "individual"
    return ""


def text(g: Graph, s: URIRef) -> tuple[str, str]:
    labels = [str(o) for o in g.objects(s, RDFS.label)]
    comment = next((str(o) for p in (RDFS.comment, DEFINITION, SKOS.definition) for o in g.objects(s, p)), "")
    en = next((str(o) for o in g.objects(s, RDFS.label) if getattr(o, "language", None) in (None, "en")), labels[0] if labels else "")
    return en, comment


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("keywords", nargs="+")
    ap.add_argument("--core")
    ap.add_argument("--kind", choices=["class", "property", "any"], default="any")
    ap.add_argument("--limit", type=int, default=12)
    a = ap.parse_args()

    g, dhc = load(find_core(a.core))
    subjects = {s for s in g.subjects(RDF.type, None) if isinstance(s, URIRef)}
    for kw in a.keywords:
        words = [w for w in re.split(r"[\s_\-]+", kw.lower()) if w]
        hits = []
        def has(hay: str, w: str) -> bool:
            return w in hay or any(x in hay.split() or x in hay.replace(" ", "") for x in SYNONYMS.get(w, []))

        for s in subjects:
            if str(s).startswith(NOISE):
                continue
            k = kind_of(g, s)
            if not k or (a.kind != "any" and k != a.kind):
                continue
            local = re.sub(r"([a-z])([A-Z])", r"\1 \2", str(s).split("#")[-1].split("/")[-1]).replace("_", " ").replace("-", " ").lower()
            label, comment = text(g, s)
            hay_name = f"{local} {label.lower()}"
            if all(has(hay_name, w) for w in words):
                score = 0 if local.replace(" ", "") == "".join(words) else 1
            elif all(has(comment.lower(), w) for w in words):
                score = 2
            elif len(words) > 1 and any(len(w) > 3 and has(hay_name, w) for w in words):
                score = 3  # a partial match: read it, it may still be the term
            else:
                continue
            dep = (s, OWL.deprecated, None) in g
            mit = next((str(o) for o in g.objects(s, MITIGATION)), "")
            hits.append((score, dep, short(str(s)), k, label, comment, mit, str(s) in dhc))
        hits.sort(key=lambda h: (h[0], h[1], len(h[2])))
        print(f"\n== {kw} ({len(hits)} found)")
        if not hits:
            print("   nothing: a real gap; draft a dhc: term (see the skill).")
        for score, dep, name, k, label, comment, mit, own in hits[: a.limit]:
            flag = " [DEPRECATED]" if dep else ""
            where = " (dhc T-Box)" if own else ""
            print(f" - {name}  {k}{flag}{where}  {label!s}")
            if comment:
                print(f"     {comment[:160]}")
            if mit:
                print(f"     → {mit[:160]}")


if __name__ == "__main__":
    main()
