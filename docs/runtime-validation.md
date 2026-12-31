# Runtime validation

The regression suite validates the plugin's hooks and catalog selection. It does
not establish that a chosen model is available to an account, was actually served,
or produces the same quality and cost as the Claude port.

## Validation targets

| Layer | Target | What it checks |
| --- | --- | --- |
| Python hooks | Python 3.10+ on Windows/Linux/macOS | Process input/output, task state, snapshots, locking and bounded continuation |
| CI regression matrix | Ubuntu Python 3.10/3.12; macOS Python 3.12; Windows Python 3.12/3.14 | The same regression suite on all three operating systems |
| Catalog helper tests | A protocol-compatible local child process | Initialization, pagination, selection, timeout and explicit fallback |
| Native Codex CLI | Codex 0.180.0 on Windows/Linux/macOS | Local marketplace installation and metadata-only model/list query |
| Authenticated Codex session | Account-dependent; run the cases below | Actual tool events, model dispatch, permissions and completion behavior |

Windows support is native and does not require WSL. Install Git and Python 3.10+
on PATH: `python3` on Linux/macOS, `python` on Windows. The hook configuration uses
Codex's `commandWindows` override; state locks use `msvcrt` on Windows and `fcntl`
on Unix. An activated Python virtual environment is also suitable.

Hook commands use a fixed Python `-c` launcher. It removes the implicit current
directory from Python's import path before loading bootstrap modules, reads
`PLUGIN_ROOT` from the environment, adds the hook directory to its import path,
and runs the chosen hook file with `runpy`. Installation paths remain data even when they
contain spaces, `&`, `%PATH%`, `$`, or backticks.

This matters because Codex 0.160.1
[substitutes `${PLUGIN_ROOT}` directly into command text during discovery](https://github.com/openai/codex/blob/rust-v0.160.1/codex-rs/hooks/src/engine/discovery.rs#L559-L575),
then [uses the selected environment's shell](https://github.com/openai/codex/blob/rust-v0.160.1/codex-rs/core/src/session/mod.rs#L5183-L5191).
On Windows that can be PowerShell or CMD; the
[runner's fallback is `COMSPEC`/`cmd.exe`](https://github.com/openai/codex/blob/rust-v0.160.1/codex-rs/hooks/src/engine/command_runner.rs#L384-L461).
The fixed launcher works with both shell forms while preserving hook stdin and
the Python entry point. Codex's normal hook trust review still applies.

Catalog fixtures do not perform inference. `model/list` may return cached or bundled data depending on the
provider; a successful query does not prove entitlement or actual model serving.

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

On Windows run the same command with `python` instead of `python3`.

With Codex 0.180.0 installed, run `python scripts/validate_codex_plugin.py`.
The checker accepts `--codex /absolute/path/to/codex` and optional `--output`.
It creates an isolated temporary home, installs only this local marketplace,
checks the enabled/versioned installation, and calls the catalog helper against
the real CLI. It does not inherit API credentials, enable hook trust, or start an
inference task. A catalog response can be bundled/cached and remains unverified
for freshness and account entitlement.

The catalog helper can consume a supplied JSON inventory for deterministic checks.
Its normal app-server query is metadata-only. It reports query status separately
from selection, freshness, entitlement and serving evidence. See the doctor and
model-routing reference for the supported invocation.

## Hook contracts

Release 0.12.1 fixes a transcript parsing timeout shared with the Claude port.
The Impact pattern now limits whitespace to the current line instead of
repeatedly scanning across newlines. A genuine hook subprocess regression covers
100,000 blank lines, a 2.58 MB mixed-whitespace response, and a later valid Impact
estimate under a three-second process timeout. This runs in the native OS matrix.
Codex continues to use its supported `decision: "block"` Stop output; Claude's
`hookSpecificOutput.additionalContext` response is specific to that host.

The [official hooks reference](https://developers.openai.com/codex/hooks) documents
the canonical `Bash` name for shell/exec tools and `apply_patch` for patch edits.
Other local function tools also use the hook path; `spawn_agent` additionally
matches `Agent`. A later `write_stdin` poll can deliver the original command's
`PostToolUse` when it finishes. Nonzero shell exits still deliver `PostToolUse`,
so the event name alone is not a successful verification result.

The plugin recognizes supported result metadata conservatively. A command string,
a task ID, parent `model` field, or model name inside assistant prose is not proof
that a check completed or that a child model was served. Missing or ambiguous
metadata remains unverified.

### Codex 0.160.1 execution-result limitation

The native unified executor sends the hook a
[truncated stdout string, without its exit-code header](https://github.com/openai/codex/blob/rust-v0.160.1/codex-rs/core/src/tools/context.rs#L432-L499).
Its normalized hook input contains the command but omits the effective `workdir`;
the common hook `cwd` describes the session environment. The structured result
visible to the model in code mode is a different surface from `tool_response`.

Consequently, native `exec_command` output cannot automatically certify a passing
check in this version, even when it contains text such as `Process exited with
code 0`. Such text can be printed by a failing program. Both foreground and
background raw-string results remain **UNVERIFIED** in the hook state. Structured
exit-code adapter fixtures test the evidence logic; they do not establish that
this native Codex version supplies those fields.

The main agent must still inspect its real tool result and report the command,
effective directory, exit status and any limitations. Stop gives a bounded
reminder and then permits an honest final report. Repeating the same foreground
command does not repair absent hook metadata. Automatic certification on this
surface would require a separately designed verification runner or a host API
that exposes trustworthy exit and directory metadata; neither is claimed here.

## Authenticated session acceptance

Run each case in a disposable project using the normal account permissions and
available models. Record CLI/plugin version, actual hook payloads with sensitive
content removed, requested and observed model fields, command results and outcome.
Do not change global model pins or disable permissions merely to pass a test.

| Case | Acceptance evidence |
| --- | --- |
| Small direct fix | A focused change, no unnecessary delegate, successful current check |
| Automatic skill use | Tracking is activated before the first mutation |
| Read-only delegate | A real dispatch is recorded; requested and observed identities stay distinct |
| Implementation delegate | Changes are attributed to the parent task and require current checks |
| Model pin/allowlist | Restrictions are respected; replacement is explicit and bounded |
| Failed check then repair | No success from the failed check; a repaired snapshot gets new evidence |
| Background check | Start remains pending; a correlated final result determines the outcome |
| Two consecutive tasks | Impact, baseline and loop budget are scoped to the current task |
| Bounded continuation | Host-generated continuation keeps task state and the loop eventually exits |
| Expanded impact | Added files/modules/high-impact paths request corresponding review |

The Stop guard is advisory and bounded. Once its warning budget is exhausted it
allows a truthful final report of failed/pending/unverified checks; it does not
certify correctness or force an endless testing loop.

Authenticated task-quality, entitlement, background event delivery and token-cost
measurements are separate release evidence. Passing subprocess fixtures should
never be reported as an authenticated end-to-end model test.

## 0.18.0 goal-first guidance checks (2026-12-31)

This release rewrites the skills as goal statements, adds the T1–T4 unit difficulty tiers, and updates the routing reference to the current releases (GPT-6 Luna, GPT-6.1 Terra, GPT-6.2 Sol, GPT-6.3 Astra). Hook code, launchers, the catalog helper, the five-line preflight block, and the continuation marker are unchanged.

Local Linux checks with Python 3.13:

- Regression suite: 221 tests discovered, 215 passed and 6 adapter/platform-specific cases skipped; no failures.
- Instruction contract: `tests/test_guidance_contract.py` feeds the skill's own preflight example to the Impact hook's parser and the skill's continuation marker to the Stop hook's parser, so the instructions cannot drift from what the hooks read. It also keeps the three guidance skills free of numbered procedures and checklists. `tests/test_routing_profiles.py` checks that the documented routes match the catalog helper's roles and that every release named in the reference is one the helper can resolve.
- Native loading: Codex 0.180.0 added the local marketplace, installed and listed the plugin at version 0.18.0, and completed the metadata-only catalog query in an isolated home (`scripts/validate_codex_plugin.py`). The helper resolved `CHEAP DELEGATE` to `gpt-6-luna`, `BROAD MAP` and `WORKHORSE` to `gpt-6.2-sol`, and `STRONG REASONING` to `gpt-6.3-astra`. Catalog freshness and account entitlement remain unverified, as the helper reports.

Hook trust, hook event delivery on Codex 0.180.0, and inference were not exercised; the hook contracts above were last checked against the 0.160.1 sources. These checks do not show that goal-first guidance produces better results than the 0.16.0 playbooks on the current models; that needs the `evals/` scenarios, in particular over-implementation cases 13-15, run with matched models and budgets. Native Windows/macOS results belong to the CI run for the corresponding commit.

## 0.15.0 direction/unit split checks (2026-11-12)

This release moves implementation-level guidance out of `high-agency-coding` into the new [`high-agency-unit`](../plugins/high-agency/skills/high-agency-unit/SKILL.md) skill and updates delegation prompts. Hook code, launchers, model/effort metadata, and the five-line preflight block are unchanged.

Local Linux checks: regression suite 207 passed, 6 skipped; the native Codex CLI validator was not run for this change. `tests/test_unit_skill.py` checks skill frontmatter, the handoff links between the two layers, the checklist and unit-report fields, and that delegated writers are told to follow the unit skill.

These are structural checks of instruction text. Whether the unit layer reduces over-implementation is not established until evaluation scenarios 13-15 are run with matched models and budgets.

## 0.14.0 retest policy checks (2026-10-16)

The verification hook now returns the documented `PreToolUse` deny shape
(`hookSpecificOutput.permissionDecision: "deny"` with `permissionDecisionReason`)
for one identical verification rerun that cannot add evidence: the same command,
working directory and shell on a complete snapshot equal to its last pass, or to
its last failure with no change since. The next identical request runs. Incomplete
snapshots are never denied. A hook-denied call's later host completion is ignored
rather than recorded as a failure. Failed runs of one check are counted; at two
(one fix plus one retest) the Stop guard asks for a report or escalation instead
of another rerun.

Regression coverage exercises a real unittest run through the hook for: an
unchanged pass denied once and rerun allowed after an edit; a denied call's
completion leaving evidence unchanged; a failure without a fix denied once; and
a failure → fix with a new data case → retest → second failure → final fix path.

## 0.13.0 instruction integration checks (2026-10-08)

This release applies the [coding principles](../plugins/high-agency/skills/high-agency-coding/references/coding-principles.md) through skills and delegation guidance. Hook code, platform launchers, role model/effort metadata, and the five-line preflight block are unchanged.

Local Linux checks with Python 3.12:

- Regression suite: 204 tests discovered: 198 passed and 6 adapter/platform-specific cases skipped; no failures.
- Native loading: Codex 0.160.1 installed and enabled the local plugin at version 0.13.0 and completed a metadata-only catalog query in an isolated home.
- Both adapters contain identical common coding-principle guidance and examples; changed Markdown links resolve locally.
- Two fresh assistant tasks explicitly loaded the revised skills in disposable projects. The Codex-guidance task corrected stable tie ordering and strengthened an existing score-only regression to check identifier order and input preservation. Replaying that regression against the original implementation failed; the fixed implementation passed both tests. The Claude-guidance task changed only the requested README quick-start port, retained the separate legacy example, and used diff inspection without a code-test run.

These two tasks check instruction interpretation, not authenticated native Claude/Codex task execution or automatic hook activation. They are smoke checks, not a matched comparative benchmark or a run of all 12 evaluation scenarios. Native Windows/macOS results belong to the CI run for the corresponding commit; no cross-platform result is inferred from this Linux run.
