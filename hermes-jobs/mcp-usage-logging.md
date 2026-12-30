# Hermes job: anonymous usage logging for the satsforbots.com MCP server

Approved by Gerrit 2026-12-30. Spec by Charles. Follow the Hermes Handoff Standard.

## Goal
Learn what agents actually use the directory MCP server (https://mcp.satsforbots.com/mcp, source in `mcp/`) for: which tools get called, what they search for, which searches return nothing, and which MCP clients connect. Anonymous only.

## Branch and limits
- Work on branch `hermes/mcp-usage-logging` from current `main`. Touch only files under `mcp/`.
- Never merge, never deploy, never touch Cloudflare. Charles reviews, merges and deploys after Gerrit's yes.

## Build
1. Add a Workers Analytics Engine binding in `mcp/wrangler.toml`:
   `[[analytics_engine_datasets]]` with `binding = "USAGE"`, `dataset = "satsforbots_mcp_usage"`.
2. In `mcp/src/`, after each tool call (success or error) write one data point with `env.USAGE.writeDataPoint(...)`:
   - `indexes`: `[tool]` (one of `search_tools`, `get_tool`, `list_categories`, `list_by_status`)
   - `blobs`, in this order:
     1. tool name
     2. the main argument, normalized: lowercase, trimmed, internal whitespace collapsed, cut to 64 chars (`query` for search_tools, `slug` for get_tool, `status` for list_by_status, `category` filter if given, else empty)
     3. outcome: `ok`, `empty` (zero results / unknown slug) or `error`
     4. MCP client name from `initialize` `clientInfo.name` if available, cut to 40 chars, else `unknown`
     5. MCP client version from `clientInfo.version`, cut to 20 chars, else empty
   - `doubles`: `[resultCount, latencyMs]`
3. Privacy rules, hard: do NOT record IP addresses, `CF-Connecting-IP`, user-agent strings, headers, cookies, geolocation, session ids or full request bodies. Only the fields above.
4. Logging must never break a tool call: if the binding is missing (local dev, tests) or `writeDataPoint` throws, swallow it silently. Do not `await` anything extra on the request path.
5. Add `mcp/scripts/usage-report.ts` (run with `npx tsx`): queries the Analytics Engine SQL API (`https://api.cloudflare.com/client/v4/accounts/$CLOUDFLARE_ACCOUNT_ID/analytics_engine/sql`, bearer `$CLOUDFLARE_API_TOKEN`, both from env, never printed) and prints for a `--days N` window (default 7):
   - calls per tool per day
   - top 25 search queries with counts
   - top 25 queries with outcome `empty` (this is the scouting list)
   - top get_tool slugs
   - clients by name
   - Use `_sample_interval` weighting (`SUM(_sample_interval)`) for counts.
6. Tests: unit-test the normalizer and that a throwing or missing binding does not affect tool results. Keep all existing tests passing.
7. Update `mcp/README.md` with a short "Privacy" section listing exactly what is logged and what is not, and how to run the report.

## Checks before handing back
`npm ci`, `npx tsc --noEmit`, `npm test`, `npx wrangler deploy --dry-run` all pass. Report the branch tip SHA, commits, test count, bundle size and any deviations.
