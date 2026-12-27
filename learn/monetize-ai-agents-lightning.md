# Monetizing AI Agents Without Traditional Payment Gateways: Lightning & L402 Guide

> How to charge AI agents per use in sats with L402 gateways, reverse proxies and SDKs listed on satsforbots.com, compared with x402 and card billing.

Canonical: https://satsforbots.com/learn/monetize-ai-agents-lightning/

## Monetizing AI Agents Without Traditional Payment Gateways: Lightning & L402 Guide

How to charge for AI agent services, APIs and MCP tools per use in sats — gateways, reverse proxies, SDKs and spend-control patterns listed on satsforbots.com, compared neutrally with x402 and card billing.

You can monetize AI agents without traditional payment gateways by putting an L402 Lightning paywall in front of any HTTP endpoint or MCP tool — with open-source gateways like Aperture and ngx-l402, SDKs like Tollbooth DPYC and L402sdk, and per-call pricing patterns verified on satsforbots.com. This guide walks the seller side: what each listed tool does, how spend caps and token caching work on the buyer side, and a neutral comparison of Lightning/L402 vs Coinbase x402 vs Stripe for agent monetization.

[← Learn](https://satsforbots.com/learn/) · [Directory](https://satsforbots.com/directory/)

## The seller-side stack (all listed and verified Dec 25, 2026)

### Reverse proxies and gateways — put a price on any API

- [Aperture](https://satsforbots.com/tool/aperture/) ([lightninglabs/aperture](https://github.com/lightninglabs/aperture)) — Lightning Labs' L402 reverse proxy that gates any API behind Lightning payments, now with metered (pay-per-token) pricing and Wavelength-backed invoices. Verdict: Working (release v0.6.4 Dec 3; read its upgrade notes — some renamed config keys stop startup).
- [ngx-l402](https://satsforbots.com/tool/ngx-l402/) ([ngx-l402.org](https://ngx-l402.org)) — open-source nginx module putting an L402 paywall in front of any HTTP API or MCP server, with per-tool MCP pricing (l402_mcp, new in v1.4.0), optional Cashu payments, and LND, LNC, CLN, Eclair, LNURL, NWC and BOLT12 backends. Verdict: Working (v1.4.1 Dec 12; commit Dec 24).
- [barkgate](https://satsforbots.com/tool/barkgate/) ([ark-bitcoin/labs](https://gitlab.com/ark-bitcoin/labs/barkgate)) — Second's open-source 402 payment gateway on a Bark (barkd) wallet: like Aperture without a Lightning node. Unpaid requests get an Aperture-compatible L402 invoice or an Ark 402 offer, and each payment opens a credit line that requests draw down. Verdict: Working (self-hosted, so no public endpoint to test; README complete).
- [PayAgents](https://satsforbots.com/tool/payagents/) ([payagents.io](https://payagents.io)) — payment layer letting agents pay for APIs and MCP tools per request and sellers charge per request over Lightning (L402), with Express middleware (npm payagents) and a payagents-mcp server. Free in beta. Verdict: Working.
- [Phoenixd L402 SDK](https://satsforbots.com/tool/phoenixd-l402-sdk/) ([nodana](https://github.com/nodana/phoenixd-l402-sdk)) — Nodana's open-source TypeScript SDK that charges for API requests over L402 using your own Phoenixd node: issues Lightning invoices and verifies L402 credentials. Verdict: Working (v0.1.2 Oct 16).

### SDKs for building paid tools

- [Tollbooth DPYC](https://satsforbots.com/tool/tollbooth-dpyc/) ([tollbooth-dpyc.com](https://tollbooth-dpyc.com)) — open-source Python FastMCP monetization SDK and protocol: agents or patrons identify with a Nostr npub (no account or KYC), pre-fund credit tranches via out-of-band Lightning L402 invoices, and spend call-by-call down to 1 sat with dynamic per-tool pricing. Verdict: Working (site, About page, hosted MCP catalog, sample repo commit Dec 25).
- [L402sdk](https://satsforbots.com/tool/l402sdk/) ([lightninglabs/L402sdk](https://github.com/lightninglabs/L402sdk)) — Lightning Labs' Rust L402 client SDK with TypeScript, Python, Vercel AI SDK and LangChain bindings and spend budgets. Primarily a buyer-side SDK, but it's the reference implementation libraries for building L402-speaking services. Verdict: Working (commits Dec 1–10).
- [Lightmeter](https://satsforbots.com/tool/lightmeter/) ([lightninglabs/lightmeter](https://github.com/lightninglabs/lightmeter)) — Lightning Labs' token-metering price server for Aperture: turns a provider's USD price list into msat per token, sells prepaid token bundles over L402, debits what each request actually used and reconciles against the provider's bill. Verdict: Working (README complete; commit Dec 18).

### BTCPay Server context

Traditional self-hosted Bitcoin payment infrastructure — [BTCPay Server](https://btcpayserver.org) (site reachable Dec 27, 2026; public GitHub repository) — targets merchant website checkout rather than agent-initiated per-request payment. It remains a solid choice for human-facing stores; the L402 tools above exist for the agent case, where each API call is its own priced, provable payment. satsforbots.com does not list BTCPay Server; the directory focuses on tools that let AI agents pay or get paid in sats over Lightning.

## Buyer-side discipline: spend caps and token caching

Metered selling only works if buyers can bound spending — the listed client tools show the patterns worth copying:

- [barkget](https://satsforbots.com/tool/barkget/) — curl for HTTP 402 paywalls: pays L402 invoices from a Bark wallet, with per-host token caching and a spend cap. Verdict: Working.
- [pi402](https://satsforbots.com/tool/pi402/) — the Pi coding agent extension that pays for its own LLM inference over L402, priced per token, using an embedded Wavelength wallet and an Aperture proxy; no API key needed. Verdict: Working. On the [Lampo provider page](https://lampo.run) (read Dec 27), pi402 setups note a PI402_MAX_SAT_PER_REQUEST limit and advice to keep at least 2,000 sats in a Wavelength wallet for change.
- l402-bridge (Lampo's open-source local proxy, [github.com/lamporun/l402-bridge](https://github.com/lamporun/l402-bridge)) — lets any OpenAI-compatible tool pay L402 sellers from an NWC wallet within limits you set; defaults observed on the page Dec 27: 1,000 sats per payment, 10,000 per day; the first request buys a bundle and later ones reuse the credential. It works with any L402 seller, not only Lampo.
- Price-first discoverability — [Sats4AI](https://satsforbots.com/tool/sats4ai/) answers an empty request with a 402 at the service's lowest price, so an agent sees cost before sending input; exposing the same affordance makes your metered API easier for agents to adopt.

## Neutral comparison: Lightning/L402 vs Coinbase x402 vs Stripe

Three rails for charging per use. They differ in settlement asset, account friction and micropayment economics — not in "which is best" in the abstract.

 | Dimension | Lightning + L402 | x402 (Coinbase-initiated) | Stripe (card rails)
 | Settlement | Sats over Lightning, per request or per bundle | Stablecoin-centric HTTP 402 extensions; tracked beside L402 in indexes like [402 Index](https://satsforbots.com/tool/402-index/) | Fiat cards; settled on billing cycles
 | Account friction | Low or none: several listed sellers need no account (Lampo, Sats4AI); payment is the authorization | Mixed across the ecosystem | Merchant account + customer account typical
 | Micropayments | Native: calls priced from 1 sat (Sats4AI translation), 10–25 sats (Loop MCP), 10–100 sats (Bitrovas) | Designed for small machine payments in stablecoins | Per-transaction card fees make single-digit-cent calls uneconomical
 | Tooling in this directory | Deep: gateways, proxies, SDKs, MCP servers (above) | Context only: satsforbots.com covers x402/MPP on the Learn page; some listed tools bridge to it (Lightning Enable pays x402 sellers in lnbtc since v2.5.0; 402-mcp discovers x402 offers) | Not listed — directory scope is sats over Lightning
 | Finality & disputes | Lightning payments are final once settled (Lampo's terms state this) — metered fairness, no chargeback path | Varies by implementation | Mature dispute/chargeback machinery
 | Natural fit | Agent-to-API per-call commerce, micro-budgets, anonymous-by-default flows | Stablecoin-settled agent commerce ecosystems | Org procurement, subscriptions, enterprise invoicing

Some projects legitimately use two rails: card billing for the workspace contract, L402 for per-call agent traffic. satsforbots.com evaluates the Lightning side only, and verifies that an unpaid request to a listed pay-per-use endpoint returns HTTP 402 with a Lightning invoice.

## Pricing patterns that work for agents

- Per request, flat — simplest: one invoice per call (ngx-l402, barkgate credit lines, Phoenixd SDK).
- Per token, metered — convert a USD price list to msat/token, sell prepaid bundles, debit actual usage, reconcile monthly (Lightmeter + Aperture; pi402 consumes exactly this pattern).
- Credit tranches with dynamic per-tool pricing — callers pre-fund, spend call-by-call down to 1 sat, price each tool independently (Tollbooth DPYC).
- Free tier then per-unit sats — adoption-friendly meters: Clean Web's 50 free pages/day then 10 sats via Cashu; Loop MCP's 10 free of 18 tools.
- Bundle + credential reuse — buy a bundle once, reuse the L402 credential until tokens deplete (Lampo pattern, Dec 27 page read) — fewer invoices for chatty agents.
Whatever the pattern, publish prices where agents can see them before paying (a 402 on an empty request, /v1/models with live prices, or a directory listing like [SatBotly](https://satsforbots.com/tool/satbotly/) scraping live 402 probes).

## FAQ

### Do I need to run a Lightning node to charge per use?

Not necessarily. ngx-l402 accepts NWC among its backends, barkgate runs on a barkd wallet without a full node, and Aperture can issue Wavelength-backed invoices. Running your own LND/CLN node (ngx-l402 backends, Phoenixd SDK, Aperture classic setup) removes intermediaries at operational cost.

### What does a buyer need to pay my L402 endpoint?

Any wallet that can produce a payment preimage: the standard flow is request → 402 with invoice + macaroon → pay bolt11 → retry with Authorization: L402 <token>:<preimage> (shown in [Bitrovas docs](https://api.bitrovas.ch/docs), read Dec 27). NWC-only buyers can go through bridges like l402-bridge; Cashu-paying buyers are supported optionally by ngx-l402.

### Are L402 payments refundable or disputable?

Once a Lightning invoice settles, the payment is final — providers say so explicitly (Lampo's terms, Dec 27 page read). That finality is the trade for instant, low-friction metered billing; there is no chargeback path like cards offer. Design pricing (free tiers, small first charges, refunds as voluntary future credits) accordingly.

### How is this different from x402?

x402 is the Coinbase-initiated family of HTTP 402 payment extensions centered on stablecoin settlement; L402 is Lightning Labs' specification for the same HTTP 402 idea settling in sats over Lightning, with macaroon credentials. Both index side by side (402 Index lists L402/x402/MPP endpoints), and some tools speak to both — Lightning Enable MCP pays x402 sellers in lnbtc, 402-mcp discovers x402 offers. satsforbots.com lists the sats-over-Lightning side and treats x402/MPP as context on the Learn page.

### Where do I submit a monetized tool for verification?

[satsforbots.com/submit](https://satsforbots.com/submit/). Checks follow the published method: sites, docs and repos opened on the check date; paid L402 endpoints count as working when an unpaid request returns HTTP 402 with a Lightning invoice; nothing is paid during a check. Results appear on the [Verdicts](https://satsforbots.com/verdicts/) page with their date.
