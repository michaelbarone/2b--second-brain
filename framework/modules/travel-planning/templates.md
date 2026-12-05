---
name: travel-planning-templates
kind: module-reference
module: travel-planning
load-before: creating any Travel Planning page, or scaffolding the module
---

# Travel Planning: page templates

Part of Travel Planning: read `modules/travel-planning/module.md` first.

## Scaffolded pages

Written when the module is enabled, with today's date in starter pages and empty dates in `_Template.md` files:

- `Travel/Travel Board.md`
- `Travel/Travel Prep Timeline.md`
- `Travel/Travel Packing List.md`
- `Travel/Places/_Template.md`
- `Travel/Trips/_Trip Template.md`, `Travel/Trips/_Leg Template.md`, `Travel/Trips/_Stay Template.md`, `Travel/Trips/_Activity Template.md`, `Travel/Trips/_Trip Day Template.md`, `Travel/Trips/_Trip Task Template.md`
- `Travel/Travel Profile.md`: only when `travel-profile` is `now`; with `later` (the default) it's offered the first time the module is used.

Trip pages, per-trip boards, packing lists and briefs are written into each trip's own folder by the operations, from the templates under "Pages written by operations".

## Starter pages

### Travel Board: `Travel/Travel Board.md`

```markdown
---
kanban-plugin: board
type: board
created: <today>
updated: <today>
tags: [type/board]
aliases: []
---

## Idea



## Researching



## Planning



## Booked



## Underway



## Done

**Complete**


## Cancelled



%% kanban:settings
{"kanban-plugin":"board","list-collapse":[false,false,false,false,false,false,false]}
%%
```

One card per trip, linking the trip page: `- [ ] [[<trip>]]`. The column and the trip's `status` move together, only with the user's confirmation.

### Travel Prep Timeline: `Travel/Travel Prep Timeline.md`

```markdown
---
type: prep-timeline
created: <today>
updated: <today>
tags: [type/prep-timeline, status/active]
aliases: []
---

# Travel Prep Timeline

Default lead times `plan-trip` counts back from a trip's `start-date` to date booking and prep tasks. Only the rows that apply to a trip are used. Basis of every starter value: general guidance from the Travel Planning module, not a rule. Edit them to suit, and note the basis of any value you change.

## Bookings

| Item | Lead time | Applies when |
|---|---|---|
| International flights | 6–8 months | international |
| Domestic flights | 3–6 months | flights |
| Lodging at a popular destination | 3–6 months | stays |
| National park lodges | 9–12 months | stays |
| Lodging along a road-trip route, peak season | 2–3 months | road trip |
| Lodging along a road-trip route, off-peak | 2–4 weeks | road trip |
| International rental cars | 3–6 months | international, rental car |
| Trains | when booking opens (often about 90 days) | rail |
| Tours and activities | 1–3 months | activities |
| Dining | 2–4 weeks | reservations |

## Documents and cover

| Item | Lead time | Applies when |
|---|---|---|
| Passport renewal | at least 8 weeks before it's needed | international |
| Travel authorizations or visas | once the trip is booked (some take days to decide) | international |
| International Driving Permit | before departure | international, driving |
| Travel insurance | when the trip is booked ("cancel for any reason" cover within 14 days of the first deposit) | every trip |
| Doctor's check on vaccines or preventive medicine | before departure | international, children |

## Before leaving

| Item | Lead time | Applies when |
|---|---|---|
| Money: tell the bank, check foreign-transaction fees, currency | 2–4 weeks | every trip |
| Phone plan or e-SIM | 2–4 weeks | international |
| Offline maps and tickets | 2–4 weeks | every trip |
| Home prep: pet or house sitter, mail hold, alarm company | 1–2 weeks | every trip |
| Packing | see `pack` | every trip |
| Shift children's sleep schedule | 2–3 days | several time zones, children |
```

### Travel Packing List: `Travel/Travel Packing List.md`

```markdown
---
type: packing-list
created: <today>
updated: <today>
tags: [type/packing-list, status/active]
aliases: []
---

# Travel Packing List

The master list `pack` builds each trip's list from. Group items by category and tag each with when it applies: every trip, kids (with age band), road trip, flight, international, cold weather, hot weather. Editing a trip's list never changes this one.

## Documents

- Passports — international
- International Driving Permit — international, driving

## Kids

- Car seat for each child, right for their age and size — kids, road trip
- Crib, unless the lodging's is confirmed — kids (infants)

## Electronics

- Plug adapters — international

## Car

- Snacks — road trip

## <Category>

- <Item> — <applies when>
```

## Page templates (`_Template.md`)

### Place: `Travel/Places/_Template.md`

```markdown
---
type: place
created:
updated:
tags: [type/place, status/active]
aliases: []
place-kind:          # country / region / city / park / poi / eat / shop / stay
country:
region:
location:            # [lat, lng], optional
best-seasons: []
want-level:          # someday / soon / must, optional
visited: []          # trip links, maintained by log-trip
rating:              # from past visits, optional
sources: []
checked:             # YYYY-MM-DD
# venue kinds (poi / eat / shop / stay) may add:
reservation-needed:
price-level:
themes: []
---

# <Place>

## Highlights

## Getting there

## Typical costs

- <Cost> (<source>, checked <YYYY-MM-DD>)

## Things to know

<Seasonal closures, local tips; each with source and checked date.>

## Visit notes

## Country check

<!-- Country pages only; built by scout, tested by check-trip. Categories: advisory, entry and passport validity, visas and travel authorizations, stay limits, traveling with minors, medications, customs, health, insurance, local laws, driving, emergency and help, convenience. -->

| Category | Rule | Applies to (passports) | Source | Source updated | Checked |
|---|---|---|---|---|---|
```

### Trip: `Travel/Trips/_Trip Template.md`

Written as `Travel/Trips/<trip>/<trip>.md`; the trip folder name starts with year and month (`2026-11 Smokies Road Trip`).

```markdown
---
type: trip
created:
updated:
tags: [type/trip, status/idea]
aliases: []
status: idea         # idea / researching / planning / booked / underway / done / cancelled
trip-kind:           # day-trip / multi-day
start-date:
end-date:
flexible-dates:      # optional note
origin:
destinations: []     # Place links
countries: []        # transit countries included
international:       # true when any country differs from a traveler's passport country
mode:                # road-trip / fly / rail / cruise / mixed
vehicle:             # road trips
party: []            # [{name, kind: adult | child, age, driver, passport-country}]
budget:              # optional
buffer: 10           # percent added to the estimate
pace:
planning:            # checklist / board
task-board:          # link, when planning: board
itinerary:           # combined / per-day
est-total:
booked-total:
actual-total:
log:                 # pending / done / declined, set once the trip ends
---

# <trip>

## Goal and interests

## Party

| Name | Adult or child | Age at travel | Driver | Passport country |
|---|---|---|---|---|

## Cost summary

| Category | Estimated | Booked | Actual |
|---|---|---|---|
| Getting there | | | |
| Stays | | | |
| Activities | | | |
| Food and other | | | |
| Buffer (<buffer>%) | | | |
| **Total** | | | |

Budget: <budget, or none> · estimates labeled with source and checked date

## Checklist

<!-- Only when planning: checklist. -->
- [ ] <Task> 📅 <YYYY-MM-DD>

## Decisions

- <YYYY-MM-DD>: <decision>. What this rules out: <note>.

## Spending

| Date | Category | Amount | Note |
|---|---|---|---|

## Itinerary

<!-- Only when itinerary: combined. build-itinerary rewrites everything between the markers; notes outside them are kept. -->
<!-- itinerary:start -->
<!-- itinerary:end -->

## Trip log

<!-- Only if logged with log-trip. -->
```

### Leg: `Travel/Trips/_Leg Template.md`

Written as `Travel/Trips/<trip>/Legs/<trip> - Leg - <name>.md`.

```markdown
---
type: leg
created:
updated:
tags: [type/leg, status/active]
aliases: []
trip: "[[<trip>]]"
status: option       # option / chosen / booked / cancelled / dropped
place:               # Place link
start:               # local date and time
end:
est-cost:
cost-basis:          # per-person / per-night / per-vehicle / total
cost-source:         # researched / user / quoted / booked
checked:
booking-ref:         # only as given by the user
cancel-by:
pay-by:
actual-cost:
source:
from:
to:
leg-mode:            # drive / flight / train / bus / ferry / rental-car / other
start-tz:
end-tz:
distance:
duration:
estimate:            # true when distance or duration is approximate
fuel-est:            # drive legs
tolls:               # drive legs
---

# <trip> - Leg - <name>

## Rental terms

<!-- Rental-car legs only, from the rental company: minimum and maximum driver age, years licensed, young-driver surcharge, International Driving Permit requirement, border-crossing limits, car seats requested. -->

## Notes

<!-- A cancelled leg is kept, with any refund or credit noted. -->
```

### Stay: `Travel/Trips/_Stay Template.md`

Written as `Travel/Trips/<trip>/Stays/<trip> - Stay - <name>.md`.

```markdown
---
type: stay
created:
updated:
tags: [type/stay, status/active]
aliases: []
trip: "[[<trip>]]"
status: option       # option / chosen / booked / cancelled / dropped
place:               # Place link
start:
end:
est-cost:
cost-basis:          # per-person / per-night / per-vehicle / total
cost-source:         # researched / user / quoted / booked
checked:
booking-ref:         # only as given by the user
cancel-by:
pay-by:
actual-cost:
source:
check-in:
check-out:
rooms:
occupancy-ok:        # checked against the party
crib:                # infants: bring one or confirm the lodging's
---

# <trip> - Stay - <name>

## Notes

<!-- A cancelled stay is kept, with any refund or credit noted. -->
```

### Activity: `Travel/Trips/_Activity Template.md`

Written as `Travel/Trips/<trip>/Activities/<trip> - Activity - <name>.md`.

```markdown
---
type: activity
created:
updated:
tags: [type/activity, status/active]
aliases: []
trip: "[[<trip>]]"
status: option       # option / chosen / booked / cancelled / dropped
place:               # Place link
start:
end:
est-cost:
cost-basis:          # per-person / per-night / per-vehicle / total
cost-source:         # researched / user / quoted / booked
checked:
booking-ref:         # only as given by the user
cancel-by:
pay-by:
actual-cost:
source:
duration:
day-part:            # morning / afternoon / evening, for items without exact times
age-min:
height-min:
priority:            # must / want / maybe / backup
---

# <trip> - Activity - <name>

## Notes

<!-- A cancelled activity is kept, with any refund or credit noted. -->
```

### Trip day: `Travel/Trips/_Trip Day Template.md`

Written as `Travel/Trips/<trip>/Days/<trip> - Day <NN> - <YYYY-MM-DD>.md`, only when `itinerary: per-day`.

```markdown
---
type: trip-day
created:
updated:
tags: [type/trip-day, status/active]
aliases: []
trip: "[[<trip>]]"
date:
overnight:           # Place link
---

# <trip> - Day <NN> - <YYYY-MM-DD>

<!-- build-itinerary rewrites everything between the markers; notes outside them are kept. -->
<!-- itinerary:start -->
<!-- itinerary:end -->

## Notes
```

### Trip task: `Travel/Trips/_Trip Task Template.md`

Written as `Travel/Trips/<trip>/<trip> Tasks/<trip> - Task - <name>.md`, only when `planning: board`.

```markdown
---
type: trip-task
created:
updated:
tags: [type/trip-task, status/active]
aliases: []
trip: "[[<trip>]]"
task-kind:           # research / route / stay / activity / booking / prep
status:              # matches the trip board column: To Do / On Hold / In Progress / Done
due:
---

# <trip> - Task - <name>

## Results

- <Trip items this task produced.>
```

## Pages written by operations

### Trip task board: `Travel/Trips/<trip>/<trip> Board.md`

Written by `plan-trip` when `planning: board`.

```markdown
---
kanban-plugin: board
type: board
created: <today>
updated: <today>
tags: [type/board]
aliases: []
---

## To Do



## On Hold



## In Progress



## Done

**Complete**


%% kanban:settings
{"kanban-plugin":"board","list-collapse":[false,false,false,false]}
%%
```

### Trip packing list: `Travel/Trips/<trip>/<trip> Packing.md`

Written by `pack` from `Travel/Travel Packing List.md`.

```markdown
---
type: packing-list
created: <today>
updated: <today>
tags: [type/packing-list, status/active]
aliases: []
---

# <trip> Packing

<!-- Items that apply to this trip's party, mode, countries and season. A road trip may group by where things go in the car: driver area, kids' area, snacks, trunk. -->

## <Category or car area>

- [ ] <Item>
```

### Trip brief: `Travel/Trips/<trip>/<trip> Brief.md`

Written by `trip-brief`, rewritten on each run.

```markdown
---
type: trip-brief
created: <today>
updated: <today>
tags: [type/trip-brief, status/active]
aliases: []
---

# <trip> Brief

Built <YYYY-MM-DD> from [[<trip>]].

## Trip

<Dates, origin, destinations.>

## Party

## Itinerary

<Day by day.>

## Bookings

| Item | Reference | Times | Address | Cancel-by |
|---|---|---|---|---|

## Addresses and contacts

## Emergency numbers and embassies

<!-- International trips only: emergency number and embassy or consulate contact for each country. -->

## Packing and prep notes
```

## Optional page

### Travel Profile: `Travel/Travel Profile.md`

Scaffolded only when `travel-profile` is `now`; otherwise created from this template when the user accepts the offer. **No document numbers.**

```markdown
---
type: travel-profile
created: <today>
updated: <today>
tags: [type/travel-profile, status/active]
aliases: []
---

# Travel Profile

Pre-fills `plan-trip`; everything here is confirmed per trip. No passport, licence, visa or other ID numbers, and no medication details.

## Travelers

### <Name>

- Birth month and year:
- Passport country:
- Passport issued / expires:
- Travel authorizations or visas: <country>, expires <YYYY-MM-DD>, linked to <passport>
- Driver: licence country <country>, first licensed <year>

## Vehicles

| Vehicle | Fuel type | MPG or EV range |
|---|---|---|

## Preferences

- Home airport or starting point:
- Pace:
- Lodging preferences:
- Preferred daily driving limit:
- Accessibility or dietary needs:
```
