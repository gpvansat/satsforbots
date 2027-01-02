# HANDOFF — satsforbots-directory MCP server

## Registry publication

Published on 2026-12-30 to the official MCP Registry as `com.satsforbots/directory` version
`0.1.0`, using HTTP domain verification. This supersedes earlier notes below that say
`server.json` is a draft or that the server has not been submitted to any registry.

## Current deployment status

**Deployed on 2026-12-30** at https://mcp.satsforbots.com/mcp.
Worker: `satsforbots-directory`; custom domain: `mcp.satsforbots.com`;
Cloudflare version: `1a30077d-6b4b-4b49-a8bd-54e15736ec96`.

Before deployment, outbound fetches were given a 10 second timeout, and responses that fail to
parse are no longer cached. Type checking passed and all 47 tests passed. Live MCP checks confirmed
the 4 tools, 48 directory entries, the 3 Stale tools, and `get_tool` for `hats-stuff`.
`server.json` now contains the live URL. The server has not been submitted to any registry or npm.

The sections below record the earlier handoff and its state at that time; this status supersedes
their statements that the server was not deployed.

## Branch and commits

- **Branch:** `hermes/mcp-directory-server` (created from `origin/main` at `dc20874`)
- **Last code commit:** `aa94e162a3a8f84961294c71bed400c3909519e1`
  (`hermes(mcp-directory-server): add README and draft registry entry`)
- This `HANDOFF.md` is added by the commit immediately after that one, which becomes the
  branch tip on push.
- Commits on the branch:
  1. `7b38495` — add read-only directory MCP server (worker + data layer)
  2. `772ea87` — add fixture-based unit tests and wrangler dev smoke test
  3. `aa94e16` — add README and draft registry entry
  4. (final) — add HANDOFF.md

Nothing was pushed to `main`; no merge, no force-push, no deploy, no npm publish, no registry
submission, no posts. Only `mcp/` was touched. Commits use the Hermes agent's repo-local bot identity.

## `git diff --stat origin/main`

All 19 paths are inside `mcp/` (this number excludes `HANDOFF.md`, which the tip commit adds):

```
 mcp/.gitignore                                  |    4 +
 mcp/README.md                                   |  101 +
 mcp/package-lock.json                           | 3197 ++++++++++++++++
 mcp/package.json                                |   22 +
 mcp/server.json                                 |   10 +
 mcp/src/data.ts                                 |  408 +++
 mcp/src/index.ts                                |  197 ++
 mcp/test/fixtures/listings.json                 |   65 +
 mcp/test/fixtures/tool-alby-mcp-server.md       |   67 +
 mcp/test/fixtures/tool-cashu.md                 |   37 +
 mcp/test/fixtures/tool-l402-protocol-spec.md    |   37 +
 mcp/test/fixtures/tool-langchainbitcoin.md      |   32 +
 mcp/test/fixtures/tool-lightning-agent-tools.md |   32 +
 mcp/test/fixtures/tool-lightning-wallet-mcp.md  |   67 +
 mcp/test/fixtures/tool-sats4ai.md               |   47 +
 mcp/test/fixtures/verdicts.md                   |   25 +
 mcp/test/run-tests.mjs                          |  344 +++
 mcp/tsconfig.json                               |   17 +
 mcp/wrangler.toml                               |    4 +
 19 files changed, 4713 insertions(+)
```

## Environment

- `node -v` → **v26.15.1**, `npm -v` → **12.2.2** (requirement is ≥ 22.19 → satisfied, nothing installed)
- `wrangler` 4.177.0, `typescript` 6.0.3, all runtime packages pinned exactly as in §2 of the spec.

## Checks (run inside `mcp/`, in this order)

| # | Check | Result |
|---|---|---|
| 1 | `npm ci` | **PASS** (rc=0). Prints a warning that 3 install scripts are blocked by npm's `allowScripts` policy (`core-js-pure`, `esbuild`, `workerd`). Harmless here: the esbuild and workerd binaries ship inside the platform packages (`@esbuild/*`, `@cloudflare/workerd-linux-64`); `esbuild --version` → 0.28.2 and `workerd --version` → 2026-12-17 both run after a clean `npm ci`, and checks 3–4 pass on the freshly installed tree. No action needed, but see "Notes" below. |
| 2 | `npx tsc --noEmit` | **PASS** (rc=0, no diagnostics) |
| 3 | `npm test` | **PASS** — **40 checks, 0 failed** (36 unit checks against fixtures + 4 smoke checks against a local `wrangler dev`) |
| 4 | `npx wrangler deploy --dry-run` | **PASS** (rc=0) — `Total Upload: 1314.99 KiB / gzip: 230.28 KiB`, `No bindings found.`, `--dry-run: exiting now.` Nothing was deployed. |
| 5 | `git diff --stat origin/main` | **PASS** — only paths under `mcp/` |

Test coverage maps to spec §7: 1) `tools/list` returns exactly the 4 tools (smoke), 2) `query: "wallet"`
matches with `page` starting `https://satsforbots.com/tool/`, 3) `rail: "NWC"` and
`category: "mcp-servers"` filter correctly (slug and name forms agree), 4) `get_tool` returns
verdict/verdict_date/evidence and an unknown slug is an error, 5) `list_categories` counts add up to
the fixture size, 6) `list_by_status` returns only `Stale` tools and an invalid status errors,
7) the `verdicts.md` parser keeps evidence containing ` | `.

## What was built

A Cloudflare Worker (TypeScript) exposing a read-only remote MCP server over Streamable HTTP at
`/mcp`, using `createMcpHandler` from `agents/mcp/server` with `McpServer` from
`@modelcontextprotocol/server` (no `McpAgent`, no Durable Objects).

- **4 tools:** `search_tools`, `get_tool`, `list_categories`, `list_by_status` — names, inputs and
  outputs per spec §5; every result carries `page` = `https://satsforbots.com/tool/<slug>/`; all four
  are annotated `readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false`.
- **Data:** fetched at request time from `listings.json`, `verdicts.md` and (for `get_tool`)
  `tool/<slug>.md`, cached 3600 s via `caches.default` keyed by source URL. No bundled listings in
  `src/`. Parsing, joining, search and filters are pure functions in `src/data.ts`.
- **Failure behaviour:** listings unavailable → tool error "The satsforbots.com data is temporarily
  unavailable."; only verdict data unavailable → tools returned with `verdict: null`.
- **Metadata:** name `satsforbots-directory`, version `0.1.0`, title `satsforbots.com directory`,
  websiteUrl `https://satsforbots.com/`, description names satsforbots.com, plus `instructions`.
- `GET /` returns the short plain-text note (`satsforbots-directory` / `MCP endpoint: /mcp` /
  `Data: https://satsforbots.com/`); everything else goes to the MCP handler.
- `server.json` is a **DRAFT**: namespace `com.satsforbots` must be verified by Gerrit and the remote
  URL is a placeholder. It was not submitted anywhere.

## How to test locally

```sh
cd mcp
npm ci
npm test               # 40 checks; starts and stops its own `wrangler dev` on 127.0.0.1:8791
npx tsc --noEmit
npx wrangler deploy --dry-run   # build only
npm run dev            # wrangler dev --local, serves http://127.0.0.1:8787
curl http://127.0.0.1:8787/            # plain-text note
# then point any MCP client at http://127.0.0.1:8787/mcp
```

The smoke test starts `wrangler dev --local --ip 127.0.0.1 --port 8791`, waits for `GET /`, calls
`initialize` → `notifications/initialized` → `tools/list` and one live `tools/call` (`search_tools`),
parses the `text/event-stream` `data:` line, and always kills the dev server (verified: no stray
`wrangler`/`workerd` processes are left behind).

## Deviations, notes and decisions

1. **`instructions` placement.** SDK 2.6.0's `McpServer` constructor is
   `constructor(serverInfo, options?: McpServerOptions)`, and `instructions` is part of
   `McpServerOptions` (not the server-info object, where `title`/`websiteUrl`/`description` live).
   It is therefore passed as the second argument. **No metadata field had to be dropped.**
2. **Parser hardening (beyond the letter of the spec).** `verdicts.md` parsing strips a trailing
   markdown table `|` before splitting and tolerates rows with no evidence; unknown verdict values
   are skipped. Real rows are unaffected (none has a trailing `|`).
3. **Pipe-in-evidence test data.** All 48 live `verdicts.md` rows were checked: none currently
   contains ` | ` inside its evidence, so the §7.7 requirement is verified with a synthetic row
   inside `test/run-tests.mjs`, while `test/fixtures/verdicts.md` stays an exact copy of the live
   content (as does `test/fixtures/listings.json` — 7 entries including two `Stale` tools and tools
   mentioning L402, NWC and Cashu).
4. **Per-tool verdict dates.** All seven fixture tool pages currently show `Last verified | 2026-12-25`
   (same as the full pass), so the "different day" path is exercised via the fallback test
   (tool page unavailable → default date from `verdicts.md`).
5. **Rail matching details.** `NWC` matches `nwc` (word boundary) or "Nostr Wallet Connect";
   `Lightning` matches "lightning", `sats`/`LN` (word boundaries — so "satsforbots" does not
   self-match), and "BOLT11"/"BOLT 11"; `Cashu` matches "cashu"; `L402` matches "l402". Unknown
   category/rail values produce an error listing the valid values.
6. **npm install-scripts warning.** npm 12 blocks postinstall scripts by default. On this machine
   that is harmless (see check 1). If a future npm release changes that behaviour, run
   `npm install-scripts approve esbuild workerd` before the checks.
7. **No `account_id`, secrets, routes, KV or Durable Object bindings** in `wrangler.toml`. No
   secrets or tokens in any committed file.
8. **`wrangler dev --local`** is still accepted by wrangler 4.177.0 (verified), so the spec's command
   works as written.

## Review fixes

- Removed the bot email address from this document.
- get_tool now explicitly validates the listing slug before building the tool Markdown URL.
- The test script picks a free local port by default (override with SMOKE_PORT) and fails
  immediately if wrangler dev exits. This replaces the fixed default port 8791 mentioned above.

## Unfinished / for Gerrit and Charles

- Namespace verification for `com.satsforbots`, and approval from Gerrit before any registry
  submission. Deployment and updating the remote URL in `server.json` were completed on 2026-12-30.
- No bugs were noticed in files outside `mcp/`; nothing outside `mcp/` was modified. Root files were
  read only to build the fixtures.

---

# Job 2 (2027-01-01): mcp-usage-logging

Spec: `hermes-jobs/mcp-usage-logging.md` (approved by Gerrit 2026-12-30). Branch
`hermes/mcp-usage-logging` from `origin/main` at `0056c2e`. Last code commit:
`3823c2b` (docs); this HANDOFF section is the commit after it — the pushed tip SHA
is reported in the job report, not here.

## What was built

Anonymous usage logging for the directory MCP server, per spec:

1. `wrangler.toml`: `[[analytics_engine_datasets]]` binding `USAGE` → dataset
   `satsforbots_mcp_usage`. No account id needed (dry-run confirms the binding).
2. `src/usage.ts` (new): pure, testable helpers —
   - `normalizeArg`: lowercase, trim, collapse internal whitespace, cut to 64 chars;
   - `mainArgFor`: `query` (search_tools, falling back to the `category` filter),
     `slug` (get_tool), `status` (list_by_status), "" (list_categories);
   - `recordUsage(env, point)`: writes one data point — `indexes: [tool]`,
     `blobs: [tool, normalizedArg, outcome, clientName<=40|unknown, clientVersion<=20|""]`,
     `doubles: [resultCount, latencyMs]` — fire-and-forget, swallowing missing
     bindings, sync throws and rejected promises. Never awaits on the request path.
3. `src/index.ts`: every tool handler now times itself and calls `recordUsage` on
   every exit path (`ok`, `empty` = zero results / unknown slug, `error`), including
   unexpected throws (logged, then rethrown unchanged). Client name/version come from
   `server.server.getClientVersion()` (SDK 2.6.0; see deviation 2). A module-level
   `latestEnv` set in `fetch` carries the env to the handlers because the SDK factory
   does not receive it (deviation 1). Privacy: no IP, CF-Connecting-IP, user-agent,
   headers, cookies, geolocation, session ids or request bodies are recorded anywhere.
4. `scripts/usage-report.ts` (new, run with `npx tsx`): queries the Analytics Engine
   SQL API (`POST .../accounts/$CLOUDFLARE_ACCOUNT_ID/analytics_engine/sql`, bearer
   `$CLOUDFLARE_API_TOKEN`, both env-only, never printed) and prints calls per tool
   per day, top 25 search queries, top 25 `empty`-outcome searches (scouting list),
   top get_tool slugs and clients by name for `--days N` (default 7). All counts use
   `SUM(_sample_interval)` weighting.
5. `test/run-tests.mjs`: 17 new unit tests (normalizer, main-arg selection, exact
   data-point shape, truncation limits, missing/throwing/async-rejecting binding
   resilience, results unaffected).
6. `README.md`: new "Privacy" section (exactly what is logged / never logged, how to
   run the report); the stale "no caller logging" bullet corrected to point at it.

## Checks (all pass, run 2027-01-01)

| Check | Result |
|---|---|
| `npm ci` | rc=0 (npm 12 install-scripts warning for workerd/esbuild postinstall — harmless, binaries ship in-package; same as job 1) |
| `npx tsc --noEmit` | rc=0 |
| `npm test` | **64 passed, 0 failed** (43 pre-existing + 17 new usage tests + 4 wrangler-dev smoke checks; dev server stopped cleanly) |
| `npx wrangler deploy --dry-run` | rc=0 — Total Upload 1320.40 KiB / gzip 231.41 KiB; bindings list shows `env.USAGE (satsforbots_mcp_usage) — Analytics Engine Dataset` |
| report script guards | `npx tsx scripts/usage-report.ts` without credentials → clear error, exit 1; `--days abc` → clear error. No network call made. |

## Deviations and interpretations

1. **env delivery.** `createMcpHandler`'s factory receives only `{ era, authInfo,
   requestInfo }` — verified in the installed `@modelcontextprotocol/server` 2.6.0
   types — and the `agents` 0.38.1 wrapper drops `env` entirely. Bindings therefore
   cannot travel through the factory; `index.ts` keeps the latest env in a
   module-level variable set at the top of `fetch`. This is safe because bindings are
   identical for every request within a Worker isolate, and it adds no await to the
   request path. Explained in a code comment.
2. **clientInfo source.** `getClientVersion()` is marked deprecated in SDK 2.6.0 but
   documented as still functional under `createMcpHandler` (backfilled per request
   from the validated envelope on 2026-era traffic; initialize-scoped on 2025-era).
   Used with a try/catch; when unavailable the client is recorded as `unknown`/""
   exactly as the spec allows ("if available"). In stateless per-request serving, a
   `tools/call` that arrives without an `initialize` in the same batch will log
   `unknown` — best-effort by design.
3. **search_tools main argument.** Spec wording ("`query` for search_tools, `slug` for
   get_tool, `status` for list_by_status, `category` filter if given, else empty")
   interpreted as: `query` when present,
   otherwise the normalized `category` filter, otherwise "".
4. **list_categories result count** = number of categories returned (the tool has no
   argument of its own).
5. **Clients-by-name report** capped at top 50 rows (spec lists no cap).
6. **usage-report.ts not live-tested** against real Analytics Engine data: this
   machine holds no Cloudflare credentials and the job rules forbid requesting live
   secrets. The SQL shapes were verified against Cloudflare's published docs (POST
   raw-SQL body, `FORMAT JSON` → `{data, meta, rows}`, `formatDateTime`,
   `timestamp`/`_sample_interval` columns, `NOW() - INTERVAL 'n' DAY`), and the
   script's guards were tested offline. First real run should be done by Charles
   after deploy, once data points exist.
7. **tsx not added to devDependencies** — the spec says "run with `npx tsx`", so npx
   fetches it on demand; `package.json`/lockfile are untouched (pinned-version
   discipline from job 1 preserved).
8. Ran the dry-run once with `--outdir dist` while checking bindings; removed the
   generated `dist/` afterwards (gitignored anyway). The final reported dry-run used
   the plain spec command.

## Unfinished / notes

- Nothing unfinished. Not deployed (forbidden); Charles reviews, merges and deploys
  after Gerrit's yes. The `USAGE` binding starts writing only after redeploy.
- No bugs noticed in files outside `mcp/`; nothing outside `mcp/` was modified.

## Job 2 fix-up (attempt 2)

Review of the original hand-off found one blocking bug: `scripts/usage-report.ts` had
`const DATASET = "…usage"` — the dataset name truncated to a Unicode ellipsis
(U+2026), so every SQL query would hit a non-existent table. Fixed per the fix-up job
spec (`jobs/inbox/2027-01-01-mcp-usage-logging-fix.md` on satsforbots-hermes):

1. `scripts/usage-report.ts`: `DATASET` is now `"satsforbots_mcp_usage"`, equal to
   `dataset` in `wrangler.toml`.
2. `test/run-tests.mjs`: two new unit tests read `scripts/usage-report.ts` and
   `wrangler.toml` as text and assert the report's `DATASET` string equals the
   wrangler `dataset` value and contains no non-ASCII characters (tests 61-62).
3. Ellipsis sweep (`…` U+2026 across `*.ts`, `*.mjs`, `*.toml`, `*.md`, excluding
   `node_modules`): exactly one other hit, this file line 238 — a spec quotation that
   had been abbreviated with `…` instead of quoting the spec in full; restored the
   full wording from `hermes-jobs/mcp-usage-logging.md`. No identifier or string
   literal anywhere else contained U+2026.
4. Checks re-run after the fix: `npm ci` pass, `npx tsc --noEmit` pass, `npm test`
   66 passed / 0 failed (was 64; +2 dataset-consistency tests), `npx wrangler deploy
   --dry-run` pass — Total Upload 1320.40 KiB / gzip 231.41 KiB, bindings include
   `env.USAGE (satsforbots_mcp_usage)` -> Analytics Engine Dataset.
5. Deviation note: the first version of the new tests used a template literal for the
   failure-detail argument, which Node 26.15.1 refused to parse in that position
   ("Missing } in template expression"); rewritten with plain string concatenation.
   Assertions unchanged. This commit adds onto the reviewed tip (no force-push);
   code PR https://github.com/gpvansat/satsforbots/pull/2 picks it up automatically.
