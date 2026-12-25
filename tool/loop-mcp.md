# Loop MCP

> Loop XXI LLC offers 18 remote MCP tools for agents: 10 free and 8 paid, including Bitcoin fee estimates, cash runway calculations and text summaries. Paid calls cost 10 to 25 sats each over Lightning (L402).

Canonical: https://satsforbots.com/tool/loop-mcp/

[← Directory](https://satsforbots.com/directory/)

## Loop MCP
[MCP Servers](https://satsforbots.com/category/mcp-servers/)

Loop XXI LLC offers 18 remote MCP tools for agents: 10 free and 8 paid, including Bitcoin fee estimates, cash runway calculations and text summaries. Paid calls cost 10 to 25 sats each over Lightning (L402).
Note: Run by Loop XXI LLC. Paid tools answer an unpaid call with an L402 Lightning invoice; free tools need no payment. Loop XXI also publishes a daily Agent Payments Index of L402 endpoints. [Docs ↗](https://mcp.loopxxi.com/)
[Visit Loop MCP ↗](https://mcp.loopxxi.com/mcp)

 | Website | [https://mcp.loopxxi.com/mcp](https://mcp.loopxxi.com/mcp)
[https://loopxxi.com/products](https://loopxxi.com/products)
[https://mcp.loopxxi.com/.well-known/agent-payments.json](https://mcp.loopxxi.com/.well-known/agent-payments.json)
 | Category | MCP Servers
 | Last verified | 2026-12-25
 | Verdict | Working checked Dec 25, 2026
Products page and MCP server (v2.5.0) up; an unpaid call to a paid tool returned a 15-sat L402 Lightning invoice. On Dec 12, 2026, the tool list and agent-payments.json showed 18 tools (10 free, 8 paid at 10 to 25 sats over L402), and an unpaid call to btc_price returned HTTP 402 with a 10-sat Lightning invoice. On Dec 18, 2026, a test wallet paid the btc_price route once: the unpaid GET returned HTTP 402 with a standard L402 challenge, and after paying the 10-sat invoice the retry with Authorization: L402 <macaroon>:<preimage> returned HTTP 200 with BTC prices. The payment flow itself did not get stuck. The routing fee was 10 sats, equal to the price, so the call cost 20 sats in total. An invoice left unpaid for about two hours had expired, and a fresh 10-sat invoice was issued on the next request. [All verdicts](https://satsforbots.com/verdicts/)

## Add the badge to your README
Built Loop MCP? Show that it is listed on satsforbots.com. The badge links back to this page. [About the badge](https://satsforbots.com/badge/)
Markdown
[![Listed on Sats for Bots](https://satsforbots.com/badge/listed.svg)](https://satsforbots.com/tool/loop-mcp/)
HTML
<a href="https://satsforbots.com/tool/loop-mcp/"><img src="https://satsforbots.com/badge/listed.svg" alt="Listed on Sats for Bots" width="196" height="28"></a>

## Related
[MCP Servers](https://satsforbots.com/category/mcp-servers/)
### [Alby MCP Server](https://satsforbots.com/tool/alby-mcp-server/)

MCP server connecting an agent to a Lightning wallet via Nostr Wallet Connect

[MCP Servers](https://satsforbots.com/category/mcp-servers/)
### [Lightning Enable MCP](https://satsforbots.com/tool/lightning-enable-mcp/)

Open-source MCP server that lets agents pay invoices and L402 APIs via NWC, LND or Strike, with budgets, plus a skill that turns any API URL and Lightning Address into a paid L402 endpoint. Since version 2.5.0, its access_l402_resource tool also pays x402 sellers (v2, exact scheme, lnbtc) over Bitcoin Lightning, alongside L402 and MPP. Since version 2.6.0, it can also connect to an Alby wallet in one click, with no NWC string to copy

[MCP Servers](https://satsforbots.com/category/mcp-servers/)
### [Lightning Wallet MCP](https://satsforbots.com/tool/lightning-wallet-mcp/)

Custodial agent wallet by Lightning Faucet with MCP server and CLI: pays L402 APIs, invoices and Lightning addresses, with budgets

[MCP Servers](https://satsforbots.com/category/mcp-servers/)
### [Spark MCP](https://satsforbots.com/tool/spark-mcp/)

Official MCP server for Spark wallets: agents create and pay Lightning invoices. Spark is a separate Bitcoin layer that connects to Lightning; keys stay local, but transfers rely on Spark operators

[MCP Servers](https://satsforbots.com/category/mcp-servers/)
### [bark-mcp](https://satsforbots.com/tool/bark-mcp/)

Second's MCP server that gives agents a Bark (barkd) wallet: pay Lightning invoices and L402 APIs, create invoices and check balances, with spend caps, network gating and confirmation guardrails

[MCP Servers](https://satsforbots.com/category/mcp-servers/)
### [402-mcp](https://satsforbots.com/tool/402-mcp/)

MCP server that finds paid APIs announced on Nostr and pays L402 and Cashu-gated endpoints over NWC within spend limits you set

[MCP Servers](https://satsforbots.com/category/mcp-servers/)
### [Clean Web](https://satsforbots.com/tool/clean-web/)

Remote MCP server and HTTP API that turns a public URL into clean Markdown, with robots.txt proof, a content hash and a did-this-page-change check. No key needed; 50 free pages per IP per UTC day, then 10 sats per page via Cashu (NUT-24), charged only on success.

[MCP Servers](https://satsforbots.com/category/mcp-servers/)
### [AIBTC MCP Server](https://satsforbots.com/tool/aibtc-mcp-server/)

Open-source MCP server from AIBTC with an embedded, self-custodial Lightning wallet (Spark SDK) that pays L402 invoices automatically, with per-invoice and daily spend caps; most of its other tools are for Bitcoin L1 and Stacks
