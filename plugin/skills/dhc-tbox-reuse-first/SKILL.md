---
name: dhc-tbox-reuse-first
description: Before any new dhc: term (class, property, individual) is drafted for the DHC T-Box, look for it in what the T-Box already has — Brick, REC and ASHRAE 223P in schema/tbox/Brick+extensions.ttl, then dhc-core.ttl and the SKOS vocabularies — so configurations stay REC + Brick + extensions compatible. Trigger whenever a feature seems to need a new term or a new rdf:type/predicate in a configuration graph (networks, racks, devices, spaces, the catalogue, boards, labels, the MCP's tools), when someone says "add a class", "we need a property for X", "model X in the ontology", "is there a Brick/REC term for X", when reviewing a draft in schema/draft/, and before handing terms to dhc-ontology-explorer's --promote. Also for claude.ai term proposals (propose_terms): check them the same way. Do NOT trigger for A-Box data that only uses existing terms, or for SHACL norm work.
---

# The T-Box: reuse first, then the smallest gap

The DHC T-Box sits on **Brick + REC + ASHRAE 223P** (the read-only baseline
`repos/core/schema/tbox/Brick+extensions.ttl`, ~75 000 lines). A configuration
that uses those terms is readable by any Brick or REC tool; one that uses a
`dhc:` twin of an existing term is not, and the twin has to be kept for ever.

So a new `dhc:` term is the **last** step, never the first. The rule came from
2026-12-13: twenty network terms (`dhc:LocalNetwork`, `dhc:NetworkCabinet`,
`dhc:uplink`, …) were drafted and promoted, then purged again, because REC and
Brick already had most of them (`rec:EquipmentCollection`, `brick:ICT_Rack`,
`rec:heightRUs`, `rec:mountedOn`, `s223:connectedTo`, `rec:IPAddress`,
`rec:MACAddress`).

## The steps

1. **List the concepts** the feature needs, in plain words: "a home's LAN",
   "a device's IP address", "a rack's height", "what a device sits on". For
   each, say whether it is a **class** (a kind of thing), a **property** (a
   fact or a link) or a **value** (one of a fixed set).

2. **Search** for each concept, from `repos/core` (or a core worktree):

   ```bash
   python3 <umbrella>/plugin/skills/dhc-tbox-reuse-first/scripts/find_terms.py \
       "ip address" hostname "rack units" shelf "equipment collection"
   ```

   It looks at local names, labels and comments in the baseline and the DHC
   T-Box, ranks exact names first, flags `[DEPRECATED]` terms with the
   baseline's own replacement, marks what is already `(dhc T-Box)`, and tries
   the baseline's spellings (`RU` for rack unit, `Wireless` for WiFi). Try two
   or three wordings per concept; read the comment of each hit, not only the
   name. `--kind class|property` narrows it.

3. **Pick, in this order:**
   1. **Brick**, when not deprecated (`brick:ICT_Rack`, `brick:Server`,
      `brick:Network_Router`, `brick:Wireless_Access_Point`, `brick:feeds`).
   2. **REC** (`rec:IPAddress`, `rec:MACAddress`, `rec:mountedOn`,
      `rec:heightRUs`, `rec:EquipmentCollection` + `rec:includes`,
      `rec:locatedIn`). A **deprecated** REC term (the ICT classes) is never
      used: take the Brick class its message names.
   3. **223P** for connections and media (`s223:connectedTo`,
      `s223:connected`, `s223:Signal-WiredEthernet`).
   4. **What DHC already has**: `dhc-core.ttl`, the SKOS vocabularies in
      `schema/skos/` (the function vocabulary has `network/controlled/router`
      and the like). A fixed set of values is better as SKOS concepts or
      existing individuals than as a free string.
   5. **Structure instead of a term**: a fact the graph already implies needs
      no predicate. The gateway is the router the collection includes; a
      mounted device's room is its rack's room; a value that belongs to a
      product (a modem's 32 reservations) is the article's, in the catalogue,
      not the T-Box's.
   6. **An open, published vocabulary** outside the baseline (darkfactory ADR
      0033 lists candidates: SAREF4WATR and ifcOWL for water, GBIF, TAXREF and
      Wikidata for plants, the GS1 Web Vocabulary for wine and beer). Check
      that the term exists, that it is maintained, and its licence.
   7. Only then, **a `dhc:` term for the gap**.

   A baseline property may be used without a declared domain or range, and it
   is not re-declared in `dhc-core.ttl`. Never subclass a baseline term just
   to rename it, and never add a `dhc:` term whose label matches a baseline
   term.

4. **Show the mapping** to the person before anything is drafted: one table,
   concept → the term chosen, or **gap** with one line on why nothing fits.
   Wait for their yes on the gaps.

5. **Draft only the gaps**, each anchored to its nearest baseline term
   (`rdfs:subClassOf brick:…`, `rdfs:subPropertyOf rec:…` when one fits), with
   an `rdfs:comment` that says what it is and, briefly, why the baseline lacks
   it. Then follow `dhc-ontology-explorer` (draft in `schema/draft/`, promote
   with `--promote`; never hand-edit `schema/tbox/`). Every new term also
   needs its overlay in `schema/draft/dhc-app-metadata.ttl` (`@de` and `@fr`
   labels, a `dhc:designView` from the test's list: governance, spatial,
   building, electrical, plumbing, heating, network, automation, compliance),
   promoted the same way. Then regenerate the copies the tests compare:
   `node scripts/mcp-concepts.mjs`, `node scripts/sync-template-shapes.mjs`,
   `node scripts/tbox-terms.mjs`, and run `npx vitest run`.

6. **Record the mapping** in the feature's ADR (the table of step 4), so the
   next reader sees which baseline terms the feature stands on.

## Traps

- **Purging a class takes its properties with it.** The explorer's `--purge`
  of a class also purges every property whose `rdfs:domain` is that class.
  Check `git diff schema/tbox/` after a purge.
- **Search the comment too.** `rec:heightRUs` does not contain "rack" or
  "unit"; `brick:hosts` is "relates ICT equipment to a point it exposes on
  the network".
- **Deprecated REC ICT classes** (`rec:Server`, `rec:WirelessAccessPoint`,
  `rec:Gateway`, `rec:EthernetSwitch`, …) point to their Brick successors in
  `brick:deprecationMitigationMessage`. The finder prints it.
- **A claude.ai proposal** (`propose_terms`, the `term-proposals` script) is
  checked the same way before it is drafted; a proposal that duplicates a
  baseline term is answered with the baseline term.

## Worked example: the home network (2026-12-13)

| Concept | Term | Note |
|---|---|---|
| A home's LAN | `rec:EquipmentCollection`, `rec:includes` each device | one per home |
| Router, switch, access point, server, gateway | `brick:Network_Router`, `brick:Ethernet_Switch`, `brick:Wireless_Access_Point`, `brick:Server`, `brick:Gateway` | not the deprecated `rec:` ones |
| IP and MAC address | `rec:IPAddress`, `rec:MACAddress` | datatype, on the device |
| Gateway, DHCP server | structure: the router the LAN includes | no predicate |
| A link between devices | `s223:connectedTo` (upstream → downstream) | the topology tree |
| A rack | `brick:ICT_Rack`, its height `rec:heightRUs` | |
| What a device sits on, how tall it is | `rec:mountedOn`, `rec:heightRUs` | |
| A device's room | `rec:locatedIn` (the rack's room) | |
| Reservations a modem can keep | the article's datasheet | not the T-Box |
| Subnet, DHCP range | **gap** | nothing in Brick, REC or 223P |
| Hostname | **gap** | REC has no network name |
| Addressing (reserved, set on the device, dynamic) | **gap** | |
| Shelf or unit a device sits at, a shelf's count | **gap** | REC has the mount, not the position |
| WiFi or powerline link | **gap** | 223P has wired and fibre Ethernet only |
