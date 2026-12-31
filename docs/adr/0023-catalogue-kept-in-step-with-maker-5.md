# ADR 0023: An organisation's catalogue kept in step with Maker-5, article by article

Status: Accepted · 2026-12-08

## Context

ADR 0021 put a home's inventory on `@dlab5/inventory`, the module Maker-5 uses for its stock. A person who builds things in Maker-5 and runs homes on DigitalHome.Cloud has the same products in both: the switch actuator on the bench is the switch actuator in the fuse board. Typing name, maker, part number and datasheet twice drifts.

The two systems should stay separate: each has its own organisations, stock, units, ids and labels. A Maker-5 label opens Maker-5; a DHC label opens DHC.

## Decision

1. **A switch on the article, in either system.** `sync` on an article keeps its descriptive fields the same in both systems, both ways. These fields are name, category, maker, distributor, part number, datasheet, the Markdown sheet and shop numbers (`SYNC_FIELDS`, module v0.8.0). Stock, units, boxes, photos, files and labels are never synced.
2. **Two ids, linked.** Each article keeps its own id and codes, and remembers its twin's id and link (`twin`).
   - Two articles are the same product when they have the same brand and part number.
   - A unit is the same device when its article is the same product and it has the same serial number (`findUnitBySerial`).
3. **The organisation links like an edge.**
   - An admin of a DHC organisation starts the link on the Organisation page. DHC asks Maker-5 for a code (RFC 8628), and a Maker-5 admin approves it on Maker-5's `/link` page with two-step sign-in. DHC then collects the token.
   - The token is kept in Secrets Manager (`dhc/<branch>/orglink/<orgId>/maker5`), never in DynamoDB. `OrgLinks` holds only the link's state and the last run's result.
   - DHC rotates the token after six months.
4. **The inventory function runs the sync,** every 15 minutes (EventBridge) and on "Sync now".
   - It reads Maker-5's `materials/sync/list` and applies each article here (`applyTwin`), then confirms with `sync/mark`.
   - It then sends DHC's changed articles with `sync/apply` and marks them here (`markSynced`).
   - When both sides changed, the later change wins. Each side remembers when it was last the same as its twin, so a change taken in is not sent back.
5. **Writing needs admins on both ends.** Linking, unlinking and "Sync now" are for the organisation's admins. On Maker-5, `sync/apply` and `sync/mark` need the Maker-5 person who approved the link to still be an admin, as `article/save` does. A chat (ADR 0022) can't link or sync.

## Consequences

- Nothing is deleted by the sync. Turning `sync` off stops it, and both articles stay as they are.
- A category one side doesn't know keeps the local one. A new article from Maker-5 is tracked unit by unit here, as every DHC article is.
- Revoking the edge in Maker-5 ends the sync. The link then shows "link it again".
- The Maker-5 edge URL per branch is written into `backend.ts`.

## Related

- ADR 0021 (the inventory), ADR 0022 (claude.ai).
- maker-5-shared ADR-0037 and ADR-0030 (the shared module).
