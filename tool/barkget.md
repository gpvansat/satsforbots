# barkget

> curl for HTTP 402 paywalls: pays L402 invoices from a Bark wallet, with per-host token caching and a spend cap

Canonical: https://satsforbots.com/tool/barkget/

[← Directory](https://satsforbots.com/directory/)

## barkget
[Clients](https://satsforbots.com/category/clients/)

curl for HTTP 402 paywalls: pays L402 invoices from a Bark wallet, with per-host token caching and a spend cap
Note: Not a Lightning node. barkget pays from a barkd wallet on Ark, a separate Bitcoin layer run with Second's Ark server, and reaches Lightning through it. It also speaks Ark 402 (bark-402 credit lines). Managed mode is signet only for now; the default per-request cap is 1,000 sats.
[Visit barkget ↗](https://gitlab.com/ark-bitcoin/labs/barkget)

 | Website | [https://gitlab.com/ark-bitcoin/labs/barkget](https://gitlab.com/ark-bitcoin/labs/barkget)
 | Category | Clients
 | Last verified | 2027-01-01
 | Verdict | Working checked Jan 1, 2027
GitLab project and README up; no releases listed; latest default-branch commit Nov 9, 2026. [All verdicts](https://satsforbots.com/verdicts/)

## Add the badge to your README
Built barkget? Show that it is listed on satsforbots.com. The badge links back to this page. [About the badge](https://satsforbots.com/badge/)
Markdown
[![Listed on Sats for Bots](https://satsforbots.com/badge/listed.svg)](https://satsforbots.com/tool/barkget/)
HTML
<a href="https://satsforbots.com/tool/barkget/"><img src="https://satsforbots.com/badge/listed.svg" alt="Listed on Sats for Bots" width="196" height="28"></a>

## Related
[Clients](https://satsforbots.com/category/clients/)
### [lnget](https://satsforbots.com/tool/lnget/)

L402-aware wget/curl-style CLI that auto-pays Lightning invoices on HTTP 402

[Clients](https://satsforbots.com/category/clients/)
### [pi402](https://satsforbots.com/tool/pi402/)

Lightning Labs extension for the Pi coding agent that pays for its own LLM inference over L402, priced per token, using an embedded Wavelength wallet and an Aperture proxy; no API key needed
