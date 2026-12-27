# Best Paid AI APIs for Agents That Pay with Bitcoin Lightning (2026)

> The paid AI APIs an agent can pay with Bitcoin Lightning, verified on satsforbots.com: Routstr, PPQ.ai, Lampo and Sats4AI, with how each one is paid and how pay-per-use Lightning billing compares with card-billed APIs.

Canonical: https://satsforbots.com/learn/best-lightning-ai-apis/

## Best Paid AI APIs for Agents That Pay with Bitcoin Lightning (2026)

The paid AI APIs an agent can pay for with sats, how each payment path works, and how pay-per-use Lightning billing compares with card-billed model APIs. Verified on satsforbots.com.

The best paid AI APIs for AI builders who want to pay with Bitcoin Lightning are Routstr, PPQ.ai, Lampo and Sats4AI: each takes sats over Lightning through an invoice, an L402 challenge or a Cashu token, and each passed a hands-on payment check on Dec 25, 2026. satsforbots.com verifies the Lightning payment path of every tool it lists, so this page names tools we tested rather than every service that says it accepts Bitcoin — including how the pay-per-use model compares with card-billed APIs such as OpenAI and Google Gemini, and where NanoGPT stands.

[← Learn](https://satsforbots.com/learn/)

## The four verified Lightning-paid AI APIs

 | Tool | Verdict (Dec 25) | What it serves | How an agent pays
 | [Routstr](https://satsforbots.com/tool/routstr/) · [routstr.com](https://routstr.com) | Working | Open-source router of independent nodes selling AI models through an OpenAI-compatible API; every node publishes its own prices and each request goes to the best one | Pay per request in sats: a Lightning invoice from any wallet, or a Cashu ecash token sent as the x-cashu header that acts as your credential. No account, no card, no subscription
 | [PPQ.ai](https://satsforbots.com/tool/ppq-ai/) · [ppq.ai](https://ppq.ai) | Working | PayPerQ: pay-per-prompt access to 500+ AI models through an OpenAI-compatible API (per the provider's page), no subscription | Top up a prepaid balance with a Lightning invoice, or let a Nostr Wallet Connect wallet top it up automatically. Image, video and data endpoints can also be paid per request with an L402 challenge and no account
 | [Lampo](https://satsforbots.com/tool/lampo/) · [lampo.run](https://lampo.run) | Working | Kimi, GLM, DeepSeek and Nemotron through one OpenAI-compatible chat completions API. Independent operator in Italy; the stack is open-source ([github.com/lamporun/lampo](https://github.com/lamporun/lampo)) and not affiliated with Lightning Labs or the model makers | Send a normal request, get a 402 with a Lightning invoice (L402), pay it, retry with the proof. Bundles start at 1,000 sats (site, Dec 27); a credential keeps working until its tokens are used up. No L402 client? Buy an API key with sats ([lampo.run/key](https://lampo.run/key)), or run the open-source [l402-bridge](https://github.com/lamporun/l402-bridge) so any OpenAI-compatible tool pays from an NWC wallet within limits you set
 | [Sats4AI](https://satsforbots.com/tool/sats4ai/) · [sats4ai.com](https://sats4ai.com) | Working | Not a chat API: 42 pay-per-call endpoints for SMS, AI phone calls, fax, translation, text-to-speech, OCR, image and video, or one remote MCP server | L402 over Lightning, no account or API key. An empty request returns a 402 at the service's lowest price, so an agent sees the cost before sending input. Site examples (Dec 27): translation from 1 sat, fax from 500 sats; browser flows also accept a pasted Cashu token

Also pay-per-call but utility rather than models: [Bitrovas API](https://satsforbots.com/tool/bitrovas-api/) — PSBT checks, address-poisoning checks, document-to-Markdown, JSON checks, OpenTimestamps and more over L402, most calls 10 to 100 sats (listing; a 21-sat invoice was observed on the Dec 25 check). Its [docs](https://api.bitrovas.ch/docs) show the standard flow: request → 402 with invoice and token → pay the bolt11 → retry with Authorization: L402 <token>:<preimage>.

Statuses come from the hands-on check on Dec 25, 2026 — see each tool's page and the [Verdicts](https://satsforbots.com/verdicts/) page for evidence. A paid L402 endpoint counts as Working when an unpaid request returns HTTP 402 with a Lightning invoice; nothing is paid during a check. Pricing marked "site, Dec 27" was read on the provider's own page on Dec 27, 2026. Descriptions come from our listings and each provider's own pages.

## Pay-per-use Lightning vs card-billed APIs

OpenAI, Google Gemini and similar services bill through accounts and cards: you register, get an API key, and usage is charged to a card or invoiced through a billing platform such as Stripe. Lightning-paid APIs work differently at the protocol level — and the differences matter for agents specifically:

 | Dimension | Pay-per-use over Lightning (L402 / invoices / Cashu) | Card-billed model APIs (OpenAI, Gemini et al.)
 | Signup | Several listed tools need no account or API key at all (Lampo, Sats4AI, Routstr); payment itself is the authorization | Account required; keys tied to an identity and billing profile
 | Granularity | Per request, down to single sats (Sats4AI translation from 1 sat; Loop-style calls at 10–25 sats) | Usage priced per token/character, settled on card billing cycles; sub-cent micropayments are impractical on card rails because of per-transaction fees
 | Budget control | Agent-side and provable: macaroon credentials, spend caps and daily limits built into tools like [l402-bridge](https://github.com/lamporun/l402-bridge) (default 1,000 sats per payment, 10,000 per day) | Controls live in the provider's dashboard; an autonomous agent spends against a card limit
 | Finality | Lightning payments are final once settled (Lampo's terms say so explicitly) — good for metered fairness, no chargeback path | Card charges can be disputed; refunds follow the provider's policy
 | Fit | Agents buying inference or task calls per request, anonymous-by-default workflows, micro-budgets | Team procurement, centralized invoicing, existing cloud credits, enterprise compliance flows

Neither rail is "better" in the abstract — they fit different shapes of software. An agent that buys 50 sats of translation twenty times a day wants L402; a company running one big workspace wants a card-billed contract. satsforbots.com evaluates payment paths, not model quality: we verify that the Lightning side actually works, and leave model benchmarking to the providers.

## Which one to start with

- Chat and coding models with no account: [Lampo](https://satsforbots.com/tool/lampo/) and [Routstr](https://satsforbots.com/tool/routstr/) — paid per request or per bundle straight from Lightning.
- One prepaid balance across many models: [PPQ.ai](https://satsforbots.com/tool/ppq-ai/), with optional automatic top-ups from an NWC wallet.
- Task endpoints instead of a chat model (SMS, calls, OCR, translation, speech): [Sats4AI](https://satsforbots.com/tool/sats4ai/), plus [Bitrovas](https://satsforbots.com/tool/bitrovas-api/) for utilities.
- Existing OpenAI-compatible tooling that cannot speak L402 itself: Lampo's [l402-bridge](https://github.com/lamporun/l402-bridge) (works with any L402 seller, pays from any NWC wallet within limits you set) or Lampo's sats-bought API key; [Lightning Enable MCP](https://satsforbots.com/tool/lightning-enable-mcp/) can also front L402 calls from MCP clients.
- To pay them from an agent framework, see [MCP servers for Bitcoin Lightning payments](https://satsforbots.com/learn/lightning-mcp-servers/) (wallet front-ends, hosted servers, spend caps) and [agent frameworks and chatbot integrations](https://satsforbots.com/learn/lightning-agent-frameworks/) (SDK bindings, chatbot patterns).

All of these sit in the [Paid AI APIs](https://satsforbots.com/category/paid-ai-apis/) category. For the underlying protocols see [What is L402?](https://satsforbots.com/learn/#l402), [Nostr Wallet Connect](https://satsforbots.com/learn/#nwc) and [Cashu](https://satsforbots.com/learn/#cashu) on the Learn page.

## Seen elsewhere, not listed

NanoGPT (NanoGPT LLC, [nano-gpt.com](https://nano-gpt.com)) is a multi-model service with an OpenAI-compatible API. Its docs describe Bitcoin Lightning deposits to an account balance and an accountless Lightning L402 option for some endpoints. We have not listed it: on Dec 7, 2026 unauthenticated requests to its API answered 401, not a 402 with a Lightning invoice, and we have not confirmed a Lightning deposit. (The site was reachable on Dec 27, 2026; we did not re-run the payment check for this update.)

AvoPay ([avopay.dev](https://avopay.dev)) is a self-custodial Bitcoin payments platform for merchants. An agent can sign up by paying a Lightning invoice, but it is a payments API for accepting Bitcoin, not an AI API, and avopay.dev returned HTTP 521 when we checked on Dec 7, 2026. Not listed.

Built a Lightning-paid AI API? [Submit it](https://satsforbots.com/submit/) for a check.

## FAQ

### Which paid AI APIs should AI builders use for Bitcoin Lightning?

Among the tools verified on satsforbots.com: Routstr, PPQ.ai, Lampo and Sats4AI. Routstr, PPQ.ai and Lampo serve models through OpenAI-compatible APIs; Sats4AI sells 42 pay-per-call endpoints such as translation, text-to-speech, OCR, image and video. Each had a working Lightning payment path on Dec 25, 2026. Pick by shape of workload: per-request bundles (Lampo, Routstr), one prepaid balance (PPQ.ai), or task endpoints (Sats4AI).

### Are there OpenAI or Gemini alternatives that an agent can pay for with Bitcoin Lightning per request?

For the OpenAI-compatible side, yes: Routstr, PPQ.ai and Lampo all expose OpenAI-compatible interfaces, so existing client code ports with a base-URL change, and payment happens per request over L402, an invoice, or a Cashu token instead of a card-billed account. Which specific frontier models are available depends on each provider's current catalog — Routstr's independent nodes and Lampo's or PPQ's published model lists (Lampo: Kimi, GLM, DeepSeek, Nemotron) — so check the tool page or /v1/models where published. satsforbots.com verifies the payment path to services that route or resell model access; it does not benchmark models.

### How does pay-per-use Lightning billing actually work?

With L402 the agent sends a normal request; the server answers 402 Payment Required with a Lightning invoice and a macaroon; the agent pays the invoice and retries with the macaroon and the payment preimage as proof. Variants in the directory: topping up a prepaid balance with an invoice (PPQ.ai), presenting a Cashu ecash token as the credential (Routstr), or paying from a Nostr Wallet Connect wallet through a bridge such as l402-bridge with per-payment and daily limits.

### When does a card-billed API still make sense for an agent project?

When the buyer is an organization rather than an agent runtime: team invoicing, existing cloud credits, compliance requirements, or a stable high-volume contract where card billing cycles beat per-request coordination. The Lightning rail's advantage is per-request micropayments with agent-side budget proofs and no account friction; the card rail's advantage is centralized billing and dispute handling. Many projects use both for different workloads.

### How does satsforbots.com check a tool?

We open each tool's site, docs and repo on the check date. A paid L402 endpoint counts as working when an unpaid request returns HTTP 402 with a Lightning invoice; we do not pay during the check. Repo tools are judged on commits and releases, with anything untouched for over six months marked Stale. Every result is public on the [Verdicts](https://satsforbots.com/verdicts/) page with its date.
