# Verdicts

> A fresh hands-on check of all 39 Lightning tools on satsforbots.com: what works, what is stale and what is down.

Canonical: https://satsforbots.com/verdicts/

## Verdicts
We re-checked every tool on satsforbots.com on Nov 20, 2026. Each one gets one of four verdicts: Working, Thin docs, Stale or Down, with the evidence behind it. A verdict is not a delisting; listings stay up while owners are contacted.

39 tools checked: 36 working, 0 thin docs, 2 stale, 1 down.

## What failed

- [402 AI Agent Tools](https://satsforbots.com/tool/402-ai-agent-tools/): Down The hosted API (api-ia-datos.onrender.com) returns HTTP 503 with a page saying the service was suspended by its owner, first seen Nov 19, 2026 and again Nov 20. The GitHub repo is still up. Owner notified.
- [LangChainBitcoin](https://satsforbots.com/tool/langchainbitcoin/): Stale Repo up, but the latest commit is Jul 3, 2024 and there are no releases. Lightning Labs' L402sdk now ships LangChain bindings.
- [lnget](https://satsforbots.com/tool/lnget/): Stale Repo up, but no commit to main or release since v1.1.0 on Mar 20, 2026 (8 months); open pull requests last updated in July.

## All tools
 | Tool | Category | Verdict | Evidence
 | [402 AI Agent Tools](https://satsforbots.com/tool/402-ai-agent-tools/) | Paid AI APIs | Down | The hosted API (api-ia-datos.onrender.com) returns HTTP 503 with a page saying the service was suspended by its owner, first seen Nov 19, 2026 and again Nov 20. The GitHub repo is still up. Owner notified.
 | [LangChainBitcoin](https://satsforbots.com/tool/langchainbitcoin/) | Frameworks & Skills | Stale | Repo up, but the latest commit is Jul 3, 2024 and there are no releases. Lightning Labs' L402sdk now ships LangChain bindings.
 | [lnget](https://satsforbots.com/tool/lnget/) | Clients | Stale | Repo up, but no commit to main or release since v1.1.0 on Mar 20, 2026 (8 months); open pull requests last updated in July.
 | [402 Index](https://satsforbots.com/tool/402-index/) | Directories | Working | Site up; its public API returned live service listings, repo updated Oct 28, 2026.
 | [402-mcp](https://satsforbots.com/tool/402-mcp/) | MCP Servers | Working | Repo up; release v4.5.1 on Nov 15, 2026, latest commit Nov 19, 2026.
 | [Agent Escrow](https://satsforbots.com/tool/agent-escrow/) | Payment APIs | Working | Site and MCP manifest up; npm @yuvlero/mark 0.4.2 published Nov 20, 2026.
 | [agent-bitcoin](https://satsforbots.com/tool/agent-bitcoin/) | SDKs | Working | Repo up with a full README; latest commit Nov 10, 2026.
 | [Alby JS SDK](https://satsforbots.com/tool/alby-js-sdk/) | SDKs | Working | Repo up; release v9.0.0 on Oct 27, 2026.
 | [Alby MCP Server](https://satsforbots.com/tool/alby-mcp-server/) | MCP Servers | Working | Repo up; release v1.1.2 on Oct 2, 2026, latest commit Oct 21, 2026.
 | [Amazap](https://satsforbots.com/tool/amazap/) | Marketplaces | Working | Site up; the remote MCP server (v0.5.23) answered and listed its priced tools.
 | [Aperture](https://satsforbots.com/tool/aperture/) | Seller Tools | Working | Repo up; release v0.6.0 on Nov 5, 2026, latest commit Nov 13, 2026.
 | [Bark](https://satsforbots.com/tool/bark/) | Wallets & Nodes | Working | Repo up; release bark-0.9.0 on Nov 19, 2026.
 | [bark-mcp](https://satsforbots.com/tool/bark-mcp/) | MCP Servers | Working | Repo up; latest commit Nov 17, 2026.
 | [barkget](https://satsforbots.com/tool/barkget/) | Clients | Working | Repo up; latest commit Nov 9, 2026.
 | [Bitrovas API](https://satsforbots.com/tool/bitrovas-api/) | Paid AI APIs | Working | Docs up; unpaid requests returned HTTP 402 with an L402 Lightning invoice (21 and 100 sats).
 | [Breez SDK](https://satsforbots.com/tool/breez-sdk/) | SDKs | Working | Site and docs up; breez/spark-sdk release 0.28.6 on Nov 18, 2026.
 | [Cashu](https://satsforbots.com/tool/cashu/) | Protocols | Working | cashu.space and docs.cashu.space up; the NUTs spec repo was updated Nov 19, 2026.
 | [HAL Market](https://satsforbots.com/tool/hal-market/) | Marketplaces | Working | Site, docs and service directory up; open beta.
 | [L402 Protocol Spec](https://satsforbots.com/tool/l402-protocol-spec/) | Protocols | Working | Spec published and readable; last edited Mar 20, 2026, and in active use (Aperture v0.6.0 shipped Nov 5, 2026).
 | [L402sdk](https://satsforbots.com/tool/l402sdk/) | SDKs | Working | Repo up with docs and examples; latest commit to main Oct 29, 2026.
 | [Lightmeter](https://satsforbots.com/tool/lightmeter/) | Seller Tools | Working | Repo up with a full README; latest commit Nov 5, 2026.
 | [Lightning Agent Tools](https://satsforbots.com/tool/lightning-agent-tools/) | Frameworks & Skills | Working | Repo and README up; latest commit May 29, 2026, latest release v0.2.5 (Feb 11, 2026).
 | [Lightning Enable MCP](https://satsforbots.com/tool/lightning-enable-mcp/) | MCP Servers | Working | Docs up; the public test endpoint returned HTTP 402 with an L402 Lightning invoice, MCP repo updated Nov 14, 2026.
 | [Lightning Wallet MCP](https://satsforbots.com/tool/lightning-wallet-mcp/) | MCP Servers | Working | Site and docs up; npm lightning-wallet-mcp 1.15.0 published Nov 16, 2026.
 | [LNbits](https://satsforbots.com/tool/lnbits/) | Wallets & Nodes | Working | Site and docs up; release v1.7.1 on Nov 11, 2026, commits on Nov 20, 2026. Run v1.7.1 or later (see note).
 | [Nostr Wallet Connect (NWC)](https://satsforbots.com/tool/nostr-wallet-connect-nwc/) | Protocols | Working | nwc.dev and docs.nwc.dev up; the NIPs repo that holds the NWC spec (NIP-47) was updated Nov 16, 2026.
 | [PayAgents](https://satsforbots.com/tool/payagents/) | Seller Tools | Working | Site, docs, app and demo up; npm payagents-mcp 0.1.2 published Aug 22, 2026. Free in beta.
 | [Phoenixd L402 SDK](https://satsforbots.com/tool/phoenixd-l402-sdk/) | Seller Tools | Working | Repo up with README and docs; release v0.1.2 on Oct 16, 2026.
 | [pi402](https://satsforbots.com/tool/pi402/) | Clients | Working | Repo and pi402.tech up; latest commit Nov 12, 2026.
 | [PPQ.ai](https://satsforbots.com/tool/ppq-ai/) | Paid AI APIs | Working | Site and API docs up; the API answers and asks for a credit ID or key.
 | [Routstr](https://satsforbots.com/tool/routstr/) | Paid AI APIs | Working | Site, docs and chat up; routstr-core release v0.5.1 on Nov 16, 2026.
 | [SatBotly](https://satsforbots.com/tool/satbotly/) | Directories | Working | Site up with L402, Cashu, wallet and MCP sections.
 | [Satring](https://satsforbots.com/tool/satring/) | Directories | Working | Site and docs up; its public API returned live service listings.
 | [Sats4AI](https://satsforbots.com/tool/sats4ai/) | Paid AI APIs | Working | Site and docs up; an empty request returned HTTP 402 with an L402 Lightning invoice.
 | [SaturnZap](https://satsforbots.com/tool/saturnzap/) | Wallets & Nodes | Working | Repo up; release v1.4.1 on Sep 25, 2026; docs site saturnzap.ai up.
 | [Spark MCP](https://satsforbots.com/tool/spark-mcp/) | MCP Servers | Working | Package README up; latest change to the spark-mcp package Aug 24, 2026, Spark repo updated Nov 4, 2026.
 | [Strike API](https://satsforbots.com/tool/strike-api/) | Payment APIs | Working | Docs up; the API answers unauthenticated calls with a 401 asking for a key, as expected.
 | [Voltage](https://satsforbots.com/tool/voltage/) | Wallets & Nodes | Working | Site and docs up, including the agent-skills page; agent-skills repo updated Oct 2, 2026.
 | [Wavelength](https://satsforbots.com/tool/wavelength/) | Wallets & Nodes | Working | Repo and site up; release v0.2.1 on Oct 31, 2026, latest commit Nov 18, 2026. Alpha on mainnet.

## How we check
Each tool's listed URL, docs and extra links were opened on the check date. Open-source repos were checked for their latest commit and release on GitHub or GitLab. Paid L402 endpoints count as working when an unpaid request returns HTTP 402 with a Lightning invoice; nothing was paid. Stale means no commits or releases in about six months; for protocol specs we check that the spec is published and in active use rather than how often it is edited.
Built one of these tools and something here is wrong or out of date? Email [hello@satsforbots.com](mailto:hello@satsforbots.com?subject=Verdict) and we will re-check it.
