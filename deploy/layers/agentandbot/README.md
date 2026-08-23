# agentandbot layer — self-hosted docker deployment

One QM deployment for `qm.agentandbot.com`, self-hosted on the operator's own
server (single host, Docker) behind Nginx Proxy Manager. Nothing runs on Fly.io:
`target: docker`, and `SANDBOX_BACKEND=local` keeps every user sandbox on the
same server.

## Topology

Nginx Proxy Manager (host ports 80/443, container `core-nginx`) terminates TLS
for `qm.agentandbot.com` and forwards **every path to the portal**, which fronts
the other surfaces on one origin:

| Path        | Upstream (portal proxy)   | Host port | Container                |
| ----------- | ------------------------- | --------- | ------------------------ |
| `/`         | web-ui                    | 8085      | `qm-agentandbot-portal`  |
| `/admin/`   | admin                     | via 8085  | `qm-agentandbot-admin`   |
| `/idp/...`  | auth broker               | via 8085  | `qm-agentandbot-auth`    |
| `/api/...`  | core                      | via 8085  | `qm-agentandbot-core`    |
| —           | postgres                  | internal  | `qm-agentandbot-pg`      |

Host port map with `QM_BASE_PORT=8084`: core 8084, portal 8085, web-ui 8086,
admin 8087. Deploy from this directory with:

```bash
QM_BASE_PORT=8084 npm run deploy     # qm up
npm exec qm -- status
npm exec qm -- logs [service]
```

Do not point NPM at the individual surfaces; the portal must own the whole
origin or sign-in cookies break. Never add a bare `return 301 ...` at server
level in an NPM custom config — it redirects every request including its own
target and produces an infinite loop.

## Sign-in

Passwordless: enter an allowed email on `/idp/authorize`, receive a one-time
link (15 minutes, single use), open it in the same browser. Allowed addresses
live in `.env` as `AUTH_ALLOWED_EMAILS`.

Until a Resend domain is verified, links are delivered by the local SMTP sink:

```bash
python3 -m venv /tmp/opencode/smtpvenv  # any venv with aiosmtpd
/tmp/.../bin/pip install aiosmtpd
setsid /tmp/.../bin/python smtp-sink.py &   # listens on 0.0.0.0:2525, STARTTLS
```

The sink needs a certificate valid for `SMTP_HOST` (`qm.agentandbot.com`):
copy the live `fullchain.pem`/`privkey.pem` next to it as
`certs-fullchain.pem`/`certs-privkey.pem` and refresh them when the
certificate renews. Every delivered link is appended to `smtp-sink.log`
(`SIGN-IN LINK:` lines). The sink must be running or sign-in fails.

Rate limits: 5 links per mailbox per 15 minutes, enforced durably through
core. To reset immediately:

```bash
docker exec qm-agentandbot-pg psql -U postgres -d qm \
  -c "DELETE FROM source_auth_replay WHERE event_id LIKE 'rate:%';"
```

Switching to Resend after domain verification:

1. Add `qm.agentandbot.com` at resend.com/domains, add the DKIM/SPF records at
   the DNS provider, wait for verification.
2. `.env`: set `AUTH_EMAIL_FROM="AgentAndBot <noreply@qm.agentandbot.com>"`.
3. `qm.config.jsonc`: `"AUTH_EMAIL_TRANSPORT": "resend"`.
4. Stop the sink; redeploy.

## Admin access

`ADMIN_GRANTS` seeds the operator grant on first boot while the grants table is
empty. The principal id is **the sign-in email** (the portal's
`OIDC_PRINCIPAL_CLAIM` defaults to `email`), not a subject hash:

```
ADMIN_GRANTS=<operator-email>:org_admin
```

Changing the value later requires deleting existing rows first
(`DELETE FROM admin_grants;`) so the lazy seed can insert the new grant.

## Known upstream bug this layer patches

The pinned `@yc-software/qm@0.1.5` CLI wires the built-in broker as
`http://auth:8080`, but its own pinned portal image refuses bare Docker
hostnames (`isPrivateNetworkUrl` accepts only localhost, `*.internal`,
`*.flycast`, `*.local`, or private IPs) and exits at boot. `patches/` rewrites
the broker hostname to `auth.qm.internal` and adds that network alias to the
auth container. Apply after every clean `npm install`:

```bash
cd node_modules/@yc-software/qm
patch -p1 < ../../deploy/layers/agentandbot/patches/qm-cli-auth-hostname.patch
```

Re-check whether the patch is still needed before applying it to a newer CLI
version.
