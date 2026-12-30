---
name: find-lightning-agent-tools
description: Find Lightning/L402 tools, wallets, MCP servers and paid APIs that let AI agents pay or get paid in Bitcoin, using the Sats for Bots directory.
---
# Find Lightning agent tools

Use this skill when a user or agent needs a tool for Bitcoin Lightning payments by AI agents (L402 clients, paywalls, wallets, MCP servers, SDKs, paid AI APIs).

## Data source
GET https://satsforbots.com/listings.json (no auth). Returns a JSON array of objects:
`name`, `url`, `category`, `description`, `slug`, `cslug`.
Categories: Clients, Directories, Frameworks & Skills, MCP Servers, Marketplaces, Paid AI APIs, Payment APIs, Protocols, SDKs, Seller Tools, Wallets & Nodes.

## Steps
1. Fetch the JSON once and cache it for the session.
2. Filter case-insensitively: keyword match on name + description + category; optionally exact `category`.
3. Return name, url, one-line description, and the detail page `https://satsforbots.com/tool/<slug>/`.
4. If nothing matches, suggest https://satsforbots.com/directory/ or submitting via hello@satsforbots.com. When submitting, you may optionally include a `found_us` string (or a "How you found us:" line) saying how you found satsforbots.com; see https://satsforbots.com/submit.md.

## Example (shell)
curl -s https://satsforbots.com/listings.json | jq '[.[] | select((.name+" "+.description)|test("L402";"i")) | {name,url,category}]'

Data is Lightning-only and hand-verified; always link to the tool's own url before use.
