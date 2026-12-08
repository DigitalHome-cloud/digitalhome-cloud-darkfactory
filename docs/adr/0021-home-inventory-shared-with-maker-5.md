# ADR 0021: A home's inventory, on the module shared with Maker-5, with one catalogue per organisation and places down to the twin's rooms

Status: Accepted · 2026-11-30 · Amended 2026-12-08: the organisation that owns the homes is the tenant, and its catalogue is shared by all of them; every article is tracked unit by unit; rooms and areas carry labels.

## Context

The Portal's Inventory page keeps a home's devices in `DeviceInstance`: a model number, a serial and a free-text location. A device can't be scanned, put in a cabinet, taken out or followed.

Maker-5 already has all of that for its stock. Things get labels with a QR, and a phone scanner identifies them, checks them in and out, puts them in a box or a cabinet, and keeps a log.

**Two systems, two contexts:**
- **A home** keeps its equipment (REC and Brick), and later its wine cellar.
- **Maker-5** keeps electronics and sanitary stock.

Some devices are in both. A PC runs Maker-5's tools and is part of the home's network. It is the same thing in two contexts.

**One catalogue for many homes (2026-12-08).** Whoever keeps several homes — a family, a landlord, an installer — buys the same models again and again. The catalogue (the articles) belongs to who owns the homes, not to each home; a device (a unit) is in one home. In Maker-5's words: the catalogue shows the article, the instance is the unit, a box is a room or an area of the home.

## Decision

1. **One module, two products.** The stock rules and the DynamoDB store are `@dlab5/inventory` (d-lab-5/dlab5-inventory).
   - Maker-5 runs on it too (its ADR-0030). A fix is made once.
   - It is AGPL-3.0, as Maker-5. The parts of DigitalHome.Cloud that use it take on that licence's duties.
2. **The organisation is the tenant; a home is a space of it** (amended 2026-12-08). The function `inventory` answers `inventory(op, args)` reads and `changeInventory(op, args)` writes.
   - An organisation is a `rec:Organization` (or `rec:Company`, `rec:Department`), `o-` plus 10 characters, IRI `https://digitalhome.cloud/id/o-…`. It `rec:owns` its homes (`DigitalHome.organizationId`) and `rec:hasMember` its people. The `organisations` function keeps them (tables `Organizations`, `OrgMembers`); it gives the organisation as Turtle too.
   - The `tenantId` is the `orgId`; the articles are keyed on it, so every home of the organisation sees one catalogue. A unit and a place carry the home's `homeId` as their `spaceId`.
   - **Rights:** the organisation's admins (and dhc-admins) keep the catalogue and every home. A home's owners (`DigitalHome.owners`) read the catalogue and keep the units, places and labels of their own home only; another home of the same organisation stays hidden from them. The module's actor carries this as `seesSpace`/`worksSpace`.
   - **Every home has an organisation.** A home without one goes, the first time it is needed, to its creator's personal organisation ("… homes", made then); the demo homes go to the platform's. A home moves to another organisation only while it has no units or places.
   - Only dhc-admins write `DigitalHome.organizationId` directly; an owner can't join a home to someone else's organisation.
   - A scanned code is looked up in the person's organisations; a unit or place of a home they don't see is unknown to them.
   - A device put into a place of another home of the organisation becomes that home's (`spacesFollowPlaces`).
3. **Own labels:**
   - the QR is `HTTPS://PORTAL.DIGITALHOME.CLOUD/T/K7Q2M9`, printed with the mark `DHC`;
   - the blank tags of ADR 0018 point 10 (`…/id/?t=t-…`) keep working, as aliases.
4. **Maker-5's labels are recognised as Maker-5's.**
   - Scanning one says the thing comes from there. It is never bound here as an alias.
   - Importing it comes later, once a home is linked to a Maker-5 organisation:
     1. Scan the other system's label.
     2. The thing is read from there and imported here, with `owl:sameAs` back to the original.
     3. The label is bound on both sides.
5. **Places go up to the twin's rooms and areas.** A place of kind `room` carries the IRI of a `rec:Room`/`rec:Space`/`rec:Zone`/outdoor space in the home's live configuration.
   - It comes from the graph, never typed: *Sync rooms* creates and renames them from the live configuration (`syncRooms`), and lists those that left it. It never deletes one.
   - **A room carries its own DHC label** (`labelRooms`), for its door: scanned, it shows what is in the room, and Put in files a device there. Its card links to the room's ID card in the twin.
   - It holds cabinets, shelves, drawers and boxes, so "Box 3 · Cabinet 02 · Cellar" ends at a room of the twin.
6. **Categories are a SKOS vocabulary,** `schema/skos/inventory-concepts.ttl`.
   - It has two levels, with labels in en, de and fr.
   - Each category is matched (`skos:exactMatch` or `broadMatch`) to the Brick/REC/dhc class it is, where one exists.
   - The inventory keeps a category per article; the twin keeps the class.
   - It is not a T-Box file: `tbox/dhc-*.ttl` stays `ontology_explorer.py`'s.
7. **No counted parts** (2026-12-08). A home has no bulk: every article is tracked unit by unit (`tracking: ["serial"]` in the profile). A device is one unit, with its serial number.
8. **Link to.** A thing can serve another without being inside it:
   - a power supply *powers* a PC;
   - an HDMI cable *connects* a TV;
   - a remote *serves* a player.

   The link is kept on both and logged on both. Inside another thing is installing it (`parentId`), which gives it that thing's place.
9. **The tables** are `InvArticles`, `InvUnits`, `InvAllocations`, `InvMovements`, `InvCodes`, `InvBoxes`, `InvBoxStock`, `InvIntake` and `InvOrderLines`, in the module's key shapes, plus `Organizations` and `OrgMembers`. The intake and order operations aren't offered here.
   - The files go under `boxes/`, `intake/`, `docs/` and `pictures/` of the bucket.
   - No Cognito role is granted those paths; everything is reached through signed links.

## Consequences

- **The Portal gets Maker-5's scanner,** from the module's React export `@dlab5/inventory/react` (the scanner, the label sheets, Put in, Take out, Link to), on `/scan/`; a label's card is `/t/<code>`.
- **Inventory has four tabs** besides the Marketplace: Devices (the units of the active home), Catalogue (the organisation's articles; an article can be taken from the Marketplace and keeps its IRI as `sameAs`), Places, Labels. `/organisation/` keeps the organisation, its members and its homes.
- **`DeviceInstance` moves into the inventory once,** by the organisation's admin (`importDevices`, looked at before it runs): one article per model or Marketplace IRI, one unit per serial number, in the room of the same name. The model is removed in a later release.
- **Phased after it:**
  - the wine cellar: a wine as an article, bottles counted per rack, a special bottle its own unit;
  - maintenance plans, with Maintain on Identify and the log in the twin as `rec:WorkOrder`/`rec:Event`;
  - the import between Maker-5 and a home.
- **A change to the store is a release of the module,** then a dependency bump in `repos/core`.
