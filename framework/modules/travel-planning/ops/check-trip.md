---
name: check-trip
kind: module-op
module: travel-planning
load-before: Operation: check-trip
commands:
  - {"name": "check-trip", "args": "<trip>", "description": "Find gaps and risks in a trip plan"}
---

# Operation: check-trip

Part of Travel Planning: read `modules/travel-planning/module.md` first.

- `Operation: check-trip <trip>`: find gaps and risks: nights with no stay, days that don't connect, overlapping items, drive days over the daily limit or without planned stops, items failing a party member's age or height minimum, stays whose occupancy doesn't fit, missing car seats or cribs, overdue prep tasks, upcoming `cancel-by` / `pay-by` dates, estimates older than about 90 days on unbooked items, estimated total (with buffer) vs. budget, and an unpacked list close to departure. For international trips, it tests each traveler against every country check: passport validity by the destination's rule, travel authorizations (transit included), minors' consent, medications, vaccines, and, for drivers, licence and permit, driving age and the rental's age terms; country checks older than about 30 days, or with no official source, are flagged to re-check. Reports findings and offers fixes; changes nothing on its own.

## Reference

- **International trips (country check):** for each country on the trip (transit included), `scout` builds a **country check** on that country's Place page, and `check-trip` tests the party against it. Each rule records its source, the source's own last-updated date, the date Claude checked it, and which passports it applies to. Rules come from official sources first: the traveler's own government's travel advice for their passport, the destination government for entry (the final authority), a health agency for vaccines, and the rental company for rental terms. If an official page can't be read (some block automated access), Claude says so and asks the user to check it, and never fills the gap from memory. Categories:
  - **Advisory:** the current travel advisory level and any regional warnings (per passport).
  - **Entry and passport validity:** the destination's actual rule (e.g. months valid after departure, issue date), never a flat six-month assumption (per passport).
  - **Visas and travel authorizations:** whether each traveler needs one, children and infants included, at the destination and any transit point; cost, decision time and validity (per passport).
  - **Stay limits:** e.g. 90 days in any 180 across a region (per passport).
  - **Traveling with minors:** consent letters or custody papers when a child isn't traveling with both parents; age rules at lodging.
  - **Medications:** whether medicines legal at home are restricted there, and what documents to carry.
  - **Customs:** food bans, cash declaration limits.
  - **Health:** health notices; vaccines recommended or required for entry (kept apart), by age and planned activities.
  - **Insurance:** whether health and auto cover apply abroad; medical and evacuation cover.
  - **Local laws:** rules that catch visitors out (ID carrying, conduct fines, drugs, restricted traffic zones).
  - **Driving** (only with drive or rental legs): licence acceptance and International Driving Permit, minimum driving age, side of the road, tolls or vignettes, required in-car equipment, child-seat rules.
  - **Emergency and help:** emergency number, embassy or consulate, embassy alert enrollment (e.g. STEP for U.S. citizens).
  - **Convenience (lower priority):** currency, tipping, plug type, transport strikes.
