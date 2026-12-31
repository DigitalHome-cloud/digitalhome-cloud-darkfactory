# ADR 0032: A home's network is designed in the Portal, on Brick, REC and 223P

Status: Accepted · 2026-12-13

## Context

A home's LAN is run by a router that DHC cannot reach. In the first home it is the internet provider's modem: its DHCP page keeps up to 32 static leases and has no API. Some devices set their own address (a CCU3, a powerline adapter with WiFi); one is reserved on the modem (a Hue bridge); everything else is dynamic.

Nothing in DHC recorded:

- the subnet and DHCP range;
- which device must have which address, and how it gets it;
- who hangs on whom (Ethernet, WiFi, powerline);
- where the network devices physically are and what they sit on.

Neither was the home's DHC edge server planned anywhere. The devops edge could scan the LAN, but kept the result to itself.

The person asked for network devices in the inventory and on the floor plan, a shelf or rack to host them, and the edge server as a slot. They also asked that it use the T-Box's REC, Brick and extensions before anything new (skill `dhc-tbox-reuse-first`).

## Decision

1. **The network is in the configuration graph, on existing terms.** Core `network-shared` reads and writes it, as `device-shared` and `board-shared` do.

   | What | Term |
   |---|---|
   | The home's LAN | `rec:EquipmentCollection`, `rec:includes` each device |
   | Router, switch, access point, server, gateway | `brick:Network_Router`, `Ethernet_Switch`, `Wireless_Access_Point`, `Server`, `Gateway` (REC's ICT classes are deprecated) |
   | Addresses | `rec:IPAddress`, `rec:MACAddress` |
   | Who hangs on whom | `<uplink> s223:connectedTo <device>` |
   | The cabinet | `brick:ICT_Rack`, `rec:heightRUs`; a device `rec:mountedOn` it; the cabinet `rec:locatedIn` its room |
   | The unit of the inventory a device is | `rec:assetTag` (the unit's id), `rec:serialNumber` |
   | Gateway and DHCP server | the router: no term |

   Eight `dhc:` terms fill the gaps, promoted through `ontology_explorer.py` with their overlays: `subnet`, `dhcpRangeStart`, `dhcpRangeEnd`, `hostname`, `addressing` (reserved, device or dynamic), `mountPosition` (a rack's lowest unit, 1 at the bottom; a shelf's shelf, 1 at the top), `shelves`, `linkMedium` (ethernet, wifi-2.4, wifi-5, wifi-6, powerline). The reservation limit belongs to the router article, not the T-Box.

2. **Edits are ops into a planning option**, all or nothing: `setNetwork`, `setAddress`, `leaveNetwork`, `connect`, `disconnect`, `addCabinet`, `setCabinet`, `removeCabinet`, `mount`, `unmount`, `suggestAddresses`. They mix with the device ops and share their refs, so one change can add a device, address it and mount it. Moving a cabinet moves what is mounted on it.

3. **Findings and suggestions.** The findings cover:

   - an address outside the subnet;
   - a fixed address inside the DHCP range;
   - a duplicate address or MAC;
   - a reservation without a MAC;
   - more reservations than the router keeps;
   - infrastructure without a fixed address;
   - no edge server.

   Suggested addresses keep a valid fixed address. Otherwise infrastructure goes in .2–.9 and the other devices in .50–.79, never inside the DHCP range. Personal devices are not in the configuration, so they stay dynamic.

4. **The cabinet is a wall shelf or a rack** (10" or 19", in height units). It lives in `network-shared`, not `board-shared`: a rack has no rails, RCDs or circuits. Its room is chosen in the Portal or later; its spot is set on the floor plan with the spatial `place` op. On `/spaces` it has its own mark, and what is mounted on it is drawn with it.

5. **The edge server is a planned slot.** "Plan the edge server" adds:

   - a `brick:Server` (function `network/controlled/gateway`, `toVerify`, no article until the hardware is chosen);
   - a reserved address in .2–.9;
   - a link to the router;
   - a place in the cabinet.

   When the edge sends its scan, it is in it (`role: "edge"`), and the Portal offers to put its MAC on the slot.

6. **Reservations are entered by hand.** The Portal prints the list in the router's order (description, MAC, address), with a copy button per line. A note says the router applies a changed address at the device's next lease renewal, up to half a day later. The next scan checks it.

7. **The edge's scan reaches the cloud only on request.** `POST /edge/v1/network/scan` (spec `edge-cloud-api.md` §3.6):

   - The home comes from the edge's token. A devops edge may send only for the one home it is linked to.
   - The edge's Status page sends after a scan, on "Send scan to DHC", never on a timer, because a scan names the household's phones and laptops.
   - The cloud keeps the latest scan only (`configurations/scans/<homeId>/lan.json`).
   - The cloud adds nothing from the scan to the configuration. The Portal shows each configured device beside what the scan saw (seen, not seen, at another address, MAC not recorded). Devices the configuration lacks are added by a person, or ignored as personal.

8. **Inventory units are matched, not merged.** "Match units" on the inventory's Devices tab:

   - proposes unit-to-device pairs by the unit's room and the words its name or article shares with the device;
   - asks the person to confirm each pair;
   - writes `rec:assetTag` and `rec:serialNumber` on the device.

   One unit is one device. `@dlab5/inventory`, shared with Maker-5, is unchanged.

9. **Where it is done:**

   - The Portal's `/network` (DESIGN → Network, after the single-line diagram): settings, findings, the devices beside the scan, devices found but not configured, the topology, the cabinet, the edge server, the reservation list.
   - GraphQL `homeNetwork` and `changeHomeNetwork`.
   - claude.ai's `network` and `change_network` (the latter "CHANGES" and goes into an option; it never adds a scanned device unasked). `change_devices` takes the unit link.

## Consequences

- A home's network can be planned before it exists and checked against what is there. The modem stays the authority for what it hands out.
- Twenty `dhc:` terms first drafted for this were purged; the reuse-first skill now runs before any new term.
- The configurations function's stack is close to CloudFormation's resource limit (409 of 500). The next large API addition splits it.
- A scan stored in the cloud names personal devices of the household. It is the latest only, is read only by the home's owners and admins, and is sent only by a person on the edge.
- Units and devices are two records joined by a tag. A unit moved to another home keeps its tag on the old home's device until it is unlinked; the match card shows such a link as gone.

## Related

- ADR 0018 (configurations and options), ADR 0020 (two kinds of edge), ADR 0021 (inventory), ADR 0022 (claude.ai), ADR 0025 (spaces and the floor plan), ADR 0029 (devices in rooms), ADR 0030 (circuits).
