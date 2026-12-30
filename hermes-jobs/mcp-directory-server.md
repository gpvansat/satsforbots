# Hermes job: satsforbots-directory MCP server

Read `HERMES.md` in the repo root first. Its rules apply to this job.
Branch: `hermes/mcp-directory-server`. Job folder: `mcp/`. Touch nothing outside `mcp/`.

## 1. Goal
Build a small, read-only, remote MCP server that answers questions about the satsforbots.com directory of Lightning tools for AI agents.
- Transport: Streamable HTTP, endpoint `/mcp`.
- No authentication, no payments, no user data, no writes, no cookies, no logging of callers.
- It only reads public satsforbots.com data and returns it.

## 2. Runtime and packages
Cloudflare Worker in TypeScript, using Cloudflare's current documented approach for remote MCP servers: `createMcpHandler` from `agents/mcp/server` with `McpServer` from `@modelcontextprotocol/server` (MCP SDK v2). Do not use the deprecated `McpAgent` class, and do not use Durable Objects.

Pin these exact versions (checked on npm on 2026-12-30):

| Package | Version | Kind |
|---|---|---|
| `agents` | 0.38.1 | dependency |
| `@modelcontextprotocol/server` | 2.6.0 | dependency (required by agents ^2.4.0) |
| `zod` | 4.6.7 | dependency |
| `wrangler` | 4.177.0 | devDependency |
| `typescript` | 6.0.3 | devDependency |
| `@cloudflare/workers-types` | 5.20261227.1 | devDependency |

Use exact versions (no `^` or `~`). Commit `package-lock.json`. Wrangler needs Node 22.19 or newer; check with `node --version`.

Minimal shape that is known to build (from the Cloudflare docs):

```ts
import { McpServer } from "@modelcontextprotocol/server";
import { createMcpHandler } from "agents/mcp/server";
import { z } from "zod";

function createServer() {
  const server = new McpServer({ name: "satsforbots-directory", version: "0.1.0" });
  server.registerTool("example", { description: "...", inputSchema: z.object({}) }, async () => ({
    content: [{ type: "text", text: "..." }],
  }));
  return server;
}
const handler = createMcpHandler(createServer);
export default {
  fetch(request, env, ctx) { return handler(request, env, ctx); },
} satisfies ExportedHandler;
```

Pass the factory function to `createMcpHandler`, not a constructed server.

## 3. Server metadata
- `name`: `satsforbots-directory`
- `version`: `0.1.0`
- `title`: `satsforbots.com directory`
- `websiteUrl`: `https://satsforbots.com/`
- `description`: `Read-only directory of Lightning tools for AI agents, from satsforbots.com.`
- `instructions`: one or two sentences saying the data comes from satsforbots.com and that every result has a satsforbots.com page link that should be cited.

If the installed SDK version does not accept one of these fields, leave that field out and say so in `HANDOFF.md`.

`GET /` returns a short plain-text note: server name, "MCP endpoint: /mcp", and "Data: https://satsforbots.com/". Everything else goes to the MCP handler.

## 4. Data source (live public data, no bundled copy)
Fetch at request time, with a 1 hour cache:

1. `https://satsforbots.com/listings.json`: a JSON array of 48 tools. Each item has `name`, `url`, `category`, `description`, `slug`, `cslug`, `logo`. It has no verdict fields.
2. `https://satsforbots.com/verdicts.md`: Markdown. Under the heading `## All tools` there is one row per tool, in this form (note the leading space):
   ```
    | [Alby MCP Server](https://satsforbots.com/tool/alby-mcp-server/) | MCP Servers | Working | Repo up; release v1.1.2 ...
   ```
   Columns: tool link, category, verdict, evidence. The slug is the part between `/tool/` and the trailing `/`. Verdict is one of `Working`, `Thin docs`, `Stale`, `Down`. Evidence may itself contain ` | `, so split each row into at most 4 parts. The page intro has a line like `We re-checked every tool on satsforbots.com on Dec 25, 2026.`; use that date as the default verdict date.
3. For `get_tool` only: `https://satsforbots.com/tool/<slug>.md`. It contains a line ` | Last verified | 2026-12-29`. Use that as the tool's verdict date, because some tools are re-checked on a different day from the full pass. If this fetch fails, fall back to the default date from `verdicts.md`.

Rules:
- Cache each fetched URL for 3600 seconds with the Workers Cache API (`caches.default`). Store the response body with `Cache-Control: max-age=3600`, and key entries by the source URL.
- Do not bundle a copy of the listings in the Worker. Test fixtures are only for tests.
- If `listings.json` cannot be fetched or parsed, return a tool error (`isError: true`) that says the satsforbots.com data is temporarily unavailable. If only verdict data fails, still return tools, with verdict fields `null`.
- Join listings and verdicts by `slug`.
- Every tool result includes `page`: `https://satsforbots.com/tool/<slug>/`.

Inspect these files with small reads only (e.g. `curl -s https://satsforbots.com/verdicts.md | sed -n '/## All tools/,+4p'`).

## 5. Tools (exactly these 4)
Return results as JSON text in `content[0].text`. Also set `structuredContent` with the same object if the SDK supports it.

Each tool entry in results has: `name`, `slug`, `url` (the tool's own site), `category`, `description`, `verdict` (status or null), `page`.

### `search_tools`
Description: "Search the satsforbots.com directory of Lightning tools for AI agents by keyword, category and payment rail."
Input:
- `query` (string, optional): free text. Case-insensitive. Split into words; a tool matches if every word appears in its name, description, category or url.
- `category` (string, optional): category name or cslug, case-insensitive, e.g. `MCP Servers` or `mcp-servers`.
- `rail` (string, optional): one of `L402`, `NWC`, `Cashu`, `Lightning`, case-insensitive. Match if the rail word appears in the tool's name, description or category. `NWC` also matches "Nostr Wallet Connect". `Lightning` also matches "sats", "BOLT11" and "LN".
- `limit` (integer, optional, default 10, max 50).
If no filter is given, return the first `limit` tools. Output: `{ "count": <total matches>, "results": [...], "source": "https://satsforbots.com/" }`. Unknown category or rail: return an error message listing the valid values.

### `get_tool`
Description: "Get one tool from satsforbots.com by slug, with its dated verdict and evidence."
Input: `slug` (string, required), e.g. `alby-mcp-server`.
Output: `name`, `slug`, `url`, `category`, `description`, `verdict`, `verdict_date` (YYYY-MM-DD or null), `evidence` (string or null), `page`.
Unknown slug: `isError: true` with a message saying the slug was not found and suggesting `search_tools`.

### `list_categories`
Description: "List the satsforbots.com directory categories with tool counts."
Input: none.
Output: `{ "categories": [ { "category", "cslug", "count", "page": "https://satsforbots.com/category/<cslug>/" } ], "total": <tools> }`, sorted by category name.

### `list_by_status`
Description: "List satsforbots.com tools by verdict: Working, Thin docs, Stale or Down."
Input: `status` (string, required): one of `Working`, `Thin docs`, `Stale`, `Down`, case-insensitive.
Output: `{ "status", "count", "results": [...] }`. Each result also includes `evidence`. Invalid status: error listing the four valid values.

Mark all 4 tools with annotations `readOnlyHint: true`, `destructiveHint: false`, `idempotentHint: true`, `openWorldHint: false` if the SDK supports annotations.

## 6. Files to produce (all inside `mcp/`)
- `src/index.ts`: Worker entry and MCP server.
- `src/data.ts`: fetching, caching, parsing, joining (split further if clearer).
- `package.json`: pinned versions, `"private": true`, scripts `dev`, `typecheck` (`tsc --noEmit`), `test`.
- `package-lock.json`
- `tsconfig.json`: strict, `noEmit`, `moduleResolution: "bundler"`, `types: ["@cloudflare/workers-types"]`.
- `wrangler.toml`: `name = "satsforbots-directory"`, `main = "src/index.ts"`, `compatibility_date = "2026-12-17"`, `compatibility_flags = ["nodejs_compat"]`. No `account_id`, no secrets, no routes, no KV or Durable Object bindings.
- `test/fixtures/listings.json`: 6 to 8 real entries copied from the live `listings.json`, including at least one Stale tool and tools mentioning L402, NWC and Cashu.
- `test/fixtures/verdicts.md` and `test/fixtures/tool-<slug>.md`: the matching parts of the live Markdown, copied exactly.
- `test/run-tests.mjs` (or `.ts`): the test script (section 7).
- `.gitignore`: `node_modules/`, `.wrangler/`, `dist/`, `.dev.vars`.
- `README.md`: what the server is, the 4 tools with inputs, how to run locally and test, data sources, and that it is not deployed yet.
- `server.json`: DRAFT registry entry (section 8).
- `HANDOFF.md`: see `HERMES.md`.

## 7. Tests
The test script must not depend on the network. Either:
- run the pure functions (parsing, search, filters) directly with the fixtures, and also start the Worker with `wrangler dev --local`, pointing it at a tiny local fixture server; or
- start `wrangler dev --local` and have the test intercept outbound fetches if your setup allows it.

Simplest reliable design: keep parsing and filtering in pure functions and unit-test those with the fixtures, and run one local `wrangler dev` smoke test that calls `tools/list` (live data is fine for the smoke test only).

The tests must check:
1. `tools/list` returns exactly the 4 tool names.
2. `search_tools` with `query: "wallet"` returns matches, and every result has a `page` starting with `https://satsforbots.com/tool/`.
3. `search_tools` with `rail: "NWC"` and with `category: "mcp-servers"` filter correctly.
4. `get_tool` for a fixture slug returns verdict, verdict_date and evidence; an unknown slug returns an error.
5. `list_categories` counts add up to the fixture size.
6. `list_by_status` with `Stale` returns only Stale tools; an invalid status returns an error.
7. The `verdicts.md` parser handles a row whose evidence contains ` | `.

MCP responses from `/mcp` may be `text/event-stream`. Parse the JSON from the `data:` line. Send `accept: application/json, text/event-stream`. Stop `wrangler dev` when the tests finish.

## 8. Draft `server.json` (official MCP Registry)
Use schema `https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json`. Required: `name`, `description`, `version`. `description` max 100 characters. Draft content:

```json
{
  "$schema": "https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json",
  "name": "com.satsforbots/directory",
  "title": "satsforbots.com directory",
  "description": "Read-only search of the satsforbots.com directory of Lightning tools for AI agents.",
  "version": "0.1.0",
  "websiteUrl": "https://satsforbots.com/",
  "repository": { "url": "https://github.com/gpvansat/satsforbots", "source": "github", "subfolder": "mcp" },
  "remotes": [ { "type": "streamable-http", "url": "https://REPLACE-AFTER-DEPLOY.invalid/mcp" } ]
}
```

Add a top-level comment is not allowed in JSON, so instead say in `README.md` and `HANDOFF.md`: "server.json is a DRAFT. The namespace `com.satsforbots` must be verified by Gerrit, and the remote URL is a placeholder until the Worker is deployed." Do not submit it anywhere.

## 9. Checks before pushing (all must pass)
Run inside `mcp/`:
1. `npm ci`
2. `npx tsc --noEmit`
3. `npm test` (the test script passes)
4. `npx wrangler deploy --dry-run` (builds only; never run `wrangler deploy` without `--dry-run`)
5. `git diff --stat origin/main` shows only paths under `mcp/`

## 10. Hard limits
- No deploying, no registry submissions, no npm publish, no posting anywhere.
- No secrets, tokens or account IDs in files.
- Push only `hermes/mcp-directory-server`. Never push to `main`, never merge, never force-push.
- Stop a step after two failures and write the exact error in `HANDOFF.md`.

## 11. Acceptance criteria (Charles checks these on review)
- Only `mcp/` changed on the branch.
- The 4 tools exist with the names, inputs and outputs above, and every result carries its `https://satsforbots.com/tool/<slug>/` page.
- Data comes from the live public URLs with a 1 hour cache; no bundled listings in `src/`.
- Server metadata name is `satsforbots-directory`, the description names satsforbots.com, homepage is `https://satsforbots.com/`.
- Versions are pinned exactly as in section 2, and `package-lock.json` is committed.
- `wrangler.toml` has no `account_id` or secrets.
- All 4 checks in section 9 pass when Charles reruns them.
- `server.json` matches the draft and is marked as a draft in the README.
- `HANDOFF.md` is present and complete.
- No deploy, publish or submission happened.
