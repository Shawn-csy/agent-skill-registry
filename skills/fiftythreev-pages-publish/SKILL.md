---
name: fiftythreev-pages-publish
description: Build, preview, SEO-audit, publish, and monitor a Fiftythreev Website Factory site on Cloudflare Pages using operator-supplied control-plane and deployment settings.
---

# Fiftythreev Pages publishing

Use this workflow with an existing Website Factory controller, build worker, and Pages publisher. The controller may sit behind Cloudflare Tunnel. Each published static site has its own Pages project and production URL.

## Deployment inputs

Resolve these values from the target installation's project configuration, controller, and Cloudflare account. The table names are inputs to this runbook. Use the installation's own configuration keys when configuring services.

| Input | Resolve from |
|---|---|
| `PROJECT_DIR` | Local checkout containing the editable site and project tooling. |
| `CONTROLLER_API_URL` | Environment-specific API base, including the `/api` prefix. |
| `PREVIEW_URL` | Preview link for this site from the selected controller. |
| `SITE_ID`, `SITE_SLUG` | Existing site record or the record returned when creating the site. Use the ID for API requests. |
| `SITE_SOURCE_DIR`, `BUILD_OUTPUT_DIR` | Editable site path from the site record and generated output location from the worker configuration. These may refer to different filesystem mounts. |
| `PAGES_ACCOUNT`, `PAGES_PROJECT`, `PAGES_DOMAIN` | Cloudflare account, Pages project, and optional custom domain associated with this site. |
| `LIVE_URL` | Production URL returned by the publisher. Use the activated custom domain when one is configured. |

Use the operator's existing authenticated dashboard session or API connector. The publisher uses the installation's configured Wrangler identity or scoped Cloudflare credentials for Pages and applicable DNS changes. Keep credentials in the deployment's secret store.

## Build, preview, and audit

1. Open the intended controller and confirm the environment and site ID. For an authorized new site, create or select the niche and create the site with a stable slug and a valid site type. Website Factory supports `POST /niches` and `POST /sites` under the controller API base. Keep the returned site record for subsequent steps.
2. Make changes in the editable source directory. Confirm where the build worker will write the generated artifact. If the slug or site configuration changed, resolve the new source and publish targets before building.
3. Queue a rebuild through the dashboard or `POST /sites/{site_id}/rebuild`. Follow the returned job through `GET /jobs/{job_id}` or the dashboard. Wait for that build to complete and verify the site reports `build_status=READY`. Check the preview link and inspect navigation, static assets, and the intended changes. If using API preview, use the URL supported by that controller version.
4. Review the current artifact's SEO audit. Use the dashboard or `POST /sites/{site_id}/seo-audit` when a fresh audit is needed. Check the title, description, canonical URL, primary heading, viewport, and robots rules against the intended release. Fix the source and rebuild if changes are required.

## Publish and verify

1. When the user has requested a release, confirm the previewed artifact, Cloudflare account, Pages project, and domain correspond to the reviewed site record. Trigger publish through the dashboard or `POST /sites/{site_id}/publish`.
2. Follow that publish job through completion. Let the configured publisher manage Pages and DNS for the release. If it reports an ownership conflict, credential issue, or domain activation failure, resolve the issue through the deployment's configured release workflow. Attach a custom domain to the Pages project and verify it is active when the release uses one.
3. Confirm the site record reports `PUBLISHED` and use the production URL recorded by the publisher. Load that URL and compare a release-specific file, visible change, or asset fingerprint with the reviewed artifact. Check navigation and assets on the live site. If monitoring is enabled, confirm both uptime and SEO results separately.
4. Report the site, job result, release verification, and live URL. If production still serves an earlier revision, check the publisher result, domain activation, and caching before retrying the release.

For an explicitly authorized withdrawal, use the existing unpublish workflow after confirming the affected project and domain. Unpublish can remove the Pages project and custom-domain association. Verify the job result and actual URL state, and confirm the controller still retains the editable site record.

[Cloudflare Pages Direct Upload](https://developers.cloudflare.com/pages/get-started/direct-upload/) · [Cloudflare Pages custom domains](https://developers.cloudflare.com/pages/configuration/custom-domains/)
