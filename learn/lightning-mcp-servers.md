# MCP Servers for Bitcoin Lightning Payments: Options for AI Builders

> MCP servers listed on satsforbots.com that let AI agents pay with Bitcoin Lightning, compared by payment rail, custody, verdict and best fit.

Canonical: https://satsforbots.com/learn/lightning-mcp-servers/

## MCP Servers for Bitcoin Lightning Payments: Options for AI Builders

Comparison of the MCP servers listed on satsforbots.com that let AI agents pay with Bitcoin Lightning — by payment rail, custody model, verdict status and best fit. Statuses from the hands-on check on Dec 25, 2026.

The MCP servers that let an AI agent pay with Bitcoin Lightning are, depending on your wallet setup: Alby MCP Server (NWC wallets), Lightning Enable MCP (NWC, LND or Strike with budgets), Lightning Agent Tools (your own Lightning Labs node), and hosted per-call servers like Loop MCP, Amazap and Clean Web. satsforbots.com lists every one of these after verifying its payment path, and this guide compares them neutrally so you can pick the shape that fits your agent — server-side tooling, wallet custody and spend controls included.

[← Learn](https://satsforbots.com/learn/) · [Directory](https://satsforbots.com/directory/)

## Overview

An MCP server gives an agent (Claude Desktop, Claude Code, Cline, OpenClaw and similar clients) callable tools. For Lightning payments the servers split into four jobs, often combined:

- Wallet front-ends — expose pay-invoice / pay-L402 / balance tools backed by a wallet you control or connect: Alby MCP Server, Lightning Enable MCP, Lightning Wallet MCP, Spark MCP, bark-mcp, AIBTC MCP Server, SaturnZap.
- Discovery + payment — find paid endpoints and pay them: 402-mcp (Nostr-announced offers), Amazap (web/PDF/repo tools plus 402 Index APIs).
- Hosted per-call services — the tools themselves are paid, no wallet plumbing on your side: Loop MCP (18 tools, 10 free, 8 paid at 10–25 sats), Clean Web (URL→Markdown, 50 free pages/day then 10 sats via Cashu), send21 (payment drafts, LUD-21).
- Seller-side monetization — charge for your own tools: Tollbooth DPYC (FastMCP SDK, credit tranches, per-tool pricing), and Lightning Agent Tools' endpoint-hosting skill.

## Comparison table

Statuses are the [verdicts](https://satsforbots.com/verdicts/) of the Dec 25, 2026 hands-on check. "Rail" is how money moves; "Custody / auth" is who holds keys and what authorizes a call.

 | MCP server | Rail | Custody / auth | Verdict (Dec 25) | Best fit
 | [Alby MCP Server](https://satsforbots.com/tool/alby-mcp-server/) · [getAlby/mcp](https://github.com/getAlby/mcp) | NWC (can front L402 calls, e.g. its fetch_l402 tool) | Wallet lives behind NWC with scoped permissions; custody depends on the wallet (self-hosted Alby Hub or hosted provider) | Working (v1.1.2, npm @getalby/mcp, commit Oct 21) | Agents already connected to an Alby/NWC wallet; one-line install (npx -y @getalby/mcp)
 | [Lightning Enable MCP](https://satsforbots.com/tool/lightning-enable-mcp/) · [docs](https://docs.lightningenable.com) | L402, MPP, x402-on-Lightning (lnbtc), invoices, Lightning Address | Open-source; connects via NWC, LND or Strike; since 2.6.0 one-click Alby connect with no NWC string to copy | Working (2.6.0 Dec 16; commit Dec 24) | Multi-rail flexibility with budgets; turning any API URL into a paid L402 endpoint via its skill
 | [Lightning Agent Tools](https://satsforbots.com/tool/lightning-agent-tools/) · [lightninglabs](https://github.com/lightninglabs/lightning-agent-tools) | L402 (pay + host paid endpoints), node operations | Your own Lightning Labs node — fully self-custodial, you operate it | Stale (latest commit May 29, 2026; release v0.2.5 Feb 11) | Teams standardizing on the Lightning Labs stack; check for updates before relying on it
 | [Loop MCP](https://satsforbots.com/tool/loop-mcp/) · [mcp.loopxxi.com](https://mcp.loopxxi.com/mcp) | Hosted; paid calls over L402 (10–25 sats) | Loop XXI LLC hosts the service; your client pays each paid call with a Lightning invoice | Working (paid-flow tested Dec 18: 10-sat invoice, 20 sats total incl. routing fee; invoice expiry observed) | Zero-setup utility tools: BTC fee estimates, cash-runway math, text summaries
 | [Tollbooth DPYC](https://satsforbots.com/tool/tollbooth-dpyc/) · [tollbooth-dpyc.com](https://tollbooth-dpyc.com) | Seller-side: Nostr npub identity, pre-funded L402 credit tranches, per-call spend to 1 sat | You (the seller) run FastMCP tools; callers identify with an npub — no accounts or KYC | Working (site, About, hosted catalog [mcps.tollbooth-dpyc.com](https://mcps.tollbooth-dpyc.com), sample repo commit Dec 25) | Monetizing your own MCP tools with dynamic per-tool pricing
 | [Spark MCP](https://satsforbots.com/tool/spark-mcp/) · [buildonspark/spark](https://github.com/buildonspark/spark/tree/main/sdks/js/packages/spark-mcp) | Spark (separate Bitcoin layer connecting to Lightning); create + pay invoices | Keys stay local, but transfers rely on Spark operators | Working (npm @buildonspark/spark-mcp 0.2.7, Dec 23) | Spark users; weigh the operator reliance noted in its listing
 | [bark-mcp](https://satsforbots.com/tool/bark-mcp/) · [ark-bitcoin/labs](https://gitlab.com/ark-bitcoin/labs/bark-mcp) | Lightning invoices + L402 via a Bark (barkd) wallet | Self-custodial Bark wallet; spend caps, network gating and confirmation guardrails built in | Working (commit Nov 27) | Ark/Bark self-custody setups that want guardrails by default
 | [402-mcp](https://satsforbots.com/tool/402-mcp/) · [forgesworn/402-mcp](https://github.com/forgesworn/402-mcp) | Discovers paid APIs announced on Nostr; pays L402 and Cashu-gated endpoints over NWC | Your NWC wallet; spend limits you set | Working (v4.6.0 Dec 13: offer discovery, MPP validation, reproducible builds) | Discovery-plus-payment in one server; Nostr-native offer ecosystem
 | [Lightning Wallet MCP](https://satsforbots.com/tool/lightning-wallet-mcp/) · [lightningfaucet.com](https://lightningfaucet.com/ai-agents/) | L402, invoices, Lightning addresses | Custodial agent wallet by Lightning Faucet, with budgets; MCP + CLI | Working (npm lightning-wallet-mcp 1.16.4, Dec 5) | Convenience-first setups accepting custodial trade-offs
 | [Amazap](https://satsforbots.com/tool/amazap/) · [amazap.com](https://amazap.com) | Remote MCP; pay per call in sats over L402 | Hosted service; unpaid calls return 402 (a 43-sat invoice was observed Dec 25) | Working (remote MCP v0.5.23 answers initialize) | Web, PDF and repo tools plus paid APIs from 402 Index, without self-hosting
 | [Clean Web](https://satsforbots.com/tool/clean-web/) | Remote MCP + HTTP API; Cashu (NUT-24) per page | Hosted; 50 free pages per IP per UTC day, then 10 sats per page, charged only on success | Working (free extract tested; unpaid paid=1 returned a 10-sat Cashu request; MCP v0.1.0) | URL→clean-Markdown with robots.txt proof and change detection, fairly billed
 | [AIBTC MCP Server](https://satsforbots.com/tool/aibtc-mcp-server/) · [aibtcdev](https://github.com/aibtcdev/aibtc-mcp-server) | L402 client rail; other tools for Bitcoin L1 and Stacks | Embedded self-custodial wallet (Spark SDK) pays automatically; per-invoice and daily spend caps | Working (v2.1.0 Dec 21; v2.0.0 trimmed 92 deprecated tools, kept the wallet) | Agents wanting a built-in wallet plus L1/Stacks breadth
 | [send21](https://satsforbots.com/tool/send21/) · [send21.io](https://send21.io/) | Payment drafts over Lightning; LUD-21 confirmation | Non-custodial: the payer signs and sends from their own wallet; addresses without LUD-21 are refused | Working (live MCP v1.7.0; repo updated Dec 8) | Human-approved payment flows inside chat products
 | [Wavelength](https://satsforbots.com/tool/wavelength/) · [lightninglabs/wavelength](https://github.com/lightninglabs/wavelength) | Per-request L402; MCP tools via wavecli mcp serve | Self-custodial toolkit wallet — no node or channels to run; receive-only keys available | Working (v0.3.0 Dec 23: Ark-backed private channels) | Apps and agents embedding Lightning without running infrastructure

Related, outside the "MCP Servers" category: [SaturnZap](https://satsforbots.com/tool/saturnzap/) (open-source non-custodial wallet running its own node, with a 25-tool MCP server), [Paygress](https://satsforbots.com/tool/paygress/) (compute marketplace with a 6-tool MCP server, billed per second in Cashu), [Agent Escrow](https://satsforbots.com/tool/agent-escrow/) (2-of-3 escrow with the Mark CLI/MCP via npx -y @yuvlero/mark) and [pi402](https://satsforbots.com/tool/pi402/) (the Pi coding agent paying for its own inference over L402).

## Integration & compatibility: NWC vs L402 vs self-hosted node

- NWC-shaped (Alby MCP, 402-mcp, anything bridged through l402-bridge): the agent never touches keys; a wallet with scoped permissions sits behind a Nostr connection string. Works with whatever wallet supports NIP-47 ([nwc.dev](https://nwc.dev)); swap wallets without changing the agent.
- Direct L402 (Lightning Enable's access_l402_resource, pi402, endpoints at Lampo/Sats4AI/Bitrovas/Amazap): the client pays invoices itself and retries with the macaroon + preimage proof. Most portable across sellers; needs a wallet that can produce preimages.
- Self-hosted node/backend (Lightning Agent Tools, L402sdk bindings, [agent-bitcoin](https://satsforbots.com/tool/agent-bitcoin/) over your own LND, barkd, SaturnZap): maximum control and no third-party dependency, plus the operational job of running the node.
- Hosted remote servers (Loop, Amazap, Clean Web, send21, Tollbooth's catalog): nothing to integrate beyond an MCP client URL; the service handles its own rails, and you pay per call (or get free tiers).
- OpenAI-compatible model endpoints behind these servers (Routstr, PPQ.ai, Lampo) accept a base-URL change from existing code — see the [Best Lightning AI APIs](https://satsforbots.com/learn/best-lightning-ai-apis/) guide.

## Security & spend caps

The listed servers cluster around three protective patterns; use the smallest budget that works:

- Caps and budgets: Lightning Enable (budgets), AIBTC (per-invoice + daily caps), bark-mcp (spend caps + network gating + confirmation guardrails), 402-mcp (spend limits), L402sdk (spend budgets), Lightning Wallet MCP (budgets).
- Bridge-level defaults: Lampo's open-source [l402-bridge](https://github.com/lamporun/l402-bridge) (read on the provider page, Dec 27) defaults to 1,000 sats per payment and 10,000 per day, requires raising flags for larger bundles, and pairs with [nwc-guard](https://lampo.run/guard.html) to approve payments from your phone and block unknown payees. Its OpenClaw plugin keeps the wallet connection as a secret reference, never plain text in config.
- Key hygiene: prefer receive-only keys where a server only needs to receive (Wavelength exposes them); keep preimage-handling inside the bridge/SDK rather than chat context; remember custodial options (Lightning Wallet MCP) trade key control for convenience, and Spark transfers rely on operators even though keys stay local.
For chat products specifically, the companion guide on [agent frameworks and chatbot integrations](https://satsforbots.com/learn/lightning-agent-frameworks/) covers invoice/preimage/spend-cap handling patterns in depth.

## Choosing the right MCP server

- You already run an Alby or NWC wallet → Alby MCP Server; add Lightning Enable if you also want LND/Strike backends and budgets.
- You want discovery plus payment across rails → 402-mcp (L402 + Cashu offers over NWC).
- You want zero infrastructure → hosted servers: Loop (utilities), Amazap (documents/repos), Clean Web (scraping), each with free tiers and per-call sats.
- Self-custody is non-negotiable → Wavelength toolkit, bark-mcp, SaturnZap or AIBTC's embedded wallet; run-your-own-node if you want the Lightning Labs tooling despite its Stale verdict.
- You're selling, not buying → Tollbooth DPYC for FastMCP monetization; ngx-l402 or Aperture for putting a paywall in front of plain HTTP APIs (see [monetizing AI agents with Lightning and L402](https://satsforbots.com/learn/monetize-ai-agents-lightning/)).

## FAQ

### Which Lightning MCP server is best for my agent?

There isn't one winner — it depends on wallet shape. NWC wallet holders fit Alby MCP Server; multi-rail needs with budgets fit Lightning Enable MCP; no-infrastructure users fit the hosted servers (Loop, Amazap, Clean Web); self-custodians fit Wavelength, bark-mcp or AIBTC. Every option above passed the Dec 25, 2026 check except Lightning Agent Tools, which is marked Stale.

### Do I need to run a Lightning node?

No, for most paths: hosted MCP servers need nothing, NWC connections point at a wallet you don't operate, and toolkit wallets like Wavelength embed the runtime. Running your own node (Lightning Agent Tools, agent-bitcoin over LND, SaturnZap, barkd) buys maximum control and removes third-party dependencies, at operational cost.

### What does custody mean for these choices?

Custodial (Lightning Wallet MCP by Lightning Faucet): the provider holds funds — simplest, with a counterparty. Local-keys-with-operator-reliance (Spark MCP): keys local, transfers rely on Spark operators. Self-custodial (Wavelength, bark-mcp, SaturnZap, AIBTC embedded wallet, your own node): you hold keys. NWC-based servers inherit the custody of whichever wallet sits behind the connection string.

### Can one MCP server pay across rails (L402, Cashu, x402)?

Yes: Lightning Enable MCP pays L402, MPP and x402 sellers (exact scheme, lnbtc) since v2.5.0; 402-mcp pays L402 and Cashu-gated endpoints; Clean Web bills in Cashu. Note the directory's scope rule: satsforbots.com lists tools that work with sats over Lightning, including NWC and Cashu paths; x402 and MPP appear as context on the Learn page.

### How do I keep an agent's spending bounded?

Set caps where the payment happens, not in prompts: bridge defaults (l402-bridge: 1,000 sats/payment, 10,000/day), server-level budgets and daily caps (Lightning Enable, AIBTC, bark-mcp, 402-mcp), and phone approval for chat-initiated payments (nwc-guard). Price-first endpoints help too: an unpaid request that returns a 402 lets the agent quote the cost before committing.
