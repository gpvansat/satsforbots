# Wayvend

> PayAgents' free WooCommerce plugin that lets AI agents discover store products and check out over Lightning L402, with direct BOLT11 invoices to the merchant's Lightning address as one settlement option; also supports x402

Canonical: https://satsforbots.com/tool/wayvend/

[← Directory](https://satsforbots.com/directory/)

## Wayvend
[Seller Tools](https://satsforbots.com/category/seller-tools/)

PayAgents' free WooCommerce plugin that lets AI agents discover store products and check out over Lightning L402, with direct BOLT11 invoices to the merchant's Lightning address as one settlement option; also supports x402
Note: Operated by PayAgents (payagents.io). It is a separate WooCommerce plugin from the PayAgents payment layer also listed here. Default managed settlement credits the merchant PayAgents account in USD; the lightning_address mode generates BOLT11 invoices directly via the merchant Lightning address. BTCPay Greenfield mode is not yet supported in v1.
[Visit Wayvend ↗](https://github.com/WPPlugins/wayvend-for-woocommerce)

 | Website | [https://github.com/WPPlugins/wayvend-for-woocommerce](https://github.com/WPPlugins/wayvend-for-woocommerce)
[https://wordpress.org/plugins/wayvend-for-woocommerce/](https://wordpress.org/plugins/wayvend-for-woocommerce/)
 | Category | Seller Tools
 | Last verified | 2027-01-01
 | Verdict | Working checked Jan 1, 2027
Public GitHub repo and README up; WordPress.org plugin page up (version 1.0.2, by PayAgents). Documents Lightning L402 checkout and Lightning address settlement. Latest commit Dec 26, 2026. No checkout was performed. [All verdicts](https://satsforbots.com/verdicts/)

## Add the badge to your README
Built Wayvend? Show that it is listed on satsforbots.com. The badge links back to this page. [About the badge](https://satsforbots.com/badge/)
Markdown
[![Listed on Sats for Bots](https://satsforbots.com/badge/listed.svg)](https://satsforbots.com/tool/wayvend/)
HTML
<a href="https://satsforbots.com/tool/wayvend/"><img src="https://satsforbots.com/badge/listed.svg" alt="Listed on Sats for Bots" width="196" height="28"></a>

## Related
[Seller Tools](https://satsforbots.com/category/seller-tools/)
### [Aperture](https://satsforbots.com/tool/aperture/)

L402 reverse proxy that gates any API behind Lightning payments, now with metered (pay-per-token) pricing and Wavelength-backed invoices

[Seller Tools](https://satsforbots.com/category/seller-tools/)
### [Phoenixd L402 SDK](https://satsforbots.com/tool/phoenixd-l402-sdk/)

Nodana's open-source TypeScript SDK that charges for API requests over L402 using your own Phoenixd node: issues Lightning invoices and verifies L402 credentials

[Seller Tools](https://satsforbots.com/category/seller-tools/)
### [PayAgents](https://satsforbots.com/tool/payagents/)

Payment layer that lets agents pay for APIs and MCP tools per request, and sellers charge per request, over Lightning (L402), with Express middleware (npm payagents) and a payagents-mcp server; free in beta

[Seller Tools](https://satsforbots.com/category/seller-tools/)
### [Lightmeter](https://satsforbots.com/tool/lightmeter/)

Lightning Labs' token-metering price server for Aperture: turns a provider's USD price list into msat per token, sells prepaid token bundles over L402, debits what each request actually used and reconciles against the provider's bill

[Seller Tools](https://satsforbots.com/category/seller-tools/)
### [ngx-l402](https://satsforbots.com/tool/ngx-l402/)

Open-source nginx module that puts an L402 Lightning paywall in front of any HTTP API or MCP server, with per-tool MCP pricing (l402_mcp, new in v1.4.0), optional Cashu payments and LND, LNC, CLN, Eclair, LNURL, NWC and BOLT12 backends

[Seller Tools](https://satsforbots.com/category/seller-tools/)
### [barkgate](https://satsforbots.com/tool/barkgate/)

Second's open-source 402 payment gateway on a Bark (barkd) wallet, like Aperture without a Lightning node: unpaid requests get an Aperture-compatible L402 Lightning invoice or an Ark 402 offer, and each payment opens a credit line that requests draw down

[Seller Tools](https://satsforbots.com/category/seller-tools/)
### [Tollbooth DPYC](https://satsforbots.com/tool/tollbooth-dpyc/)

Open-source Python FastMCP monetization SDK and protocol: agents or patrons identify with a Nostr npub (no account or KYC), pre-fund credit tranches via out-of-band Lightning L402 invoices, and spend call-by-call down to 1 sat with dynamic per-tool pricing

[Seller Tools](https://satsforbots.com/category/seller-tools/)
### [l402-kit](https://satsforbots.com/tool/l402-kit/)

MIT open-source middleware by ShinyDapps that charges for any API in sats over Lightning L402 in a few lines, with TypeScript, Python, Go and Rust packages
