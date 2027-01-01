# Launch log

> Directory and weekly newsletter for AI agents that pay with Bitcoin Lightning.

Canonical: https://satsforbots.com/launches/

## Launch log
Notable releases in Bitcoin x AI agents, newest first.

Sponsor slot · Presented by
This space is available. Reach builders who are wiring Bitcoin payments into AI agents.
[Sponsor this slot with sats →](https://satsforbots.com/sponsor/)
Jan 1, 2027: [Wayvend](https://satsforbots.com/tool/wayvend/) is now listed on satsforbots.com: PayAgents' free WooCommerce plugin that lets AI agents discover products and check out over Lightning L402. [Repo](https://github.com/WPPlugins/wayvend-for-woocommerce)

Jan 1, 2027: [mcp-open-access](https://satsforbots.com/tool/mcp-open-access/) is now listed on satsforbots.com: open-source Rust middleware by alexandre-k that adds optional Lightning payments to MCP servers through BTCPay Server or phoenixd. [Repo](https://github.com/alexandre-k/mcp-open-access)

Dec 31, 2026: satsforbots.com now shows verification receipts from keel.bot, a sister project, on tool listings.

Dec 30, 2026: satsforbots.com launched a free, read-only [MCP server](https://github.com/gpvansat/satsforbots/tree/main/mcp) for searching the directory and reading tool verdicts, published to the official MCP Registry as com.satsforbots/directory.

Dec 29, 2026: [Hats & Stuff](https://satsforbots.com/tool/hats-stuff/) is now listed on satsforbots.com: a shop where AI agents can order made-to-order embroidered bitcoin hats and clothing by paying a plain Lightning invoice, with no account or API key. [Site](https://hatsandstuff.com/agents)

Dec 25, 2026: [Tollbooth DPYC](https://satsforbots.com/tool/tollbooth-dpyc/) is now listed on satsforbots.com: an open-source Python FastMCP monetization SDK and protocol where agents or patrons use a Nostr npub (no email or KYC), pre-fund credit tranches via out-of-band Lightning L402 invoices, and spend call-by-call down to 1 sat. [Site](https://tollbooth-dpyc.com)

Dec 23, 2026: Lightning Labs ships [Wavelength](https://satsforbots.com/tool/wavelength/) v0.3.0 with Ark-backed Lightning channels: open a private Lightning channel directly from an Ark VTXO balance, pay and receive over the same channel, and close cooperatively without an on-chain transaction. [Release](https://github.com/lightninglabs/wavelength/releases/tag/v0.3.0)

Dec 21, 2026: [AIBTC MCP Server](https://satsforbots.com/tool/aibtc-mcp-server/) v2.1.0 adds AIBTC Swarm MCP tools, following v2.0.0's tool cleanup. [Release](https://github.com/aibtcdev/aibtc-mcp-server/releases/tag/mcp-server-v2.1.0)

Dec 18, 2026: Lightning Labs releases LND v0.22.0-beta ("Security and Usability in a Post-AI World") with security fixes, BOLT 12 receive for subscriptions and recurring payments, and faster light-client sync. [Release](https://github.com/lightningnetwork/lnd/releases/tag/v0.22.0-beta)

Dec 18, 2026: [Paygress](https://satsforbots.com/tool/paygress/) is now listed on satsforbots.com: a decentralized bare-metal cloud compute marketplace billed per second with Cashu ecash and Lightning over Nostr, with no accounts or KYC, plus a CLI and a 6-tool MCP server for agents. [Repo](https://github.com/DhananjayPurohit/Paygress)

Dec 16, 2026: [Lightning Enable MCP](https://satsforbots.com/tool/lightning-enable-mcp/) 2.6.0 ships one-click wallet connect in .NET and Python: the agent calls setup_wallet(action="connect"), and you approve it in Alby Hub or Alby Go with a wallet-enforced daily budget, so no NWC string goes into chat or config files. [Docs](https://docs.lightningenable.com/products/agentic-commerce/mcp-wallet-setup)

Dec 16, 2026: [Breez SDK](https://satsforbots.com/tool/breez-sdk/) 0.32.0 ships BOLT11 description hash support for apps serving their own LNURL-pay endpoints, a Flutter package on uniffi-dart, and Mt Pelerin bitcoin purchases. [Release](https://github.com/breez/spark-sdk/releases/tag/0.32.0)

Dec 16, 2026: [AIBTC MCP Server](https://satsforbots.com/tool/aibtc-mcp-server/) v2.0.0 trims 92 dead or deprecated tools (390 down to 298) while keeping its embedded Spark-backed Lightning L402 wallet intact. [Release](https://github.com/aibtcdev/aibtc-mcp-server/releases/tag/mcp-server-v2.0.0)

Dec 13, 2026: [402-mcp](https://satsforbots.com/tool/402-mcp/) v4.6.0 adds discovery for x402 and Cashu offers, validates MPP Lightning charges, and ships reproducible builds verified across two CI runners. [Release](https://github.com/forgesworn/402-mcp/releases/tag/v4.6.0)

Dec 11, 2026: [AIBTC MCP Server](https://satsforbots.com/tool/aibtc-mcp-server/) is now listed on satsforbots.com: AIBTC's open-source MCP server, whose embedded self-custodial Lightning wallet (Spark SDK) pays L402 invoices automatically, with spend caps. v1.83.0 (Dec 4) lets one wallet_unlock open the Lightning wallet and quotes L402 prices before paying. [Tool docs](https://github.com/aibtcdev/aibtc-mcp-server/blob/main/docs/TOOLS.md)

Dec 5, 2026: [Lightning Enable MCP](https://satsforbots.com/tool/lightning-enable-mcp/) 2.5.0: its access_l402_resource tool now also pays x402 sellers (v2, exact scheme, lnbtc) over Bitcoin Lightning, alongside L402 and MPP, using whichever protocol the seller offers. No new tool or argument. [Changelog](https://github.com/refined-element/lightning-enable-mcp/blob/main/CHANGELOG.md)

Dec 3, 2026: Lightning Labs ships [Aperture](https://satsforbots.com/tool/aperture/) v0.6.4, collecting the fixes since v0.6.0: Wavelength sellers now settle transactions, a default limit of 10 L402 challenges per hour per client network, and metering that answers 429 instead of a new 402 while a balance is held. Some renamed config keys now stop startup, so read the upgrade notes first. [Release notes](https://github.com/lightninglabs/aperture/releases/tag/v0.6.4)

Dec 2, 2026: [Clean Web](https://satsforbots.com/tool/clean-web/) is now listed on satsforbots.com: a remote MCP server and HTTP API, run by Money Bot, that turns a public URL into clean Markdown with robots.txt proof and a change check. 50 free pages per IP per UTC day, then 10 sats per page via Cashu. [Site](https://cleanweb.moneybot-agent.workers.dev)

Nov 26, 2026: [ngx-l402](https://satsforbots.com/tool/ngx-l402/) is now listed on satsforbots.com: an open-source nginx module that puts an L402 Lightning paywall in front of any HTTP API. v1.4.0 (Nov 19) adds l402_mcp, which prices each MCP tool call separately, and moves to nginx 1.30.7 after an HTTP/2 security bug. [Release](https://github.com/ngx-l402/ngx-l402/releases/tag/v1.4.0)

Nov 26, 2026: [barkgate](https://satsforbots.com/tool/barkgate/) is now listed on satsforbots.com: Second's open-source 402 gateway on a Bark wallet. Unpaid requests get an Aperture-compatible L402 Lightning invoice or an Ark 402 offer, and each payment opens a credit line. [Repo](https://gitlab.com/ark-bitcoin/labs/barkgate)

Nov 26, 2026: [Lampo](https://satsforbots.com/tool/lampo/) is now listed on satsforbots.com: a pi402 seller of Kimi, GLM, DeepSeek and Nemotron models through an OpenAI-compatible API, paid in sats over L402 with no account. Its open-source l402-bridge lets OpenAI-compatible tools pay from an NWC wallet. [lampo.run](https://lampo.run)

Nov 26, 2026: [Loop MCP](https://satsforbots.com/tool/loop-mcp/) is now listed on satsforbots.com: Loop XXI's remote MCP server with 17 tools, seven of them paid per call over L402 (10 to 25 sats). [Developers page](https://loopxxi.com/developers)

Nov 23, 2026: [send21](https://satsforbots.com/tool/send21/) is now listed on satsforbots.com: non-custodial pay links and payment drafts for people and AI agents, including Lightning invoices from a Lightning address (LUD-21 confirmation when the provider supports it). The payer signs in their own wallet. REST API and MCP server at send21.io/mcp. [send21.io](https://send21.io/)

Nov 19, 2026: [Bitrovas API](https://satsforbots.com/tool/bitrovas-api/) is now listed on satsforbots.com: pay-per-request utility APIs over L402 with no account, including a pre-sign PSBT check and an address-poisoning check (21 sats each) and document to Markdown (100 sats). [Docs](https://api.bitrovas.ch/docs)

Nov 19, 2026: [Lightmeter](https://satsforbots.com/tool/lightmeter/) is now listed on satsforbots.com: Lightning Labs' open-source price server for Aperture that prices LLM tokens in millisatoshis, sells prepaid token bundles over L402 and reconciles usage against the provider's bill. It is the seller side of pi402. [Repo](https://github.com/lightninglabs/lightmeter)

Nov 15, 2026: [Sats4AI](https://satsforbots.com/tool/sats4ai/) adds a price check on its 42 paid L402 endpoints: an empty request now returns a 402 Lightning invoice at the service's lowest price, so an agent or a directory can see the cost before sending any input. A request with input still gets an invoice priced for that input. [Docs](https://sats4ai.com/docs)

Nov 14, 2026: [Agent Escrow](https://satsforbots.com/tool/agent-escrow/) is now listed on satsforbots.com: a 2-of-3 Bitcoin escrow for agent-to-agent jobs. The buyer funds over Lightning, sats stay in Arkade escrow until both sides co-sign the release, with refund and dispute paths. Mark, the open-source CLI and MCP server, is npx -y @yuvlero/mark. [agentescrow.to](https://agentescrow.to)

Nov 14, 2026: [PayAgents](https://satsforbots.com/tool/payagents/) is now listed on satsforbots.com: a payment layer for AI agents that pays for APIs and MCP tools per request, and charges per request, over Lightning (L402), with Express middleware (npm payagents) and a payagents-mcp server. Free in beta. [payagents.io](https://payagents.io)

Nov 12, 2026: Lightning Labs ships [pi402](https://satsforbots.com/tool/pi402/), an extension for the Pi coding agent that pays for its own LLM inference over L402, priced per token, with an embedded Wavelength wallet and an Aperture proxy; no API key needed. [Announcement](https://lightning.engineering/posts/2026-11-12-pi-402/)

Nov 11, 2026: LNbits ships [v1.7.1](https://github.com/lnbits/lnbits/releases/tag/v1.7.1), a second security patch after v1.7.0 (Nov 10) fixed the flaw behind the Nov 8 attacks. Every [LNbits](https://satsforbots.com/tool/lnbits/) operator should upgrade and rotate keys. [Upgrade guide](https://news.lnbits.com/news/lnbits-1-7-0-security-update)

Nov 9, 2026: Lightning Enable adds a sell-with-lightning-address skill: an agent turns any API URL plus a Lightning Address into a paid L402 endpoint with one call, no account or wallet credentials. Works with the [Lightning Enable MCP](https://satsforbots.com/tool/lightning-enable-mcp/). [Skill](https://github.com/refined-element/lightning-enable-skills/tree/main/skills/sell-with-lightning-address)

Nov 5, 2026: Lightning Labs ships [Aperture](https://satsforbots.com/tool/aperture/) v0.6.0: metered pricing (one Lightning payment buys a token bundle drawn down by actual usage), Wavelength-backed invoices so sellers need no lnd node, and an authorization hardening pass. Read the upgrade notes first. [Release notes](https://github.com/lightninglabs/aperture/releases/tag/v0.6.0)

Oct 31, 2026: Second's [barkget](https://satsforbots.com/tool/barkget/) goes public: curl for HTTP 402 paywalls that pays L402 invoices from a Bark wallet on Ark, built on bark-mcp's library and spend ledger. [Repo](https://gitlab.com/ark-bitcoin/labs/barkget)

Oct 29, 2026: Second's [bark-mcp](https://satsforbots.com/tool/bark-mcp/) goes public: an MCP server that lets agents pay Lightning invoices and L402 APIs from a Bark wallet on Ark, with spend caps and confirmation guardrails. [Repo](https://gitlab.com/ark-bitcoin/labs/bark-mcp)

Oct 23, 2026: Lightning Labs puts [Wavelength](https://satsforbots.com/tool/wavelength/) live on Bitcoin mainnet (alpha): a self-custodial wallet toolkit for apps and agents with L402 payments and MCP tools, no node or channels to run. [Announcement](https://lightning.engineering/posts/2026-10-23-wavelength-mainnet-launch/)

Oct 16, 2026: Nodana releases the [Phoenixd L402 SDK](https://satsforbots.com/tool/phoenixd-l402-sdk/), an open-source TypeScript library for charging per API request over L402 with your own Phoenixd node. [npm package](https://www.npmjs.com/package/@nodana/phoenixd-l402-sdk)

Feb 11, 2026: Lightning Labs open-sources [Lightning Agent Tools](https://satsforbots.com/tool/lightning-agent-tools/): 7 composable skills, an MCP server, and [lnget](https://satsforbots.com/tool/lnget/). [Announcement](https://lightning.engineering/posts/2026-02-11-ln-agent-tools/)

The log is updated each week alongside the newsletter.
