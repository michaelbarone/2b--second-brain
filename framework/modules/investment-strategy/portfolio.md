---
name: investment-strategy-portfolio
kind: module-reference
module: investment-strategy
load-before: Operation: set-profile, build-policy, import-holdings, check-portfolio; anything under Investing/Portfolio/
---

# Investment Strategy: portfolio layer

Part of Investment Strategy: read `modules/investment-strategy/module.md` first.

- **Portfolio layer (the overall rules every strategy works within):**
  - **Investor Profile → Portfolio Policy → strategies → rules.** The profile states who is investing and why. The policy turns that into limits. Each strategy declares its share of those limits, and its sizing and stop rules must fit inside them.
  - **Limits are ceilings.** A strategy or rule may be stricter than the policy, never looser.
  - **Encouraged, never required, and can be put off.** Rules and strategies can be built, backtested and graded with no Investor Profile or Portfolio Policy. Research ingested along the way is expected to shape both, along with the user's own needs and goals. Until they exist, every policy check reads `unchecked (no policy)`, never a pass or a breach.
    - **Each policy limit is optional too.** A limit left blank reads `not set` and isn't checked. A policy can start with just a per-trade risk figure and grow from there.
    - **Offered at setup, then an occasional reminder.** The first time the module is used, Claude offers `set-profile` / `build-policy` once and accepts a deferral. After that, one line is shown in the following cases:
      - each `review-rules` run, while either page is missing or thin (only some sections stated or limits set)
      - each `build-rulebook`, whose policy summary reads "no portfolio policy yet"
      - the first time a strategy moves to `forward-testing`, since real or paper money is now involved
    - **Never more than that.** No per-session or per-prompt nudging, and a declined reminder isn't repeated within the same operation run.
  - **Investor Profile** (`Investing/Portfolio/Investor Profile.md`, one per vault, versioned). All in the user's words and values:
    - **Goals and outlook:** what the money is for and the user's own view of how they want to invest (e.g. growth, income, capital preservation).
    - **Time horizon:** target date (e.g. retirement year), with years remaining calculated from it. Also any earlier dated needs (a house, tuition).
    - **Risk capacity:** how much loss the user can *afford*: income stability, emergency fund held outside the investable amount, other assets, and dependants.
    - **Risk tolerance:** how much loss the user is *willing* to sit through, e.g. the largest drop from peak they'd hold through without abandoning the plan. **Where capacity and tolerance differ, the lower one governs the policy.**
    - **Liquidity needs:** planned withdrawals and when.
    - **Experience:** per asset class and per style (long-term holding vs active trading).
    - **Constraints and exclusions:** asset classes, sectors or instruments the user won't hold, and whether leverage, margin, short selling or options are allowed at all, and which option structures.
    - **Accounts:** each with a type (e.g. taxable, retirement, crypto exchange), the asset classes it can hold, and its constraints (e.g. no margin or shorting in a retirement account). Labels only. Never account numbers.
    - **Market outlook (optional):** the user's current dated view of the market, with cited research. It informs market conditions and policy reviews but never sets a limit on its own.
  - **Portfolio Policy** (`Investing/Portfolio/Portfolio Policy.md`, versioned like a strategy, each limit with a rationale citing the profile and any research behind it):
    - **Allocation:** target percentage per asset class, and a **core vs active split**: a long-term core and an active sleeve. Both are run by strategies (see Long-term strategies). Each target has a rebalancing band.
    - **Per-trade risk:** the most any one trade can lose if its stop is hit, as a percentage of account value. The standard sizing input: position size = (account × risk %) ÷ distance to the stop.
    - **Position limits:** the largest single position as a percentage of account, overall and per asset class.
    - **Total open risk ("portfolio heat"):** the most the account can lose if every open position hit its stop at once.
    - **Per-strategy allocation cap:** the largest share of the active sleeve any one strategy may use, and the most open positions it may hold.
    - **Concentration limits:** per symbol, per sector and per group of closely correlated holdings. Crypto assets are treated as one correlated group unless the policy says otherwise. **This is an exposure check only:** it adds up what the account holds in one symbol across strategies, to see the total risk. **Results are never combined by ticker.** Grades, metrics and discipline always stay per strategy, since the point is to find the best strategy for each need.
    - **Cash reserve:** minimum cash held inside the investable account, separate from the emergency fund in the profile.
    - **Leverage, margin, shorting and options:** allowed or not, which option structures, and limits if allowed. Never looser than the profile's constraints or the account's.
    - **Custody:** the largest share of crypto held on an exchange rather than in the user's own wallet.
    - **Drawdown circuit breakers:** staged responses to losses from the account's peak value, e.g. at −X% halve per-trade risk, at −Y% pause new active trades and review. Optionally also daily or weekly loss limits for active trading. The user sets the levels.
    - **Horizon glide path:** a table of limits by years remaining (e.g. 20+, 10–20, 5–10, under 5). The active sleeve, crypto cap and per-trade risk typically shrink as the target date gets closer. When the profile's years remaining crosses into a new band, the policy is flagged for review, not changed automatically.
    - **Review triggers:** a set period (e.g. yearly), a change to the profile, a glide-path band crossed, a circuit breaker hit, or a planned withdrawal coming up.
  - **Liquidity lives in the entry rules, not the policy.** A minimum average daily traded value, so a position can be exited at its stop, is usually part of a strategy's entry criteria: a `filter` rule. It matters most for small-cap stocks and small crypto assets. `define-rule` mentions it as useful context when a strategy has no liquidity filter. It isn't required.
  - **Claude proposes the numbers, the user sets them.** `build-policy` proposes each limit with its reasoning and any cited typical ranges, and flags any proposed limit that conflicts with the profile. Only the values the user confirms are written to the policy.
  - **Portfolio snapshots:** `Investing/Portfolio/Snapshots/` holds one page per imported holdings export (a position and balance statement), **never edited after creation, same as `Raw/`**, with the original file in `Assets/`. Snapshots give account value over time. That's what allocation drift, portfolio heat and the drawdown from peak are measured against.
  - **Policy changes cascade:** when a new policy version tightens a limit, every strategy whose declared allocation or sizing now exceeds it is flagged. It must be brought within the limit in a new strategy version before its next rulebook. Strategies never run on an out-of-date policy silently.
