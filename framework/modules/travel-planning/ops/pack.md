---
name: pack
kind: module-op
module: travel-planning
load-before: Operation: pack
commands:
  - {"name": "pack", "args": "<trip>", "description": "Build or refresh a trip's packing list"}
---

# Operation: pack

Part of Travel Planning: read `modules/travel-planning/module.md` first.

- `Operation: pack <trip>`: build or refresh the trip's packing list from the master list (see Packing).

## Reference

- **Packing:** `pack` builds `<trip> Packing.md` from the master list, keeping the items that apply to this trip's party (kids by age band), mode (road trip, flight), countries (international, plug adapters) and season. Road trips can group the list by where things go in the car (driver area, kids' area, snacks, trunk), so needed items stay reachable. Packed items are checked off; the trip's list can be edited freely without changing the master. Offered by `plan-trip` and rebuilt on request; `check-trip` notes an unpacked list in the last few days before departure.
