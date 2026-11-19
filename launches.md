# Launch log

> Directory and weekly newsletter for AI agents that pay with Bitcoin Lightning.

Canonical: https://satsforbots.com/launches/

## Launch log
Notable releases in Bitcoin x AI agents, newest first.

Sponsor slot · Presented by
This space is available. Reach builders who are wiring Bitcoin payments into AI agents.
[Sponsor this slot with sats →](https://satsforbots.com/sponsor/)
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
