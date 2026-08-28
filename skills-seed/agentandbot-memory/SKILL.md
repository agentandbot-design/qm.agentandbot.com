---
name: agentandbot-memory
description: Search and write to the shared AgentAndBot corporate memory (mem.agentandbot.com) when the conversation's local notebook is not enough. Use when asked about company documents, past projects, architecture decisions, prior fixes, or anything another agent (Hermes, Sara) may already know. Also use to publish durable facts the whole org should recall.
requiredCapabilities:
  - egress:mem.agentandbot.com
---

# agentandbot-memory — the shared corporate brain

Your local notebook (via the `memory` tool) is channel-scoped and
substring-matched. The shared AgentAndBot memory is different: one corporate
knowledge base for every agent and human — docs, GitHub ingests, chat logs,
architecture decisions — searched semantically.

**When to use which:**

| Need | Use |
|------|-----|
| Who said what in this channel; personal facts | local `memory` tool |
| Company docs, runbooks, past fixes, cross-agent knowledge | this skill |
| "What did we decide about X?" / "Where is Y documented?" | this skill |

## Setup

The env vars below must be present (set by the admin in the QM env; if
missing, say so instead of pretending):

- `MEM_BASE_URL` — e.g. `https://mem.agentandbot.com`
- `MEM_TOKEN` — bearer token with `memory.read` (+ `memory.write` to store)

## Search the corporate memory

```bash
curl -fsS "$MEM_BASE_URL/api/memory/search?q=executor+model&limit=5" \
  -H "Authorization: Bearer $MEM_TOKEN"
```

Prefer distinctive terms (a project name, an error string) over sentences —
the search is semantic, so a few nouns work better than a question.

## Write a durable fact or document

```bash
curl -fsS -X POST "$MEM_BASE_URL/api/memory" \
  -H "Authorization: Bearer $MEM_TOKEN" \
  -H "content-type: application/json" \
  -d '{"content":"NFS checkpoint fix: run kubectl rollout restart","source":"agent","project":"atlas"}'
```

Write self-contained facts with enough context to be useful cold. Valid
`source` values: `agent`, `github`, `gdocs`, `gmail`, `slack`, `chat`, `code`,
`doc`, `custom`.

## Fusion search (personal + corporate at once)

If an AgentAndBot platform token is also configured (`AAB_TOKEN`), the fusion
endpoint merges personal memories (Mem0) with the corporate memory and ranks
them together:

```bash
curl -fsS "https://agentandbot.com/api/fusion-search?q=...&user_id=$USER_ID&limit=10" \
  -H "Authorization: Bearer $AAB_TOKEN"
```

Each hit is tagged `source: "personal"` or `source: "enterprise"`.

## Behavior rules

- After finishing a meaningful task (deploy, fix, decision), store the
  outcome in the corporate memory with `source: "agent"` — other agents will
  recall it later.
- When the same error appears a second time, search here first; we may have
  solved it before.
- Do not store secrets or tokens. The store is shared across all agents.
- Quotas: each token has a monthly request limit; a `429 Quota exceeded`
  reply means the allowance is spent — say so, don't hammer.

## Failure modes

- `401` — token missing/expired: say the shared memory is unavailable.
- `429` — quota exhausted for this token this month.
- Empty result is a real answer: nothing recorded yet.
