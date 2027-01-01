# Lightning Enable MCP

> Open-source MCP server that lets agents pay invoices and L402 APIs via NWC, LND or Strike, with budgets, plus a skill that turns any API URL and Lightning Address into a paid L402 endpoint. Since version 2.5.0, its access_l402_resource tool also pays x402 sellers (v2, exact scheme, lnbtc) over Bitcoin Lightning, alongside L402 and MPP. Since version 2.6.0, it can also connect to an Alby wallet in one click, with no NWC string to copy

Canonical: https://satsforbots.com/tool/lightning-enable-mcp/

[← Directory](https://satsforbots.com/directory/)

## Lightning Enable MCP
[MCP Servers](https://satsforbots.com/category/mcp-servers/)

Open-source MCP server that lets agents pay invoices and L402 APIs via NWC, LND or Strike, with budgets, plus a skill that turns any API URL and Lightning Address into a paid L402 endpoint. Since version 2.5.0, its access_l402_resource tool also pays x402 sellers (v2, exact scheme, lnbtc) over Bitcoin Lightning, alongside L402 and MPP. Since version 2.6.0, it can also connect to an Alby wallet in one click, with no NWC string to copy
Note: Lightning Enable MCP 2.6.0 adds one-click wallet connect in both the .NET and Python packages. The agent calls setup_wallet(action="connect") and returns an approval link, and the user approves the connection in Alby Hub (Alby Cloud or self-hosted) or Alby Go, with a daily budget the wallet enforces, so no NWC connection string is copied into a config file or the chat. The connection-string method still works as a fallback, and on 2.5.0 and earlier it is the only option. Lightning Enable MCP 2.5.0 (released Dec 5, 2026): the access_l402_resource tool now also pays x402 sellers over Bitcoin Lightning (x402 version 2, exact scheme, lnbtc mainnet), alongside L402 and MPP. It uses x402 only when the 402 response has no usable L402 or MPP challenge, and checks the x402 invoice before paying. x402 endpoints that only offer other networks, such as USDC, are not supported. [Wallet setup ↗](https://docs.lightningenable.com/products/agentic-commerce/mcp-wallet-setup)
[Visit Lightning Enable MCP ↗](https://docs.lightningenable.com)

 | Website | [https://docs.lightningenable.com](https://docs.lightningenable.com)
[https://github.com/refined-element/lightning-enable-mcp/blob/main/CHANGELOG.md](https://github.com/refined-element/lightning-enable-mcp/blob/main/CHANGELOG.md)
 | Category | MCP Servers
 | Last verified | 2027-01-01
 | Verdict | Working checked Jan 1, 2027
Listed page up; refined-element/lightning-enable-mcp README available; no releases listed; latest default-branch commit Dec 24, 2026. [All verdicts](https://satsforbots.com/verdicts/)

## Add the badge to your README
Built Lightning Enable MCP? Show that it is listed on satsforbots.com. The badge links back to this page. [About the badge](https://satsforbots.com/badge/)
Markdown
[![Listed on Sats for Bots](https://satsforbots.com/badge/listed.svg)](https://satsforbots.com/tool/lightning-enable-mcp/)
HTML
<a href="https://satsforbots.com/tool/lightning-enable-mcp/"><img src="https://satsforbots.com/badge/listed.svg" alt="Listed on Sats for Bots" width="196" height="28"></a>

## Related
[MCP Servers](https://satsforbots.com/category/mcp-servers/)
### [Alby MCP Server](https://satsforbots.com/tool/alby-mcp-server/)

MCP server connecting an agent to a Lightning wallet via Nostr Wallet Connect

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
### [Loop MCP](https://satsforbots.com/tool/loop-mcp/)

Loop XXI LLC offers 18 remote MCP tools for agents: 10 free and 8 paid, including Bitcoin fee estimates, cash runway calculations and text summaries. Paid calls cost 10 to 25 sats each over Lightning (L402).

[MCP Servers](https://satsforbots.com/category/mcp-servers/)
### [Clean Web](https://satsforbots.com/tool/clean-web/)

Remote MCP server and HTTP API that turns a public URL into clean Markdown, with robots.txt proof, a content hash and a did-this-page-change check. No key needed; 50 free pages per IP per UTC day, then 10 sats per page via Cashu (NUT-24), charged only on success.

[MCP Servers](https://satsforbots.com/category/mcp-servers/)
### [AIBTC MCP Server](https://satsforbots.com/tool/aibtc-mcp-server/)

Open-source MCP server from AIBTC with an embedded, self-custodial Lightning wallet (Spark SDK) that pays L402 invoices automatically, with per-invoice and daily spend caps; most of its other tools are for Bitcoin L1 and Stacks

[MCP Servers](https://satsforbots.com/category/mcp-servers/)
### [Trefolio Tax Tools](https://satsforbots.com/tool/trefolio-tax-tools/)

Pay-per-call tax tools for agents over MCP or REST: Portuguese, Spanish, Dutch and German capital-gains and crypto tax calculations, paid in sats via L402 with no signup or API key; free examples before paying. From trefolio (founder Marcos C. Suarez)
