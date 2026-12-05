---
name: investment-strategy-templates
kind: module-reference
module: investment-strategy
load-before: creating any Investment Strategy page, or scaffolding the module
---

# Investment Strategy: page templates

Part of Investment Strategy: read `modules/investment-strategy/module.md` first.

## Scaffolded pages

Written when the module is enabled, with empty dates in `_Template.md` files and today's date in starter pages:

- `Investing/Portfolio/Investor Profile.md`
- `Investing/Portfolio/Portfolio Policy.md`
- `Investing/Portfolio/Snapshots/_Template.md`
- `Investing/Strategies/_Template.md`
- `Investing/Rules/_Template.md`
- `Investing/Conditions/_Template.md`
- `Investing/Indicators/_Template.md`
- `Investing/Backtests/_Template.md`
- `Investing/Trades/_Template.md`
- `Investing/Grading Policy.md`
- `Investing/Investing Library.base`

- **Page templates:** scaffolded as `Investing/Portfolio/Investor Profile.md` and `Investing/Portfolio/Portfolio Policy.md` (both with empty sections, filled by `set-profile` and `build-policy`), `Investing/Portfolio/Snapshots/_Template.md`, `Investing/Strategies/_Template.md`, `Investing/Rules/_Template.md`, `Investing/Conditions/_Template.md`, `Investing/Indicators/_Template.md`, `Investing/Backtests/_Template.md`, `Investing/Trades/_Template.md`, plus `Investing/Grading Policy.md` pre-filled with the starting defaults above, and `Investing/Investing Library.base`. Every page template carries `created`, `updated` and `aliases` and a `status/*` tag alongside its `type/*` tag, as core Conventions and `lint` require; the Snapshot and Grading Policy pages too.
  - **Rule page:**
    ```
    ---
    type: rule
    created:
    updated:
    kind: entry
    direction: []
    asset-classes: []
    option-structures: []
    timeframe:
    conditions: []
    indicators: []
    strategies: []
    status: draft
    current-version: 1
    derived-from:
    themes: []
    tags: [type/rule, status/idea]   # add direction/<x>, asset/<class>
    aliases: []
    ---

    # Rule - <Name>

    ## Current
    <!-- v1 · <date> -->
    **Trigger:** <conditions with versions, combined with AND / OR>
    **Action:**
    **Parameters:**
    **Applies to / when:** <asset classes, market conditions>
    **Rationale:** <cited>

    ## Version history

    ## Evidence
    | Date | Kind | Link | Version | Effect | Note |
    |---|---|---|---|---|---|

    ## Changelog
    ```
  - **Strategy page:**
    ```
    ---
    type: strategy
    created:
    updated:
    need:
    horizon:
    direction: []
    asset-classes: []
    option-structures: []
    dte:
    leveraged: false
    timeframe:
    benchmark:
    sleeve: active
    allocation:
    risk-per-trade:
    max-positions:
    policy-version:
    status: draft
    current-version: 1
    grades: {}
    evidence-level: {}
    last-graded:
    grade-version:
    tags: [type/strategy, status/idea]   # add horizon/<x>, direction/<x>, asset/<class>
    aliases: []
    ---

    # Strategy - <Horizon> <Direction> - <Name>

    ## Current
    <!-- v1 · <date> -->
    **Rules (pinned):**
    - [[Rule - …]] v1
    **Scenarios:**
    | Scenario (market condition) | What changes |
    |---|---|

    ## Candidate rules (to define)
    | Role | Candidate | Idea | Note |
    |---|---|---|---|

    ## Open questions

    ## Grades
    | Asset class | Grade | Evidence level | Trades (paper / live) | Discipline | Graded version | Date |
    |---|---|---|---|---|---|---|

    ## Version history

    ## Evidence
    | Date | Kind | Link | Version | Effect | Note |
    |---|---|---|---|---|---|

    ## Grade history

    ## Changelog
    ```
  - **Backtest page:**
    ```
    ---
    type: backtest
    created:
    updated:
    strategy: "[[Strategy - <Name>]]"
    strategy-version:
    rule-versions: []
    indicator-versions: []
    asset-class:
    option-structures: []
    dte:
    leveraged: false
    symbols: []
    timeframe:
    period-start:
    period-end:
    sample: in-sample
    platform:
    costs:
    sizing:
    optimization-runs:
    compares:
    report:
    bias-flags: []
    tags: [type/backtest, status/active]
    aliases: []
    ---

    # Backtest - <Strategy> v<n> · <asset class> · <period>

    ## Metrics
    | Trades | Win rate | Avg win | Avg loss | Expectancy | Profit factor | Max drawdown | Net return | Time in market |
    |---|---|---|---|---|---|---|---|---|
    Source: <report | computed from imported trade list — method>

    ## Benchmark
    ## Bias check
    ## Review
    ```
  - **Investor Profile page:**
    ```
    ---
    type: investor-profile
    created:
    updated:
    current-version: 1
    target-date:
    years-remaining:
    governing-risk: <capacity | tolerance>
    tags: [type/investor-profile, status/active]
    aliases: []
    ---

    # Investor Profile

    ## Current
    <!-- v1 · <date> · user's words and values -->
    **Goals and outlook:**
    **Time horizon:** <target date, years remaining, earlier dated needs>
    **Risk capacity:**
    **Risk tolerance:** <largest drop from peak you'd hold through>
    **Liquidity needs:**
    **Experience:**
    **Constraints and exclusions:** <incl. leverage / margin / shorting / options (which structures) allowed?>
    **Accounts:**
    | Label | Type | Asset classes | Constraints |
    |---|---|---|---|
    **Market outlook (optional, dated, cited):**

    ## Version history

    ## Changelog
    ```
  - **Portfolio Policy page:**
    ```
    ---
    type: portfolio-policy
    created:
    updated:
    current-version: 1
    profile-version:
    glide-path-band:
    circuit-breaker: none
    next-review:
    tags: [type/portfolio-policy, status/active]
    aliases: []
    ---

    # Portfolio Policy

    ## Current
    <!-- v1 · <date> · every value confirmed by the user -->
    ### Allocation
    | Asset class | Target % | Band | Core / active split |
    |---|---|---|---|
    ### Risk limits
    | Limit | Value | Rationale (profile section / research) |
    |---|---|---|
    <per-trade risk, position size, portfolio heat, per-strategy cap, concentration, cash reserve, leverage/margin/shorting/options, custody>
    ### Circuit breakers
    | Drawdown from peak | Response | Review needed to lift |
    |---|---|---|
    ### Glide path
    | Years remaining | Active sleeve % | Crypto cap % | Per-trade risk % | Other changes |
    |---|---|---|---|---|
    ### Review triggers

    ## Status log
    <!-- circuit-breaker stages reached and lifted, glide-path bands crossed -->

    ## Version history

    ## Changelog
    ```
  - **Indicator page:**
    ```
    ---
    type: indicator
    created:
    updated:
    source: built-in
    platform:
    status: needed
    current-version: 1
    outputs: []
    repaints: unknown
    used-by: []
    concept: []
    scope: symbol
    data: price
    script: todo
    build-priority:
    tags: [type/indicator, status/idea]
    aliases: []
    ---

    # Ind - <Name>

    ## Purpose
    <!-- For a pattern-detecting custom indicator, the pattern in the user's words. -->

    ## What it measures

    ## How to build it
    1.

    ## Inputs and outputs
    | Input | Default | Notes |
    |---|---|---|

    | Output (plot / signal) | Meaning |
    |---|---|

    ## Settings the sources use

    ## Data

    ## Current
    <!-- v1 · <date> · script in a fenced block, or a link to Assets/ -->

    ## Used by

    ## Version history

    ## Changelog
    ```
  - **Condition page:**
    ```
    ---
    type: condition
    created:
    updated:
    scope: symbol
    indicators: []
    asset-classes: []
    timeframe:
    current-version: 1
    used-by: []
    status: draft
    tags: [type/condition, status/idea]
    aliases: []
    ---

    # Cond - <Name>

    ## Current
    <!-- v1 · <date> -->
    **Statement:** <indicator> <comparison> <value> on <timeframe>
    **Open choices:** <until confirmed by define-rule>

    ## Used by

    ## Version history

    ## Changelog
    ```
  - **Trade page:**
    ```
    ---
    type: trade
    created:
    updated:
    symbol:
    asset-class:
    underlying:
    structure:
    strike:
    expiry:
    leveraged: false
    account-type: paper
    direction: long
    entry-date:
    entry-price:
    exit-date:
    exit-price:
    size:
    fees:
    pnl:
    r-multiple:
    strategy:
    strategy-version:
    rules: []
    attribution: unassigned
    followed:
    account:
    risk-at-entry:
    policy-version:
    policy-breaches: []
    screenshots: []
    import:
    tags: [type/trade, status/active]
    aliases: []
    ---
    <!-- Imported fields (symbol through pnl) are never edited after creation. -->

    # Trade - <Symbol> <entry-date>

    ## Charts
    <!-- embedded screenshots, if any -->

    ## Review
    <!-- the user's notes: setup, execution, mistakes -->
    ```
  - **Investing Library base** (`Investing/Investing Library.base`):
    ```
    filters:
      and:
        - file.name != "_Template"
    views:
      - type: table
        name: Strategies
        filters:
          and:
            - file.inFolder("Investing/Strategies")
        order:
          - file.name
          - status
          - horizon
          - direction
          - need
          - asset-classes
          - sleeve
          - grades
          - evidence-level
          - current-version
          - grade-version
          - last-graded
      - type: table
        name: Strategies by horizon
        filters:
          and:
            - file.inFolder("Investing/Strategies")
        groupBy:
          property: horizon
          direction: ASC
        order:
          - file.name
          - direction
          - asset-classes
          - status
          - grades
          - evidence-level
      - type: table
        name: Rules
        filters:
          and:
            - file.inFolder("Investing/Rules")
        order:
          - file.name
          - kind
          - direction
          - status
          - asset-classes
          - timeframe
          - current-version
          - strategies
      - type: table
        name: Conditions
        filters:
          and:
            - file.inFolder("Investing/Conditions")
        order:
          - file.name
          - scope
          - timeframe
          - status
          - used-by
      - type: table
        name: Indicators
        filters:
          and:
            - file.inFolder("Investing/Indicators")
        groupBy:
          property: build-priority
          direction: ASC
        order:
          - file.name
          - status
          - source
          - scope
          - data
          - script
          - repaints
          - used-by
    ```
  - **Grading Policy page:** the starting defaults above as editable values: minimum sample, grade thresholds, drawdown adjustment, promotion gate, drift trigger, probation review window. Also a `## Changelog`: a change to the policy is dated, and grades computed under an older policy say which policy date they used.
