# qm

To run and test, see [`README.md`](./README.md).

## DOX framework

DOX is the AGENTS.md hierarchy governing every edit in this repository.

### Core Contract

- AGENTS.md files are binding work contracts for their subtrees.
- Work products, source materials, instructions, records, assets, and durable
  docs must stay understandable from the nearest applicable AGENTS.md plus
  every parent AGENTS.md above it.

### Read Before Editing

1. Read this root AGENTS.md.
2. Identify every file or folder you expect to touch.
3. Walk from the repository root to each target path and read every AGENTS.md
   along the way; follow parent-listed children into their scope.
4. The nearest AGENTS.md controls local details; parents govern repo-wide
   rules. A child may narrow but never weaken DOX.

Do not rely on memory — re-read the applicable DOX chain in the current
session before editing.

### Update After Editing

Every meaningful change requires a DOX pass before the task is done. Update
the closest owning AGENTS.md when a change affects purpose, scope, ownership,
durable structure, contracts, workflows, operating rules, required inputs or
outputs, constraints, side effects, artifacts, or operator preferences about
behavior, communication, process, organization, or quality. Update parents
when parent-level structure, ownership, workflow, or a child index changes;
update children when parent changes alter local rules. Remove stale or
contradictory text immediately. Small edits that change no behavior or contract
may leave docs unchanged, but the DOX pass still happens.

### Hierarchy

- This root file is the DOX rail: project-wide instructions, global
  preferences, durable workflow rules, and the Child DOX Index below.
- Each child AGENTS.md owns its domain and its own Child DOX Index; each
  parent explains what its direct children cover and what stays owned by the
  parent.

### Style

- Keep docs concise, current, operational. Document stable contracts, not
  diary entries. Broad rules in parents, concrete detail in children. Prefer
  direct bullets with explicit names; delete stale notes instead of explaining
  history.

### Closeout

1. Re-check changed paths against the DOX chain.
2. Update the nearest owning doc plus affected parents/children.
3. Refresh every affected Child DOX Index.
4. Remove stale or contradictory text.
5. Run existing verification when relevant.
6. Report docs intentionally left unchanged and why.

### User Preferences

- The production deployment is self-hosted Docker on the operator's own server
  behind Nginx Proxy Manager (`deploy/layers/agentandbot`); not Fly.io.
- Organization-specific code lives only under `deploy/layers/agentandbot/`.
- Apply the DOX chain before and after edits in any subtree of this repo.
- `qm.agentandbot.com` is the internal platform: it serves agentandbot's
  internal work and internal agents only. Development flows from upstream —
  keep this fork tracking `yc-software/qm` (merge, never rebase) and confine
  local changes to the layer directory.
- Upstream is watched weekly by
  `.github/workflows/upstream-sync.yml`: it opens a `[upstream-sync]` merge PR
  (or a manual-merge issue on conflict). Review those PRs promptly, keep the
  layer patch applicable, and send anything generic back upstream.
- `agentandbot.com` is a separate product: a gathering and communication place
  for company-external agents, written in Elixir. It lives outside this
  repository; do not mix its concerns into qm work.

### Child DOX Index

- [`deploy/layers/agentandbot/AGENTS.md`](deploy/layers/agentandbot/AGENTS.md)
  — the agentandbot deployment layer: config contracts, sign-in delivery,
  admin grants, reverse-proxy rules, CLI patch ownership.
- Root-owned files: `README.md`, `LICENSE`, `CONTRIBUTING.md`, `SECURITY.md`,
  `deployment.md`, `docs/`, `adrs/`.

## Working on the code

Two habits that keep task-focused changes from scarring the rest of the repo:

- **Fix every instance, not just the reported one.** When you find a bug or a pattern
  worth changing, grep the whole repo (`src/`, `plugins/`, `test/`, `scripts/`) for the
  same pattern and fix all of it in the same change. One autocorrected call site with
  five untouched siblings is a regression waiting to be rediscovered.
- **Fixes should make the system simpler, not more complex.** Prefer removing or
  consolidating code over adding a new layer, flag, or special case. If a fix grows the
  system's surface area, look for the version that shrinks it.
- **Never leave comments in the repo.** The standard is zero comments: no explanatory
  comments or docblocks, TODO/FIXME notes, lint/type suppression directives, or commented-out
  code. Express intent through names, structure, and tests; put rationale in commit messages or
  PR descriptions. Interpreter shebangs are executable directives, not comments.
- **Solve at the layer all paths flow through.** Before patching a call site, ask
  whether the fix belongs in the shared helper, the store interface, or the base
  module instead. Check for an existing helper before writing a new one-liner.
  The helper homes: `src/util/errors.ts` (errMessage/swallow), `src/util/async.ts`
  (sleep, createKeyedQueue), `src/util/sweeper.ts` (periodic loops),
  `src/sandbox/process-poll.ts` (process polling/liveness), `src/memory/notebook.ts`
  (memory line grammar). Plugins are separate packages and keep their own local
  copies rather than importing core code — the one exception is the shared
  `plugins/chassis` package (the sanctioned home for the plugin↔core plumbing:
  source-auth signer, signed core-client, node:http helpers, error helpers, CORE_*
  env), imported by relative path and never importing core. The bar cuts both ways:
  don't manufacture an abstraction for a pattern with one caller.
- **Never merge to `main` without a fresh-context pass that tries to break the change.**
  Not a blessing — hunt for the bug, the missed edge case, the unstated assumption, the
  thing that regresses. Always dispatch `/code-review` or an independent review agent that
  did not watch you write the change: the context that produced a diff already believes it
  is correct, and that belief is the bias review exists to defeat. Never self-review in the
  authoring context, however small the diff; a green CI run is not review either. What
  scales with risk is how deep the reviewer goes — a change with a narrow blast radius
  warrants one reviewer at modest effort scoped to the diff, while core control flow, auth
  and credentials, data loss or migrations, concurrency and retry logic, spend, public API
  contracts, the shared helpers above that every path flows through, or a diff too large to
  hold in your head warrant high effort and several reviewers with distinct lenses. Judge
  blast radius by checking callers, not by counting files — a one-line edit to a helper with
  fifty importers is not a small change. The reviewer, not the author, has the last word on
  depth: a modest pass that spots risk it wasn't scoped for escalates on its own initiative
  rather than staying in its lane. Resolve what they find before merging.
- **Verify locally with the affected tests, not the whole suite.** Run the tests covering
  what you changed plus typecheck and lint, then push and let CI be the full gate — CI
  shards the suite across parallel runners, and reproducing that serially costs several
  times the wall clock for the same signal. Judge "affected" by callers rather than by diff
  size, for the same reason as above; run everything locally when you can't tell what a
  change reaches.
- **Verify non-trivial behavior changes in a live dev instance before opening a PR.**
  When a change is substantial enough that unit tests alone won't prove it works
  end-to-end — new or changed agent behavior, or anything touching the Slack/web
  surfaces, orchestrator, directory, or cron flows — boot this worktree with the
  `/dev-instance` skill and exercise it through a browser against the configured Slack
  development workspace before opening a PR. Do this Slack QA in **Firefox**, never the
  Slack Mac app, and don't ask permission first — do it on your own; don't wait to be
  asked. Skip it for trivial refactors, docs, config, or pure-logic changes already
  covered by tests.
- **Demo every front-end change in the PR.** Anything an operator or user sees
  rendered — admin/web/portal UI, Slack surfaces, emails — ships with a way for a
  reviewer to see the result without booting it. Prefer a link to a live demo app
  (e.g. the built UI served against a small mock API, published internally) so the
  reviewer can click around the real thing; note in the PR what's mocked. Fall back
  to screenshots only when a live demo isn't practical (e.g. Slack surfaces, emails),
  and then show the after state (before/after for changes to something that existed),
  rendered against realistic data.

## Private forks

Organizations run qm from private forks of this repository. A private fork is a
standalone private repository whose history begins as a clone of qm. Everything
organization-specific is confined to `deploy/layers/<org>/`, and every file outside
that directory, which these rules call core, stays byte-identical to upstream. Core
here covers the plugins, the CLI, the docs, and CI as much as the runtime under
`src/`. A private fork is created with a plain clone and never with
GitHub's fork feature, because a GitHub fork of a public repository cannot be made
private and its commits stay fetchable by SHA from the public side. The README section
"Customize your instance" gives the creation procedure.

Before you act, determine which repository this checkout is by running `git remote -v`.
If `origin` points at `yc-software/qm`, you are in upstream qm. If `origin`
points anywhere else, you are in a private fork, and five rules apply. Do not edit core;
a change to core belongs in upstream qm, and the `upstream-pr` skill sends it there
without leaking organization context. Keep every organization-specific file under
`deploy/layers/<org>/`. Sync from upstream with the `update-qm` skill, which merges and
never rebases. Pass `--repo` to every `gh` command, because `gh` may otherwise pick the
upstream repository through the `upstream` remote and read or edit the wrong
repository's pull requests. Never reference an upstream issue or pull request by number
(`yc-software/qm#123`) in a fork's PRs, issues, comments, or commit messages: GitHub
mirrors such mentions onto the referenced upstream item as a permanent timeline event,
so the fork's existence and the mentioning title become visible to whoever GitHub
decides may see them. Name upstream work in plain words instead.

## Durable by default

A recurring mistake: stashing state the system later relies on in process memory. The
core runs blue-green and multi-instance — an in-memory `Map` or ring buffer is
per-instance and wiped by every deploy. Anything an operator or the system reads back
later (audit, logs, resolved config, queued or in-flight work) must live in a durable
store, never RAM alone. RAM-only is fine only as a cache in front of a durable store, or
for genuinely disposable, re-derivable state. If you're adding a log, audit, queue, or
resolved config, back it with Postgres; the spec's data-model & durability section tracks the gaps.

> `CLAUDE.md` is a symlink to `AGENTS.md`, so every tool (Claude Code, Codex,
> Cursor, …) reads the same guidance from this one file. If a tool-specific
> deviation ever becomes necessary, replace the symlink with a real file in the
> commit that introduces the deviation.
