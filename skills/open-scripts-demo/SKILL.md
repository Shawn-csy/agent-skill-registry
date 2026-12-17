---
name: open-scripts-demo
description: 核對、投稿、審核及管理 Open Scripts 的台本 Demo，包含外部試聽連結與聲演身份頁。使用者要把演出或 YouTube 試聽接到本站台本時使用；純粹詢問 Demo 設計時不啟用。
---

# Open Scripts Demo

Use the Open Scripts content-management MCP for Demo management. The Dev launcher is `scripts/dev/run-local-demo-mcp-dev.sh` in the Open Scripts checkout and uses separate Dev configuration. Confirm which API and environment the connector targets before applying any change. Keep credentials and `.env` contents out of the report.

## Match the work

Read the source script page and the proposed Demo page. Verify the work title, production credit, cast, and whether the link is a full performance, sample, trailer, or PV. Do not infer a match from a similar title alone. Keep separate versions distinct. Search existing Demo records and targets before adding one, so reruns update an existing record instead of creating a duplicate.

For a series-wide PV with only chapter records in the database, link it to a published overview or series setup record when that record genuinely describes the whole series. Label the Demo as a series PV; do not present it as one chapter's performance. If the appropriate script is absent, use the external-public-script-import workflow to create the script entry first, when the user has authorized adding it.

## Link people

Use `list_demo_voice_actors` to find existing voice-actor identities. Reuse a verified matching identity. For a named performer without a page, `ensure_demo_voice_actor` creates an **unclaimed** public identity; use it only when the source credits that performer and the user has asked to add or connect the Demo. Do not merge ambiguous same-name people. Pass the resulting IDs in `voice_actor_ids` when adding or updating the Demo. Keep `cast` as readable credit, but it does not create a profile link by itself.

The script's author identity is separate from the cast. Ensure an external script has its correct `authorName` and `authorUrl` or linked author persona, so the Demo page can link the credited scriptwriter to the author page. Do not label a production group or voice performer as the scriptwriter unless the source supports it.

## Add or review

For an authorized admin addition or update, use `add_demo` or `update_demo` with the script target, URL, accurate Demo label, cast, and linked actor IDs. Preview the change before setting `confirm=true`. A public submission uses `submit_demo_for_review` and requires at least one performer and confirmation that the Demo link may be shared. Follow the submission's consent requirements for performers outside the directory. Use `review_demo_submission` only when the user has authorized the review decision.

After a mutation, read back the Demo and public bundle. Verify the Demo URL, script association, performer IDs, and author identity. Check `/demos`, `/voice-actors`, one linked performer page, and the author page on the target environment. A static public deployment may need rebuilding so new `/author/{id}` paths exist; do not call a database write a complete public release until those pages work.

For connector setup and supported tools, read the Open Scripts project's [content-management MCP guide](https://github.com/Shawn-csy/write_project/blob/main/docs/architecture/local-external-script-mcp.md).
