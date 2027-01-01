# ADR 0025: A home's spaces are designed in the Portal, by the ontology's rules

Status: Accepted · 2026-12-08 · Amended 2026-12-09 (devices and points on the plan, walls, doors and windows, the first configuration, making a variant live, the MCP's address; several buildings, large outdoor areas with zones, the site plan) · Amended 2026-12-31 (zones in rooms and over several rooms) · Amended 2027-01-01 (a number for every space)

## Context

The platform is built in the cloud first: claude.ai, through the DHC MCP (ADR 0022), and the DHC ontology do what a local agent on the pro edge was meant to do.

The spatial design of a home (its site, buildings, outdoor areas, levels and rooms) was prototyped in Blockly (`repos/core/blockly/`). The prototype proved the model, but Blockly is made for programming and offers far more than a person needs to describe a house. The step from the blocks to the A-Box was never written.

The pro edge writes rooms as `rec:Room` with the level as text (`dhp:level`), not as a `rec:Level` node.

## Decision

1. **The spaces are designed in the Portal, at `/spaces`** (DESIGN → Build environment).
   - An outline: the home, then its buildings and outdoor areas, then levels, then rooms. A form beside it holds a space's name, type, place and fields, and lists what is located in it.
   - A first-time guide asks five questions (kind of house, levels, rooms per level, other buildings, outdoor areas) and makes the outline in one change. It is offered only for a home with no building and no open variant. The page opens the newest open variant.
   - **A site plan** of the home's plot: its buildings and outdoor areas as outlines, on a 5 m grid. An outdoor area's zones are drawn over it and move with it. Devices and points located in an outdoor area are placed there as in a room. The site plan has no walls, doors or windows.
   - An optional plan per level, in metres on a 10 cm grid, with zoom, pan and full screen. It shows:
     - **rooms:** their outlines, kept as `dhc:planGeometry`, with the area following as `dhc:floorAreaM2`;
     - **walls:** drawn from the outlines, not stored. An edge another room shares is an inner wall (12 cm); any other edge is an outer wall (25 cm);
     - **doors and windows** in the walls;
     - **devices and points** located in each room, placed by dragging them inside it;
     - **zones:** dashed outlines over the rooms. With the zone tool, a rectangle drawn over one room is a zone in it, and one drawn over several rooms spans them. A room's zones move with it.
2. **The rules come from the T-Box, in one place.**
   - `dhc:offeredInSpaces true` marks the classes offered. A class's kind follows from its superclass (`rec:Site`, `rec:Building`, `rec:OutdoorSpace`, `rec:Level`, `rec:Room`).
   - A home holds buildings and outdoor areas, a building holds levels, and a level holds rooms. **An outdoor area holds outdoor areas, its zones**: a permaculture garden its beds, herb spiral, pond and compost area; a pool area its pool.
   - **A home may have several buildings.** Each building stands directly on the home, never inside an outdoor area: a greenhouse in the garden is a building on the site, its place shown on the site plan. A building in an area would be `rec:hasPart` between a `rec:OutdoorSpace` and a `rec:Building`, which REC does not have.
   - **A zone (`rec:Zone`) is a part of a room set aside for a use, without walls of its own**, such as a workshop corner in a large basement. What has its own walls is a room. A zone stands:
     - in one room (`rec:isPartOf` the room); or
     - on a level, where it may span several of that level's rooms. The rooms are its `brick:hasPart`, one way, so each room's place stays its level. Brick's own zone is a space or a group of spaces.
   - **A zone that gets walls becomes a room** of its level: the same node, with its name, outline and devices. The room it was in keeps its outline until a person changes it.
   - A zone holds no zones and doesn't span levels. Its area is its own and isn't added to its rooms'.
   - A class's group is its nearest offered superclass. The guide uses it to tell outbuildings (`dhc:Outbuilding` and its subclasses) from houses.
   - A class's fields are the `dhc:` datatype properties whose domain is the class or one of its superclasses.
   - `repos/core/scripts/spatial-rules.mjs` generates `amplify/functions/spatial-shared/rules.generated.ts`; a test keeps the two in step.
   - New T-Box terms:
     - `dhc:Kitchen` (REC has no home kitchen);
     - `dhc:levelNumber`, `dhc:elevationM`, `dhc:floorAreaM2` and `dhc:planGeometry`;
     - `dhc:planPosition`: a device's or point's spot, a JSON `[x, y]`;
     - `dhc:planOpening`: a door's or window's centre and width, a JSON `{"at": [x, y], "width": w}`;
     - outbuildings: `dhc:Outbuilding` with `DetachedGarage`, `Carport`, `GardenShed`, `Greenhouse`, `PoolHouse`, `Barn` and `AnimalShelter`;
     - outdoor areas: `PermacultureGarden`, `KitchenGarden`, `Orchard`, `FoodForest` and `Lawn` (gardens); `Meadow`, `Woodland`, `PoolArea`, `Courtyard`, `Driveway`, `ParkingArea`, `PlayArea` and `GardenPath`;
     - zones, which may also stand on their own: `GardenBed` (with `RaisedBed` and `HerbSpiral`), `WaterBody` (with `SwimmingPool` and `Pond`), `Swale`, `CompostArea` and `AnimalRun`;
     - their fields: `dhc:permacultureZone` (0 to 5) and `dhc:sunExposure` on any outdoor area, `dhc:irrigated` on a garden, `dhc:waterVolumeM3` on a water body and `dhc:heated` on a pool.
   - Doors and windows are REC's `rec:Door` and `rec:Window`, located in their room with `rec:locatedIn`. The older `dhc:Door` is not used.
3. **Changes are ops, applied in the cloud.**
   - `spatial-shared/spatial.ts` reads a configuration graph as a tree and applies ops:
     - for spaces: add, set, rename, retype, move, remove and geometry, and span for the rooms under a zone;
     - for devices and points: place;
     - for doors and windows: addOpening, moveOpening and removeOpening.
   - The ops are applied all or none. They touch only spatial triples and write `rec:hasPart` / `rec:isPartOf` both ways.
   - A space that holds others, or that devices or points are located in, is not removed; the refusal names them.
   - A room's doors and windows don't count as what is in it, and they go with it when it is removed.
   - New spaces and openings are minted under the home's minted homeId (ADR 0018).
4. **The result is A-Box Turtle in a planning variant.**
   - The configurations function serves `homeSpaces` (a version or variant as a tree) and `changeHomeSpaces` (ops into a variant, checked against `baseVersion`).
   - The first change from the live configuration makes a new variant.
   - **A home with no configuration yet:** its first change seeds 0001-0000 holding only the home itself, and the rest goes into a variant.
   - **A live version is never changed.** A change always makes a new version: a major one when a variant is promoted, or a minor one for additions only (ADR 0018).
   - **Promotion** puts the spaces into the home's twin. It can be done:
     - on Configurations, with "Make live" and a second click to confirm;
     - from an edge;
     - from claude.ai, on professional plans and for admins.
5. **claude.ai follows the same rules.**
   - The MCP's `spaces`, `spatial_types`, `add_space`, `change_space`, `remove_space` and `change_spaces` tools call the same two fields. `change_spaces` also takes the plan's ops. A chat writes no spatial Turtle itself.
   - The connector's address is stable: `mcp.digitalhome.cloud` on main, `stage-mcp.digitalhome.cloud` on stage.
     - It is the OAuth resource identifier, so it must not change when the function is made again.
     - An HTTP API with a regional custom domain carries every path to the function. Core's CDK makes the certificate and the records in the account's Route 53 zone, as for `stage-api`. Sandboxes keep the Function URL.
     - The Portal shows it under Settings → Link Claude AI, from the backend's `custom.mcp_url`.
6. **The Blockly spatial workspace is retired for this.** It stays in `repos/core/blockly/` as a reference; its plan geometry was ported to the Portal (`src/spaces/plan.ts`).

### Amended 2027-01-01: every space has a number

Rooms, zones and outdoor areas have a number, `<floor>.<running number>`: `0.3` is a space on the ground floor, `-1.2` one in the basement.

- **Where it is kept:** on the space, as `dct:identifier` (Dublin Core). REC and Brick have no term for it, and an open one exists, so no `dhc:` term was made.
- **The floor** is the level's `dhc:levelNumber`; outdoor areas are on floor 0. A basement without a number becomes -1, a roof level the one above the highest. A space on any other floor without a number has none until the floor has.
- **The running number** is the next one on that floor, counted over all buildings of the home. A name written with a number ("0.3 Salon") keeps it: it becomes the space's number.
- **It stays.** It may be on a door label or in a note, so nothing is renumbered when a space is added or renamed. It changes only when the space moves to another floor, the floor gets another number, or a person changes it; two spaces then swap.
- **No migration:** a graph without numbers is read with the ones its next change will write.

## Consequences

- Rooms the pro edge wrote with a text level are shown as "on no level". A suggestion offers to add the levels and move the rooms onto them.
- **A pro edge publish replaces the whole configuration graph.** Levels, plans, doors and windows made in the Portal are lost on the next publish unless the edge reads the live configuration first. Until the pro edge pulls before it publishes, spaces are best designed before the electrical work is published from the edge, or published again from the Portal's variant.
- The Designer's spatial view is no longer linked from the Portal.
- A garden's equipment (irrigation valves, pumps, lights, a pool's pump and heater) is located in its area or zone with `rec:locatedIn`, like a room's devices, so the electrical design can reach it.
- **What zones are for:** a device, a socket or a board can be located in a zone, so the electrical design and the walk can say "workshop" rather than "basement". Zones also say which rooms are lit, heated or watched together; the edges don't automate by zone yet. A circuit is not a zone: circuits and the norm's checks don't follow zones.
- The site plan and the level plans are separate drawings: nothing aligns a building's footprint with its levels' rooms yet.
- The plan is a sketch, not a building survey.
  - Walls are drawn from the outlines and stored nowhere: there are no `rec:Wall` nodes yet.
  - Spots and openings are absolute on the level's grid. Moving a room moves its placed items and openings with it; reshaping it does not.
- A claude.ai connector made with the earlier Function URL has to be added again once, with the new address.

## Related

- ADR 0012 (modular ontology), ADR 0015 (auth domains), ADR 0018 (configurations, homeId), ADR 0022 (claude.ai), ADR 0024 (labels).
