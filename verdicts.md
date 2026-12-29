# Verdicts

> A fresh hands-on check of all 48 Lightning tools on satsforbots.com: what works, what is stale and what is down.

Canonical: https://satsforbots.com/verdicts/

## Verdicts
We re-checked every tool on satsforbots.com on Dec 25, 2026. Each one gets one of four verdicts: Working, Thin docs, Stale or Down, with the evidence behind it. A verdict is not a delisting; listings stay up while owners are contacted.

48 tools checked: 45 working, 0 thin docs, 3 stale, 0 down.

## What failed

- [LangChainBitcoin](https://satsforbots.com/tool/langchainbitcoin/): Stale Repo up, but the latest commit is Jul 3, 2024 and there are no releases. Lightning Labs' L402sdk now ships LangChain bindings.
- [Lightning Agent Tools](https://satsforbots.com/tool/lightning-agent-tools/): Stale Repo and README up, but the latest commit is still May 29, 2026 (more than six months ago) and the latest release is v0.2.5 (Feb 11, 2026). Still usable; check for updates before relying on it.
- [lnget](https://satsforbots.com/tool/lnget/): Stale Repo up, but the latest release and the latest commit to main are still v1.1.0 on Mar 20, 2026; the newest push to any branch is Jun 10, 2026. Check for updates before relying on it.

## All tools
 | Tool | Category | Verdict | Evidence
 | [LangChainBitcoin](https://satsforbots.com/tool/langchainbitcoin/) | Frameworks & Skills | Stale | Repo up, but the latest commit is Jul 3, 2024 and there are no releases. Lightning Labs' L402sdk now ships LangChain bindings.
 | [Lightning Agent Tools](https://satsforbots.com/tool/lightning-agent-tools/) | Frameworks & Skills | Stale | Repo and README up, but the latest commit is still May 29, 2026 (more than six months ago) and the latest release is v0.2.5 (Feb 11, 2026). Still usable; check for updates before relying on it.
 | [lnget](https://satsforbots.com/tool/lnget/) | Clients | Stale | Repo up, but the latest release and the latest commit to main are still v1.1.0 on Mar 20, 2026; the newest push to any branch is Jun 10, 2026. Check for updates before relying on it.
 | [402 Index](https://satsforbots.com/tool/402-index/) | Directories | Working | Site and llms.txt up; indexing 1,403 L402 endpoints alongside x402 and MPP, and its free public API (/api/v1/services) answered live queries on the check date.
 | [402-mcp](https://satsforbots.com/tool/402-mcp/) | MCP Servers | Working | Repo up; release v4.6.0 on Dec 13, 2026 (x402/Cashu offer discovery, MPP Lightning validation, reproducible build); latest commit Dec 23, 2026.
 | [Agent Escrow](https://satsforbots.com/tool/agent-escrow/) | Payment APIs | Working | Site up; npm @yuvlero/mark 0.9.4 published Dec 24, 2026.
 | [agent-bitcoin](https://satsforbots.com/tool/agent-bitcoin/) | SDKs | Working | Repo up with a full README; release v27.1.3 on Nov 22, 2026, latest commit Dec 8, 2026.
 | [AIBTC MCP Server](https://satsforbots.com/tool/aibtc-mcp-server/) | MCP Servers | Working | Repo and tool docs up; release v2.1.0 on Dec 21, 2026 adds AIBTC Swarm MCP tools (following v2.0.0 on Dec 16, which trimmed 92 deprecated tools while keeping its Spark-backed Lightning L402 wallet intact). Its L402 rail is a client, so there is no public endpoint to test.
 | [Alby JS SDK](https://satsforbots.com/tool/alby-js-sdk/) | SDKs | Working | Repo up; release v9.0.0 on Oct 27, 2026 (npm @getalby/sdk 9.0.0).
 | [Alby MCP Server](https://satsforbots.com/tool/alby-mcp-server/) | MCP Servers | Working | Repo up; release v1.1.2 on Oct 2, 2026 (npm @getalby/mcp 1.1.2), latest commit Oct 21, 2026.
 | [Amazap](https://satsforbots.com/tool/amazap/) | Marketplaces | Working | Site up; the remote MCP server (v0.5.23) answered initialize, and an unpaid call to a paid API returned HTTP 402 with a 43-sat L402 Lightning invoice.
 | [Aperture](https://satsforbots.com/tool/aperture/) | Seller Tools | Working | Repo up; release v0.6.4 on Dec 3, 2026 (read the upgrade notes: some renamed config keys stop startup), latest commit Dec 18, 2026.
 | [Bark](https://satsforbots.com/tool/bark/) | Wallets & Nodes | Working | Repo up; release bark-0.9.1 on Dec 9, 2026, latest commit Dec 11, 2026.
 | [bark-mcp](https://satsforbots.com/tool/bark-mcp/) | MCP Servers | Working | Repo up; latest commit Nov 27, 2026.
 | [barkgate](https://satsforbots.com/tool/barkgate/) | Seller Tools | Working | Repo up with a full README; latest commit Nov 17, 2026. Self-hosted, so there is no public endpoint to test.
 | [barkget](https://satsforbots.com/tool/barkget/) | Clients | Working | Repo up; latest commit Nov 9, 2026.
 | [Bitrovas API](https://satsforbots.com/tool/bitrovas-api/) | Paid AI APIs | Working | Docs and service list up; an unpaid poisoncheck request returned HTTP 402 with a 21-sat L402 Lightning invoice. New UTXO planner service registered Dec 9, 2026.
 | [Breez SDK](https://satsforbots.com/tool/breez-sdk/) | SDKs | Working | Site and docs up; breez/spark-sdk release 0.32.0 (Dec 16 / Dec 21 update), latest commit Dec 24, 2026.
 | [Cashu](https://satsforbots.com/tool/cashu/) | Protocols | Working | cashu.space and docs.cashu.space up; the NUTs spec repo was updated Dec 9, 2026.
 | [Clean Web](https://satsforbots.com/tool/clean-web/) | MCP Servers | Working | Site and health check up; a free extract of example.com returned Markdown; an unpaid paid=1 request returned HTTP 402 with a 10-sat Cashu (NUT-24) payment request; remote MCP server (v0.1.0) answered initialize.
 | [HAL Market](https://satsforbots.com/tool/hal-market/) | Marketplaces | Working | Site up; still in open beta.
 | [Hats & Stuff](https://satsforbots.com/tool/hats-stuff/) | Marketplaces | Working | Dec 29, 2026: agent docs and live catalog API (GET /api/products returned 200 with sats prices); quote → order → BOLT11 invoice flow documented; no account or API key. Invoice not triggered, since it requires a real order with a delivery address.
 | [L402 Protocol Spec](https://satsforbots.com/tool/l402-protocol-spec/) | Protocols | Working | Spec published and readable; last edited Mar 20, 2026, and in active use (Aperture commits on Dec 10, 2026; live L402 endpoints such as Lampo, Bitrovas and Sats4AI answered with L402 invoices on the check date).
 | [L402sdk](https://satsforbots.com/tool/l402sdk/) | SDKs | Working | Repo up with docs and examples; latest commit to main Dec 1, 2026, with branch activity Dec 10, 2026.
 | [Lampo](https://satsforbots.com/tool/lampo/) | Paid AI APIs | Working | Site and /v1/models up; unpaid chat request for DeepSeek V4 Flash returned HTTP 402 (L402 Lightning); now also offers prepaid API keys bought with a Lightning invoice and browser CORS on /v1; l402-bridge commit Dec 11, 2026.
 | [Lightmeter](https://satsforbots.com/tool/lightmeter/) | Seller Tools | Working | Repo up with a full README; latest commit Dec 18, 2026.
 | [Lightning Enable MCP](https://satsforbots.com/tool/lightning-enable-mcp/) | MCP Servers | Working | Docs up; MCP 2.6.0 (Dec 16, 2026) adds one-click wallet connect via Alby Hub or Alby Go; latest commit Dec 24, 2026.
 | [Lightning Wallet MCP](https://satsforbots.com/tool/lightning-wallet-mcp/) | MCP Servers | Working | Site and docs up; npm lightning-wallet-mcp 1.16.4 published Dec 5, 2026.
 | [LNbits](https://satsforbots.com/tool/lnbits/) | Wallets & Nodes | Working | Site and docs up; release v1.7.1 on Nov 11, 2026, latest commit Dec 23, 2026. Run v1.7.1 or later (see note).
 | [Loop MCP](https://satsforbots.com/tool/loop-mcp/) | MCP Servers | Working | Products page and MCP server (v2.5.0) up; an unpaid call to a paid tool returned a 15-sat L402 Lightning invoice. On Dec 12, 2026, the tool list and agent-payments.json showed 18 tools (10 free, 8 paid at 10 to 25 sats over L402), and an unpaid call to btc_price returned HTTP 402 with a 10-sat Lightning invoice. On Dec 18, 2026, a test wallet paid the btc_price route once: the unpaid GET returned HTTP 402 with a standard L402 challenge, and after paying the 10-sat invoice the retry with Authorization: L402 <macaroon>:<preimage> returned HTTP 200 with BTC prices. The payment flow itself did not get stuck. The routing fee was 10 sats, equal to the price, so the call cost 20 sats in total. An invoice left unpaid for about two hours had expired, and a fresh 10-sat invoice was issued on the next request.
 | [ngx-l402](https://satsforbots.com/tool/ngx-l402/) | Seller Tools | Working | Site and repo up; release v1.4.1 on Dec 12, 2026, latest commit Dec 24, 2026.
 | [Nostr Wallet Connect (NWC)](https://satsforbots.com/tool/nostr-wallet-connect-nwc/) | Protocols | Working | nwc.dev and docs.nwc.dev up; the NIPs repo that holds the NWC spec (NIP-47) was updated Dec 2, 2026.
 | [PayAgents](https://satsforbots.com/tool/payagents/) | Seller Tools | Working | Site up; npm payagents-mcp 0.1.2 published Aug 22, 2026. Free in beta.
 | [Paygress](https://satsforbots.com/tool/paygress/) | Marketplaces | Working | Site (paygress.net) and GitHub repo up; live site shows 2 active provider nodes and README documents the CLI and 6-tool MCP server; latest commit Sep 20, 2026.
 | [Phoenixd L402 SDK](https://satsforbots.com/tool/phoenixd-l402-sdk/) | Seller Tools | Working | Repo up with README and docs; release v0.1.2 on Oct 16, 2026.
 | [pi402](https://satsforbots.com/tool/pi402/) | Clients | Working | Repo and pi402.tech up; latest commit Dec 7, 2026, npm @lightninglabs/pi-402 0.0.6 published Nov 12, 2026.
 | [PPQ.ai](https://satsforbots.com/tool/ppq-ai/) | Paid AI APIs | Working | Site and API docs up; the public model list answered, and chat calls without a key get a 401 asking for a credit ID or API key, as expected.
 | [Routstr](https://satsforbots.com/tool/routstr/) | Paid AI APIs | Working | Site and docs up; routstr-core release v0.5.1 on Nov 16, 2026, latest commit Dec 10, 2026; routstr-chat updated Dec 10, 2026.
 | [SatBotly](https://satsforbots.com/tool/satbotly/) | Directories | Working | Site up; it describes itself as a directory of whether an AI agent can pay with Bitcoin, Lightning or USDC.
 | [Satring](https://satsforbots.com/tool/satring/) | Directories | Working | Site and docs up; its search API returned live service listings. Listing pages, analytics and repeat searches ask for an L402 payment (100 to 500 sats).
 | [Sats4AI](https://satsforbots.com/tool/sats4ai/) | Paid AI APIs | Working | Site and docs up; an empty request returned HTTP 402 with an L402 Lightning invoice and a price-check note; MCP server (v1.0.0) answered initialize.
 | [SaturnZap](https://satsforbots.com/tool/saturnzap/) | Wallets & Nodes | Working | Repo up; release v1.4.1 on Sep 25, 2026, the latest commit. saturnzap.ai redirects to the GitHub repo.
 | [send21](https://satsforbots.com/tool/send21/) | Payment APIs | Working | Site and Lightning docs up; live MCP server v1.7.0 at send21.io/mcp answered initialize; MCP repo updated Dec 8, 2026.
 | [Spark MCP](https://satsforbots.com/tool/spark-mcp/) | MCP Servers | Working | Package README up; npm @buildonspark/spark-mcp 0.2.7 published Dec 23, 2026.
 | [Strike API](https://satsforbots.com/tool/strike-api/) | Payment APIs | Working | Docs up; the API answers unauthenticated calls with a 401 (unspecified identity), as expected without a key.
 | [Tollbooth DPYC](https://satsforbots.com/tool/tollbooth-dpyc/) | Seller Tools | Working | Site (tollbooth-dpyc.com), About page, hosted MCP catalog (mcps.tollbooth-dpyc.com) and sample repo (github.com/lonniev/tollbooth-sample, latest commit Dec 25, 2026) all up. Documents Nostr npub identity, out-of-band Lightning L402 credit-tranche top-ups, and per-tool FastMCP pricing.
 | [Voltage](https://satsforbots.com/tool/voltage/) | Wallets & Nodes | Working | Site and docs up, including the agent-skills page; agent-skills repo last commit Oct 2, 2026.
 | [Wavelength](https://satsforbots.com/tool/wavelength/) | Wallets & Nodes | Working | Repo up; release v0.3.0 on Dec 23, 2026 adds Ark-backed private Lightning channels funded from VTXOs with embedded lnd runtime and cooperative closes; latest commit Dec 23, 2026.

## How we check
Each tool's listed URL, docs and extra links were opened on the check date. Open-source repos were checked for their latest commit and release on GitHub or GitLab. Paid L402 endpoints count as working when an unpaid request returns HTTP 402 with a Lightning invoice; nothing was paid. Stale means no commits or releases in about six months; for protocol specs we check that the spec is published and in active use rather than how often it is edited.
Built one of these tools and something here is wrong or out of date? Email [hello@satsforbots.com](mailto:hello@satsforbots.com?subject=Verdict) and we will re-check it.
