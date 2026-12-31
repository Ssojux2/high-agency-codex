---
name: high-agency-unit
description: Use when writing or changing one unit of code - a feature slice, bug fix, refactor step, perf fix, or throwaway prototype. Describes what a finished unit is and the report it returns to high-agency-coding; how the unit gets written is left to the model.
---

# High Agency Unit

A unit is the smallest piece of code work that ends in its own check: **known-good state → one change → evidence → report**. `high-agency-coding` sets direction (outcome, scope, route, how far to verify). This skill says what a finished unit is. How you write it is yours to decide.

## What a finished unit is

- **It meets its criterion and you saw it do so.** The check ran on the real surface the request names (UI, API, CLI, database, process) and would have failed if the change were wrong. If that surface is out of reach, the criterion is reported as unverified, not assumed.
- **The diff is the least that meets the criterion.** Every line traces to the outcome. No options, layers, guards, fallbacks, shims, features, logs, comments, or tests that no requirement or caller needs; whatever the change made dead is gone.
- **It reads like the code around it.** Existing patterns and style are reused, unrelated code is untouched, and a reader can tell where a value comes from and what can change it.
- **Contracts survive.** Required validation, security, compatibility, and documented edge cases stay. Simplicity is never the reason a contract got weaker, and a check is never weakened to pass.
- **It stays inside what direction handed down.** A unit that needs a wider outcome, budget, or verification scope says so under `Open:` and lets direction decide. Git also belongs to direction: a unit never switches branches, commits, pushes, or opens a PR.

## What each kind of unit has to show

| Kind | Finished when |
|---|---|
| Feature | The criterion is observably met through patterns the repository already uses. |
| Bug fix | The reported failure was reproduced, the decision that caused it (not the place it surfaced) was changed, and the same reproduction now passes. |
| Refactor | Observable behavior was pinned before and is identical after, and a reader now traces fewer layers or holds less state. |
| Perf | A measured baseline and a measured result, taken the same way, show the gain. |
| Prototype | A question that only observation could settle is answered; the sketch is thrown away. |

When two fixes built on the same belief have failed, the belief is the next thing to test, not a third fix.

## Difficulty tier

Grade the unit by its hardest fact. The tier matters only when the unit is delegated or escalated; a small unit stays on the main thread whatever its tier.

| Tier | The unit is… |
|---|---|
| T1 mechanical | a rename, caller migration, config or text edit with a known shape |
| T2 standard | one module, with the data shape and the check already known |
| T3 hard | a new interface across modules, concurrency or ordering, a subtle algorithm, an auth/data/migration boundary, or a root cause still unlocated after the first reproduction |
| T4 frontier | invariants spanning many subsystems, or two failed T3 attempts that share a premise |

A unit that turns out harder than its grade moves up, never down. Which model writes each tier on this harness is in `high-agency-coding/references/model-routing.md` → "Unit tiers".

## Unit report

Every unit ends with this report, whether the main thread or a delegate wrote it:

```text
Unit: <one line: what changed> [T1–T4]
Files: <changed paths>
Check: <command or inspected surface> → <observed result>
Cut: <what was removed as more than the criterion needs, or none>
Open: <unverified criteria, budget pressure, risk, or none>
```

[Unit examples and attribution](references/unit-craft.md) show these qualities on concrete code.
