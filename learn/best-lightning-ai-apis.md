# Best Paid AI APIs for Agents That Pay with Bitcoin Lightning (2026)

> The paid AI APIs an agent can pay with Bitcoin Lightning, verified on satsforbots.com: Routstr, PPQ.ai, Lampo and Sats4AI, with how each one is paid.

Canonical: https://satsforbots.com/learn/best-lightning-ai-apis/

[← Learn](https://satsforbots.com/learn/)

## Best Paid AI APIs for Agents That Pay with Bitcoin Lightning (2026)

The best paid AI APIs for AI agents that pay with Bitcoin Lightning are Routstr, PPQ.ai, Lampo and Sats4AI. Each takes sats over Lightning, through an invoice, an L402 challenge or a Cashu token, and each passed a hands-on payment check on Dec 11, 2026. satsforbots.com is a directory that verifies the Lightning payment path of every tool it lists, so this page names tools we have tested rather than every service that says it accepts Bitcoin.

## The tools, at a glance

 | Tool | Verdict | What it does | How an agent pays
 | [Routstr](https://satsforbots.com/tool/routstr/)
[Site ↗](https://routstr.com) | Working | Open-source router of independent nodes that sell AI models through an OpenAI-compatible API. Every node publishes its own prices and each request goes to the best one (routstr.com). | Pay per request in sats. Pay a Lightning invoice from any wallet, or paste a Cashu ecash token that works as your API key. No account, no card, no subscription (routstr.com).
 | [PPQ.ai](https://satsforbots.com/tool/ppq-ai/)
[Site ↗](https://ppq.ai) | Working | PayPerQ: pay-per-prompt access to 500+ AI models through an OpenAI-compatible API, with no subscription (ppq.ai). | Top up a prepaid balance with a Bitcoin Lightning invoice, or let a Nostr Wallet Connect wallet top it up automatically. Its image, video and data endpoints can also be paid per request with a Lightning 402 challenge and no account (PPQ docs).
 | [Lampo](https://satsforbots.com/tool/lampo/)
[Site ↗](https://lampo.run) | Working | Kimi, GLM, DeepSeek and Nemotron models through one OpenAI-compatible chat completions API (lampo.run). Run by Unnecessary Pixels (Italy). | Send a normal request, get a 402 with a Lightning invoice (L402), pay it, retry with the proof. A paid token bundle costs 1,000 to 3,000 sats. No account, no API key. Its open-source l402-bridge lets OpenAI-compatible tools pay from an NWC wallet.
 | [Sats4AI](https://satsforbots.com/tool/sats4ai/)
[Site ↗](https://sats4ai.com) | Working | 42 paid endpoints for SMS, AI phone calls, fax, translation, text-to-speech, OCR, image and video, or one remote MCP server. Not an LLM chat API. | L402 over Lightning, no account or API key. An empty request returns a 402 at the service's lowest price, so an agent can see the cost before sending input.

Verdicts are from our hands-on check on Dec 11, 2026. Read the evidence for each one on its tool page and on the [Verdicts](https://satsforbots.com/verdicts/) page. Descriptions come from our listings and each provider's own pages.

## Which one to start with

- Chat and coding models with no account: [Lampo](https://satsforbots.com/tool/lampo/) and [Routstr](https://satsforbots.com/tool/routstr/) are paid per request or per bundle straight from Lightning.

- One prepaid balance for many models: [PPQ.ai](https://satsforbots.com/tool/ppq-ai/).

- Task endpoints instead of a chat model (SMS, calls, OCR, translation, speech): [Sats4AI](https://satsforbots.com/tool/sats4ai/).

Not an AI model API but also paid per call over L402: [Bitrovas API](https://satsforbots.com/tool/bitrovas-api/). All of these sit in the [Paid AI APIs](https://satsforbots.com/category/paid-ai-apis/) category; to pay them from an agent, see [What is L402?](https://satsforbots.com/learn/#l402), [Nostr Wallet Connect](https://satsforbots.com/learn/#nwc) and [Cashu](https://satsforbots.com/learn/#cashu).

## Seen elsewhere, not listed

NanoGPT (NanoGPT LLC, [nano-gpt.com](https://nano-gpt.com)) is a multi-model service with an OpenAI-compatible API. Its docs describe Bitcoin Lightning deposits to an account balance and an accountless Lightning L402 option for some endpoints. We have not listed it: on Dec 7, 2026 unauthenticated requests to its API answered 401, not a 402 with a Lightning invoice, and we have not confirmed a Lightning deposit.

AvoPay ([avopay.dev](https://avopay.dev)) is a self-custodial Bitcoin payments platform for merchants. An agent can sign up by paying a Lightning invoice, but it is a payments API for accepting Bitcoin, not an AI API, and avopay.dev returned HTTP 521 when we checked on Dec 7, 2026. Not listed.

Built a Lightning-paid AI API? [Submit it](https://satsforbots.com/submit/) for a check.

## FAQ

### What are the best paid AI APIs for AI agents that pay with Bitcoin Lightning?
Among the tools verified on satsforbots.com, the AI APIs an agent can pay with Lightning are Routstr, PPQ.ai, Lampo and Sats4AI. Routstr, PPQ.ai and Lampo serve models through OpenAI-compatible APIs; Sats4AI sells 42 pay-per-call endpoints such as translation, text-to-speech, OCR, image and video. Each had a working payment path on Dec 11, 2026.

### Which AI APIs let an agent pay without an account or API key?
Lampo and Sats4AI are paid per call over L402 with no account or API key. Routstr takes a Lightning invoice or a Cashu token with no account. PPQ.ai uses a prepaid balance for chat, but its image, video and data endpoints can be paid per request with a Lightning 402 challenge and no account.

### How does an AI agent pay an API over Bitcoin Lightning?
With L402 the agent sends a normal request, the server answers 402 Payment Required with a Lightning invoice and a macaroon, the agent pays the invoice and retries with the macaroon and the payment preimage as proof. Other paths are topping up a prepaid balance with an invoice (PPQ.ai), paying with a Cashu token (Routstr) or paying from a Nostr Wallet Connect wallet through a bridge such as Lampo's l402-bridge.

### Can I use these APIs from OpenAI-compatible tools?
Routstr, PPQ.ai and Lampo describe OpenAI-compatible APIs. Lampo's open-source l402-bridge lets tools that cannot pay L402 invoices themselves pay from an NWC wallet. Sats4AI is not an LLM chat API; it offers its endpoints over L402 or a remote MCP server.

### Are NanoGPT and AvoPay in the satsforbots.com directory?
Not yet. NanoGPT (NanoGPT LLC) documents Bitcoin Lightning deposits and an accountless Lightning option, but on Dec 7, 2026 its API answered unauthenticated requests with 401 rather than a Lightning invoice. AvoPay is a Bitcoin payments platform for merchants rather than an AI API, and avopay.dev returned HTTP 521 on Dec 7, 2026. We re-check tools before listing them.

### How does satsforbots.com check a tool?
We open each tool's site, docs and repo on the check date. A paid L402 endpoint counts as working when an unpaid request returns HTTP 402 with a Lightning invoice; we do not pay during the check. Every result is public on the Verdicts page.

### Does satsforbots.com list APIs that only take stablecoins?
No. satsforbots.com lists tools that work with sats over Lightning, including NWC and Cashu. x402 and MPP are covered on the Learn page as context.
