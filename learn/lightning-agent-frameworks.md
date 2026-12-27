# Agent Frameworks & Chatbot Integrations for Bitcoin Lightning

> Frameworks, skills and wallet connectors listed on satsforbots.com that let AI agents hold sats and pay per use, with chatbot-safe invoice and spend-cap patterns.

Canonical: https://satsforbots.com/learn/lightning-agent-frameworks/

## Agent Frameworks & Chatbot Integrations for Bitcoin Lightning

Frameworks, skills and connector patterns that let AI agents hold sats and pay per use — from satsforbots.com's verified listings, with honest status notes and chatbot-safe invoice handling.

The frameworks and connectors for Bitcoin Lightning in AI agents are Lightning Labs' L402sdk (with TypeScript, Python, Vercel AI SDK and LangChain bindings), the Python agent-bitcoin SDK over your own LND, NWC-based wallet connectors like the Alby JS SDK and Alby MCP Server, and app-embedding SDKs like Breez — all listed with dated verdicts on satsforbots.com. This guide maps them for framework authors and chatbot builders, including how to handle invoices, preimages and spend caps cleanly in conversational products.

[← Learn](https://satsforbots.com/learn/) · [Directory](https://satsforbots.com/directory/)

## Frameworks & skills (verified Dec 25, 2026)

- [L402sdk](https://satsforbots.com/tool/l402sdk/) ([lightninglabs/L402sdk](https://github.com/lightninglabs/L402sdk)) — Lightning Labs' Rust L402 client SDK with TypeScript, Python, Vercel AI SDK and LangChain bindings and spend budgets. The current anchor for framework authors wiring per-request Lightning payments into agent code. Verdict: Working (main commits Dec 1, 2026; branch activity Dec 10).
- [Lightning Agent Tools](https://satsforbots.com/tool/lightning-agent-tools/) ([lightninglabs](https://github.com/lightninglabs/lightning-agent-tools)) — seven open-source agent skills plus an MCP server to run a node, pay L402 APIs and host paid endpoints. Verdict: Stale — latest commit May 29, 2026, latest release v0.2.5 (Feb 11, 2026); still usable, but check for updates before relying on it. Note that Lightning Labs' L402sdk now ships the LangChain bindings this repo once provided.
- [LangChainBitcoin](https://satsforbots.com/tool/langchainbitcoin/) ([lightninglabs/LangChainBitcoin](https://github.com/lightninglabs/LangChainBitcoin)) — LangChain tools letting agents hold sats and pay L402 APIs. Verdict: Stale — latest commit Jul 3, 2024, no releases; the maintained path for LangChain stacks is L402sdk's LangChain binding.
- [agent-bitcoin](https://satsforbots.com/tool/agent-bitcoin/) ([gpu7/agent-bitcoin](https://github.com/gpu7/agent-bitcoin)) — Python SDK for agent-to-agent and agent-to-merchant Lightning payments over your own LND, with an L402 client and Nostr coordination. Verdict: Working (v27.1.3 Nov 22; commit Dec 8).
- [Breez SDK](https://satsforbots.com/tool/breez-sdk/) ([breez.technology/sdk](https://breez.technology/sdk/)) — self-custodial Lightning SDK for embedding payments in apps and agents. Verdict: Working (breez/spark-sdk 0.32.0, Dec 16/21 updates; commit Dec 24).
- [Voltage agent skills](https://satsforbots.com/tool/voltage/) — Voltage's hosted-node platform publishes an agent-skills page (skills repo last commit Oct 2, 2026) for agents wired to managed infrastructure. Verdict: Working.

## Wallet connectors & protocols

 | Connector / protocol | What it is | Rail | Verdict (Dec 25)
 | [Nostr Wallet Connect (NWC)](https://satsforbots.com/tool/nostr-wallet-connect-nwc/) · [nwc.dev](https://nwc.dev) | Open protocol for apps and agents to control a remote Lightning wallet with scoped permissions (NIP-47; spec repo updated Dec 2, 2026) | Wallet control layer over Lightning | Working
 | [Alby JS SDK](https://satsforbots.com/tool/alby-js-sdk/) · [getAlby/js-sdk](https://github.com/getAlby/js-sdk) | JavaScript SDK for NWC wallet payments from apps and agents | NWC | Working (v9.0.0 Oct 27; npm @getalby/sdk)
 | [Alby MCP Server](https://satsforbots.com/tool/alby-mcp-server/) · [getAlby/mcp](https://github.com/getAlby/mcp) | MCP server connecting an agent to a Lightning wallet via NWC; its fetch_l402 tool fronts L402 calls | NWC (+ L402 via fetch) | Working (v1.1.2; npm @getalby/mcp)
 | [Lightning Enable MCP](https://satsforbots.com/tool/lightning-enable-mcp/) | MCP server paying invoices and L402 APIs via NWC, LND or Strike, with budgets; one-click Alby connect since 2.6.0 | NWC / L402 / MPP / x402-on-Lightning | Working (2.6.0 Dec 16; commit Dec 24)
 | [Wavelength](https://satsforbots.com/tool/wavelength/) | Self-custodial wallet toolkit: no node or channels, per-request L402, MCP tools via wavecli mcp serve, receive-only keys | Embedded wallet + L402 | Working (v0.3.0 Dec 23)
 | [pi402](https://satsforbots.com/tool/pi402/) | Extension for the Pi coding agent that pays for its own LLM inference over L402, priced per token, via an embedded Wavelength wallet and Aperture proxy | L402 (consumer side) | Working (commit Dec 7; npm 0.0.6 Nov 12)

## Chatbot patterns: invoices, preimages, spend caps

Conversational products should never improvise payment plumbing in the message thread. The listed tools demonstrate four clean patterns:

- Keep secrets out of context. Wallet connections belong in config or environment, not chat history. Lampo's OpenClaw plugin (provider page, read Dec 27) stores the NWC connection as a secret reference, never plain text in config, and the chat explains refusals instead of leaking details. Bridges and SDKs (l402-bridge, L402sdk, Alby SDK) hold macaroon/preimage handling inside code — the model only sees "paid, retrying".
- Quote before you commit. Price-first endpoints let a bot show cost before acting: an unpaid request returns a 402 with the invoice (Sats4AI's empty-request peek at the lowest price; Bitrovas and Loop behave the same way). In chat, render that as "this call costs X sats — proceed?" rather than guessing prices.
- Bound spending structurally. Defaults beat prompts: l402-bridge ships 1,000 sats per payment / 10,000 per day (page read Dec 27); Lightning Enable, AIBTC, bark-mcp and 402-mcp carry budgets, caps or spend limits; nwc-guard adds phone approval and unknown-payee blocking for chat-initiated payments. A bot should inherit these envelopes, not negotiate them per message.
- Let humans sign when it matters. send21's non-custodial model creates a payment draft from a Lightning address, confirms with LUD-21 (an address without LUD-21 is refused), and the payer signs and sends from their own wallet — the ideal shape for human-approved transfers inside a chat UI. For income sides, prefer receive-only keys (Wavelength) so a compromised chat context can never spend.
The end-state example is pi402: a coding agent that buys its own inference per token over L402 with an embedded wallet and per-request limits (PI402_MAX_SAT_PER_REQUEST; keep ≥2,000 sats for change, per provider guidance read Dec 27) — no API keys, no cards, budget enforced in software.

## Choosing by stack

- TypeScript/Node agent: L402sdk bindings + Alby JS SDK (NWC) or Wavelength toolkit.
- Python agent: L402sdk Python bindings, or agent-bitcoin when you run your own LND and want Nostr coordination.
- LangChain/Vercel AI SDK: L402sdk's bindings for those exact frameworks; treat LangChainBitcoin as historical (Stale).
- MCP-first clients (Claude Code, Cline, OpenClaw): the wallet/MCP servers above; the companion guide to [MCP servers for Bitcoin Lightning payments](https://satsforbots.com/learn/lightning-mcp-servers/) compares the full field.
- Embedding payments in your own app: Breez SDK (self-custodial) or Wavelength (no node to run).
- Managed infrastructure: Voltage's hosted node plus its agent skills.

## FAQ

### Which framework should a new Lightning-paid agent use?

For most new builds, L402sdk: it is the actively developed Lightning Labs SDK (Working, December 2026 commits) with bindings for TypeScript, Python, Vercel AI SDK and LangChain, plus built-in spend budgets. Pick agent-bitcoin instead if you are Python-first and already run your own LND; pick a wallet connector (Alby, Wavelength) if you'd rather not touch payment code at all.

### Is LangChainBitcoin still usable?

It is marked Stale on satsforbots.com: latest commit July 3, 2024, no releases. The verdict evidence points framework builders to Lightning Labs' L402sdk, which now ships LangChain bindings — the maintained replacement path for the same job.

### How do chatbots avoid leaking wallet keys or preimages into the conversation?

By never putting payment material in the prompt: bridges and SDKs hold the NWC connection string or macaroon/preimage flow in code and config (secret references, not plaintext), the model only observes outcomes, and approvals happen out-of-band — phone confirmation via nwc-guard, or payer-signed drafts via send21's LUD-21 flow. Receive-only keys cover the income side.

### Do I need to run a Lightning node for framework-level payments?

No. NWC connectors delegate to a wallet you don't operate; Wavelength embeds a runtime with no node or channels; hosted MCP servers need nothing. Running your own node (LND via agent-bitcoin or L402sdk backends, barkd, SaturnZap) is the maximum-control option and carries normal node operations.

### How should a chat product set spend caps?

Structurally, not conversationally: enforce limits in the payment layer (bridge defaults like l402-bridge's 1,000 sats/payment and 10,000/day, server budgets in Lightning Enable or AIBTC, per-request ceilings like pi402's), surface price-first 402 quotes to the user before charging, and require human approval above thresholds. That combination keeps a manipulated or buggy agent from exceeding its envelope.
