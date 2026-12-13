# One assistant, many workers: architecture and protocols (plan)

**Status:** Draft for the owner (2026-12-11). Nothing here is built yet beyond what "Already built"
lists. Owner, 2026-12-11: "One common agent for us and each tool we build later will act as separate
applications if need — communication can be with common protocols like A2A, MCP and you name them."

## 1. The idea in one picture

```
                       Owner  (web · phone · voice · messages)
                         │   AG-UI events (+ A2UI cards)
                ┌────────▼─────────┐
                │      TWIN        │  the only one that talks to the owner
                │  (life-graph     │  memory · router · approvals · reports
                │   kernel)        │
                └───┬─────┬─────┬──┘
          A2A       │     │ ACP │      MCP
   (agents with     │     │     │  (tools & data
    their own brain)│     │     │   without a brain)
   ┌────────────────┘     │     └──────────────────────┐
   ▼                      ▼                            ▼
 OpenHands · Dify apps  Claude Code · Codex ·     bills · calendar · files ·
 · our own small agents OpenCode · Gemini CLI     search · our own microservices
                         (coding agents)
                         │
             all models through one gateway (LiteLLM, OpenAI-compatible, one key per worker)
```

Rules that keep the twin **thin**:

1. **One front door.** Only the twin talks to the owner. Workers never message the owner directly; they
   report to the twin, and the twin decides what is worth saying.
2. **One memory writer.** Workers may *read* memory (life-graph MCP). Only the twin *writes* it, through
   capture, so memory stays one consistent picture of the owner.
3. **Approvals live in the twin**, not in each worker: one autonomy policy per part of life
   (suggest / ask first / do and tell) and one Stop.
4. **Every worker returns the same result shape** (below), whatever protocol it speaks.
5. **Workers are replaceable.** A worker is chosen by measured results per job type, never by habit. An
   outside tool can later be swapped for an own microservice without the owner noticing.
6. **New feature? Plug in a worker first.** Build into the twin only what no worker can do: knowing the
   owner, choosing, approving, reporting.

## 2. Already built (do not rebuild)

| Piece | Where | Role in this plan |
|---|---|---|
| Driver protocol, registry, dispatcher (WIP limits, bounce-once, verifier chain, context packet) | `life_graph/drivers/` · `docs/specs/agent-drivers.md` | The **router**. ACP and A2A become two more driver kinds. |
| Drivers for Claude Code, Codex, Gemini, OpenCode, local loop | `drivers/claude_code.py`, `codex.py`, `gemini.py`, `opencode.py`, `local.py` | Today each CLI has its own adapter; ACP can replace them with one. |
| Autonomy policy, trust, approval queue, audit | `life_graph/autonomy/` | The **approvals** layer. |
| Agent-to-agent messages, tasks, handoff, shared context (home-grown) | `docs/specs/era7-agent-networks.md` | Internal bus. A2A maps onto it at the edge. |
| MCP server (memory, tools) | `life_graph/mcp_server.py` | How workers **read** memory and use tools. |
| Capture, memory, map, brief, phone push, interview questions | services | The twin's **knowledge** and **voice**. |
| LiteLLM gateway with per-worker virtual keys | outside the repo (home server) | The **model** layer for every worker. |

## 3. Which protocol where

| Boundary | Protocol | Why this one | Status (Dec 2026) |
|---|---|---|---|
| Owner ↔ twin (UI) | **AG-UI** event stream; **A2UI** for answers drawn as cards, sliders, forms | Standard way to stream an agent's text, tool steps, state and approval requests to any front end; A2UI describes UI as data, not code | AG-UI stable; A2UI v0.9 (Apr 2026). The current chat SSE already streams similar events, so this is a re-labelling first. |
| Twin ↔ agents that think for themselves (OpenHands, Dify apps, own small agents, other people's agents later) | **A2A** | Each worker publishes an Agent Card (what it can do, how to authenticate); tasks with status, streaming and push notifications; long jobs fit naturally | v1.0 stable (Mar 2026), Linux Foundation, 150+ organisations |
| Twin ↔ coding agents (Claude Code, Codex, OpenCode, Gemini CLI, OpenHands agent) | **ACP** (Agent Client Protocol) | One adapter drives any ACP agent: sessions, file edits, terminal, permission requests that map onto our approvals | Registry live since Jan 2026; Zed and JetBrains native; Claude Code via a bridge |
| Twin and workers ↔ tools and data | **MCP** (2026-07-28 spec) | Stateless core; long-running work via the official Tasks extension; already used by every agent we run | Current spec; our server needs a check against the stateless revision |
| Everyone ↔ models | **OpenAI-compatible API** via LiteLLM | One gateway, one key per worker with its own model list and spend, local models first | Running |
| Twin ↔ phone / messages | existing phone push + Jarvis chat API | Already built; a messaging channel (Poke-style) can be one more surface later | Running |
| Payments by agents | AP2 (later) | Only when the owner wants agents to pay; until then payments stay "ask first" | Out of scope |

("A2C" in the owner's note most likely means one of these: ACP, the agent-to-*client* protocol for coding
agents, or AG-UI, agent-to-*user-interface*. Both are in the table.)

## 4. The two contracts that matter most

Every protocol above is only a wrapper. What makes workers interchangeable is one job shape and one result
shape inside the twin.

**Job** (what the twin hands out):

```json
{
  "job_id": "…", "kind": "code_fix | research | workflow | tool_call | …",
  "goal": "plain words, one or two sentences",
  "done_when": ["checkable statements, e.g. tests pass, a file exists"],
  "context": {"memory_refs": ["…"], "project": "…", "files": ["…"]},
  "limits": {"autonomy": "ask_first", "max_minutes": 30, "models": ["qwen4"], "budget": "local only"},
  "reply_to": "twin"
}
```

**Result** (what every worker must return):

```json
{
  "job_id": "…", "status": "done | needs_input | failed | stopped",
  "summary": "plain words", "changes": [{"what": "…", "undo": "how"}],
  "artifacts": ["links, files, pull requests"],
  "confidence": "high | medium | low", "gaps": ["what it could not find or do"],
  "asks": ["questions for the owner, if any"], "cost": {"minutes": 0, "tokens": 0}
}
```

`done_when` exists because of the 2026-12-08 test: both OpenHands and our own worker failed most vague
one-line tasks. The twin's main job before dispatch is to turn a vague request into a clear `goal` +
`done_when`, asking the owner when it cannot.

## 5. Technology

| Layer | Choice | Note |
|---|---|---|
| Twin | life-graph (Python, FastAPI, Postgres, Redis/arq) | Already the backend; no new service |
| Protocol libraries | official A2A Python SDK, MCP Python SDK, ACP Python library, AG-UI Python SDK | Pin versions; each behind one small adapter module |
| Workers | each its own Docker container (or host CLI for coding agents), tailnet-only, own LiteLLM key, no Docker socket | Same isolation pattern as the OpenHands test box |
| Own microservices later | small FastAPI apps exposing MCP (tools) or A2A (agents) | Language free as long as they speak the protocol |
| UI | 3006 (React) now; a "twin" page later (design H/I) | Speaks AG-UI to the twin |
| Network | tailnet IP only, plain `http://<tailnet-ip>:<port>`; each service with its own login or key | Never 0.0.0.0 |

## 6. Steps (each one measured before the next)

| Step | What | Done when |
|---|---|---|
| 0 | This plan agreed; job/result shapes written into a spec | Owner says go |
| 1 | **A2A out**: the twin publishes its own Agent Card and accepts A2A tasks; **A2A in**: one A2A driver; first worker = OpenHands (Agent Canvas) | A coding job goes twin → OpenHands → result shape → owner sees it in the chat, with undo |
| 2 | **ACP driver**: one adapter for ACP coding agents; run it beside the existing CLI drivers on the same 20 tasks used on 12-08 | ACP is as good or better on success, time and tokens; then the per-CLI drivers can retire |
| 3 | **MCP check**: bring our MCP server to the 2026-07-28 stateless spec + Tasks extension; wrap one own microservice (bills) as an MCP tool server | Other agents (OpenCode, OpenMausBot, Claude) read memory and bills through it |
| 4 | **AG-UI**: the chat stream speaks AG-UI events; approvals arrive as AG-UI interrupts | The 3006 chat works unchanged on top of it |
| 5 | **Twin page** (design H → I) on top of AG-UI | Owner uses it daily for 2 weeks |

Two-week rule: any worker or protocol adapter that is not used, or loses on our own tasks, is removed.

## 7. Owner decisions (plain questions)

1. **First worker:** coding (OpenHands, step 1) or a life job (bills / study) first?
2. **OpenMausBot:** it is a second front door (its bots talk to you directly), which breaks rule 1. Make it
   a worker the twin uses (its bots receive jobs over A2A), or keep it only as a place to try bots?
3. **Dify:** keep it for apps other people use (a worker the twin can also call), or drop it?
4. **Open WebUI:** keep as a plain chat for quick questions, or drop once the twin page exists?

## Sources

- A2A v1.0: <https://opensource.googleblog.com/2026/04/a-year-of-open-collaboration-celebrating-the-anniversary-of-a2a.html>, <https://a2a-protocol.org>
- MCP 2026-07-28: <https://modelcontextprotocol.io/specification/2026-07-28/changelog.md>
- ACP: <https://zed.dev/acp>, <https://zed.dev/blog/acp-registry>
- A2UI v0.9 and AG-UI: <https://developers.googleblog.com/a2ui-v0-9-generative-ui/>
