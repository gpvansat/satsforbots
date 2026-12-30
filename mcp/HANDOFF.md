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
