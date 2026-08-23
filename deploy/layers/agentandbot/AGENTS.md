# agentandbot layer

## Purpose

One QM deployment for `qm.agentandbot.com`: self-hosted on the operator's own
server (Docker target), every public path served by the portal behind Nginx
Proxy Manager. This directory is the only home for organization-specific code;
everything outside `deploy/layers/agentandbot/` is upstream core and stays
byte-identical to `yc-software/qm`.

This deployment serves agentandbot **internal** work and internal agents only.
External-agent communication lives on `agentandbot.com`, a separate Elixir
product outside this repository — do not mix its concerns into qm work.

## Ownership

- The layer owner is the agentandbot operator; changes here never travel
  upstream (`upstream-pr` skill must not pick this directory up).
- Upstream sync is pull-only: developments come from `yc-software/qm`
  (merge, never rebase, via the `update-qm` skill); core outside this layer
  stays byte-identical to upstream.
- `.env` holds secret values and is gitignored — it is never committed, never
  printed, never copied into other files.
- `patches/qm-cli-auth-hostname.patch` is owned here and re-applied after every
  clean `npm install`; see README "Known upstream bug".

## Local Contracts

- `qm.config.jsonc` is the deployment contract: `target: docker`, all five
  services (`core`, `web-ui`, `admin`, `portal`, `auth`),
  `SANDBOX_BACKEND=local`. Read its comments before editing.
- `ADMIN_GRANTS` principal ids are sign-in emails (portal's
  `OIDC_PRINCIPAL_CLAIM` default), formatted `<email>:org_admin`.
- Sign-in links go through the local SMTP sink (`smtp-sink.py`, port 2525,
  STARTTLS with a cert valid for `SMTP_HOST`) until Resend domain verification,
  then `AUTH_EMAIL_TRANSPORT: resend`.
- Deploy command pins the port base: `QM_BASE_PORT=8084 npm run deploy`
  (core 8084, portal 8085, web-ui 8086, admin 8087).
- Reverse proxy rule: NPM forwards the whole origin to portal host port 8085;
  no per-surface routing, no server-level `return 301`.

## Work Guidance

- Run `npm exec qm -- check` after every config or sandbox edit.
- Sandbox skills/tools follow the shapes in the generated scaffold under
  `sandbox/`; replace the examples rather than growing around them.
- Never reference real emails, tokens, or key values in committed files;
  placeholders only.
- Next feature: agentandbot messaging surface plugin — plan and locked
  decisions live in [`AGENTANDBOT-SURFACE-PLAN.md`](./AGENTANDBOT-SURFACE-PLAN.md);
  follow it when implementing.

## Verification

- `npm exec qm -- check` passes from this directory.
- After a redeploy: sign-in link round-trip works (fresh `SIGN-IN LINK:` in
  `smtp-sink.log`, verify page returns 302 to `/auth/callback`), and
  `https://qm.agentandbot.com/admin/` returns the admin dashboard for an
  email listed in `ADMIN_GRANTS`.

## Child DOX Index

- No child AGENTS.md files — this layer has no subdirectory that is a durable
  boundary of its own yet.
