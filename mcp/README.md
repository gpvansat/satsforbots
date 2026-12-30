# satsforbots-directory MCP server

A small, read-only, remote [MCP](https://modelcontextprotocol.io/) server that answers questions
about the [satsforbots.com](https://satsforbots.com/) directory of tools for AI agents that pay
in Bitcoin Lightning.

- Transport: Streamable HTTP, endpoint `/mcp`.
- No authentication, no payments, no user data, no writes, no cookies, no caller logging.
- It only reads public satsforbots.com data at request time and returns it.

**Deployed on 2026-12-30** at https://mcp.satsforbots.com/mcp (Cloudflare Worker version
`1a30077d-6b4b-4b49-a8bd-54e15736ec96`).

## Tools

All results include a `page` field (`https://satsforbots.com/tool/<slug>/`) that should be cited.

### `search_tools`
Search the directory by keyword, category and payment rail.

| Input | Type | Notes |
|---|---|---|
| `query` | string, optional | Free text, case-insensitive. Every word must appear in the tool's name, description, category or url. |
| `category` | string, optional | Category name or slug, case-insensitive, e.g. `MCP Servers` or `mcp-servers`. |
| `rail` | string, optional | One of `L402`, `NWC`, `Cashu`, `Lightning` (case-insensitive). `NWC` also matches "Nostr Wallet Connect"; `Lightning` also matches "sats", "BOLT11" and "LN". |
| `limit` | integer, optional | Default 10, max 50. |

Output: `{ "count": <total matches>, "results": [...], "source": "https://satsforbots.com/" }`.
Unknown category or rail returns an error listing the valid values.

### `get_tool`
Get one tool by slug, with its dated verdict and evidence.

| Input | Type | Notes |
|---|---|---|
| `slug` | string, required | e.g. `alby-mcp-server`. |

Output: `name`, `slug`, `url`, `category`, `description`, `verdict`, `verdict_date`
(YYYY-MM-DD or null), `evidence`, `page`. Unknown slug returns an error suggesting `search_tools`.

### `list_categories`
No input. Output: `{ "categories": [ { "category", "cslug", "count", "page" } ], "total": <tools> }`,
sorted by category name.

### `list_by_status`
List tools by verdict.

| Input | Type | Notes |
|---|---|---|
| `status` | string, required | One of `Working`, `Thin docs`, `Stale`, `Down` (case-insensitive). |

Output: `{ "status", "count", "results": [...] }`; each result includes `evidence`.
Invalid status returns an error listing the four valid values.

## Data sources (live public data, no bundled copy)

Fetched at request time with a 10 second timeout and a 1 hour cache (`caches.default`, keyed by source URL). Responses that fail to parse are not cached:

1. `https://satsforbots.com/listings.json` — the directory listings (name, url, category,
   description, slug, cslug, logo).
2. `https://satsforbots.com/verdicts.md` — the dated verdict table (`## All tools`), joined to
   listings by slug.
3. `https://satsforbots.com/tool/<slug>.md` — used by `get_tool` only, for the tool's own
   `Last verified` date; falls back to the full-pass date from `verdicts.md`.

If `listings.json` cannot be fetched or parsed, tools return an error saying the satsforbots.com
data is temporarily unavailable. If only verdict data fails, tools are still returned with
`verdict: null`.

## Run locally

```sh
npm ci
npm run dev          # wrangler dev --local, serves http://127.0.0.1:8787
```

`GET /` returns a short plain-text note. MCP clients connect to `http://127.0.0.1:8787/mcp`.

## Tests

```sh
npm test             # unit tests (fixtures, no network) + one local `wrangler dev` smoke test
```

The unit tests exercise the pure parsing/search/filter functions against
`test/fixtures/` (real entries copied from the live files). The smoke test starts
`wrangler dev --local`, calls `tools/list` and stops the dev server.

## Checks

```sh
npm ci
npx tsc --noEmit
npm test
npx wrangler deploy --dry-run   # build only, never a real deploy
```

## Registry entry

Published on 2026-12-30 to the official MCP Registry as `com.satsforbots/directory`, version
`0.1.0`. See [the registry entry](https://registry.modelcontextprotocol.io/v0/servers?search=satsforbots).
Domain ownership is verified by `https://satsforbots.com/.well-known/mcp-registry-auth`, which
the site build generates.
