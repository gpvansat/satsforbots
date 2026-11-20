# Spark MCP

> Official MCP server for Spark wallets: agents create and pay Lightning invoices. Spark is a separate Bitcoin layer that connects to Lightning; keys stay local, but transfers rely on Spark operators

Canonical: https://satsforbots.com/tool/spark-mcp/

[← Directory](https://satsforbots.com/directory/)

## Spark MCP
[MCP Servers](https://satsforbots.com/category/mcp-servers/)

Official MCP server for Spark wallets: agents create and pay Lightning invoices. Spark is a separate Bitcoin layer that connects to Lightning; keys stay local, but transfers rely on Spark operators
Note: Not a Lightning node. Spark connects to Lightning, so agents can pay and receive normal Lightning invoices, but funds move on Spark, run by a group of operators led by Lightspark. No L402 tool built in yet. Defaults to a test network, so set mainnet explicitly.
[Visit Spark MCP ↗](https://github.com/buildonspark/spark/tree/main/sdks/js/packages/spark-mcp)

 | Website | [https://github.com/buildonspark/spark/tree/main/sdks/js/packages/spark-mcp](https://github.com/buildonspark/spark/tree/main/sdks/js/packages/spark-mcp)
 | Category | MCP Servers
 | Last verified | 2026-11-20
 | Verdict | Working checked Nov 20, 2026
Package README up; latest change to the spark-mcp package Aug 24, 2026, Spark repo updated Nov 4, 2026. [All verdicts](https://satsforbots.com/verdicts/)

## Add the badge to your README
Built Spark MCP? Show that it is listed on satsforbots.com. The badge links back to this page. [About the badge](https://satsforbots.com/badge/)
Markdown
[![Listed in Sats for Bots](https://satsforbots.com/badge/listed.svg)](https://satsforbots.com/tool/spark-mcp/)
HTML
<a href="https://satsforbots.com/tool/spark-mcp/"><img src="https://satsforbots.com/badge/listed.svg" alt="Listed in Sats for Bots" width="196" height="28"></a>

## Related
[MCP Servers](https://satsforbots.com/category/mcp-servers/)
### [Alby MCP Server](https://satsforbots.com/tool/alby-mcp-server/)

MCP server connecting an agent to a Lightning wallet via Nostr Wallet Connect

[MCP Servers](https://satsforbots.com/category/mcp-servers/)
### [Lightning Enable MCP](https://satsforbots.com/tool/lightning-enable-mcp/)

Open-source MCP server that lets agents pay invoices and L402 APIs via NWC, LND or Strike, with budgets, plus a skill that turns any API URL and Lightning Address into a paid L402 endpoint

[MCP Servers](https://satsforbots.com/category/mcp-servers/)
### [Lightning Wallet MCP](https://satsforbots.com/tool/lightning-wallet-mcp/)

Custodial agent wallet by Lightning Faucet with MCP server and CLI: pays L402 APIs, invoices and Lightning addresses, with budgets

[MCP Servers](https://satsforbots.com/category/mcp-servers/)
### [bark-mcp](https://satsforbots.com/tool/bark-mcp/)

Second's MCP server that gives agents a Bark (barkd) wallet: pay Lightning invoices and L402 APIs, create invoices and check balances, with spend caps, network gating and confirmation guardrails

[MCP Servers](https://satsforbots.com/category/mcp-servers/)
### [402-mcp](https://satsforbots.com/tool/402-mcp/)

MCP server that finds paid APIs announced on Nostr and pays L402 and Cashu-gated endpoints over NWC within spend limits you set
