# Model routing — Codex

Read this when a task may be better served by another model or agent than the current main thread. It lists what this harness offers. Whether to use any of it is your judgment.

## Goal

Spend each subtask on the cheapest model that can do it reliably, and put the strongest reasoning where one decision changes everything after it. The main thread stays the integrator and owns the result. Delegation has a cost (handoff, duplicated context, a second thing to verify), so it has to buy something: lower cost, a stronger view of the bottleneck, or real parallelism.

Delegate through native Codex subagents with an explicit model and reasoning effort. Never launch a nested `codex exec` just to change models.

## Models this harness offers

Routing is by family, so it follows new releases without edits to the plugin. A family name is policy, never a spawn ID.

| Family | Current release (reviewed 2026-12-31) | Good at |
|---|---|---|
| Luna | GPT-6 Luna | focused, high-volume, repeatable work |
| Terra | GPT-6.1 Terra | fast, efficient general work; a compatibility fallback here |
| Sol | GPT-6.2 Sol | everyday coding; the default delegated writer |
| Astra | GPT-6.3 Astra | demanding work across a codebase; hard reasoning |

The table is a snapshot, not a catalog. Which releases and reasoning efforts an account can use depends on plan, provider, and client, so resolve the exact model ID and its `supportedReasoningEfforts` from the running catalog before the first delegation of a task, and trust that over this table and over anything remembered from training.

## Resolving the catalog

Use the active runtime's `model/list` response when the host exposes it (all pages, `includeHidden: false`). In a local CLI session on the same account, provider, and profile, the bundled helper reads the same catalog without sending an inference request:

```sh
python3 "<installed-plugin-root>/scripts/model_catalog.py"
```

Use `python` on native Windows. The helper sends only `initialize`, `initialized`, and `model/list` to `codex app-server`; it starts no thread, reads no credentials, and edits no configuration. A catalog the host already supplied can be passed with `--catalog <file>` or `--catalog -`.

What a good resolution looks like:

- the newest stable release **within the chosen family**, compared numerically, with hidden, disabled, preview, and unavailable entries left out;
- only an effort the selected model advertises. `max` is not universal. Levels above it (the catalog currently lists `ultra`, which fans out to subagents of its own, and `persistent`) are session-level choices for the user, not something to hand a child;
- resolved once per task, refreshed after a rejection, with at most one refreshed fallback before continuing on the current main model;
- nothing invented: no fabricated IDs, no model chosen because an announcement mentioned it, no version written back into configuration, no user or admin pin rewritten.

If the catalog cannot be read (missing executable, timeout, malformed or empty result, delegation disabled), keep the current main model and report latest availability as unverified.

## Routes

The preflight's `Route` names the task's main bottleneck. `Model` names the exact catalog ID and effort that answer it.

| Route | Bottleneck | Family / effort |
|---|---|---|
| `DIRECT` | none; the main thread is the right worker | current main model |
| `CHEAP DELEGATE` | deterministic search, command and test reporting, mechanical bounded edits | Luna / low–medium |
| `BROAD MAP` | mapping a large unfamiliar codebase, dependency tracing, docs lookup, first-pass triage | Sol / medium |
| `WORKHORSE` | an isolated implementation, refactor, or debugging package | Sol / medium–high |
| `STRONG REASONING` | ambiguous architecture, a high-impact boundary, a root cause that decides the implementation | Astra / high–xhigh; `max` only for the rare unresolved case |

A non-DIRECT route is a decision to dispatch, so spawn before doing that thinking yourself, and make the spawn request match the `Model` line. If later evidence changes what is needed, say so and act on it; the first preflight stays as written.

## Unit tiers

`high-agency-unit` grades a unit T1–T4. When a unit is delegated or escalated, the tier picks the writer.

| Tier | Writer | Family / effort |
|---|---|---|
| T1 mechanical | main thread; bulk edits → a `CHEAP DELEGATE` child | Luna / low |
| T2 standard | main thread or a `WORKHORSE` child | Sol / medium |
| T3 hard | a `WORKHORSE` child on the stronger family | Astra / high |
| T4 frontier | a `STRONG REASONING` child sketches types, signatures, invariants, and unit order; the units are then written at T2/T3 | Astra / xhigh |

One T3 fact makes the whole unit T3; split a unit that mixes a hard core with mechanical bulk. A unit that fails at its tier moves up one, and one question goes to one tier at a time.

## A good handoff

A child starts cold. Give it the smallest packet that still lets it be right: the goal and the criteria it owns, the evidence it needs (facts kept apart from assumptions), its write boundary and limits, what to send back, and when to stop and return instead of exploring. Children do not delegate further unless the root asks them to.

A child that writes code also gets the unit contract:

```text
Follow the high-agency-unit skill at <installed path>/skills/high-agency-unit/SKILL.md.
Outcome: <acceptance criteria this unit owns>
Budget: <the preflight Impact: line and write boundary>
Scope of proof: <touched | affected | broad>
Tier: <T1–T4>
Do not switch branches, commit, push, or run gh; the main thread owns git.
Return only the unit report (Unit / Files / Check / Cut / Open).
```

Keep fan-out shallow. Two concurrent children is the normal ceiling, three only for three independent workstreams, and never two writers in the same files. If multi-agent tools are disabled, every route is `DIRECT`.

## When a model is unavailable

Do not block the task on a preferred model. Fall back once along the chain, then continue on the current main model and say so.

- mechanical work and test reporting: Luna → Terra → Sol → current main model
- broad mapping and triage: Sol → Terra → current main model
- delegated implementation: Sol → current main model
- hard architecture, root cause, security: Astra → Sol → current main model

## Evidence

Catalog query success, catalog freshness, account entitlement, and an actual dispatch are separate facts. `hooks/routing_observer.py` records the requested model and effort for native `Agent`/`spawn_agent` calls; read it with `--report --session-id <current-session-id>`. This adapter cannot see which model or effort served a child, so that stays UNVERIFIED, and a route counts as executed only when the child was actually spawned. `high-agency-doctor` reports the same evidence read-only.

## Sources

Contracts reviewed 2026-12-31. Documentation is not proof of what a given account can access:

- https://developers.openai.com/codex/models
- https://developers.openai.com/codex/app-server#list-models-modellist
- https://developers.openai.com/codex/hooks
- https://developers.openai.com/codex/plugins/build
