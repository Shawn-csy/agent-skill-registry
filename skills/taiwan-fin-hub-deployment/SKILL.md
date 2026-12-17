---
name: taiwan-fin-hub-deployment
description: Deploy and verify Taiwan Fin Hub on its actual serving path, using operator-supplied settings for the local container or Cloudflare Worker and D1.
---

# Taiwan Fin Hub deployment

Identify which backend serves the requested production URL. A working local container, an existing Worker deployment, or a successful build establishes only the state of that component.

## Deployment inputs

Resolve these inputs from the operator's checkout, routing configuration, and authorized deployment tooling. Run project commands from the verified checkout root, following its current `AGENTS.md` and deployment documentation.

| Input | When to use it |
|---|---|
| Checkout directory, production URL, release identifier | All deployments. Record the expected revision, version marker, or built JavaScript asset fingerprint before publishing. |
| `TAIWAN_FIN_LOCAL_BASE_URL`, `TAIWAN_FIN_LOCAL_CONTAINER` | Local route. Use the actual base URL on the deployment host and the configured container name. |
| Local deployment command and health check | Local route. Resolve the host's project-supported rebuild command, required runtime, and service health check. |
| `TAIWAN_FIN_WRANGLER_CONFIG`, Worker name, account, environment if used | Worker route. Use the operator-supplied configuration file and authorized Wrangler context. |
| `TAIWAN_FIN_D1_DATABASE` | Worker route when migrations are in scope. Resolve the target database name or binding from the selected configuration and environment. |

Keep deployment configuration and credentials in the operator's environment. Use the same verified Wrangler account and environment for migrations, release, and verification. Keep secret values out of command examples, logs, and the completion report.

## Confirm the route and validate the revision

1. Check the production hostname's routing in the authorized Cloudflare configuration. Determine whether it maps to a Tunnel origin or a Worker. Check the runtime response and frontend asset references from the serving URL when access permits. Use an authenticated browser if the site requires Cloudflare Access.
2. Where the local route is configured, check its container state and runtime. For the Taiwan Fin Hub development setup, the runtime endpoint is `/api/runtime`. A `deploymentMode` of `local-primary` confirms the origin's runtime mode. Confirm the Tunnel points to that origin before choosing the local release path.

   ```bash
   : "${TAIWAN_FIN_LOCAL_CONTAINER:?set the target container name}"
   : "${TAIWAN_FIN_LOCAL_BASE_URL:?set the origin URL from deployment configuration}"
   docker container inspect --format '{{.State.Status}}' "$TAIWAN_FIN_LOCAL_CONTAINER"
   curl -fsS "${TAIWAN_FIN_LOCAL_BASE_URL%/}/api/runtime"
   ```

3. Run the checks required by the checkout. The usual checks are `npm run format:check`, `npm run typecheck`, `npm run test:unit`, `npm run test:backend`, `npm run build`, and `git diff --check`. Obtain the expected frontend asset fingerprint from the artifact that will be deployed.

## Release through the confirmed path

### Local container behind Cloudflare Tunnel

Run the documented rebuild and restart command on the deployment host. On a checkout configured for OrbStack, this is typically `npm run dev:orbstack`. Use the host's existing runtime configuration and configured secret provider. Wait for health to recover and verify the local runtime and frontend asset fingerprint. Confirm the Tunnel still points to that origin.

### Cloudflare Worker and D1

Check that the configuration points to the intended Worker and database. Resolve Wrangler from the checkout's locked dependencies. If migrations are required, list the pending ones for the exact target, review them, and apply only as part of the authorized release. The example uses a configuration with deployment settings at the top level. When the target uses a named Wrangler environment, add the same `--env` value to each command and to the project's deployment wrapper.

   ```bash
   : "${TAIWAN_FIN_WRANGLER_CONFIG:?set the target Wrangler configuration path}"
   : "${TAIWAN_FIN_D1_DATABASE:?set the target D1 database name or binding}"
   npx wrangler d1 migrations list "$TAIWAN_FIN_D1_DATABASE" --remote --config "$TAIWAN_FIN_WRANGLER_CONFIG"
   ```

Use `wrangler d1 migrations apply` with the same target and flags when applying the planned migrations. Then use the checkout's documented release command. On versions with `scripts/deploy-with-vapid.mjs`, run the wrapper to retain the configured push credentials.

   ```bash
   : "${TAIWAN_FIN_WRANGLER_CONFIG:?set the target Wrangler configuration path}"
   node scripts/deploy-with-vapid.mjs --config "$TAIWAN_FIN_WRANGLER_CONFIG"
   ```

Verify the rollout with `wrangler deployments list` for the same configuration and environment.

## Verify production

Open the configured production URL with the authorized session. Compare the reported revision or served JavaScript asset fingerprint with the expected artifact. Check the visible feature covered by the release. If the hostname serves the previous artifact, recheck the actual serving route and caching before retrying either deployment.

Report the serving path, checks run, release identifier, and evidence from the production URL. If production access is unavailable, state what was verified and what remains pending.

[Cloudflare D1 migrations](https://developers.cloudflare.com/d1/reference/migrations/)
