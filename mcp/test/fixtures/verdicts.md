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
 | [LangChainBitcoin](https://satsforbots.com/tool/langchainbitcoin/) | Frameworks & Skills | Stale | Repo up, but the latest commit is Jul 3, 2024 and there are no releases. Lightning Labs' L402sdk now ships LangChain bindings.
 | [Lightning Agent Tools](https://satsforbots.com/tool/lightning-agent-tools/) | Frameworks & Skills | Stale | Repo and README up, but the latest commit is still May 29, 2026 (more than six months ago) and the latest release is v0.2.5 (Feb 11, 2026). Still usable; check for updates before relying on it.
 | [Alby MCP Server](https://satsforbots.com/tool/alby-mcp-server/) | MCP Servers | Working | Repo up; release v1.1.2 on Oct 2, 2026 (npm @getalby/mcp 1.1.2), latest commit Oct 21, 2026.
 | [Cashu](https://satsforbots.com/tool/cashu/) | Protocols | Working | cashu.space and docs.cashu.space up; the NUTs spec repo was updated Dec 9, 2026.
 | [L402 Protocol Spec](https://satsforbots.com/tool/l402-protocol-spec/) | Protocols | Working | Spec published and readable; last edited Mar 20, 2026, and in active use (Aperture commits on Dec 10, 2026; live L402 endpoints such as Lampo, Bitrovas and Sats4AI answered with L402 invoices on the check date).
 | [Lightning Wallet MCP](https://satsforbots.com/tool/lightning-wallet-mcp/) | MCP Servers | Working | Site and docs up; npm lightning-wallet-mcp 1.16.4 published Dec 5, 2026.
 | [Sats4AI](https://satsforbots.com/tool/sats4ai/) | Paid AI APIs | Working | Site and docs up; an empty request returned HTTP 402 with an L402 Lightning invoice and a price-check note; MCP server (v1.0.0) answered initialize.
