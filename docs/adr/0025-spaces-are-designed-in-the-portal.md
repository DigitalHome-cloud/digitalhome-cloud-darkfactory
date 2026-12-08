# ADR 0025: A home's spaces are designed in the Portal, by the ontology's rules

Status: Accepted · 2026-12-08

## Context

The platform is built in the cloud first: claude.ai, through the DHC MCP (ADR 0022), and the DHC ontology do what a local agent on the pro edge was meant to do.

The spatial design of a home (its site, buildings, outdoor areas, levels and rooms) was prototyped in Blockly (`repos/core/blockly/`). The prototype proved the model, but Blockly is made for programming and offers far more than a person needs to describe a house. The step from the blocks to the A-Box was never written.

The pro edge writes rooms as `rec:Room` with the level as text (`dhp:level`), not as a `rec:Level` node.

## Decision

1. **The spaces are designed in the Portal, at `/spaces`** (DESIGN → Build environment).
   - An outline: the home, then its buildings and outdoor areas, then levels, then rooms. A form beside it holds a space's name, type, place and fields, and lists what is located in it.
   - A first-time guide asks four questions (kind of house, levels, rooms per level, outdoor areas) and makes the outline in one change.
   - An optional plan per level: room outlines in metres, kept as `dhc:planGeometry`, with the area following as `dhc:floorAreaM2`.
2. **The rules come from the T-Box, in one place.**
   - `dhc:offeredInSpaces true` marks the classes offered. A class's kind follows from its superclass (`rec:Site`, `rec:Building`, `rec:OutdoorSpace`, `rec:Level`, `rec:Room`).
   - A home holds buildings and outdoor areas, a building holds levels, and a level holds rooms.
   - A class's fields are the `dhc:` datatype properties whose domain is the class or one of its superclasses.
   - `repos/core/scripts/spatial-rules.mjs` generates `amplify/functions/spatial-shared/rules.generated.ts`; a test keeps the two in step.
   - New T-Box terms: `dhc:Kitchen` (REC has no home kitchen), `dhc:levelNumber`, `dhc:elevationM`, `dhc:floorAreaM2` and `dhc:planGeometry`.
3. **Changes are ops, applied in the cloud.**
   - `spatial-shared/spatial.ts` reads a configuration graph as a tree and applies ops: add, set, rename, retype, move, remove and geometry.
   - The ops are applied all or none. They touch only spatial triples and write `rec:hasPart` / `rec:isPartOf` both ways.
   - A space that holds others, or that devices or points are located in, is not removed; the refusal names them.
   - New spaces are minted under the home's minted homeId (ADR 0018).
4. **The result is A-Box Turtle in a planning option.**
   - The configurations function serves `homeSpaces` (a version or option as a tree) and `changeHomeSpaces` (ops into an option, checked against `baseVersion`).
   - The first change from the live configuration makes a new option.
   - The spaces enter the home's twin when the option is promoted (ADR 0018).
5. **claude.ai follows the same rules.** The MCP's `spaces`, `spatial_types`, `add_space`, `change_space`, `remove_space` and `change_spaces` tools call the same two fields; a chat writes no spatial Turtle itself. Making the option live stays as it is (ADR 0022).
6. **The Blockly spatial workspace is retired for this.** It stays in `repos/core/blockly/` as a reference; its plan geometry was ported to the Portal (`src/spaces/plan.ts`).

## Consequences

- Rooms the pro edge wrote with a text level are shown as "on no level". A suggestion offers to add the levels and move the rooms onto them.
- **A pro edge publish replaces the whole configuration graph.** Levels and plans made in the Portal are lost on the next publish unless the edge reads the live configuration first. Until the pro edge pulls before it publishes, spaces are best designed before the electrical work is published from the edge, or published again from the Portal's option.
- The Designer's spatial view is no longer linked from the Portal.
- The plan is a sketch on a 10 cm grid: it is not a building survey and has no walls, doors or windows yet.

## Related

- ADR 0012 (modular ontology), ADR 0018 (configurations, homeId), ADR 0022 (claude.ai), ADR 0024 (labels).
