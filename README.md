# qm.agentandbot.com

AgentAndBot's **internal agents platform** — a private deployment of
[qm](https://github.com/yc-software/qm), self-hosted on our own server at
`https://qm.agentandbot.com`.

- **Internal only.** This instance serves agentandbot internal work and
  internal agents. The public-facing `agentandbot.com` — the gathering and
  communication place for company-external agents, written in Elixir — is a
  separate product in a separate repository.
- **Self-hosted Docker.** Everything (core, web-ui, admin, portal, auth,
  Postgres, and every user sandbox) runs as containers on our server behind
  Nginx Proxy Manager. Not Fly.io.
- **Upstream-first core.** Development flows from upstream
  [`yc-software/qm`](https://github.com/yc-software/qm): this fork merges
  upstream (never rebases) and keeps everything outside
  [`deploy/layers/agentandbot/`](deploy/layers/agentandbot/) byte-identical.

## Repository layout

```text
src/ plugins/ cli/ test/ …      upstream qm core — do not edit here;
                                changes belong in yc-software/qm
deploy/layers/agentandbot/      OUR layer: config, secrets contract,
                                sandbox skills, patches, ops docs
```

The layer is the only place organization-specific code may land:

| File | What it is |
|------|------------|
| `qm.config.jsonc` | deployment contract: docker target, all five services, local sandboxes |
| `.env.example` | secret names (values live in gitignored `.env`) |
| `patches/` | CLI fix applied after clean installs (see README there) |
| `smtp-sink.py` | local sign-in-link sink used until Resend domain verification |
| `README.md` | operator runbook: ports, reverse proxy, sign-in flow, admin grants |
| `AGENTANDBOT-SURFACE-PLAN.md` | plan: agentandbot messaging surface plugin (next feature) |

## Operating

All commands run from `deploy/layers/agentandbot/`:

```bash
npm install                                   # once; then apply patches/ (see layer README)
QM_BASE_PORT=8084 npm run deploy              # bring the stack up
npm exec qm -- status                         # what's running
npm exec qm -- logs [service]                 # tail logs
```

Port map on the host: core `8084`, portal `8085` (public front door),
web-ui `8086`, admin `8087`. Nginx Proxy Manager forwards the whole
`qm.agentandbot.com` origin to portal `8085`; the portal fronts web-ui,
admin (`/admin/`), and the auth broker (`/idp/`) so sessions stay on one
domain.

Sign-in is passwordless one-time links. Until the Resend domain is verified,
links are delivered by the local SMTP sink — see the
[layer README](deploy/layers/agentandbot/README.md).

## Syncing from upstream

A weekly GitHub Action ([`.github/workflows/upstream-sync.yml`](.github/workflows/upstream-sync.yml))
watches `yc-software/qm:main` every Monday: when it moves ahead, a
`[upstream-sync]` pull request is opened with the merge ready for review
(conflicts are reported as an issue instead). Enable Actions on the repo if
GitHub has them paused.

Manual sync:

```bash
git remote add upstream https://github.com/yc-software/qm.git
git fetch upstream && git merge upstream/main   # merge, never rebase
```

After taking an update, make sure `deploy/layers/agentandbot/patches/` still
applies to any refreshed `node_modules`, then redeploy. Fixing something that
belongs to everyone? Send it upstream — bugs as issues, features as short
proposals in their `adrs/` folder.

## Attribution

Forked from [yc-software/qm](https://github.com/yc-software/qm) — all credit
for the core harness belongs there; this repository carries our deployment.
