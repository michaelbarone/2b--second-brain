---
name: add-booking
kind: module-op
module: travel-planning
load-before: Operation: add-booking
commands:
  - {"name": "add-booking", "args": "<trip> <confirmation>", "description": "Turn a booking confirmation into a booked leg, stay or activity"}
---

# Operation: add-booking

Part of Travel Planning: read `modules/travel-planning/module.md` first.

- `Operation: add-booking <trip> <confirmation>`: turn a pasted confirmation (email text, PDF or screenshot) into a booked Leg, Stay or Activity, or update an existing `chosen` one: times and time zones, cost, `booking-ref`, `cancel-by`, `pay-by`, and rental terms. Fields the confirmation doesn't state are asked for or left blank, never guessed. Rebuilds the itinerary.
