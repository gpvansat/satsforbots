# barkgate

> Second's open-source 402 payment gateway on a Bark (barkd) wallet, like Aperture without a Lightning node: unpaid requests get an Aperture-compatible L402 Lightning invoice or an Ark 402 offer, and each payment opens a credit line that requests draw down

Canonical: https://satsforbots.com/tool/barkgate/

[← Directory](https://satsforbots.com/directory/)

## barkgate
[Seller Tools](https://satsforbots.com/category/seller-tools/)

Second's open-source 402 payment gateway on a Bark (barkd) wallet, like Aperture without a Lightning node: unpaid requests get an Aperture-compatible L402 Lightning invoice or an Ark 402 offer, and each payment opens a credit line that requests draw down
Note: Not a Lightning node. barkgate runs on a barkd wallet on Ark, a separate Bitcoin layer run with Second's Ark server; barkd mints and claims the Lightning invoices. Needs barkd 0.7.1 or newer. No tagged release yet; build from source with Cargo.
[Visit barkgate ↗](https://gitlab.com/ark-bitcoin/labs/barkgate)

 | Website | [https://gitlab.com/ark-bitcoin/labs/barkgate](https://gitlab.com/ark-bitcoin/labs/barkgate)
 | Category | Seller Tools
 | Last verified | 2027-01-01
 | Verdict | Working checked Jan 1, 2027
GitLab project and README up; no releases listed; latest default-branch commit Nov 17, 2026. Self-hosted, so there is no public endpoint to test. [All verdicts](https://satsforbots.com/verdicts/)

## Add the badge to your README
Built barkgate? Show that it is listed on satsforbots.com. The badge links back to this page. [About the badge](https://satsforbots.com/badge/)
Markdown
[![Listed on Sats for Bots](https://satsforbots.com/badge/listed.svg)](https://satsforbots.com/tool/barkgate/)
HTML
<a href="https://satsforbots.com/tool/barkgate/"><img src="https://satsforbots.com/badge/listed.svg" alt="Listed on Sats for Bots" width="196" height="28"></a>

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
### [Tollbooth DPYC](https://satsforbots.com/tool/tollbooth-dpyc/)

Open-source Python FastMCP monetization SDK and protocol: agents or patrons identify with a Nostr npub (no account or KYC), pre-fund credit tranches via out-of-band Lightning L402 invoices, and spend call-by-call down to 1 sat with dynamic per-tool pricing

[Seller Tools](https://satsforbots.com/category/seller-tools/)
### [Wayvend](https://satsforbots.com/tool/wayvend/)

PayAgents' free WooCommerce plugin that lets AI agents discover store products and check out over Lightning L402, with direct BOLT11 invoices to the merchant's Lightning address as one settlement option; also supports x402

[Seller Tools](https://satsforbots.com/category/seller-tools/)
### [l402-kit](https://satsforbots.com/tool/l402-kit/)

MIT open-source middleware by ShinyDapps that charges for any API in sats over Lightning L402 in a few lines, with TypeScript, Python, Go and Rust packages
