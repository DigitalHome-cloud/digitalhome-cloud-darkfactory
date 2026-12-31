# ADR 0024: Every label is made in DigitalHome.Cloud

Status: Accepted · 2026-12-08

## Context

Labels were made in three places:

- The pro edge printed board strips, QR labels, tags, cable labels and blank survey tags from its own design (`labels.py`, `symbols.py`).
- The Portal's inventory printed QR stock labels with `@dlab5/inventory`.
- Maker-5 has a label designer with a symbol library and one print queue (maker-5-shared ADR-0035, ADR-0036). The library's NF C 15-100 symbols were themselves ported from DHC's core.

One sheet of sticker paper should take all of them. A label that opens a home's ID card should be made where the home is.

## Decision

1. **Labels live in the Portal, under BUILD → Labels.** The page holds the designer, the symbol library and the one print queue, copied from Maker-5 (not shared through a module). Maker-5 keeps its own.
2. **Core's `labels` function keeps them** (copy of Maker-5's).
   - A `Labels` table: pk `owner` (the Cognito sub), sk `id`.
   - The `labels` query and `changeLabels` mutation.
   - A design is a frame in mm plus up to 200 elements: text, symbol, qr, line, rect.
   - Changes from Maker-5's:
     - A rect may be filled from a fixed palette, which includes the IEC 60445 phase colours.
     - A folder may name a home the person keeps, and `kind: "board"`.
     - `replaceDesigns` swaps a folder's designs in one call.
   - A chat can't reach it yet (`noChat`, ADR 0022).
3. **DHC builds the board labels itself** from the home's configuration graph, the live one or an option (`src/labels/board.ts`, a port of the pro edge's `labels.py`). The pro edge sends nothing beyond the design it already publishes. The kinds:
   - strips per board row, following `dhp:row` and `dhp:slot`;
   - 70 × 37 QR labels;
   - small tags;
   - cable wraps, sized from the cores and section;
   - blank survey tags minted for the home.

   "Make" writes them as designs into the home's folder for that kind, replacing what was made there before. "Queue all" puts them in the queue. From then on a label can be changed in the designer.
4. **QR codes carry the minted homeId**, `https://<portal>/id/?h=<homeId>&i=<item>`, never the SmartHome ID (ADR 0018). Blank tags carry `/id/?t=<tagId>`.
5. **The pro edge prints nothing.** It keeps what is design data:
   - each label's text, short line, pictogram and phase (`dhp:labelText`, `dhp:labelShort`, `dhp:symbol`, `dhp:phaseConductor`);
   - the checks next to them.

   Its Labels tab opens the Portal's Labels page on the home. Its pictogram ids stay its own and map to the library in `board.ts` (`PRO_SYMBOLS`).

## Consequences

- A label text changed on the edge reaches the labels only after the design is published again.
- The supply system is not in the cloud's copy of a design. The Portal guesses it from the phases, and the person can set it on the page.
- Edits made in the designer to a made label are lost when that kind is made again.
- The edge no longer depends on `segno`. Its blank-tag store (`blank-tags.json`) and print settings (`label-settings.json`) are gone.

## Related

- ADR 0018 (homeId, blank tags), ADR 0021 (inventory), ADR 0022 (claude.ai).
- maker-5-shared ADR-0035 (queue), ADR-0036 (designer and symbols).
- digitalhome-pro-edge ADR-0001, amended.
