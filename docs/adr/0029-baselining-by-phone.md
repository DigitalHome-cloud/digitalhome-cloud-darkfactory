# ADR 0029: An existing home is baselined on a phone, and claude.ai turns the walk into its first configuration

Status: Accepted · 2026-12-12

## Context

Most homes are not built new. A modernisation starts from what is already there: rooms, sockets, lights, appliances and the network, often with no plan at all. Recording that as-is means walking through the house, so it is done on a phone:

- room by room;
- function by function;
- device by device;
- with a photo of the nameplate when brand and model matter.

The person doing it should not have to sign in on the phone. What they record is rough: a photo instead of a model number, "other" instead of a category. Someone has to read it and make a configuration of it. That someone is claude.ai, reaching the home as the person (ADR 0022).

## Decision

1. **A function vocabulary.** The vocabulary is core `schema/skos/capture-functions.ttl`: SKOS, labels in EN/DE/FR, at most three levels. A generator, `scripts/capture-functions.mjs`, writes `functions.generated.ts`, and a test keeps the two in step. The levels follow REC/Brick:
   - **Level 1, the function:** actuators, sensors, power sockets, fixed consumer electronics, network devices, other functions.
   - **Level 2:** controlled or passive.
   - **Level 3, the device type:**
     - its class (`dhc:`, `brick:` or `rec:`);
     - its symbol in the Portal's library;
     - the kind of end point it is on a circuit (socket, light, switch, appliance, outlet);
     - the circuit types it belongs on.

   Every level also has "other", which takes free text. A device may do several functions; it stays one node holding several concepts.
2. **Devices in the configuration.** `device-shared` adds the ops `addDevice`, `setDevice` and `removeDevice`. A device sits in its room through `rec:locatedIn`. The board ops gain:
   - end points: `addEndpoint`, `moveEndpoint` and `removeEndpoint`, through `dhc:feedsEquipment`;
   - a breaker's trip curve;
   - the main breaker.

   claude.ai has the same ops through `change_devices` and `change_board`.
3. **A capture link.**
   - **Making a link:** on Configurations, "Record on phone" makes a link for one home and shows it as a QR code.
   - **The key:** the link is `/c/?k=<key>`. The key is random and only its hash is kept, in the `CaptureLinks` table.
   - **Lifetime:** a link lasts 12 hours by default, at most 72. It can be withdrawn on the site.
   - **What the phone talks to:** the `capture` Lambda Function URL. It checks the key on every call, and its CORS allows only the Portal. It can do only this, for that one home:
     - list the rooms and devices of the walk's source;
     - save and remove an entry;
     - get a signed upload for a photo into the home's vault;
     - hand the walk in.
   - **What it can't do:** change a configuration.
4. **A walk.**
   - **Where it is kept:** `configurations/<homeId>/capture/<id>.json`, with its status in the link's row.
   - **Status:** open, then submitted (handed in), then taken, then done.
   - **An entry holds:**
     - a room (existing, or new with its floor);
     - a function path;
     - a device (registered, or new);
     - notes, a barcode, and up to 10 photos.
   - **Saving:** every tap saves an entry, so a dropped connection loses nothing.
   - **Its source:** a walk shows the rooms of a configuration chosen when the link is made: the newest open baseline option, else the newest open option, else the live configuration.
   - **On the desktop:** Configurations shows the walks with their entries, thumbnails, status and comments.
5. **claude.ai finalises it.** Five MCP tools:
   - `capture_inbox` lists the handed-in walks.
   - `capture_draft` returns a walk's entries, with thumbnails as images.
   - `vault_image` returns a photo, so a nameplate can be read.
   - `comment_capture` comments on a walk or on one entry.
   - `baseline_from_capture` writes the walk, plus what claude.ai adds, as ops into a **baseline** option. The ops are new rooms, devices, and end points on circuits. The walk is then taken. While the walk's source option is still open, it writes there.
6. **A baseline is an option with `purpose: "baseline"`** (as opposed to `"design"`). Promoting it is unchanged: on the site, or with `promote_option` once the person says so. Promoting a baseline in a home without a configuration makes its first configuration. In a home that has one, it makes a new major version: the as-is.

### Amended 2027-01-01: a walk starts anywhere

A walk is a way to enter information, at any time: taking stock, planning, building, daily use. So it is no longer a part of Configurations.

- The Overview chooses the home in its centre. Each step (Observe, Design, Build, Run) opens its page or starts a walk: its QR code is shown in the step's own box.
- A code is made when the button is pressed, never just by opening the page: it is a key to that home.
- All walks are on their own page, `/walks`. Spaces links there with the open option's rooms.
- The walk keeps its step, and the phone asks accordingly:
  - **Observe:** room → function → device, and a room's measurements in metres.
  - **Design:** room → add, change, move or remove, in the person's own words, with photos.
  - **Build and Run** have no questions of their own yet; they record devices that are there.
- A design walk takes wishes only, and no other walk takes them. A baseline is never made from wishes: claude.ai proposes them in a planning option and then marks the walk as taken.
- Measurements are handed to claude.ai with the baseline. They don't change a drawn room by themselves.

### Amended 2027-01-01: the steps, and the space itself

What the steps of the loop mean:

- **Observe is the as-is:** the baseline of an existing house. The walk improves the twin (the A-Box), shows where twin and house have drifted apart, and finds the terms the ontology (the T-Box) still lacks.
- **Design is the to-be:** wishes, then scenarios and options (ADR 0036).
- **Build** realises one or more scenarios.
- **Run** operates the one that was chosen.

Observe and Design come first; Build and Run get their own questions later.

On every walk but a design walk, the first choice in a room is now **Space**: the space itself, with up to ten photos, three short videos (about a minute, at most 200 MB each), its size and notes. One entry per space; it is opened again to add more. It replaces the entry for measurements only.

- A video's thumbnail is six stills of it, made on the phone. That is what claude.ai sees: it does not watch the video.
- claude.ai is asked to say first where the walk and the twin differ, and to propose missing terms. Nothing compares them automatically yet.
- Photos, videos and sizes are handed on with the baseline. They don't change a drawn room by themselves.

## Consequences

- Anyone holding the link can add to that home's walk until the link expires or is withdrawn. They can't read or change anything else, so a link is shared like a key.
- Photos land in the vault before anyone has looked at them. They are kept with the walk's tag and can be deleted there.
- What a walk records is only as good as the walk. The baseline is an option for the person to check before promoting it; it is never live on its own.
- The vocabulary is ours, not Brick's. A new device type is added in the TTL and generated, like the spatial rules.

## Related

- ADR 0018 (versions and options), ADR 0019 (vault), ADR 0021 (inventory), ADR 0022 (claude.ai), ADR 0025 (spaces).
- ADR 0030 (circuits and the diagram), ADR 0031 (the Designer retired).
