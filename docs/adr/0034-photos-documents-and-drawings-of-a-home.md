# ADR 0034: A home's photos, documents and drawings are a module of DHC

Status: Accepted · 2026-12-31 · Extends ADR 0019, follows ADR 0033

## Context

A home needs its papers: photos of the work, invoices, warranties, manuals, certificates, and its 2D and 3D drawings.

- **DHC** has the vault (ADR 0019): originals stored once by fingerprint, thumbnails, tags for the configuration they document. It has no summaries, no document types and no viewer for drawings.
- **The Mediathek** has more for photos and documents: a viewer, summaries in three languages that claude drafts and a person checks (its ADR 0016), and a vocabulary of document types. It has nothing for drawings: a DXF or a 3D file is kept as "other" and can only be downloaded.
- **Maker-5** and the Mediathek stay separate products for now.

## Decision

1. **The vault becomes the documents module of DHC,** in the shape of ADR 0033: vocabulary, rules, claude.ai tools, one Portal page.
2. **What it is about decides where it goes.** What documents the home, its equipment or its garden is in DHC. What is a family's memory or private paper (people, events, school, health, bank) is in the Mediathek. Nothing is synchronised between the two.
3. **Taken over from the Mediathek,** as ideas and code, not as a dependency:
   - summaries as draft, then checked by a person;
   - the document types that concern a home: invoice, receipt, contract, certificate, warranty, manual, insurance, report;
   - the viewer.
4. **A file is linked to what it shows:** a space, a device, an inventory unit or a configuration version. So a warranty is found from the boiler, and a pipe photo from the bathroom.
5. **Drawings are new for both.** 2D first (PDF, SVG, DXF), then 3D (GLB, STL; IFC and STEP converted before viewing). The original is always kept, and a drawing is never shown in the platform's origin as active content.
6. **Terms:** open vocabularies first (ADR 0033, point 7).
7. **If both products come to need the same code,** it moves to a shared package, as the inventory did (`@dlab5/inventory`). Not before.

## Consequences

- Family photos do not come into DHC, and the home's papers need not go to the Mediathek.
- Papers can hold private details. They stay readable by the home's owners only, as the vault is today.

## Related

- ADR 0018 (configurations), 0019 (the vault), 0021 (inventory), 0029 (the phone walk), 0033.
