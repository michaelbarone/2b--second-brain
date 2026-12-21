---
name: plan-trip
kind: module-op
module: travel-planning
load-before: Operation: plan-trip
commands:
  - {"name": "plan-trip", "args": "<idea | trip>", "description": "Create or continue a trip plan"}
---

# Operation: plan-trip

Part of Travel Planning: read `modules/travel-planning/module.md` first and, for an international trip, the International trips section of `modules/travel-planning/ops/check-trip.md`.

- `Operation: plan-trip <idea | trip>`: create or continue a trip. Creates the trip folder, trip page and Travel Board card. Asks about dates (and how flexible), origin, the party (adults, children and ages, plus the international questions when they apply), budget (optional), pace, interests and mode; then asks whether the trip needs its own task board or a checklist will do (with context, see Trip size) and which itinerary form to use. Seeds planning tasks (research destinations, routes between stops, a stay per overnight location, activities) and dated prep tasks from the Prep timeline, drafts a route and day outline, offers `pack`, and offers to move the card from Idea to Researching or Planning.

## Reference

- **Prep timeline:** `plan-trip` seeds booking and prep tasks with due dates counted back from `start-date`, using `Travel/Travel Prep Timeline.md`, and only the ones that apply to this trip (international items only for international trips, driving items only with drive legs, kids' items only with children). A task whose date has already passed is created as due now and flagged as late. The starter timeline, all general guidance the user can edit:
  - **Bookings:** international flights about 6–8 months ahead, domestic 3–6 months; lodging at a popular destination 3–6 months (national park lodges 9–12); lodging along a road-trip route 2–3 months in peak season, 2–4 weeks off-peak; international rental cars 3–6 months; trains when booking opens (often about 90 days); tours and activities 1–3 months; dining 2–4 weeks.
  - **Documents and cover:** passport renewal at least 8 weeks before it's needed; travel authorizations or visas once the trip is booked (some take days to decide); International Driving Permit before departure; travel insurance when the trip is booked ("cancel for any reason" cover within 14 days of the first deposit); a doctor's check on vaccines or preventive medicine for international trips with children.
  - **Before leaving:** money (tell the bank, check foreign-transaction fees, currency), phone plan or e-SIM, offline maps and tickets 2–4 weeks out; home prep (pet or house sitter, mail hold, alarm company) 1–2 weeks out; packing (see Packing). When the trip crosses several time zones with children, shifting their sleep schedule 2–3 days before departure.
