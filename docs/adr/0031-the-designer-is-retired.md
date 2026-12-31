# ADR 0031: The Designer app is retired

Status: Accepted · 2026-12-12

## Context

The Designer (`repos/designer`, `designer.digitalhome.cloud`) was the first place a home was designed:

- the SmartHome Manager;
- a Blockly workspace for the spatial and electrical views, with NF C 15-100 validation;
- DXF export;
- a 3D A-Box viewer.

Everything except the viewer has since moved into the Portal:

- the Manager and the home selector (Portal central admin);
- spaces (ADR 0025);
- boards, with the norm's findings (ADRs 0016, 0017);
- circuits and the single-line diagram (ADR 0030);
- baselining (ADR 0029).

The Designer had become a read-only home selector next to a second, older way to design the same thing.

## Decision

1. **The Designer is retired.**
   - **Where its work goes:**
     - spatial design → `/spaces`;
     - electrical design → `/boards` and `/circuits`;
     - validation → the board findings;
     - DXF export → `/diagram`.
   - **The 3D A-Box viewer is dropped,** not moved.
2. **Its addresses forward to the Portal.** The app builds nothing: it serves one page for every path. That page goes:
   - to `/circuits/` for `?view=electrical`, else to `/spaces/`;
   - on `stage-portal` for a stage address, else on `portal`;
   - keeping `?home=`.
3. **The order:**
   1. Stage forwards first (done 2026-12-12).
   2. Production forwards only after the Portal with `/spaces`, `/boards`, `/circuits` and `/diagram` is promoted to main.
   3. Then:
      - the repo is archived on GitHub;
      - the `repos/designer` submodule leaves the umbrella;
      - the Designer leaves core's S3 CORS list;
      - core's vendored diagram engine (`blockly/dxf`, `blockly/diagram.js`) and the Blockly preview's Diagram tab are removed.

   Each step is confirmed on its own.
4. **The Portal links nowhere into the Designer.** DESIGN loses "Electrical", and the overview's Design card opens `/spaces`.

## Consequences

- A bookmark to the Designer still lands in the right place, for as long as the domain is kept.
- No 3D view of the A-Box remains. If one is wanted again, it is built in the Portal from the configuration graph, not revived.
- Core's Blockly harness (`repos/core/blockly`) stays as a developer tool for the T-Box's generated blocks. It is no longer what an app runs.
- ADRs 0002 and 0014 describe the Designer as it was. They stay as history.

## Related

- ADR 0001 (multi-repo), ADR 0008 (umbrella), ADR 0014 (superseded by 0030), ADR 0025, ADR 0029, ADR 0030.
