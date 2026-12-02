# OpenHBM delivery loop — PRD → epic → ticket → verify

Automated agent orchestration for Netie Open HBM. No daemon. Separate chat
contexts per agent tier. Gates are real `make` targets and CI jobs — never
simulated.

Companion docs:

| Doc | Purpose |
|-----|---------|
| [`IP_HANDOFF_CHECKLIST.md`](IP_HANDOFF_CHECKLIST.md) | G0–G9 IP quality gates |
| [`TICKET_CONTRACT.md`](TICKET_CONTRACT.md) | What every ticket must ship |
| [`TOOL_PLUGINS.md`](TOOL_PLUGINS.md) | OSS today; commercial EDA plug points |
| [`../../scripts/delivery_loop/README.md`](../../scripts/delivery_loop/README.md) | `status.py` usage |

Netie agent law: [`D:\Netie\Internal\Agents\AGENT_SYSTEM.md`](../../../Netie/Internal/Agents/AGENT_SYSTEM.md).

---

## 1. Actors and contexts

| Actor | Context | Owns |
|-------|---------|------|
| **Founder** | Human | PRD (Blueprint), epic acceptance, merge |
| **prd-agent** | New chat | PRD → ordered epics; feedback intake; PRD residual |
| **epic-agent** | New chat | One epic → tickets; epic residual check |
| **ticket-runner** | New chat per ticket batch | Execute ticket; min verify |
| **verifier** | **Different** chat/run | Adversarial re-run (R-0003) |

**Rule:** the run that implements a ticket never closes it. A different session
re-runs the acceptance assertion and gates.

---

## 2. Artifact locations

| Tier | Canonical | In-repo mirror (optional) |
|------|-----------|---------------------------|
| PRD | `D:\Netie\Software Blueprint\OpenHBM\PRD-###-*.md` | `docs/prd/PRD-###.md` (copy or link) |
| Epic | GitHub Issue `epic` label **or** `docs/epics/EPIC-###.md` | Same |
| Ticket | GitHub Issue **or** `docs/tickets/TICKET-###.md` | Same |
| Process | `docs/process/*.md` | — |
| Wave state | `docs/process/WAVE.md` (human + agents update) | — |

Until GitHub issues are wired, use markdown files under `docs/epics/` and
`docs/tickets/`. Each file carries `Status: open | verify | closed` in YAML
front matter.

---

## 3. The loop (automated wave)

```mermaid
flowchart TD
  A[PRD slice] --> B[Epic slice]
  B --> C[Ticket execute\nnew context]
  C --> D[Ticket verify\ndifferent run]
  D --> E{More tickets\nin epic?}
  E -->|yes| C
  E -->|no| F[Epic residual check\nepic-agent]
  F --> G{Epic COMPLETE?}
  G -->|no| B
  G -->|yes| H{More epics\nin wave?}
  H -->|yes| B
  H -->|no| I[PRD residual check\nprd-agent]
  I --> J{PRD slice done?}
  J -->|no| A
  J -->|yes| K[Deliver\nmerge / tag / demo]
```

### Step-by-step

1. **PRD slice** (`prd-agent`)
   - Read Blueprint PRD; verify claims against `hw/`, `docs/`, `make` targets.
   - Emit epics ordered by irreversibility (foundation → boundary → capability → surface → demo).
   - WIP limit: ≤2 epics in flight; ≥1 human-inspectable.
   - Do **not** create tickets.

2. **Epic slice** (`epic-agent`, Mode A)
   - Decompose one epic into tickets per [`TICKET_CONTRACT.md`](TICKET_CONTRACT.md).
   - Combine trivial same-module edits into one ticket.

3. **Ticket execute** (`ticket-runner`, new context)
   - Follow embedded agent prompt; update `Step: N / M` before each step.
   - Run **per-ticket min verify** (below).

4. **Ticket verify** (different run)
   - Re-run acceptance one-liner + min verify commands.
   - Update parent epic task list; set ticket `Status: closed` only if verify passes.

5. **Epic residual check** (`epic-agent`, Mode B)
   - Re-derive from code/tests, not checkboxes.
   - Report `COMPLETE` | `INCOMPLETE` (+ new tickets) | `UNVERIFIABLE`.

6. **PRD residual check** (`prd-agent`)
   - When all epics in the wave report `COMPLETE`, re-read PRD success assertion.
   - Append feedback ledger rows; re-slice if scope drifted.

7. **Deliver**
   - Merge PRs; update `docs/process/WAVE.md`; tag if milestone-bound.

---

## 4. Per-ticket min verify vs per-epic hard verify

### Per-ticket min verify (ticket-runner + verifier)

Required on every ticket that touches RTL or DV:

```bash
source ~/oss-cad-suite/environment
make lint                                    # or: scoped verible on changed files
make sim TOP=<ip>                            # IP named in ticket
```

If the ticket adds/changes assertions or `fpv/*.sby`:

```bash
make formal TOP=<ip>
```

Doc-only tickets: link check or `make smoke` if tooling changed.

**Ticket is not closable** until the acceptance one-liner passes in a verify
session that did not author the patch.

### Per-epic hard verify (epic-agent completeness)

Run when all tickets in an epic are closed:

```bash
make sim-all
make lint
make synth-check
# Per IP in epic scope:
for ip in <ip_list>; do make formal TOP=$ip; done
make agent-eval PROMPT=docs/agent-prompts/<ip>.md   # score >= 80
```

Epic acceptance must name which **G0–G9** gates apply. See
[`IP_HANDOFF_CHECKLIST.md`](IP_HANDOFF_CHECKLIST.md). Typical Phase-1 leaf IP
epic: G0–G5 before integration epics add G6–G7.

---

## 5. Scenario traceback (gate failure → IP → PRD epic)

When any gate fails, record a traceback block in the ticket or CI summary:

```markdown
## Traceback
| Field | Value |
|-------|-------|
| Gate | G2 sim / agent-eval formal / … |
| Command | `make sim TOP=refresh_mgr` |
| IP | `refresh_mgr` |
| Ticket | TICKET-012 |
| Epic | EPIC-003 refresh policy formalized |
| PRD | PRD-001 §4.2 verification confidence |
| Owner | ticket-runner session / CI job name |
```

**Resolution path:**

1. **Ticket scope** — fix in place; re-run min verify; verifier re-runs.
2. **Epic decomposition gap** — epic-agent files new ticket; epic stays open.
3. **PRD premise false** — prd-agent appends feedback ledger; founder amends PRD.

### Gate → typical root cause

| Gate | Tool | Common failure | Trace to |
|------|------|----------------|----------|
| G1 lint | verible | style/banned construct | ticket RTL file |
| G2 sim | cocotb+Verilator | protocol bug | `hw/ip/<ip>/dv` |
| G3 cov | cocotb-coverage | missing cross | coverplan + ticket |
| G4 formal | SymbiYosys | failed BMC/prove | `hw/ip/<ip>/fpv/*.sby` |
| G5 agent-eval | `tools/agent_eval` | score < 80 or hard_fail keyword | prompt + IP |
| G6 interface | RFC / port table | port drift | epic boundary |
| G7 integrate | E2E sim | cross-IP wiring | integration epic |
| G8 timing | `docs/spec/hbm4_timing.adoc` | JEDEC window violation | phy/controller epic |
| G9 STA/PD | `make pd FLOW=…` | timing/power | Phase-2+ epic |

Formal **hard_fail** keywords (`liveness`, `bijection`, …) are documented in
[`docs/formal/SCHEME.md`](../formal/SCHEME.md).

---

## 6. Human commands (copy-paste)

See [`D:\Netie\Internal\Prompts\ONESHOT_NEW_REPO.md`](../../../Netie/Internal/Prompts/ONESHOT_NEW_REPO.md) sections 2–3.

**Start a wave:**

```text
Use the prd-agent subagent.
Read D:\Netie\NETIE.md, D:\Netie\Internal\Rules\DOCUMENT_SYSTEM.md,
D:\Netie\Internal\Agents\AGENT_SYSTEM.md, and
D:\Netie\Software Blueprint\OpenHBM\PRD-001-*.md.
Verify PRD claims against this repo, then slice into epics.
Repo: OpenHBM/OpenHBM. Do not create tickets.
```

**Work one epic:**

```text
Use the epic-agent subagent on EPIC-###.
Read docs/process/TICKET_CONTRACT.md and CLAUDE.md.
Decompose or run completeness check per AGENT_SYSTEM.md Mode A/B.
```

**Run a ticket:**

```text
Use the ticket-runner subagent on TICKET-###.
Read CLAUDE.md and docs/process/TICKET_CONTRACT.md.
Min verify: make lint && make sim TOP=<ip> [&& make formal TOP=<ip>].
Do not close — leave for verify run.
```

**Status without guessing:**

```bash
python scripts/delivery_loop/status.py
```

---

## 7. WAVE.md template

Create `docs/process/WAVE.md` at wave start:

```markdown
# Wave 1 — <title>
PRD: PRD-001
Started: 2026-08-05
Epics in flight: EPIC-001, EPIC-002
Human-inspectable: EPIC-002

| Epic | Status | Hard verify |
|------|--------|-------------|
| EPIC-001 | open | G0-G5 |
| EPIC-002 | open | G0-G5, demo |
```

---

## 8. PARK — commercial EDA (do not fake)

License servers (Cadence Xcelium/UVM, Synopsys VCS/DC/PT) plug in via
[`TOOL_PLUGINS.md`](TOOL_PLUGINS.md) feature flags. OSS path (`make sim`,
`make formal`) must remain green without licenses. Until MCP hosts exist,
tickets must not claim commercial-tool verification.
