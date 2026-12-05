---
name: physical-projects
title: Physical Projects
version: 1.1
kind: standalone
requires: []
folders: [Projects/Properties/, Projects/Vendors/, Projects/Profiles/]
operations: [add-property, check-local, weigh-options, add-bid, compare-bids, redate]
load-before:
  paths: [Projects/Properties/, Projects/Vendors/, Projects/Profiles/]
hooks:
  plan-project: hooks/projects.md
  check-project: hooks/projects.md
  close-project: hooks/projects.md
  log-cost: hooks/projects.md
  log-work: hooks/projects.md
  review: module.md
  plan-day: module.md
  dashboard: module.md
  archive: module.md
always:
  - "Never hire, pay, sign, order, cancel or contact a vendor or office."
  - "Never state a local rule from general knowledge; it's researched for this project's jurisdiction with a source and checked date, or flagged unchecked."
  - "Never store VINs, licence or account numbers unless the user asks."
scaffold: [Projects/Properties/_Template.md, Projects/Vendors/_Template.md, Projects/Profiles/_Template.md, Projects/Profiles/Renovation Profile.md, Projects/Profiles/Outbuilding Profile.md, Projects/Profiles/Vehicle Restoration Profile.md, Projects/Profiles/Woodworking Profile.md, Projects/Profiles/Landscape Profile.md, Projects/Profiles/Move Profile.md]
---

# Physical Projects

**Module version: 1.1**

**Use case:** extends core Projects for hands-on physical projects, from research and decisions through phased, budgeted work to close-out and maintenance. Standalone module that depends only on core. Claude researches, structures, estimates, checks and suggests, but never hires, pays, signs, orders, cancels or contacts anyone; it records only what the user has done.

- **Folders** (shared reference pages only; projects stay in core board folders):
  - `Projects/Properties/`: one page per thing projects are done to, shared across projects (see Property pages).
  - `Projects/Vendors/`: one page per contractor, shop or supplier, shared across projects.
  - `Projects/Profiles/`: editable project-type profiles, one page each named `<Type> Profile.md` (see Profiles), plus `_Template.md`.
  - Photos, quotes and documents go in core `Assets/`, linked from the project or property page.
- **Property pages** (`Projects/Properties/`), per Asset Pages With Maintenance Logs, like Travel's Shared Place Pages Across Trips. `property-kind`: `home` / `land` / `room` / `yard-zone` / `vehicle` / `item` (furniture, an appliance). Frontmatter: `type: property`, `property-kind`, `part-of` (a room or yard zone links to its home or land), `jurisdiction` (homes and land), `year` (built or made), `projects` (list, maintained by `plan-project` and `close-project`), `checked`. Body:
  - **Specs:** measurements, materials, paint and finish codes, filter and part sizes, anything the next project needs.
  - **Local facts** (homes, land and yard zones): what `check-local` has found that applies to every project at this address, such as hardiness zone, frost dates, permit office, zoning or HOA rules, each with its source and checked date.
  - **Maintenance:** recurring Tasks lines (`- [ ] Replace HVAC filter 🔁 every 3 months 📅 …`) so service shows in the Deadline hook; mileage-based service is written as a note with the mileage, since Tasks can't count miles.
  - **Log:** dated entries (what was done, by whom, cost, link to the project or a receipt). A big job links to its project instead of repeating it.
  - **Warranties and documents:** links to manuals, warranties and receipts in `Assets/`, with expiry dates as dated Tasks lines.
  - **No document numbers:** no VINs, licence or account numbers unless the user asks to keep one.
- **Countdown projects:** a profile with `countdown: true` dates its tasks as offsets from the project's `anchor-date` (e.g. `T-8w`, `T+2w`), written as Tasks lines with a computed due date and the offset noted. `redate` moves every open offset-dated line when the anchor changes. Any physical project can use an anchor date if the user wants one.
- **Local checks:** facts that depend on the user's place and project are never given from general rules, per core Projects. `check-local` takes the profile's starter questions plus anything the project raises, and for each one: researches it for the project's `jurisdiction`, official sources first (the city or county building or planning office, the state agency, the utility-locate service, the extension service, the vehicle agency); records the answer with its source, the source's own updated date if shown, and the date checked; and stores it on the property page when it applies to every project there, or in the project's Local checks section when it's project-specific. If an official page can't be read, Claude says so and asks the user to check it. Local checks are information, not legal advice; the issuing office is the final authority.
- **Conditions and seasons:** a milestone that can only happen in certain conditions (planting season, temperature and humidity for paint, finish or concrete, a cure or acclimation time) carries a short `window:` note on its line, with where the window came from. Claude doesn't monitor weather; the user confirms conditions on the day.
- **Lead times:** profile lead-time items (permits, contractor booking, special-order materials, shop backlogs, utility locates) are seeded as dated tasks counted back from the milestone that needs them, with the lead time researched for this project or given by the vendor, and marked as an estimate until confirmed.
- **Materials and parts:**
  - **Materials** (section, or its own page when long): one row per item: item, phase, net quantity, waste factor, quantity to buy, unit cost, supplier, lead time, status (`needed` / `ordered` / `received` / `installed` / `returned`), cost source. Ordering is a committed cost and paying an actual one in core's Budget, through `log-cost`. Quantities from plans are estimates for buying, not final dimensions.
  - **Parts** (for teardown work): part, bag or bin label, storage location, removal order, photos, condition, plan (`reuse` / `refurbish` / `replace`), status (`removed` / `at vendor` / `ready` / `reinstalled`). Offered for Vehicle Restoration and any project that takes something apart.
- **Vendors and bids:**
  - **Vendor pages** (`Projects/Vendors/`): `type: vendor`, `trade`, `projects`, what was checked about them (licence, insurance, registration, references) with checked dates, and how the work went. If Personal CRM is active, the contact person can be a CRM contact linked from here.
  - **Bids** (the project's `## Bids` section): one row per bid: vendor, status (`requested` / `received` / `chosen` / `declined` / `expired`), received, valid until, total, materials / labor / other, scope covered, exclusions, payment schedule offered, dates offered, and a link to the original quote in `Assets/`. `add-bid` adds a row from a pasted quote; `compare-bids` lines bids up on the same scope, notes scope gaps and exclusions, and flags a bid far from the others, per Contractor Bids, Contracts and Milestone Payments.
  - **Contract and payments:** a chosen bid gets a contract checklist on the project page (what the contract should state, and the local rules for deposits, cancellation and liens from `check-local`). Payments are dated Tasks lines that depend on the milestone they pay for (`⛔ <milestone id>`), so a payment can't come due before its work is done. A change order is a dated line in core's Budget Changes list with its cause and its effect on cost and dates.
- **Decisions (`weigh-options`):** compares the options for one decision on cost (tools and rentals included), time, skill needed, safety, quality and the user's interest, and records the choice with a short "what this rules out" note in the project's Decisions section. Typical decisions: DIY, hire or hybrid for a phase; restore, buy finished or preserve; do it now or later. Safety-critical work (structural, gas, electrical service, hazardous materials) is flagged for a professional decision, never encouraged as DIY. **Escalation:** when Opportunity Cost / Options Comparison is active, a big one-off decision can go to `compare-options` instead, with the project's estimates as criteria. Offered, never required.
- **Tags:** `#type/property`, `#type/vendor`, `#type/physical-profile`, `#type/materials-list`, `#type/parts-inventory` (the last two only for lists moved to their own page). Physical projects themselves keep core `#type/project`.
- **Volatile facts:** prices, lead times, vendor details and local rules always carry a source and a checked date; estimates are labeled as estimates.
- **Deadline hook:** lead-time and payment lines, bid valid-until dates, and property maintenance and warranty-expiry lines feed both core `Operation: review`'s deadline sweep and `Operation: plan-day`'s morning synthesis, alongside core Projects' own milestone and punch-list dates.
- **Dashboard contribution:** physical projects in progress with their current phase and next ready milestones; gates and payments due in the next 14 days; lead-time items to order or book; property maintenance due in the next 30 days. Bases/Dataview queries over `Projects/**` filtered to pages with a `profile` field, plus `Projects/Properties/`.
- **Archive behavior:** archiving a physical project works as for any project, taking its own materials or parts pages and its quote files with it. **Property pages, vendor pages and profiles are never archived with a project**, since they're shared; their links to the project get the usual archived marker. A project with open lasting-obligation lines is archived only after the user confirms they're no longer needed.
- **Boundaries addition:**
  - Never hires, pays, signs, orders, cancels or contacts a vendor or office; only records what the user reports having done.
  - Never invents prices, quantities, specs, bid details or dates; missing fields are asked for or left blank.
  - Never states a local rule (permits, zoning, deposits, liens, seasons, vehicle rules) from general knowledge or another place's rule: each comes from research for this project's jurisdiction, with a source and checked date, or it's flagged as unchecked for the user to confirm. Local checks are information, not legal advice.
  - Never marks a gate passed (an inspection, a locate, a sign-off) without the user confirming it happened.
  - Never encourages skipping a permit or inspection, or doing safety-critical work without a professional decision.
  - Never stores VINs, licence or account numbers unless the user asks to.
- **Independence:** physical projects are core projects on `Projects/` boards; this module adds no board. Its shared pages live in their own subfolders of `Projects/` (`Properties/`, `Vendors/`, `Profiles/`), none of which is a board folder. Core matches projects by `type: project`, not by folder, so these pages never show up as projects in core's sweeps, queries or Dashboard.
- **Recommended plugins:** core's Kanban, **Tasks** (required for dependencies, gates, payment lines, maintenance and the Deadline hook; without it those are plain text) and Bases/Dataview (dashboard queries, budget totals, materials and parts lists, property lists).
- **Operations:** each has its own file; read it before running the operation.
  - `Operation: add-property` (`ops/add-property.md`): create or update a property page (kind, what it's part of, jurisdiction, year, specs).
  - `Operation: check-local` (`ops/check-local.md`): research the project's local checks (see Local checks) and record each answer with its source and checked date.
  - `Operation: weigh-options` (`ops/weigh-options.md`): the lightweight comparison above.
  - `Operation: add-bid` (`ops/add-bid.md`): add a bid row from a pasted quote, email or PDF, saving the original in `Assets/`.
  - `Operation: compare-bids` (`ops/compare-bids.md`): line up the project's bids on the same scope (see Vendors and bids).
  - `Operation: redate` (`ops/redate.md`): move every open offset-dated line to match a new anchor date.
- **Other files:** `hooks/projects.md`, read before Operation: plan-project, check-project, close-project, log-cost or log-work on a physical project; `profiles.md`, read before planning or checking a project with a profile field; editing Projects/Profiles/; `templates.md`, read before creating any Physical Projects page, or scaffolding the module.
