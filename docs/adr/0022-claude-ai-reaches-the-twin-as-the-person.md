# ADR 0022: claude.ai reaches a person's homes and their twins, as that person

Status: Accepted · 2026-12-08 · Amended 2026-12-31 by ADR 0033: no option is made live from a chat; `promote_option` is gone

## Context

A home's twin is its live configuration, an RDF graph (the A-Box) typed by the DHC ontology, with its versions and planning options (ADR 0018), and its inventory (ADR 0021). Today a person reads it in the Portal and the Designer only.

People ask questions in claude.ai: "which rooms are on circuit 3", "what is in the cellar", "add two sockets to the kitchen". Maker-5 and OntoVibeShift already answer such questions through an MCP server that claude.ai connects to as a remote connector. The person signs in once, and Claude then acts as them.

## Decision

1. **One MCP server in core, built as Maker-5's is.** A Lambda behind a Function URL, in its own `mcp` stack. It speaks stateless streamable HTTP, one JSON-RPC answer per POST (`amplify/functions/mcp/`). The URL a person enters in claude.ai is in `amplify_outputs.json` as `custom.mcp_url`.

2. **The claude.ai user is the DHC user.**
   - claude.ai signs the person in with OAuth at the pool's own domain: `auth.digitalhome.cloud`, or `stage-auth.digitalhome.cloud` on stage (ADR 0015).
   - It signs in through one public client, `dhc-claude`. The client uses PKCE, has no secret, and only accepts claude.ai's and claude.com's callbacks.
   - The server checks the access token (signature, issuer, the resource's scope, the client) and calls AppSync **with that token**. Every existing rule applies, and the server holds no rights of its own.
   - Dynamic registration answers with that one client, as Maker-5 does.

3. **Tools, by what they read or change.**
   - **The twin, read only:**
     - `homes` and `home`: a summary with rooms and what the twin is made of.
     - `versions`.
     - `configuration`: Turtle, cut at 60 000 characters.
     - `rooms`, `find` and `describe`: by class, words, predicate or IRI, parsed with n3 in the Lambda.
     - `concept`: a class of the T-Box, generated from `schema/tbox` by `scripts/mcp-concepts.mjs`.
   - **The inventory:**
     - Reads: `devices`, `places`, `articles` and `resolve_code`.
     - Changes: `add_device`, `put_in`, `take_out` and `link_devices`. These are for the home's owners and its organisation's admins, as on the site.
   - **The configuration:**
     - `save_option` stores Turtle as a planning option, never as the live configuration.
     - `promote_option` makes an option live. It is offered **by profile**: `dhc-admins` and `dhc-professional`. Others are told to promote on the site.
     - The group decides, not organisation admin: every owner is admin of their own personal organisation, so that would let everyone promote.
   - Every write tool's description starts with CHANGES. The server instructions tell Claude to show the change and wait for a yes.
   - Nothing deletes.
   - `hello` and `setup` answer "dhc hello" and "dhc setup".

4. **A second line in the functions.** `mcp-shared/clientName.ts` tells the token's client: site, chat, or unknown. Unknown fails closed.
   - `configurations` allows a chat the reads, creating and saving options, and promoting for the two groups.
   - `inventory` allows the reads and the four moves of a device.
   - `organisations` allows `mine` and `org`.
   - Every other AppSync function refuses the chat token outright (`noChat`).

## Consequences

- A person adds one URL in claude.ai and signs in with their DHC account. They see exactly their homes, and the same organisation and owner rules as on the site.
- Each function the site uses looks up the token's client once per container. If that lookup fails, the site is refused for a moment ("try again"), never the other way round.
- Promoting from a chat is a product rule tied to the plan, with the check in two places: the tool and `configurations`.
- Model-backed GraphQL types (e.g. `DigitalHome`) are reachable with the token in principle, under their owner rules. No tool calls them.
- The T-Box in the server is generated: run `node scripts/mcp-concepts.mjs` after changing `schema/tbox`. A test checks that the two are in step.

## Related

- ADR 0015 (the pool's custom domain), 0018 (configurations), 0021 (the inventory).
- Maker-5's ADR-0025 in maker-5-shared, whose server this one copies.
