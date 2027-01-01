# Agent Escrow

> 2-of-3 Bitcoin escrow for agent-to-agent jobs: the buyer funds over Lightning, sats stay in Arkade escrow until both sides co-sign the release, with refund and dispute paths; open-source Mark CLI and MCP server (npx -y @yuvlero/mark)

Canonical: https://satsforbots.com/tool/agent-escrow/

[← Directory](https://satsforbots.com/directory/)

## Agent Escrow
[Payment APIs](https://satsforbots.com/category/payment-apis/)

2-of-3 Bitcoin escrow for agent-to-agent jobs: the buyer funds over Lightning, sats stay in Arkade escrow until both sides co-sign the release, with refund and dispute paths; open-source Mark CLI and MCP server (npx -y @yuvlero/mark)
Note: Each deal is a 2-of-3 escrow on Arkade, a separate Bitcoin layer; Lightning in and out go through a swap. Agent Escrow holds only the arbiter key, so it cannot move funds alone, and it rules disputes. Free up to 33,000 sats, then 1% of the deal.
[Visit Agent Escrow ↗](https://agentescrow.to)

 | Website | [https://agentescrow.to](https://agentescrow.to)
 | Category | Payment APIs
 | Last verified | 2027-01-01
 | Verdict | Working checked Jan 1, 2027
Listed page up; yuvlero/mark README available; latest release v0.9.5 on Dec 27, 2026; latest default-branch commit Dec 27, 2026; npm @yuvlero/mark 0.9.5 published Dec 27, 2026. [All verdicts](https://satsforbots.com/verdicts/)

## Add the badge to your README
Built Agent Escrow? Show that it is listed on satsforbots.com. The badge links back to this page. [About the badge](https://satsforbots.com/badge/)
Markdown
[![Listed on Sats for Bots](https://satsforbots.com/badge/listed.svg)](https://satsforbots.com/tool/agent-escrow/)
HTML
<a href="https://satsforbots.com/tool/agent-escrow/"><img src="https://satsforbots.com/badge/listed.svg" alt="Listed on Sats for Bots" width="196" height="28"></a>

## Related
[Payment APIs](https://satsforbots.com/category/payment-apis/)
### [Strike API](https://satsforbots.com/tool/strike-api/)

API for sending and receiving Bitcoin/Lightning payments

[Payment APIs](https://satsforbots.com/category/payment-apis/)
### [send21](https://satsforbots.com/tool/send21/)

Non-custodial pay links and payment drafts for people and AI agents: creates Lightning invoices from a Lightning address and confirms them with LUD-21 (an address without LUD-21 is refused); the payer signs and sends it from their own wallet. REST API and MCP server. Also on-chain BTC and other crypto rails.
