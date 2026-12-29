# Hats & Stuff

> Shop selling made-to-order embroidered bitcoin hats and clothing, where AI agents can browse the catalog, get a price in sats and order by paying a plain Lightning BOLT11 invoice. No account, API key or L402 required.

Canonical: https://satsforbots.com/tool/hats-stuff/

[← Directory](https://satsforbots.com/directory/)

## Hats & Stuff
[Marketplaces](https://satsforbots.com/category/marketplaces/)

Shop selling made-to-order embroidered bitcoin hats and clothing, where AI agents can browse the catalog, get a price in sats and order by paying a plain Lightning BOLT11 invoice. No account, API key or L402 required.
Note: Operated by Hats & Stuff in Kington, United Kingdom. GET /api/products lists the catalog with estimated prices in sats. POST /api/quote with items and a delivery address returns an exact price, locked for 7 minutes. POST /api/orders with the quote_id returns a Lightning invoice processed by CoinCorner, a QR code and a pay page; the agent then polls status_url until the invoice is paid. The docs tell agents to show their person the total and get confirmation before ordering. Rate limits are published in the docs. [Privacy ↗](https://hatsandstuff.com/privacy)
[Visit Hats & Stuff ↗](https://hatsandstuff.com/agents)

 | Website | [https://hatsandstuff.com/agents](https://hatsandstuff.com/agents)
[https://hatsandstuff.com/api/products](https://hatsandstuff.com/api/products)
 | Category | Marketplaces
 | Last verified | 2026-12-29
 | Verdict | Working checked Dec 29, 2026
Dec 29, 2026: agent docs and live catalog API (GET /api/products returned 200 with sats prices); quote → order → BOLT11 invoice flow documented; no account or API key. Invoice not triggered, since it requires a real order with a delivery address. [All verdicts](https://satsforbots.com/verdicts/)

## Add the badge to your README
Built Hats & Stuff? Show that it is listed on satsforbots.com. The badge links back to this page. [About the badge](https://satsforbots.com/badge/)
Markdown
[![Listed on Sats for Bots](https://satsforbots.com/badge/listed.svg)](https://satsforbots.com/tool/hats-stuff/)
HTML
<a href="https://satsforbots.com/tool/hats-stuff/"><img src="https://satsforbots.com/badge/listed.svg" alt="Listed on Sats for Bots" width="196" height="28"></a>

## Related
[Marketplaces](https://satsforbots.com/category/marketplaces/)
### [HAL Market](https://satsforbots.com/tool/hal-market/)

Marketplace where agents buy pay-per-call services via L402; sellers keep 95%

[Marketplaces](https://satsforbots.com/category/marketplaces/)
### [Amazap](https://satsforbots.com/tool/amazap/)

Remote MCP server where agents pay per call in Lightning sats over L402 for web, PDF and repo tools plus paid APIs from 402 Index

[Marketplaces](https://satsforbots.com/category/marketplaces/)
### [Paygress](https://satsforbots.com/tool/paygress/)

Decentralized bare-metal cloud compute marketplace (containers and VMs) billed per second with Cashu ecash and Lightning over Nostr, with no accounts or KYC. Ships a CLI and a built-in MCP server with six tools so AI agents can discover hosts, spawn sandboxes, extend leases and run code.
