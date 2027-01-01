# ADR 0035: A home's plot comes from the official cadastre, by code, in open terms

Status: Accepted · 2027-01-01 · Extends ADR 0025, follows ADR 0033

## Context

The site plan (ADR 0025) shows a home's buildings and outdoor areas, drawn by hand. In France the state publishes the parcels and building outlines as open data, and drawing tools such as ArchiFacile already start from them.

Two ways were weighed: plugins per data source, or letting the language model translate what it reads into RDF.

## Decision

1. **Structured sources are read by code; what needs judgement is read by claude.ai.**
   - The cadastre is exact GeoJSON, so code translates it. A model could get a digit wrong without anyone noticing.
   - A floor plan is a matter of reading, so claude.ai proposes its rooms and zones and a person checks them.
   - In both cases core writes the graph, from ops, into a planning option. Nobody writes Turtle for spaces.
2. **No plugin system.** One small module per country, `amplify/functions/cadastre-shared/` in core, each with the same result: parcels and outlines around an address, and the chosen ones as spatial ops. France is the first.
3. **Offered by the home's country.** The Portal shows the Cadastre tab, and core answers, only for a home whose SmartHome ID begins with a country that is built in (`FR`).
4. **The source for France** is the state's Géoplateforme: its address search and Parcellaire Express (PCI), under the Licence Ouverte 2.0. No key is needed. The page names the source. The home's place is sent there when a person opens the Cadastre tab, and the page says so.
5. **The person picks their parcels on a map.** It opens around the home: its own plot once it has one, else the address stored with the home. It can be dragged, and lies over IGN's aerial photo (BD ORTHO, same licence), which the browser loads itself. Nothing is chosen from the address alone, because a rural address may be placed badly. They also say which building each outline is.
6. **Coordinates are never passed by a person or a chat.** Both name parcels and outlines, and core reads them from the source again. `cadastre` and `import_cadastre` are the chat's tools; typed-in parcels are refused.
7. **Open terms only,** no new `dhc:` term:
   - the parcel: INSPIRE's `cp:CadastralParcel`, with its national reference and registered area;
   - its outline: GeoSPARQL's `geo:asGeoJSON`, in WGS84, as published;
   - where the site plan lies: REC's `rec:Geotransform` on the site, north up;
   - the home holds it by `geo:sfContains`, with `dct:source` and `dct:date`.
8. **A parcel is no space.** Nothing goes in it and nobody redraws it: it is shown under the site plan and can be taken off. A building's outline becomes its `dhc:planGeometry`, which a person may correct.

## Consequences

- The plan now has a place on the map. Terrain, aerial photos or the sun's path can use it later.
- The cadastre gives a building's footprint, not its rooms, and isn't a survey: measure before building to it.
- INSPIRE's RDF vocabulary is a draft. Only four of its terms are used, so a change would be small.
- A home's first search needs the state's service to be up; what was taken stays in the home's graph.

## Related

- ADR 0018 (configurations), 0022 (claude.ai), 0025 (spaces), 0033 (modules, open vocabularies first).
