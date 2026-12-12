# ADR 0030: Circuits are designed in the Portal, and the single-line diagram is drawn there in D-LAB-5 frames

Status: Accepted · 2026-12-12 · Supersedes ADR 0014

## Context

The Portal already designs the boards (`/boards`: board, RCDs, circuits, from templates, checked by the norm). What hangs on each circuit was missing: a circuit had a count of points and a free-text appliance. A baseline from a phone walk (ADR 0029) brings real devices in rooms, and they have to end up on circuits.

The single-line diagram was drawn in two places:

- the Designer's DXF engine (`src/export/dxf`, with ADR 0014's block library), from Blockly;
- a vendored copy in core's Blockly harness.

Both drew only the first board. Their frame was code (`drawDlab5Frame`), and their symbols were a second set next to the Portal's.

## Decision

1. **A circuit designer** at Portal `/circuits` (DESIGN → Circuits).
   - **What it is:** our own block editor, not Blockly. Its columns read board → RCD → circuit → end points, with each sub-board under the circuit that feeds it.
   - **The left panel:**
     - the devices that hang on no circuit yet, room by room;
     - new generic parts from the function vocabulary, with their symbols, for a room picked by floor.
   - **Placing:** a block is dragged, or on a phone tapped and then its target tapped. While something is held:
     - each circuit shows whether it fits its type (a light on lighting);
     - a misfit is allowed and flagged, as an as-is may be wrong;
     - feeds refuse, and so does an RCD at DHC's limit (`RcdCircuits`, 6 circuits, served as `rcdMaxCircuits`).
   - **Saving:** every drop is a board op into a planning option, as on `/boards`, and the norm's findings come back per circuit.
2. **The single-line diagram** at Portal `/diagram` (DESIGN → Single-line diagram).
   - **Sheets:** every board of a configuration gets its own sheet, the main board first. Each sheet shows:
     - the supply: the main breaker, or the feed from the board above with its sheet;
     - the bus;
     - each RCD and its circuits;
     - each breaker's rating and curve, and the cable section;
     - the circuit's number and name;
     - the end points, with their symbol, name and room.
   - **Feeds:** a feed circuit points to the sub-board's sheet.
   - **Read only:** the diagram doesn't change the board.
3. **One engine, one set of symbols.** The engine is written anew in TypeScript in `src/diagram/`: `sheet` lays out mm primitives, then SVG, the DXF writer, and path flattening. It draws with the Portal's symbol library (`src/labels/symbols`), so labels and diagram share it. The Designer's engine and its block library (ADR 0014) are not carried over.
4. **Frames are designs.**
   - **Where they live:** a frame is a design of `kind: "frame"` in the labels store (ADR 0024).
   - **Its size:** A4 or A3, either way round.
   - **What it holds:**
     - `field` elements bound to title-block values: title, project, SmartHome, board, date, scale, author, checked by, revision, sheet, paper size, norm;
     - exactly one drawing `area`.
   - **Printing:** a frame is never queued as a label.
   - **Designing one:** frames are designed in the label designer. "New frame A4 / A3" starts from the D-LAB-5 frame, transcribed from the Designer's `frames.js`: ISO 7200 margins, centring marks, the six-cell title block.
5. **Output.**
   - **Choosing the frame:** a sheet takes the smallest frame it fits at 1:1, else the one it shrinks least in, with the scale written in the title block. The person can also pick a frame.
   - **Formats:**
     - print, in a window of its own at the frame's paper size;
     - SVG;
     - DXF: AutoCAD R12, layers FRAME, TITLE_BLOCK, WIRES, SYMBOLS and LABELS, with the symbols flattened into lines.

## Consequences

- A DXF from the Portal has no BLOCKs. A bureau d'études edits the frame in the Portal's frame designer rather than in LibreCAD, and the drawing is lines and texts.
- A circuit's number on the sheet (F1, F2…, Q1… in French) follows the order on the board. It is not stored, and it changes when circuits move.
- The trip curve shows only where a breaker has one; older boards have none until it is set.
- Core's vendored engine (`blockly/dxf`, `blockly/diagram.js`) is now a third copy. It goes with the Designer's retirement (ADR 0031).

## Related

- ADR 0014 (superseded), ADR 0017 (board templates), ADR 0024 (labels), ADR 0029 (baselining), ADR 0031 (the Designer retired).
