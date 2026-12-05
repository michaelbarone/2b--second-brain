---
name: physical-projects-templates
kind: module-reference
module: physical-projects
load-before: creating any Physical Projects page, or scaffolding the module
---

# Physical Projects: page templates

Part of Physical Projects: read `modules/physical-projects/module.md` first, and `modules/physical-projects/profiles.md` for what a profile holds.

## Scaffolded pages

Written when the module is enabled, with empty dates in `_Template.md` files and today's date in the starter profiles:

- `Projects/Properties/_Template.md`
- `Projects/Vendors/_Template.md`
- `Projects/Profiles/_Template.md`
- `Projects/Profiles/Renovation Profile.md`, `Projects/Profiles/Outbuilding Profile.md`, `Projects/Profiles/Vehicle Restoration Profile.md`, `Projects/Profiles/Woodworking Profile.md`, `Projects/Profiles/Landscape Profile.md`, `Projects/Profiles/Move Profile.md`

Physical projects themselves are core projects (`core/templates.md`, Project) with the additions under "Project page additions"; a materials list or parts inventory moved to its own page uses the templates at the end.

## Page templates (`_Template.md`)

### Property: `Projects/Properties/_Template.md`

```markdown
---
type: property
created:
updated:
tags: [type/property, status/active]
aliases: []
property-kind:       # home / land / room / yard-zone / vehicle / item
part-of:             # a room or yard zone links to its [[home or land]]
jurisdiction:        # homes and land: city or county, state or region, country
year:                # built or made
projects: []         # maintained by plan-project and close-project
checked:
---

# <Property>

## Specs

<Measurements, materials, paint and finish codes, filter and part sizes: anything the next project needs.>

## Local facts

<!-- Homes, land and yard zones: what check-local found that applies to every project here. -->
- <Fact, e.g. hardiness zone, frost dates, permit office, zoning or HOA rule> (<source>, source updated <date>, checked <YYYY-MM-DD>)

## Maintenance

- [ ] <Service task> 🔁 every <interval> 📅 <YYYY-MM-DD>
- <Mileage-based service>: every <n> miles, next at <mileage>

## Log

- <YYYY-MM-DD>: <what was done>, by <who>, <cost>. [[<project or receipt>]]

## Warranties and documents

- [[<manual, warranty or receipt in Assets>]]
- [ ] <Warranty> expires 📅 <YYYY-MM-DD>
```

No VINs, licence or account numbers unless the user asks to keep one.

### Vendor: `Projects/Vendors/_Template.md`

```markdown
---
type: vendor
created:
updated:
tags: [type/vendor, status/active]
aliases: []
trade:
projects: []
---

# <Vendor>

<!-- If Personal CRM is active, link the contact person's CRM page here. -->

## Checks

| Check | Result | Source | Checked |
|---|---|---|---|
| Licence | | | |
| Insurance | | | |
| Registration | | | |
| References | | | |

## How the work went

- <YYYY-MM-DD>: [[<project>]]: <how it went>
```

### Project-type profile: `Projects/Profiles/_Template.md`

Copy it as `Projects/Profiles/<Type> Profile.md`. `plan-project` copies a profile into a new project; editing a profile affects only new projects.

```markdown
---
type: physical-profile
created:
updated:
tags: [type/physical-profile, status/active]
aliases: []
property-kind: []    # home / land / room / yard-zone / vehicle / item
levels: []           # the level or goal choices
countdown: false     # true: tasks dated as offsets from the project's anchor-date
---

# <Type> Profile

## Phases

<!-- Default phases in order, with their usual gates and dependencies. -->
1. <Phase>
2. <Phase> (gate)

## Levels

- <level>: <what it changes>

## Local checks

<!-- Questions to research for the project's jurisdiction, never answers. -->
- <Question?>

## Conditions and seasons

<!-- What to check before scheduling, as questions. -->
- <Question?>

## Lead-time items

- <Item>: lead time researched per project or given by the vendor

## Budget lines

- <Line>

## Materials or parts

<Materials list, parts inventory, or neither.>

## Close-out hand-offs

<!-- What goes to the property page at close-out. -->
- <Hand-off>
```

## Starter profiles

Each is a filled-in copy of the profile template, written to `Projects/Profiles/` and editable like any other.

### Renovation: `Projects/Profiles/Renovation Profile.md`

```markdown
---
type: physical-profile
created: <today>
updated: <today>
tags: [type/physical-profile, status/active]
aliases: []
property-kind: [home, room]
levels: [cosmetic, partial, full]
countdown: false
---

# Renovation Profile

## Phases

Each phase follows the one before; an inspection gate must pass before the next phase starts.

1. Assess and design
2. Permits
3. Demolition
4. Rough-in: framing, plumbing, electrical, HVAC
5. Rough-in inspection (gate)
6. Insulation and drywall
7. Finishes
8. Final inspection (gate)

## Levels

- cosmetic: <what it changes>
- partial: <what it changes>
- full: <what it changes>

## Local checks

- Is a permit needed for this work, and which inspections apply?
- What zoning and HOA rules apply?
- What are the contractor licensing and insurance rules?
- What are the deposit and cancellation rules for home-improvement contracts?
- What are the lien notice and waiver rules?
- Do lead-safe rules apply (older homes)?

## Conditions and seasons

- What temperature and humidity do the paints and finishes need?

## Lead-time items

- Permits
- Contractor booking
- Special-order materials

## Budget lines

- Contingency: asked per project, with sources' guidance shown as context
- Living-disruption costs, as their own line

## Materials or parts

Materials list, offered by `plan-project`.

## Close-out hand-offs

- Specs, finishes and materials used to the property page's Specs
- Warranties and manuals to its documents, with expiry lines
- A log entry on the property page linking the project
- Lien windows and any held-back payment stay as dated lines
```

### Outbuilding: `Projects/Profiles/Outbuilding Profile.md`

```markdown
---
type: physical-profile
created: <today>
updated: <today>
tags: [type/physical-profile, status/active]
aliases: []
property-kind: [home, land]
levels: []
countdown: false
---

# Outbuilding Profile

For a shed, garage, deck or fence.

## Phases

Each phase follows the one before; no digging before the utility locate.

1. Site and plan
2. Permit decision
3. Utility locate (gate)
4. Foundation
5. Framing
6. Roofing
7. Siding, doors and windows
8. Finish
9. Final inspection (gate), if permitted

## Levels

<!-- None in the starter profile. -->

## Local checks

- What size and height thresholds trigger a permit?
- What setbacks apply?
- Does adding power or plumbing change the answer?
- What HOA rules apply?
- What are the utility-locate rules and lead time?

## Conditions and seasons

- What temperature and cure time does the foundation concrete need?
- What temperature and humidity does the finish need?

## Lead-time items

- Permit, if one is needed
- Utility locate

## Budget lines

<!-- None beyond core's Budget. -->

## Materials or parts

Materials list, offered by `plan-project`.

## Close-out hand-offs

- Specs, finishes and materials used to the property page's Specs
- Warranties and manuals to its documents, with expiry lines
- Maintenance (re-finishing) to recurring tasks on the property page
- A log entry on the property page linking the project
- A final inspection still open stays as a dated line
```

### Vehicle Restoration: `Projects/Profiles/Vehicle Restoration Profile.md`

```markdown
---
type: physical-profile
created: <today>
updated: <today>
tags: [type/physical-profile, status/active]
aliases: []
property-kind: [vehicle]
levels: [preservation, partial, mechanical, full, driver, show, concours]   # scope: preservation / partial / mechanical / full; goal: driver / show / concours
countdown: false
---

# Vehicle Restoration Profile

Decision offered up front: restore, buy finished, or preserve.

## Phases

By subsystem, each finished before the next where possible.

1. Assessment and teardown
2. Body and rust
3. Paint
4. Drivetrain
5. Suspension and brakes
6. Electrical
7. Interior
8. Reassembly
9. Shakedown (gate)

## Levels

The level sets scope and budget.

- Scope: preservation / partial / mechanical / full: <what each changes>
- Goal: driver / show / concours: <what each changes>

## Local checks

- What title rules apply to the finished vehicle?
- Which registration class fits it?
- What inspection or emissions rules apply?

## Conditions and seasons

- What temperature and humidity does the paint need?

## Lead-time items

- Shop backlogs, for hired-shop work
- Special-order parts

## Budget lines

- Budget and buy per phase, so a pause lands at a tidy stopping point

## Materials or parts

Parts inventory: part, bag or bin label, storage location, removal order, photos, condition, plan, status.

## Close-out hand-offs

- Specs, finishes and parts used to the property page's Specs
- Warranties and manuals to its documents, with expiry lines
- Service intervals to the property page (mileage-based service as a note)
- A log entry on the property page linking the project
- Registration or inspection still open stays as a dated line
```

### Woodworking: `Projects/Profiles/Woodworking Profile.md`

```markdown
---
type: physical-profile
created: <today>
updated: <today>
tags: [type/physical-profile, status/active]
aliases: []
property-kind: [item]
levels: []
countdown: false
---

# Woodworking Profile

## Phases

Each phase follows the one before.

1. Design and drawing
2. Cut list and materials
3. Acclimate stock (gate: time and moisture)
4. Mill
5. Joinery
6. Dry fit
7. Glue-up
8. Sand
9. Finish (gate: conditions)
10. Cure (gate: time)
11. Hardware

## Levels

<!-- None in the starter profile. -->

## Local checks

<!-- None in the starter profile. -->

## Conditions and seasons

- How long, and to what moisture, does the stock need to acclimate?
- What finishing temperature and humidity does the finish maker give?
- What cure time does the finish maker give?

## Lead-time items

- Special-order materials

## Budget lines

<!-- None beyond core's Budget. -->

## Materials or parts

Materials list from the cut list, with a waste factor. The cut list is for buying; final sizes come from the work.

## Close-out hand-offs

- Finish and materials used to the item's property page Specs
- Re-finishing to recurring tasks on the property page
- A log entry on the property page linking the project
```

### Landscape: `Projects/Profiles/Landscape Profile.md`

```markdown
---
type: physical-profile
created: <today>
updated: <today>
tags: [type/physical-profile, status/active]
aliases: []
property-kind: [yard-zone, home, land]
levels: []
countdown: false
---

# Landscape Profile

A master plan lives on the home or land page and is installed in phases over seasons or years as money allows; each installed phase is its own project.

## Phases

Usual dependencies, in no fixed order (sources differ; the project sets the order):

- Grading and drainage
- Hardscape
- Irrigation
- Soil
- Plants
- Lawn
- Mulch

## Levels

<!-- None in the starter profile. -->

## Local checks

- What is the property's hardiness zone?
- What are the utility-locate rules and lead time?
- What are the planting windows and frost dates?
- What water restrictions apply?
- What HOA rules apply?

## Conditions and seasons

- Is the planned planting date inside the planting window?

## Lead-time items

- Utility locate

## Budget lines

<!-- None beyond core's Budget. -->

## Materials or parts

Materials list, offered by `plan-project`.

## Close-out hand-offs

- Establishment watering and seasonal care to recurring tasks on the property page
- Plants and materials used to the property page's Specs
- A log entry on the property page linking the project
```

### Move: `Projects/Profiles/Move Profile.md`

```markdown
---
type: physical-profile
created: <today>
updated: <today>
tags: [type/physical-profile, status/active]
aliases: []
property-kind: [home]
levels: []
countdown: true
---

# Move Profile

Countdown profile: tasks are dated by offset from the move date (the project's `anchor-date`), before and after it. Repairs or work on either home are separate projects linked to the move.

## Phases

- Mover estimates and booking: T-<n>w
- Inventory: T-<n>w
- Utilities: T-<n>w
- Mail forwarding: T-<n>w
- Address changes: T-<n>w
- Packing: T-<n>w
- Move day: T-0
- First weeks after: T+<n>w

## Levels

<!-- None in the starter profile. -->

## Local checks

- What mover registration applies for this route?
- What are the licence and registration deadlines in the new place?
- How long is the damage-claim window for this move?

## Conditions and seasons

<!-- None in the starter profile. -->

## Lead-time items

- Mover booking
- Mail forwarding

## Budget lines

<!-- None beyond core's Budget. -->

## Materials or parts

<!-- None in the starter profile. -->

## Close-out hand-offs

- The damage-claim window stays open as a dated line, its length found by `check-local`
- Create or update the new home's property page
```

## Project page additions

Added to a core project page (`type: project`) by `plan-project` when the project uses a profile. Fields go in its frontmatter; each section is added only when used.

```markdown
profile: "[[<Type> Profile]]"
property: "[[<Property>]]"   # link or list
level:               # the profile's level or goal
who-does:            # diy / hire / hybrid
jurisdiction:        # city or county, state or region, country; only what local checks need
anchor-date:         # countdown profiles

## Local checks

| Question | Answer | Source | Source updated | Checked |
|---|---|---|---|---|

## Materials

| Item | Phase | Net qty | Waste factor | Qty to buy | Unit cost | Supplier | Lead time | Status | Cost source |
|---|---|---|---|---|---|---|---|---|---|

## Parts

| Part | Bag or bin | Location | Removal order | Photos | Condition | Plan | Status |
|---|---|---|---|---|---|---|---|

## Bids

| Vendor | Status | Received | Valid until | Total | Materials | Labor | Other | Scope covered | Exclusions | Payment schedule | Dates offered | Quote |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

## Decisions

- <YYYY-MM-DD>: <decision>. What this rules out: <note>.
```

Materials status: `needed` / `ordered` / `received` / `installed` / `returned`. Parts plan: `reuse` / `refurbish` / `replace`; status: `removed` / `at vendor` / `ready` / `reinstalled`. Bid status: `requested` / `received` / `chosen` / `declined` / `expired`.

## Pages split off a project

### Materials list: `<project> - Materials.md`

Beside the project page, when the Materials section grows long.

```markdown
---
type: materials-list
created:
updated:
tags: [type/materials-list, status/active]
aliases: []
---

# <project> - Materials

For [[<project>]]. Quantities from plans are estimates for buying, not final dimensions.

| Item | Phase | Net qty | Waste factor | Qty to buy | Unit cost | Supplier | Lead time | Status | Cost source |
|---|---|---|---|---|---|---|---|---|---|
```

### Parts inventory: `<project> - Parts.md`

Beside the project page, when the Parts section grows long.

```markdown
---
type: parts-inventory
created:
updated:
tags: [type/parts-inventory, status/active]
aliases: []
---

# <project> - Parts

For [[<project>]].

| Part | Bag or bin | Location | Removal order | Photos | Condition | Plan | Status |
|---|---|---|---|---|---|---|---|
```
