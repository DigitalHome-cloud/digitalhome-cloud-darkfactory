# ADR 0033: One habitat in small modules: claude.ai proposes, the Portal approves

Status: Accepted · 2026-12-31 · Amends ADR 0022 (promoting from a chat)

## Context

The first home to be run productively on DHC needs more than electricity and a network: sanitary circuits, a garden with its plants, a cellar with wine and beer. Its owner wants one user experience for the whole habitat, without the platform becoming a monster, and parts that can be developed separately.

What the code showed on this date:

- The domain rules in core are already separate (`spatial-shared`, `board-shared`, `device-shared`, `network-shared`).
- They meet in a few shared files: the MCP's `tools.ts` (all tools in one file), the Portal's rail and its locale files.
- Old code is still there: Blockly in core, generated forms in the Portal, the Designer's production site.

## Decision

1. **The closed loop.** The person asks, decides and approves. claude.ai is the harness and the main editor. Core holds the MCP server and the twin (the RDF graph). The Portal is the web frontend: view, check, correct, scan, print, approve. The home and its edge report the new state back.
2. **The gate is the planning option, and only the Portal opens it.** No chat makes an option live, whatever the person's groups. The MCP has no tool for it, and `configurations` refuses it for the chat's token. A person at a pro edge can still promote there, as before.
3. **One user experience, one graph, one inventory.** No module has an app, a database or a sign-in of its own.
4. **A module is a small pack:**
   - its vocabulary, and the rules and findings on it (`<name>-shared` in core: pure functions with tests);
   - a few MCP tools;
   - its inventory categories;
   - at most one Portal page, added only when claude.ai alone is not enough.
5. **Modules meet only through spaces, devices and inventory items,** never through each other's code. That is what lets them be developed, tested and released separately. The modules are spaces (the base), electrical, network, sanitary, garden and cellar.
6. **The garden:** which plant stands where is kept in DHC. PermTek-5 is the knowledge behind it (crops, seasons, care calendar); its robots and simulation stay separate.
7. **Gaps in the ontology: open options first.** The order is Brick, REC and 223P; then what DHC and PermTek-5 have; then an open, published vocabulary; only then a `dhc:` term. Candidates, each to be confirmed term by term, licence included, when its module is built:

   | Module | Candidate | Seen on 2026-12-31 |
   |---|---|---|
   | Sanitary | 223P, Brick | `s223:Pipe`, `Faucet`, `Sink`, `Shower`, `Bathtub`, `Fluid-Water`; `brick:Water_Heater`, `Water_Meter` |
   | Sanitary | SAREF4WATR (ETSI) | `Pipe`, `Valve`, `Tank`, `Pump`, `DrinkingWater`, `Wastewater`; ETSI software licence |
   | Sanitary | ifcOWL (buildingSMART) | CC BY 3.0; its lists of fixtures and water systems not checked yet |
   | Garden | GBIF, TAXREF, Wikidata | already linked by PermTek-5 |
   | Cellar | GS1 Web Vocabulary | `gs1:beverageVintage`, `vintner`, `alcoholicBeverageSubregion`, `percentageOfAlcoholByVolume`, `bestBeforeDate`; Apache 2.0 |

8. **No big-bang migration.** The graph stays as it is, so no home's data is migrated.
   - The next module (sanitary) is built in the new shape, with its MCP tools in its own file. Existing modules move to it when they are next changed.
   - Old code is retired in separate commits, each confirmed on its own: the Portal's generated forms; the Designer (ADR 0031); core's Blockly harness; last, the unused tables `SmartHomeDesign` and `DeviceInstance`, after a look at what they hold on stage and in production.

## Consequences

- Admins and professional plans lose promoting from a chat; they do it on the Configurations page.
- A module can be left out of a home, and a new one added, without touching the others.
- Removing a table deletes its data, so it never travels in the same change as a feature.

## Related

- ADR 0018 (configurations), 0021 (inventory), 0022 (claude.ai), 0025, 0029, 0030, 0031, 0032.
