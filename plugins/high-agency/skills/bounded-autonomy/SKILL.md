---
name: bounded-autonomy
description: Use when the user asks the agent to keep working autonomously, iterate until done, fix until tests pass, or run a bounded Ralph-style loop with objective or practically verifiable acceptance criteria.
---

# Bounded Autonomy

Keep working until the user's acceptance criteria are met, without turning the task into an open-ended loop.

## The goal of every pass

Each pass leaves the task measurably closer to done: one more criterion with fresh evidence, written as a [`high-agency-unit`](../high-agency-unit/SKILL.md) unit. Which criterion to take next, and how, is your call.

The criteria stay the user's. Do not add requirements, and do not lower the bar to keep the loop moving. Settle reversible, low-risk gaps with a stated assumption; raise material ones before work that depends on them.

## When to stop

- **Done** — every criterion has sufficient fresh evidence. Unused passes are not a reason to add features, cleanup, or tests.
- **Blocked** — the next step needs something you do not have.
- **Stalled** — the last pass produced no new progress or evidence, or the next one would repeat an approach that already failed. More passes do not make up for a reasoning problem; change the approach or the model (`high-agency-coding/references/model-routing.md`) instead.

Report any criterion that is still unverified. Never weaken verification to manufacture success.

## What the guard relies on

Before the first mutating pass, switch the guard on as `high-agency-coding` describes (`hooks/verification_state.py --activate`). If hooks are unavailable, verify by hand and report the continuation guard as UNVERIFIED.

To ask for another pass, end the turn with:

`<!-- high-agency:continue max=N -->`

- Choose the smallest `N` that fits the work: 1 for a narrow fix, 3 for ordinary multi-step work, more only when clearly justified or requested. The hooks cap it at 12.
- Keep `N` the same across passes, and leave the marker off when the continuation prompt says the pass is final or when a stop condition above holds.

On a feature branch, commit the verified unit after each pass and open the PR only once, after the final pass (`high-agency-coding` → "Feature work ends in a pull request").
