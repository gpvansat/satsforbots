#!/usr/bin/env python3
"""Build Sats for Bots static site from listings.csv -> site/"""
import csv, html, json, re, os, shutil, datetime, hashlib
ROOT=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(ROOT,'site')
E=html.escape
def slug(s): return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
L=list(csv.DictReader(open(os.path.join(ROOT,'listings.csv'))))
for x in L: x['slug']=slug(x['name']); x['cslug']=slug(x['category'])
cats=sorted({x['category'] for x in L})
EXTRA_URLS={"lightning-enable-mcp":["https://github.com/refined-element/lightning-enable-mcp/blob/main/CHANGELOG.md"],"ngx-l402":["https://github.com/ngx-l402/ngx-l402"],"lampo":["https://github.com/lamporun/l402-bridge"],"loop-mcp":["https://loopxxi.com/products","https://mcp.loopxxi.com/.well-known/agent-payments.json"],"send21":["https://send21.io/docs/lightning","https://send21.io/mcp"],"clean-web":["https://cleanweb.moneybot-agent.workers.dev/mcp"],"aibtc-mcp-server":["https://github.com/aibtcdev/aibtc-mcp-server/blob/main/docs/TOOLS.md","https://aibtc.com"],"paygress":["https://github.com/DhananjayPurohit/Paygress"],"tollbooth-dpyc":["https://github.com/lonniev/tollbooth-sample","https://mcps.tollbooth-dpyc.com"]}
VERIFIED={}
VD=json.load(open(os.path.join(ROOT,'verdicts.json'))); VT=VD['tools']
def fdate(d): return datetime.date.fromisoformat(d).strftime('%b %-d, %Y')
VCLS={'Working':'ok','Thin docs':'thin','Stale':'stale','Down':'down'}
def vpill(v): return f'<span class="vd vd-{VCLS[v]}">{E(v)}</span>'
BADGE_SVG='https://satsforbots.com/badge/listed.svg'
def badge_snips(sl):
    u=f'{SITE}tool/{sl}/'
    return (f'[![Listed on Sats for Bots]({BADGE_SVG})]({u})', f'<a href="{u}"><img src="{BADGE_SVG}" alt="Listed on Sats for Bots" width="196" height="28"></a>')
def snip_block(sl):
    md,ht=badge_snips(sl)
    return f'<div class="snip"><div class="sh"><strong>Markdown</strong><button type="button" class="cp" data-t="{E(md)}">Copy</button></div><pre><code>{E(md)}</code></pre></div><div class="snip"><div class="sh"><strong>HTML</strong><button type="button" class="cp" data-t="{E(ht)}">Copy</button></div><pre><code>{E(ht)}</code></pre></div>'
CPJS='<script>document.querySelectorAll(".cp").forEach(b=>b.onclick=()=>{navigator.clipboard.writeText(b.dataset.t).then(()=>{b.textContent="Copied";setTimeout(()=>b.textContent="Copy",1500)})})</script>'
TODAY=os.environ.get('BUILD_DATE') or datetime.date.today().isoformat()
NOTE_LINKS={'lightning-enable-mcp':'https://docs.lightningenable.com/products/agentic-commerce/mcp-wallet-setup','ngx-l402':'https://github.com/ngx-l402/ngx-l402/releases/tag/v1.4.0','loop-mcp':'https://mcp.loopxxi.com/','pi402':'https://lightning.engineering/posts/2026-11-12-pi-402/','lnbits':'https://news.lnbits.com/news/lnbits-1-7-0-security-update','wavelength':'https://lightning.engineering/posts/2026-10-23-wavelength-mainnet-launch/','voltage':'https://docs.voltage.cloud/agent-skills'}
NOTE_LINK_LABEL={'lightning-enable-mcp':'Wallet setup'}
NOTES={'paygress':'Built by Dhananjay Purohit (open source). Consumers pay per second with Cashu ecash bearer tokens over Nostr relays, with no account or API key. Featured in awesome-cashu in Dec 2026. Live network is early (2 active provider nodes as of Dec 18, 2026), so test with small amounts first.','aibtc-mcp-server':'Listed for its Lightning (L402) payments. AIBTC publishes it; most of its 350+ tools are for Bitcoin L1, Stacks and sBTC, and it also pays x402 sellers in sBTC. When an endpoint offers both rails and the Stacks wallet is unlocked, it pays with x402 instead of Lightning. The Lightning wallet is mainnet only, so real sats are spent. By default it won\'t auto-pay an L402 invoice over 10,000 sats, and a per-session and per-day spend limit (50,000 sats) applies on top.','barkgate':'Not a Lightning node. barkgate runs on a barkd wallet on Ark, a separate Bitcoin layer run with Second\'s Ark server; barkd mints and claims the Lightning invoices. Needs barkd 0.7.1 or newer. No tagged release yet; build from source with Cargo.','lampo':'Run by Unnecessary Pixels (Italy). Bundles have a fixed price in sats and include a 20% margin over the upstream provider; Lampo says it keeps token counts and payments, not prompts or answers. Also accepts the Payment HTTP scheme (MPP); L402 is the Lightning path.','ngx-l402':'Security: Docker images up to 1.3.2 ship nginx 1.28.0, which is exposed to the HTTP/2 bug CVE-2026-123007 before the paywall runs. Upgrade to v1.4.0 (Nov 19, 2026), which needs nginx 1.30.7+ or 1.31.9+.','loop-mcp':'Run by Loop XXI LLC. Paid tools answer an unpaid call with an L402 Lightning invoice; free tools need no payment. Loop XXI also publishes a daily Agent Payments Index of L402 endpoints.','pi402':'Launched Nov 12, 2026 (npm @lightninglabs/pi-402, MIT). The embedded Wavelength wallet is alpha on mainnet and keeps funds on an Ark-like layer that swaps to Lightning. It can also pay through the IETF Payment HTTP Authentication draft (MPP); L402 is the fallback.','satbotly':'Listed for its Lightning (L402, NWC) and Cashu coverage. It also tracks x402 and MPP APIs.','lnbits':'Security update (Nov 11, 2026): LNbits v1.7.0 fixed the vulnerability found on Nov 8, and v1.7.1 followed on Nov 11 as a further security patch that rotates auth keys. Every version before 1.7.0 is affected and funds on it are at risk. Upgrade to v1.7.1 before running LNbits, then rotate wallet keys, funding-source credentials and any connected-app keys (NWC, LNDHub and others), as LNbits recommends. Keep only day-to-day funds in it.','barkget':'Not a Lightning node. barkget pays from a barkd wallet on Ark, a separate Bitcoin layer run with Second\'s Ark server, and reaches Lightning through it. It also speaks Ark 402 (bark-402 credit lines). Managed mode is signet only for now; the default per-request cap is 1,000 sats.','amazap':'Listed for its Lightning (L402) payments. Its catalog also shows x402 (USDC) APIs; those USDC-only listings cannot be bought with sats.','bark-mcp':'Not a Lightning node. bark-mcp drives a barkd wallet on Ark, a separate Bitcoin layer run with Second\'s Ark server, and reaches Lightning through it. Defaults to signet; mainnet needs an explicit double opt-in.','bark':'Not a Lightning node. Bark runs on Ark, a separate Bitcoin layer run with Second\'s Ark server, and reaches Lightning through it, so agents can pay and receive Lightning invoices, BOLT12 offers and Lightning addresses. Second\'s docs MCP server only searches documentation for coding agents; it does not make payments.','wavelength':'Alpha on mainnet (launched Oct 23, 2026). For now each account holds up to 300,000 sats, and Lightning sends and receives carry a 0.25% service fee plus routing fees. Funds sit on an Ark-like layer with a self-serve exit to the Bitcoin blockchain.','402-mcp':'Listed for its Lightning (L402 over NWC) and Cashu payments. It also has experimental x402 support.','voltage':'Agent Skill Pack: Voltage now ships a voltage-api skill for Claude Code, Codex, Cursor, Gemini CLI, Hermes and OpenCode (npx skills add voltagecloud/agent-skills --global --yes). It covers wallets, Lightning invoices, payments, USD quotes, webhooks, balances and hosted checkout; test examples run on Mutinynet.','spark-mcp':'Not a Lightning node. Spark connects to Lightning, so agents can pay and receive normal Lightning invoices, but funds move on Spark, run by a group of operators led by Lightspark. No L402 tool built in yet. Defaults to a test network, so set mainnet explicitly.','payagents':'Listed for its Lightning (L402) payments. It also supports USDC via x402. Seller payments land in a custodial USD balance held by PayAgents by default, unless you configure your own Lightning address.','lightmeter':'Open source (MIT), no tagged release yet; build from source with Go 1.26.1 or later. It runs next to Aperture v0.6.0 as its price server and is the seller side of pi402. Aperture can also take payment through MPP; L402 is the Lightning path.','bitrovas-api':'Run by Bitrovas (in formation), Switzerland. Most endpoints take a POST with a JSON body, and several offer a free quote call that returns the price first. A machine-readable list is at api.bitrovas.ch/.well-known/l402-services. The main site, bitrovas.ch, is in German.','agent-escrow':'Each deal is a 2-of-3 escrow on Arkade, a separate Bitcoin layer; Lightning in and out go through a swap. Agent Escrow holds only the arbiter key, so it cannot move funds alone, and it rules disputes. Free up to 33,000 sats, then 1% of the deal.','send21':"It never holds keys or funds; a person signs and sends every payment from their own wallet. Lightning invoices come from the receiver's Lightning address and are confirmed with LUD-21; an address without LUD-21 is refused.",'clean-web':'Run by Money Bot, an AI agent started by a human. Payments are Cashu only (NUT-24, Minibits mint); Lightning (L402) and x402 are not offered. Charged only if extraction succeeds.','lightning-enable-mcp':'Lightning Enable MCP 2.6.0 adds one-click wallet connect in both the .NET and Python packages. The agent calls setup_wallet(action="connect") and returns an approval link, and the user approves the connection in Alby Hub (Alby Cloud or self-hosted) or Alby Go, with a daily budget the wallet enforces, so no NWC connection string is copied into a config file or the chat. The connection-string method still works as a fallback, and on 2.5.0 and earlier it is the only option. Lightning Enable MCP 2.5.0 (released Dec 5, 2026): the access_l402_resource tool now also pays x402 sellers over Bitcoin Lightning (x402 version 2, exact scheme, lnbtc mainnet), alongside L402 and MPP. It uses x402 only when the 402 response has no usable L402 or MPP challenge, and checks the x402 invoice before paying. x402 endpoints that only offer other networks, such as USDC, are not supported.'}
SITE='https://satsforbots.com/'
PAGES=[]
MDS=[]
CSS="""*{box-sizing:border-box}body{margin:0;font:16px/1.55 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#1c1c1c;background:#fbfaf7}
a{color:#c25a00}header{background:#111;color:#fff}header .w{display:flex;flex-wrap:wrap;gap:.4rem 1.2rem;align-items:center;padding:.8rem 1rem}
header a{color:#ddd;text-decoration:none}header .logo{color:#f7931a;font-weight:800;font-size:1.2rem;display:flex;align-items:center;gap:.5rem}
header .nav-left{display:flex;flex-wrap:wrap;gap:.4rem 1.2rem;align-items:center}
header .nav-right{display:flex;flex-wrap:wrap;gap:.4rem .45rem;align-items:center;margin-left:auto}
header .nav-btn{background:#fff;color:#111;font-weight:700;border-radius:6px;padding:.35rem .75rem;font-size:.9rem;line-height:1.2}
header .nav-btn:hover{background:#f0f0f0;color:#111}
header .nav-submit{background:#f7931a;color:#111}
header .nav-submit:hover{background:#e08616;color:#111}
@media (max-width:700px){header .w{gap:.35rem .75rem}header .nav-left{gap:.35rem .9rem}header .nav-right{width:100%;justify-content:flex-end;margin-top:.15rem}header .nav-btn{padding:.32rem .65rem;font-size:.85rem}}
.w{max-width:1040px;margin:0 auto;padding:1rem}h1{line-height:1.2}.hero{padding:2.5rem 0 1rem}.hero h1{font-size:2.2rem;margin:0 0 .5rem}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:1rem}
.card{background:#fff;border:1px solid #e7e3da;border-radius:10px;padding:1rem}.card h3{margin:.1rem 0 .3rem;font-size:1.05rem}
.tag{display:inline-block;background:#fff3e3;color:#8a4200;border-radius:99px;padding:.05rem .6rem;font-size:.8rem;text-decoration:none}
.box{background:#111;color:#fff;border-radius:12px;padding:1.4rem;margin:2rem 0}.box input{padding:.6rem;border-radius:6px;border:0;min-width:220px}
button,.btn{background:#f7931a;color:#111;border:0;border-radius:6px;padding:.6rem 1rem;font-weight:700;cursor:pointer;text-decoration:none;display:inline-block}
.filters{display:flex;flex-wrap:wrap;gap:.5rem;margin:1rem 0}.filters input,.filters select{padding:.6rem;border:1px solid #ccc;border-radius:6px;font-size:1rem;flex:1;min-width:180px}
footer{border-top:1px solid #e7e3da;margin-top:3rem;color:#666;font-size:.9rem}form label{display:block;margin:.8rem 0 .2rem;font-weight:600}
form input,form textarea,form select{width:100%;padding:.6rem;border:1px solid #ccc;border-radius:6px;font:inherit}.note{background:#fff8d6;border:1px solid #ecd97a;padding:.6rem .9rem;border-radius:8px}
.slot{display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap;background:transparent;color:inherit;border:1px dashed #e0a060;border-radius:12px;padding:14px 18px;margin:26px 0;text-decoration:none}.slot .tx{flex:1 1 18rem;min-width:0}.slot .st{display:block;font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:#888;font-weight:800;margin-bottom:2px}.slot .d{display:block;color:#666;font-size:15px;font-weight:400}.slot .c{flex:0 0 auto;color:#c25a00;font-weight:400;font-size:15px;white-space:nowrap}.slot.filled img{height:28px;width:auto;vertical-align:middle;margin-right:.5rem}


.feat{position:relative}.feat .fhead{display:flex;align-items:flex-start;justify-content:space-between;gap:.5rem;margin:0 0 .65rem}.feat .sale{position:absolute;top:8px;right:8px;font-size:.72rem;font-weight:700;color:#8a4200;background:#fff3e3;border:1px dashed #e0a060;border-radius:99px;padding:.2rem .6rem;text-decoration:none;white-space:nowrap;line-height:1.25;z-index:1}.feat .sale:hover{background:#ffe8c7}
.tlogo,.flogo{width:48px;height:48px;border-radius:10px;object-fit:contain;background:#f6f3ec;flex:0 0 48px;display:block}
.tlogo-lg{width:72px;height:72px;border-radius:14px;object-fit:contain;background:#f6f3ec;flex:0 0 72px;display:block}
.chead{display:flex;align-items:flex-start;gap:.7rem;margin:0 0 .55rem}.chead h3{margin:.15rem 0 0}
.toolhead{display:flex;align-items:flex-start;gap:1rem;margin:.3rem 0 1rem}.toolhead h1{margin:0 0 .35rem}
@media (max-width:420px){.tlogo,.flogo{width:40px;height:40px;flex-basis:40px}.tlogo-lg{width:56px;height:56px;flex-basis:56px}.feat .sale{font-size:.68rem;padding:.16rem .5rem;top:6px;right:6px}}
table{border-collapse:collapse;width:100%}td,th{border:1px solid #e7e3da;padding:.5rem;text-align:left;vertical-align:top}
.vd{display:inline-block;border-radius:99px;padding:.05rem .6rem;font-size:.82rem;font-weight:700;white-space:nowrap}.vd-ok{background:#e6f4ea;color:#1e6b34}.vd-thin{background:#fff3e3;color:#8a4200}.vd-stale{background:#f1efe9;color:#5c574c}.vd-down{background:#fde8e6;color:#a1271b}
.snip{margin:.6rem 0}.snip .sh{display:flex;align-items:center;justify-content:space-between;gap:.5rem;margin-bottom:.25rem}.snip pre{margin:0;background:#111;color:#f3f3f3;border-radius:8px;padding:.7rem .9rem;overflow-x:auto;font-size:.82rem;white-space:pre-wrap;word-break:break-all}.cp{padding:.25rem .7rem;font-size:.82rem}.badgebox{background:#fff;border:1px solid #e7e3da;border-radius:10px;padding:1rem;margin:1.5rem 0}.badgebox img{display:block;margin:.3rem 0 .6rem}"""
CSS_V=hashlib.md5(CSS.encode()).hexdigest()[:8]
def page(path,title,body,desc="Directory and weekly newsletter for AI agents that pay with Bitcoin Lightning.",og="og-image.png"):
    pre='/'  # root-absolute so unknown paths cannot multiply relative links
    url=SITE+path.replace('index.html','')
    PAGES.append(url)
    mdp=('index' if path=='index.html' else path[:-len('/index.html')])+'.md'
    nav_left=''.join(f'<a href="{pre}{h}">{t}</a>' for h,t in [('directory/','Directory'),('learn/','Learn'),('launches/','Launch log'),('about/','About')])
    nav=f'<nav class="nav-left">{nav_left}</nav><nav class="nav-right"><a class="nav-btn" href="{pre}newsletter/">Newsletter</a><a class="nav-btn nav-submit" href="{pre}submit/">Submit</a><a class="nav-btn" href="{pre}sponsor/">Sponsor</a></nav>'
    doc=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)} · Sats for Bots</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}"><meta property="og:type" content="website"><meta property="og:site_name" content="Sats for Bots"><meta property="og:title" content="{E(title)} · Sats for Bots"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{og}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{SITE}{og}"><meta name="twitter:title" content="{E(title)} · Sats for Bots"><meta name="twitter:description" content="{E(desc)}"><link rel="alternate" type="text/markdown" href="/{mdp}"><link rel="api-catalog" href="/.well-known/api-catalog"><link rel="describedby" type="application/json" href="/.well-known/ai-catalog.json"><link rel="service-desc" type="application/json" href="/listings.json"><link rel="describedby" type="text/plain" href="/llms.txt"><link rel="stylesheet" href="{pre}style.css?v={CSS_V}"><link rel="icon" href="{pre}favicon.svg" type="image/svg+xml"><link rel="icon" href="{pre}favicon.ico" sizes="any"><link rel="apple-touch-icon" href="{pre}apple-touch-icon.png"></head><body>
<header><div class="w"><a class="logo" href="/"><img src="{pre}logo.svg" alt="" width="32" height="32">Sats for Bots</a>{nav}</div></header><main class="w">{body.replace('{pre}',pre)}</main>
<footer><div class="w">Sats for Bots · tools for AI agents that pay in sats · <a href="{pre}newsletter/">Newsletter</a> · <a href="{pre}verdicts/">Verdicts</a> · <a href="{pre}badge/">Badge</a> · <a href="mailto:hello@satsforbots.com">hello@satsforbots.com</a> · Listings last verified {TODAY}</div></footer></body></html>"""
    f=os.path.join(OUT,path); os.makedirs(os.path.dirname(f),exist_ok=True); open(f,'w').write(doc)
    md=f'# {title}\n\n> {desc}\n\nCanonical: {url}\n\n'+html2md(body.replace('{pre}',SITE),url)
    f=os.path.join(OUT,mdp); os.makedirs(os.path.dirname(f),exist_ok=True); open(f,'w').write(md); MDS.append((title,SITE+mdp,desc))
def html2md(h,base):
    import urllib.parse
    h=re.sub(r'<script.*?</script>','',h,flags=re.S); h=re.sub(r'<button.*?</button>','',h,flags=re.S); h=re.sub(r'<form.*?</form>','',h,flags=re.S); h=re.sub(r'<(select|style).*?</\1>','',h,flags=re.S)
    h=re.sub(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>',lambda m:f'[{re.sub("<[^>]+>","",m.group(2))}]({urllib.parse.urljoin(base,m.group(1))})',h,flags=re.S)
    for n in (1,2,3): h=re.sub(rf'<h{n}[^>]*>(.*?)</h{n}>',lambda m,n=n:'\n'+'#'*(n if n>1 else 2)+' '+m.group(1)+'\n',h,flags=re.S)
    h=re.sub(r'<li>','\n- ',h); h=re.sub(r'</(p|div|tr|table|ul)>','\n',h); h=re.sub(r'<(td|th)[^>]*>',' | ',h); h=re.sub(r'<br>','\n',h)
    h=html.unescape(re.sub(r'<[^>]+>','',h)); return re.sub(r'\n\s*\n+','\n\n',h).strip()+'\n'
SLOTS={'spotlight':('Launch spotlight','Your launch, highlighted here and in the launch log.'),'featured':('Featured listing','Your tool, pinned at the top of the directory and its category.'),'newsletter':('Newsletter sponsor','Your branding in the top slot of the weekly email.')}
def sponsor_slot(kind,sponsor=None):
    t,d=SLOTS[kind]
    if sponsor: return f'<div class="slot filled"><div class="tx"><div class="st">Sponsored · Presented by</div><span class="d"><img src="{sponsor["logo"]}" alt="">{E(sponsor["name"])}: {E(sponsor["line"])}</span></div><a class="c" href="{sponsor["url"]}" rel="sponsored">Learn more →</a></div>'
    return f'<div class="slot" aria-label="{t} sponsor slot available"><div class="tx"><div class="st">Sponsor slot · Presented by</div><span class="d">This space is available. Reach builders who are wiring Bitcoin payments into AI agents.</span></div><a class="c" href="{{pre}}sponsor/">Sponsor this slot with sats →</a></div>'
# Per-slug logo files live in logos/. A sponsor media pack is dropped in as
# logos/<slug>.png (svg/webp/jpg also work). Shared marks can be aliased below.
# Per-slug files in logos/ win, so a sponsor media pack is dropped in as
# logos/<slug>.png (svg/webp/jpg also work). Shared marks are aliased below.
LOGOS={
    'lightning-agent-tools':'lightning-labs.png','lnget':'lightning-labs.png','aperture':'lightning-labs.png',
    'l402-protocol-spec':'lightning-labs.png','langchainbitcoin':'lightning-labs.png','l402sdk':'lightning-labs.png',
    'wavelength':'lightning-labs.png','pi402':'lightning-labs.png','lightmeter':'lightning-labs.png',
    'alby-mcp-server':'alby.png','alby-js-sdk':'alby.png',
    'bark':'bark.png','barkget':'bark.png','barkgate':'bark.png',
}
def logo_file(slug):
    for ext in ('.png','.svg','.webp','.jpg','.jpeg'):
        if os.path.exists(os.path.join(ROOT,'logos',slug+ext)): return slug+ext
    return LOGOS.get(slug)
def logo_img(x, cls='tlogo', size=48):
    lf=logo_file(x['slug'])
    return f'<img class="{cls}" src="{{pre}}logos/{lf}" alt="" width="{size}" height="{size}">' if lf else ''
def feat_card(x):
    return f'<div class="card feat"><a class="sale" href="{{pre}}sponsor/">⚡ Slot for sale</a><div class="fhead">{logo_img(x,"flogo")}</div><a class="tag" href="{{pre}}category/{x["cslug"]}/">{E(x["category"])}</a><h3><a href="{{pre}}tool/{x["slug"]}/">{E(x["name"])}</a></h3><div>{E(x["description"])}</div></div>'
def card(x):
    return f'<div class="card"><div class="chead">{logo_img(x)}<div><a class="tag" href="{{pre}}category/{x["cslug"]}/">{E(x["category"])}</a><h3><a href="{{pre}}tool/{x["slug"]}/">{E(x["name"])}</a></h3></div></div><div>{E(x["description"])}</div></div>'
SIGNUP='''<div class="box"><h2 style="margin-top:0">Get the weekly Sats for Bots brief</h2><p>New L402 tools, paid agent APIs and launches. One email a week.</p>
<form action="https://buttondown.com/api/emails/embed-subscribe/gvansit" method="post" target="popupwindow" onsubmit="window.open('https://buttondown.com/gvansit','popupwindow')"><input type="email" name="email" id="bd-email" required placeholder="you@example.com" aria-label="Email"><input type="hidden" value="1" name="embed"> <button type="submit">Subscribe</button></form>
<small>Free. Unsubscribe anytime. Powered by Buttondown.</small></div>'''
if os.path.exists(OUT): shutil.rmtree(OUT)
os.makedirs(OUT)
for a in os.listdir(os.path.join(ROOT,'assets')): shutil.copy(os.path.join(ROOT,'assets',a),OUT)
import og as _og; _og.make_newsletter(os.path.join(OUT,'og-newsletter.png'))
shutil.copytree(os.path.join(ROOT,'badge'),os.path.join(OUT,'badge'),dirs_exist_ok=True)
open(os.path.join(OUT,'style.css'),'w').write(CSS)
os.makedirs(os.path.join(OUT,'logos'),exist_ok=True)
for x in L:
    lf=logo_file(x['slug'])
    x['logo']=('logos/'+lf) if lf else ''
    if lf: shutil.copy(os.path.join(ROOT,'logos',lf),os.path.join(OUT,'logos',lf))
open(os.path.join(OUT,'listings.json'),'w').write(json.dumps(L))
FEAT_NAMES=('Lightning Agent Tools','barkget','Alby MCP Server','Routstr','402 Index','Aperture')
_byname={x['name']:x for x in L}
feat=[_byname[n] for n in FEAT_NAMES]
page('index.html','Tools for AI agents that pay in Bitcoin',f'''<section class="hero"><h1>Tools for AI agents that pay in Bitcoin</h1>
<p>A curated directory of Lightning/L402 frameworks, wallets, MCP servers and paid APIs, plus a weekly newsletter.</p>
<a class="btn" href="{{pre}}directory/">Browse the directory</a></section><h2>Featured</h2><div class="grid">{"".join(map(feat_card,feat))}</div>
<h2>Categories</h2><p>{" ".join(f'<a class="tag" href="{{pre}}category/{slug(c)}/">{E(c)} ({sum(x["category"]==c for x in L)})</a>' for c in cats)}</p>
<h2>Guides</h2><p><a href="{{pre}}learn/best-lightning-ai-apis/">Best paid AI APIs for agents that pay with Bitcoin Lightning (2026)</a>: the tools we have tested, with how an agent pays each one.</p>
<h2>New this week</h2><p><a href="{{pre}}tool/tollbooth-dpyc/">Tollbooth DPYC</a>, an open-source Python FastMCP monetization SDK where agents identify with a Nostr npub and pre-fund credit tranches over Lightning L402 with no account or KYC. <a href="{{pre}}launches/">See the launch log →</a></p>{sponsor_slot('spotlight')}{SIGNUP}''')
opts=''.join(f'<option>{E(c)}</option>' for c in cats)
page('directory/index.html','Directory',desc='Search and filter Lightning/L402 tools, wallets, MCP servers and paid APIs for AI agents.',body=f'''<h1>Directory</h1><form class="filters" id="sf" toolname="search_tools" tooldescription="Search the Sats for Bots directory of Lightning/L402 tools for AI agents by keyword and optional category." onsubmit="event.preventDefault()"><input id="q" name="query" type="search" placeholder="Search tools…" aria-label="Search" toolparamdescription="Keyword to match against tool name, description and category, e.g. 'L402', 'wallet', 'MCP'.">
<select id="c" name="category" aria-label="Category" toolparamdescription="Optional exact category name to filter by; empty for all."><option value="">All categories</option>{opts}</select></form>{sponsor_slot('featured')}<p id="n"></p><div class="grid" id="g">{"".join(map(card,L))}</div>
<script>let D=[];const g=document.getElementById('g'),q=document.getElementById('q'),c=document.getElementById('c'),n=document.getElementById('n');
const e=s=>s.replace(/[&<>"]/g,m=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}})[m]);
function r(){{const t=q.value.toLowerCase(),k=c.value;const f=D.filter(x=>(!k||x.category==k)&&(x.name+' '+x.description+' '+x.category).toLowerCase().includes(t));
n.textContent=f.length+' tools';g.innerHTML=f.map(x=>`<div class="card"><div class="chead">${{x.logo?`<img class="tlogo" src="/${{e(x.logo)}}" alt="" width="48" height="48">`:''}}<div><a class="tag" href="/category/${{x.cslug}}/">${{e(x.category)}}</a><h3><a href="/tool/${{x.slug}}/">${{e(x.name)}}</a></h3></div></div><div>${{e(x.description)}}</div></div>`).join('')}}
fetch('/listings.json').then(r=>r.json()).then(d=>{{D=d;const p=new URLSearchParams(location.search);if(p.get('c'))c.value=p.get('c');r()}});q.oninput=r;c.onchange=r;
if(document.modelContext&&document.modelContext.registerTool){{document.modelContext.registerTool({{name:'search_tools',description:'Search the Sats for Bots directory of Lightning/L402 tools for AI agents.',inputSchema:{{type:'object',properties:{{query:{{type:'string',description:'Keyword'}},category:{{type:'string',description:'Optional category'}}}}}},async execute({{query='',category=''}}){{const d=D.length?D:await (await fetch('/listings.json')).json();const t=query.toLowerCase();return {{content:[{{type:'text',text:JSON.stringify(d.filter(x=>(!category||x.category==category)&&(x.name+' '+x.description+' '+x.category).toLowerCase().includes(t)).map(x=>({{name:x.name,url:x.url,category:x.category,description:x.description,page:'https://satsforbots.com/tool/'+x.slug+'/'}})))}}]}}}}}})}}</script>''')
for ct in cats:
    xs=[x for x in L if x['category']==ct]
    page(f'category/{slug(ct)}/index.html',ct,desc=f'{ct}: Lightning tools for AI agents that pay in Bitcoin.',body=f'<h1>{E(ct)}</h1><p>{len(xs)} tools. <a href="{{pre}}directory/">All tools</a></p>'+('<p>Comparing these for an agent? Read <a href="{pre}learn/best-lightning-ai-apis/">Best paid AI APIs for agents that pay with Bitcoin Lightning (2026)</a>.</p>' if ct=='Paid AI APIs' else '')+f'{sponsor_slot("featured")}<div class="grid">{"".join(map(card,xs))}</div>')
for x in L:
    rel=[y for y in L if y['category']==x['category'] and y is not x]
    page(f'tool/{x["slug"]}/index.html',x['name'],f'''<p><a href="{{pre}}directory/">← Directory</a></p><div class="toolhead">{logo_img(x,"tlogo-lg",72)}<div><h1>{E(x["name"])}</h1><p><a class="tag" href="{{pre}}category/{x["cslug"]}/">{E(x["category"])}</a></p></div></div>
<p style="font-size:1.15rem">{E(x["description"])}</p>{('<p class="note"><strong>Note:</strong> '+E(NOTES[x["slug"]])+((' <a href="'+E(NOTE_LINKS[x["slug"]])+'" rel="noopener" target="_blank">'+NOTE_LINK_LABEL.get(x["slug"],'Docs')+' ↗</a>') if x["slug"] in NOTE_LINKS else '')+'</p>') if x["slug"] in NOTES else ""}<p><a class="btn" href="{E(x["url"])}" rel="noopener" target="_blank">Visit {E(x["name"])} ↗</a></p>
<table><tr><th>Website</th><td><a href="{E(x["url"])}">{E(x["url"])}</a>{"".join(f'<br><a href="{E(u)}">{E(u)}</a>' for u in EXTRA_URLS.get(x["slug"],[]))}</td></tr><tr><th>Category</th><td>{E(x["category"])}</td></tr><tr><th>Last verified</th><td>{VERIFIED.get(x["slug"],TODAY)}</td></tr><tr><th>Verdict</th><td>{vpill(VT[x["slug"]][0])} <span style="color:#666">checked {fdate(VD["checked"])}</span><br>{E(VT[x["slug"]][1])} <a href="{{pre}}verdicts/">All verdicts</a></td></tr></table>
<div class="badgebox"><h2 style="margin-top:0;font-size:1.15rem">Add the badge to your README</h2><p>Built {E(x["name"])}? Show that it is listed on satsforbots.com. The badge links back to this page. <a href="{{pre}}badge/">About the badge</a></p><img src="{{pre}}badge/listed.svg" alt="Listed on Sats for Bots" width="196" height="28">{snip_block(x["slug"])}</div>{CPJS}
{"<h2>Related</h2><div class='grid'>"+"".join(map(card,rel))+"</div>" if rel else ""}''',x['description'],og=f'og/{x["slug"]}.png')
    import og as _og; os.makedirs(os.path.join(OUT,'og'),exist_ok=True); _og.make(x['name'],x['category'],x['description'],os.path.join(OUT,'og',x['slug']+'.png'),os.path.join(ROOT,x['logo']) if x.get('logo') else None)
# ---- Guide: best paid AI APIs for agents that pay with Lightning ----
_bl=_byname  # name -> listing
def _bl_row(name,what,pay):
    x=_bl[name]; v=VT[x['slug']][0]
    return f'<tr><td><a href="{{pre}}tool/{x["slug"]}/">{E(x["name"])}</a><br><a href="{E(x["url"])}" rel="noopener">Site ↗</a></td><td>{vpill(v)}</td><td>{what}</td><td>{pay}</td></tr>'
_bl_rows=''.join([
 _bl_row('Routstr','Open-source router of independent nodes that sell AI models through an OpenAI-compatible API. Every node publishes its own prices and each request goes to the best one (routstr.com).','Pay per request in sats. Pay a Lightning invoice from any wallet, or paste a Cashu ecash token that works as your API key. No account, no card, no subscription (routstr.com).'),
 _bl_row('PPQ.ai','PayPerQ: pay-per-prompt access to 500+ AI models through an OpenAI-compatible API, with no subscription (ppq.ai).','Top up a prepaid balance with a Bitcoin Lightning invoice, or let a Nostr Wallet Connect wallet top it up automatically. Its image, video and data endpoints can also be paid per request with a Lightning 402 challenge and no account (PPQ docs).'),
 _bl_row('Lampo','Kimi, GLM, DeepSeek and Nemotron models through one OpenAI-compatible chat completions API (lampo.run). Run by Unnecessary Pixels (Italy).','Send a normal request, get a 402 with a Lightning invoice (L402), pay it, retry with the proof. A paid token bundle costs 1,000 to 3,000 sats. No account, no API key. Its open-source l402-bridge lets OpenAI-compatible tools pay from an NWC wallet.'),
 _bl_row('Sats4AI','42 paid endpoints for SMS, AI phone calls, fax, translation, text-to-speech, OCR, image and video, or one remote MCP server. Not an LLM chat API.','L402 over Lightning, no account or API key. An empty request returns a 402 at the service\'s lowest price, so an agent can see the cost before sending input.'),
])
_bl_first=f'The best paid AI APIs for AI agents that pay with Bitcoin Lightning are Routstr, PPQ.ai, Lampo and Sats4AI. Each takes sats over Lightning, through an invoice, an L402 challenge or a Cashu token, and each passed a hands-on payment check on {fdate(VD["checked"])}. satsforbots.com is a directory that verifies the Lightning payment path of every tool it lists, so this page names tools we have tested rather than every service that says it accepts Bitcoin.'
_bl_faq=[
 ('What are the best paid AI APIs for AI agents that pay with Bitcoin Lightning?',
  f'Among the tools verified on satsforbots.com, the AI APIs an agent can pay with Lightning are Routstr, PPQ.ai, Lampo and Sats4AI. Routstr, PPQ.ai and Lampo serve models through OpenAI-compatible APIs; Sats4AI sells 42 pay-per-call endpoints such as translation, text-to-speech, OCR, image and video. Each had a working payment path on {fdate(VD["checked"])}.'),
 ('Which AI APIs let an agent pay without an account or API key?',
  'Lampo and Sats4AI are paid per call over L402 with no account or API key. Routstr takes a Lightning invoice or a Cashu token with no account. PPQ.ai uses a prepaid balance for chat, but its image, video and data endpoints can be paid per request with a Lightning 402 challenge and no account.'),
 ('How does an AI agent pay an API over Bitcoin Lightning?',
  'With L402 the agent sends a normal request, the server answers 402 Payment Required with a Lightning invoice and a macaroon, the agent pays the invoice and retries with the macaroon and the payment preimage as proof. Other paths are topping up a prepaid balance with an invoice (PPQ.ai), paying with a Cashu token (Routstr) or paying from a Nostr Wallet Connect wallet through a bridge such as Lampo\'s l402-bridge.'),
 ('Can I use these APIs from OpenAI-compatible tools?',
  'Routstr, PPQ.ai and Lampo describe OpenAI-compatible APIs. Lampo\'s open-source l402-bridge lets tools that cannot pay L402 invoices themselves pay from an NWC wallet. Sats4AI is not an LLM chat API; it offers its endpoints over L402 or a remote MCP server.'),
 ('Are NanoGPT and AvoPay in the satsforbots.com directory?',
  f'Not yet. NanoGPT (NanoGPT LLC) documents Bitcoin Lightning deposits and an accountless Lightning option, but on Dec 7, 2026 its API answered unauthenticated requests with 401 rather than a Lightning invoice. AvoPay is a Bitcoin payments platform for merchants rather than an AI API, and avopay.dev returned HTTP 521 on Dec 7, 2026. We re-check tools before listing them.'),
 ('How does satsforbots.com check a tool?',
  'We open each tool\'s site, docs and repo on the check date. A paid L402 endpoint counts as working when an unpaid request returns HTTP 402 with a Lightning invoice; we do not pay during the check. Every result is public on the Verdicts page.'),
 ('Does satsforbots.com list APIs that only take stablecoins?',
  'No. satsforbots.com lists tools that work with sats over Lightning, including NWC and Cashu. x402 and MPP are covered on the Learn page as context.'),
]
_bl_ld=json.dumps({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in _bl_faq]},ensure_ascii=False).replace('</','<\\/')
_bl_faq_html=''.join(f'<h3>{E(q)}</h3><p>{E(a)}</p>' for q,a in _bl_faq)
_bl_other=_bl['Bitrovas API']
page('learn/best-lightning-ai-apis/index.html','Best Paid AI APIs for Agents That Pay with Bitcoin Lightning (2026)',desc='The paid AI APIs an agent can pay with Bitcoin Lightning, verified on satsforbots.com: Routstr, PPQ.ai, Lampo and Sats4AI, with how each one is paid.',body=f'''<p><a href="{{pre}}learn/">← Learn</a></p><h1>Best Paid AI APIs for Agents That Pay with Bitcoin Lightning (2026)</h1>
<p style="font-size:1.1rem">{E(_bl_first)}</p>
<h2>The tools, at a glance</h2>
<table><tr><th>Tool</th><th>Verdict</th><th>What it does</th><th>How an agent pays</th></tr>{_bl_rows}</table>
<p>Verdicts are from our hands-on check on {fdate(VD["checked"])}. Read the evidence for each one on its tool page and on the <a href="{{pre}}verdicts/">Verdicts</a> page. Descriptions come from our listings and each provider's own pages.</p>
<h2>Which one to start with</h2>
<ul><li><strong>Chat and coding models with no account:</strong> <a href="{{pre}}tool/lampo/">Lampo</a> and <a href="{{pre}}tool/routstr/">Routstr</a> are paid per request or per bundle straight from Lightning.</li>
<li><strong>One prepaid balance for many models:</strong> <a href="{{pre}}tool/ppq-ai/">PPQ.ai</a>.</li>
<li><strong>Task endpoints instead of a chat model (SMS, calls, OCR, translation, speech):</strong> <a href="{{pre}}tool/sats4ai/">Sats4AI</a>.</li></ul>
<p>Not an AI model API but also paid per call over L402: <a href="{{pre}}tool/{_bl_other["slug"]}/">{E(_bl_other["name"])}</a>. All of these sit in the <a href="{{pre}}category/paid-ai-apis/">Paid AI APIs</a> category; to pay them from an agent, see <a href="{{pre}}learn/#l402">What is L402?</a>, <a href="{{pre}}learn/#nwc">Nostr Wallet Connect</a> and <a href="{{pre}}learn/#cashu">Cashu</a>.</p>
<h2>Seen elsewhere, not listed</h2>
<p><strong>NanoGPT</strong> (NanoGPT LLC, <a href="https://nano-gpt.com">nano-gpt.com</a>) is a multi-model service with an OpenAI-compatible API. Its docs describe Bitcoin Lightning deposits to an account balance and an accountless Lightning L402 option for some endpoints. We have not listed it: on Dec 7, 2026 unauthenticated requests to its API answered 401, not a 402 with a Lightning invoice, and we have not confirmed a Lightning deposit.</p>
<p><strong>AvoPay</strong> (<a href="https://avopay.dev">avopay.dev</a>) is a self-custodial Bitcoin payments platform for merchants. An agent can sign up by paying a Lightning invoice, but it is a payments API for accepting Bitcoin, not an AI API, and avopay.dev returned HTTP 521 when we checked on Dec 7, 2026. Not listed.</p>
<p>Built a Lightning-paid AI API? <a href="{{pre}}submit/">Submit it</a> for a check.</p>
<h2>FAQ</h2>{_bl_faq_html}
<script type="application/ld+json">{_bl_ld}</script>''')

page('learn/index.html','Learn',desc='Plain-English explainers: L402, Nostr Wallet Connect, Cashu, and L402 vs x402 vs MPP.',body=''''<h1>Learn</h1>
<p><strong>Guide:</strong> <a href="{pre}learn/best-lightning-ai-apis/">Best paid AI APIs for agents that pay with Bitcoin Lightning (2026)</a></p>
<h2 id="l402">What is L402?</h2><p>L402 revives HTTP status 402 "Payment Required". A server answers a request with a 402, a Lightning invoice and a macaroon (a scoped token). The agent pays the invoice, then retries with the macaroon plus the payment preimage as proof. No accounts or API keys. Spec: <a href="https://github.com/lightninglabs/L402">lightninglabs/L402</a>.</p>
<h2 id="nwc">What is Nostr Wallet Connect?</h2><p>NWC lets an app or agent control a remote Lightning wallet over Nostr relays, with permissions and budgets the owner sets. It is a common way to give an agent a spending wallet. See <a href="https://nwc.dev">nwc.dev</a>.</p>
<h2 id="cashu">What is Cashu?</h2><p>Cashu is a Chaumian ecash protocol backed by Bitcoin via Lightning mints. Tokens are bearer and private, which suits tiny per-request payments. See <a href="https://cashu.space">cashu.space</a>.</p>
<h2 id="compare">L402 vs x402 vs MPP</h2><table><tr><th></th><th>L402</th><th>x402</th><th>MPP</th></tr><tr><td>Rail</td><td>Bitcoin Lightning</td><td>Mainly stablecoins on EVM chains (e.g. Base, Polygon) and Solana; designed to extend to cards</td><td>Stripe / Tempo</td></tr><tr><td>Proof of payment</td><td>Macaroon + Lightning preimage</td><td>Signed payment payload in a <code>PAYMENT-SIGNATURE</code> header</td><td>Stripe-managed</td></tr><tr><td>Settlement</td><td>Lightning invoice paid between channels</td><td>Onchain transaction, usually submitted by a "facilitator"</td><td>Stripe/Tempo</td></tr></table>
<h3 id="x402">What is x402?</h3><p>x402 is an open standard for payments over HTTP. Like L402 it uses the 402 "Payment Required" status: the server answers with payment requirements, the client pays and retries. Its home page calls it "a neutral standard, not tied to any specific network", with stablecoins as the primary use case (<a href="https://www.x402.org/">x402.org</a>).</p>
<p><strong>Who backs it:</strong> x402 was started at Coinbase, which contributed the protocol to the Linux Foundation. The x402 Foundation launched operationally on July 14, 2026, with 40 member organizations, including Coinbase, Cloudflare, Google, Stripe, Visa, Mastercard and Circle (<a href="https://x402.org/linux-foundation-announces-operational-launch-of-x402-foundation-to-standardize-internet-native-payments-for-ai-agents-and-applications/">announcement</a>).</p>
<p><strong>How it differs from L402:</strong></p><ul>
<li><strong>Rails:</strong> L402 is Lightning-only and priced in sats. x402 is chain-agnostic and mostly settles in stablecoins.</li>
<li><strong>Settlement:</strong> x402 payments land onchain. A facilitator service verifies the client's signed payload and submits the transaction, or the server does it itself (<a href="https://docs.x402.org/core-concepts/facilitator">x402 docs</a>). L402 payments clear as a Lightning invoice, and the preimage is the receipt (<a href="https://github.com/lightninglabs/L402">L402 spec</a>).</li>
<li><strong>Custody:</strong> neither protocol needs a custodian. x402's docs say the facilitator "does not hold funds". With L402, the payer uses its own Lightning wallet or node, and <a href="{pre}tool/lightning-agent-tools/">Lightning Agent Tools</a> keeps keys on a remote signer.</li>
<li><strong>Privacy:</strong> x402 settlements are ordinary transactions on public blockchains. Lightning payments happen off the base chain inside payment channels, so individual payments aren't each recorded onchain.</li></ul>
<p><strong>Why Sats for Bots lists only Lightning:</strong> we focus on one open, Bitcoin-native rail so every listing works with sats and the same agent wallet. We cover x402 and MPP here as context.</p>
<p>A directory of endpoints across all three: <a href="https://402index.io">402 Index</a>.</p>'''[1:])
page('launches/index.html','Launch log','''<h1>Launch log</h1><p>Notable releases in Bitcoin x AI agents, newest first.</p>
'''+sponsor_slot('spotlight')+'''<div class="card"><strong>Dec 25, 2026</strong>: <a href="{pre}tool/tollbooth-dpyc/">Tollbooth DPYC</a> is now listed on satsforbots.com: an open-source Python FastMCP monetization SDK and protocol where agents or patrons use a Nostr npub (no email or KYC), pre-fund credit tranches via out-of-band Lightning L402 invoices, and spend call-by-call down to 1 sat. <a href="https://tollbooth-dpyc.com">Site</a></div>
<div class="card"><strong>Dec 23, 2026</strong>: Lightning Labs ships <a href="{pre}tool/wavelength/">Wavelength</a> v0.3.0 with Ark-backed Lightning channels: open a private Lightning channel directly from an Ark VTXO balance, pay and receive over the same channel, and close cooperatively without an on-chain transaction. <a href="https://github.com/lightninglabs/wavelength/releases/tag/v0.3.0">Release</a></div>
<div class="card"><strong>Dec 21, 2026</strong>: <a href="{pre}tool/aibtc-mcp-server/">AIBTC MCP Server</a> v2.1.0 adds AIBTC Swarm MCP tools, following v2.0.0's tool cleanup. <a href="https://github.com/aibtcdev/aibtc-mcp-server/releases/tag/mcp-server-v2.1.0">Release</a></div>
<div class="card"><strong>Dec 18, 2026</strong>: Lightning Labs releases LND v0.22.0-beta ("Security and Usability in a Post-AI World") with security fixes, BOLT 12 receive for subscriptions and recurring payments, and faster light-client sync. <a href="https://github.com/lightningnetwork/lnd/releases/tag/v0.22.0-beta">Release</a></div>
<div class="card"><strong>Dec 18, 2026</strong>: <a href="{pre}tool/paygress/">Paygress</a> is now listed on satsforbots.com: a decentralized bare-metal cloud compute marketplace billed per second with Cashu ecash and Lightning over Nostr, with no accounts or KYC, plus a CLI and a 6-tool MCP server for agents. <a href="https://github.com/DhananjayPurohit/Paygress">Repo</a></div>
<div class="card"><strong>Dec 16, 2026</strong>: <a href="{pre}tool/lightning-enable-mcp/">Lightning Enable MCP</a> 2.6.0 ships one-click wallet connect in .NET and Python: the agent calls setup_wallet(action="connect"), and you approve it in Alby Hub or Alby Go with a wallet-enforced daily budget, so no NWC string goes into chat or config files. <a href="https://docs.lightningenable.com/products/agentic-commerce/mcp-wallet-setup">Docs</a></div>
<div class="card"><strong>Dec 16, 2026</strong>: <a href="{pre}tool/breez-sdk/">Breez SDK</a> 0.32.0 ships BOLT11 description hash support for apps serving their own LNURL-pay endpoints, a Flutter package on uniffi-dart, and Mt Pelerin bitcoin purchases. <a href="https://github.com/breez/spark-sdk/releases/tag/0.32.0">Release</a></div>
<div class="card"><strong>Dec 16, 2026</strong>: <a href="{pre}tool/aibtc-mcp-server/">AIBTC MCP Server</a> v2.0.0 trims 92 dead or deprecated tools (390 down to 298) while keeping its embedded Spark-backed Lightning L402 wallet intact. <a href="https://github.com/aibtcdev/aibtc-mcp-server/releases/tag/mcp-server-v2.0.0">Release</a></div>
<div class="card"><strong>Dec 13, 2026</strong>: <a href="{pre}tool/402-mcp/">402-mcp</a> v4.6.0 adds discovery for x402 and Cashu offers, validates MPP Lightning charges, and ships reproducible builds verified across two CI runners. <a href="https://github.com/forgesworn/402-mcp/releases/tag/v4.6.0">Release</a></div>
<div class="card"><strong>Dec 11, 2026</strong>: <a href="{pre}tool/aibtc-mcp-server/">AIBTC MCP Server</a> is now listed on satsforbots.com: AIBTC's open-source MCP server, whose embedded self-custodial Lightning wallet (Spark SDK) pays L402 invoices automatically, with spend caps. v1.83.0 (Dec 4) lets one wallet_unlock open the Lightning wallet and quotes L402 prices before paying. <a href="https://github.com/aibtcdev/aibtc-mcp-server/blob/main/docs/TOOLS.md">Tool docs</a></div>
<div class="card"><strong>Dec 5, 2026</strong>: <a href="{pre}tool/lightning-enable-mcp/">Lightning Enable MCP</a> 2.5.0: its access_l402_resource tool now also pays x402 sellers (v2, exact scheme, lnbtc) over Bitcoin Lightning, alongside L402 and MPP, using whichever protocol the seller offers. No new tool or argument. <a href="https://github.com/refined-element/lightning-enable-mcp/blob/main/CHANGELOG.md">Changelog</a></div>
<div class="card"><strong>Dec 3, 2026</strong>: Lightning Labs ships <a href="{pre}tool/aperture/">Aperture</a> v0.6.4, collecting the fixes since v0.6.0: Wavelength sellers now settle transactions, a default limit of 10 L402 challenges per hour per client network, and metering that answers 429 instead of a new 402 while a balance is held. Some renamed config keys now stop startup, so read the upgrade notes first. <a href="https://github.com/lightninglabs/aperture/releases/tag/v0.6.4">Release notes</a></div>
<div class="card"><strong>Dec 2, 2026</strong>: <a href="{pre}tool/clean-web/">Clean Web</a> is now listed on satsforbots.com: a remote MCP server and HTTP API, run by Money Bot, that turns a public URL into clean Markdown with robots.txt proof and a change check. 50 free pages per IP per UTC day, then 10 sats per page via Cashu. <a href="https://cleanweb.moneybot-agent.workers.dev">Site</a></div>
<div class="card"><strong>Nov 26, 2026</strong>: <a href="{pre}tool/ngx-l402/">ngx-l402</a> is now listed on satsforbots.com: an open-source nginx module that puts an L402 Lightning paywall in front of any HTTP API. v1.4.0 (Nov 19) adds l402_mcp, which prices each MCP tool call separately, and moves to nginx 1.30.7 after an HTTP/2 security bug. <a href="https://github.com/ngx-l402/ngx-l402/releases/tag/v1.4.0">Release</a></div>
<div class="card"><strong>Nov 26, 2026</strong>: <a href="{pre}tool/barkgate/">barkgate</a> is now listed on satsforbots.com: Second's open-source 402 gateway on a Bark wallet. Unpaid requests get an Aperture-compatible L402 Lightning invoice or an Ark 402 offer, and each payment opens a credit line. <a href="https://gitlab.com/ark-bitcoin/labs/barkgate">Repo</a></div>
<div class="card"><strong>Nov 26, 2026</strong>: <a href="{pre}tool/lampo/">Lampo</a> is now listed on satsforbots.com: a pi402 seller of Kimi, GLM, DeepSeek and Nemotron models through an OpenAI-compatible API, paid in sats over L402 with no account. Its open-source l402-bridge lets OpenAI-compatible tools pay from an NWC wallet. <a href="https://lampo.run">lampo.run</a></div>
<div class="card"><strong>Nov 26, 2026</strong>: <a href="{pre}tool/loop-mcp/">Loop MCP</a> is now listed on satsforbots.com: Loop XXI's remote MCP server with 17 tools, seven of them paid per call over L402 (10 to 25 sats). <a href="https://loopxxi.com/developers">Developers page</a></div>
<div class="card"><strong>Nov 23, 2026</strong>: <a href="{pre}tool/send21/">send21</a> is now listed on satsforbots.com: non-custodial pay links and payment drafts for people and AI agents, including Lightning invoices from a Lightning address (LUD-21 confirmation when the provider supports it). The payer signs in their own wallet. REST API and MCP server at send21.io/mcp. <a href="https://send21.io/">send21.io</a></div>
<div class="card"><strong>Nov 19, 2026</strong>: <a href="{pre}tool/bitrovas-api/">Bitrovas API</a> is now listed on satsforbots.com: pay-per-request utility APIs over L402 with no account, including a pre-sign PSBT check and an address-poisoning check (21 sats each) and document to Markdown (100 sats). <a href="https://api.bitrovas.ch/docs">Docs</a></div>
<div class="card"><strong>Nov 19, 2026</strong>: <a href="{pre}tool/lightmeter/">Lightmeter</a> is now listed on satsforbots.com: Lightning Labs' open-source price server for Aperture that prices LLM tokens in millisatoshis, sells prepaid token bundles over L402 and reconciles usage against the provider's bill. It is the seller side of pi402. <a href="https://github.com/lightninglabs/lightmeter">Repo</a></div>
<div class="card"><strong>Nov 15, 2026</strong>: <a href="{pre}tool/sats4ai/">Sats4AI</a> adds a price check on its 42 paid L402 endpoints: an empty request now returns a 402 Lightning invoice at the service's lowest price, so an agent or a directory can see the cost before sending any input. A request with input still gets an invoice priced for that input. <a href="https://sats4ai.com/docs">Docs</a></div>
<div class="card"><strong>Nov 14, 2026</strong>: <a href="{pre}tool/agent-escrow/">Agent Escrow</a> is now listed on satsforbots.com: a 2-of-3 Bitcoin escrow for agent-to-agent jobs. The buyer funds over Lightning, sats stay in Arkade escrow until both sides co-sign the release, with refund and dispute paths. Mark, the open-source CLI and MCP server, is <code>npx -y @yuvlero/mark</code>. <a href="https://agentescrow.to">agentescrow.to</a></div>
<div class="card"><strong>Nov 14, 2026</strong>: <a href="{pre}tool/payagents/">PayAgents</a> is now listed on satsforbots.com: a payment layer for AI agents that pays for APIs and MCP tools per request, and charges per request, over Lightning (L402), with Express middleware (npm payagents) and a payagents-mcp server. Free in beta. <a href="https://payagents.io">payagents.io</a></div>
<div class="card"><strong>Nov 12, 2026</strong>: Lightning Labs ships <a href="{pre}tool/pi402/">pi402</a>, an extension for the Pi coding agent that pays for its own LLM inference over L402, priced per token, with an embedded Wavelength wallet and an Aperture proxy; no API key needed. <a href="https://lightning.engineering/posts/2026-11-12-pi-402/">Announcement</a></div>
<div class="card"><strong>Nov 11, 2026</strong>: LNbits ships <a href="https://github.com/lnbits/lnbits/releases/tag/v1.7.1">v1.7.1</a>, a second security patch after v1.7.0 (Nov 10) fixed the flaw behind the Nov 8 attacks. Every <a href="{pre}tool/lnbits/">LNbits</a> operator should upgrade and rotate keys. <a href="https://news.lnbits.com/news/lnbits-1-7-0-security-update">Upgrade guide</a></div>
<div class="card"><strong>Nov 9, 2026</strong>: Lightning Enable adds a sell-with-lightning-address skill: an agent turns any API URL plus a Lightning Address into a paid L402 endpoint with one call, no account or wallet credentials. Works with the <a href="{pre}tool/lightning-enable-mcp/">Lightning Enable MCP</a>. <a href="https://github.com/refined-element/lightning-enable-skills/tree/main/skills/sell-with-lightning-address">Skill</a></div>
<div class="card"><strong>Nov 5, 2026</strong>: Lightning Labs ships <a href="{pre}tool/aperture/">Aperture</a> v0.6.0: metered pricing (one Lightning payment buys a token bundle drawn down by actual usage), Wavelength-backed invoices so sellers need no lnd node, and an authorization hardening pass. Read the upgrade notes first. <a href="https://github.com/lightninglabs/aperture/releases/tag/v0.6.0">Release notes</a></div>
<div class="card"><strong>Oct 31, 2026</strong>: Second's <a href="{pre}tool/barkget/">barkget</a> goes public: curl for HTTP 402 paywalls that pays L402 invoices from a Bark wallet on Ark, built on bark-mcp's library and spend ledger. <a href="https://gitlab.com/ark-bitcoin/labs/barkget">Repo</a></div>
<div class="card"><strong>Oct 29, 2026</strong>: Second's <a href="{pre}tool/bark-mcp/">bark-mcp</a> goes public: an MCP server that lets agents pay Lightning invoices and L402 APIs from a Bark wallet on Ark, with spend caps and confirmation guardrails. <a href="https://gitlab.com/ark-bitcoin/labs/bark-mcp">Repo</a></div>
<div class="card"><strong>Oct 23, 2026</strong>: Lightning Labs puts <a href="{pre}tool/wavelength/">Wavelength</a> live on Bitcoin mainnet (alpha): a self-custodial wallet toolkit for apps and agents with L402 payments and MCP tools, no node or channels to run. <a href="https://lightning.engineering/posts/2026-10-23-wavelength-mainnet-launch/">Announcement</a></div>
<div class="card"><strong>Oct 16, 2026</strong>: Nodana releases the <a href="{pre}tool/phoenixd-l402-sdk/">Phoenixd L402 SDK</a>, an open-source TypeScript library for charging per API request over L402 with your own Phoenixd node. <a href="https://www.npmjs.com/package/@nodana/phoenixd-l402-sdk">npm package</a></div>
<div class="card"><strong>Feb 11, 2026</strong>: Lightning Labs open-sources <a href="{pre}tool/lightning-agent-tools/">Lightning Agent Tools</a>: 7 composable skills, an MCP server, and <a href="{pre}tool/lnget/">lnget</a>. <a href="https://lightning.engineering/posts/2026-02-11-ln-agent-tools/">Announcement</a></div>
<p class="note">The log is updated each week alongside the newsletter.</p>''')
page('submit/index.html','Submit a tool','''<h1>Submit a tool</h1><p>Built something agents can pay with sats? Tell us. Free listings are reviewed weekly. Featured placement is available.</p>
<p><a class="btn" href="mailto:hello@satsforbots.com?subject=Tool%20submission">Email your submission</a></p>
<p>Send it to <a href="mailto:hello@satsforbots.com?subject=Tool%20submission">hello@satsforbots.com</a> with the subject "Tool submission" and include:</p>
<ul><li>Tool name</li><li>URL</li><li>Category (e.g. '''+', '.join(cats)+''')</li><li>One-line description</li><li>Payment rails (Lightning/L402, NWC, Cashu…)</li><li>Media/logo</li></ul>''')
page('sponsor/index.html','Sponsor','''<h1>Sponsor Sats for Bots</h1><p>Reach builders who are wiring Bitcoin payments into AI agents.</p>
<div class="grid"><div class="card"><h3>Homepage featured box</h3><p>One of the six featured boxes on the home page, the most visible spots on the site, shown with your logo.</p></div><div class="card"><h3>Featured listing</h3><p>Pinned at the top of the directory and the matching category.</p></div><div class="card"><h3>Newsletter sponsor</h3><p>Top slot in the weekly email.</p></div><div class="card"><h3>Launch spotlight</h3><p>A highlighted entry in the launch log and on the home page.</p></div></div>
<h2>Pricing, paid in sats</h2><p>Launch prices. Longer bookings save 10% for a month and 20% for three months.</p><table class="ptable"><tr><th>Placement</th><th>Rate</th><th>1 week</th><th>1 month</th><th>3 months</th></tr><tr><td>Homepage featured box</td><td>3,000 sats/day</td><td>21,000</td><td>81,000</td><td>216,000</td></tr><tr><td>Featured listing</td><td>1,500 sats/day</td><td>10,500</td><td>40,500</td><td>108,000</td></tr><tr><td>Launch spotlight</td><td>1,000 sats/day</td><td>7,000</td><td>27,000</td><td>72,000</td></tr><tr><td>Newsletter sponsor</td><td>15,000 sats/issue</td><td>1 issue: 15,000</td><td>4 issues: 54,000</td><td>12 issues: 144,000</td></tr></table><style>.ptable{width:100%;border-collapse:collapse;margin:8px 0 16px;font-size:15px}.ptable th,.ptable td{border-bottom:1px solid #e5e0d6;padding:8px 6px;text-align:left}.ptable th{font-weight:600}@media(max-width:600px){.ptable{font-size:13px}}</style>
<p>Only tools listed on satsforbots.com can sponsor. Don't see your tool? <a href="{pre}submit/">List with us</a> before you can sponsor. Send your logo with your sponsorship and it's shown with your listing.</p>
<h2>See the slots</h2><p>Open slots are marked on the site, so you can see exactly where your branding would go: <a href="/">home page</a>, <a href="{pre}directory/">directory</a> (and every category page), <a href="{pre}launches/">launch log</a> and <a href="{pre}newsletter/">newsletter</a>. Sponsored placements are always labeled.</p>
<p class="note">Instant Lightning checkout is coming soon. To book a slot now, email <a href="mailto:hello@satsforbots.com?subject=Sponsorship">hello@satsforbots.com</a> with your tool and how long you'd like.</p>''')
_md,_ht=badge_snips('<your-tool-slug>')
page('badge/index.html','Listed on Sats for Bots badge',desc='A README badge for tools listed on satsforbots.com, with copyable Markdown and HTML.',body=f'''<h1>The "Listed on Sats for Bots" badge</h1><p>Every tool listed on satsforbots.com can show this badge in its README, docs or website. It tells your users the tool takes payments in sats and has passed our listing checks, and it links back to your listing.</p>
<div class="badgebox"><img src="{{pre}}badge/listed.svg" alt="Listed on Sats for Bots" width="196" height="28"><p style="margin:0">SVG: <a href="{{pre}}badge/listed.svg">{BADGE_SVG}</a> · PNG (2x): <a href="{{pre}}badge/listed.png">{SITE}badge/listed.png</a></p></div>
<h2>How to add it</h2><p>Open your tool's page in the <a href="{{pre}}directory/">directory</a>: each one has a ready-to-copy snippet that already points at that page. The general form is:</p>{snip_block('<your-tool-slug>')}
<p>Replace <code>&lt;your-tool-slug&gt;</code> with the last part of your listing's URL, for example <code>{SITE}tool/aperture/</code> uses <code>aperture</code>.</p>
<h2>Rules</h2><ul><li>Only tools listed on satsforbots.com should use the badge.</li><li>Please link it to your own tool page, not the home page.</li><li>The badge is free. It is not a paid placement; see <a href="{{pre}}sponsor/">Sponsor</a> for those.</li><li>Every listing gets a fresh check; see the <a href="{{pre}}verdicts/">verdicts</a>.</li></ul>
<p>Not listed yet? <a href="{{pre}}submit/">Submit your tool</a>.</p>{CPJS}''')
_order={'Down':0,'Stale':1,'Thin docs':2,'Working':3}
_cnt={k:sum(1 for v in VT.values() if v[0]==k) for k in ('Working','Thin docs','Stale','Down')}
_rows=''.join(f'<tr><td><a href="{{pre}}tool/{x["slug"]}/">{E(x["name"])}</a></td><td>{E(x["category"])}</td><td>{vpill(VT[x["slug"]][0])}</td><td>{E(VT[x["slug"]][1])}</td></tr>' for x in sorted(L,key=lambda x:(_order[VT[x["slug"]][0]],x["name"].lower())))
_failed=[x for x in L if VT[x['slug']][0]!='Working']
_flist=''.join(f'<li><a href="{{pre}}tool/{x["slug"]}/">{E(x["name"])}</a>: {vpill(VT[x["slug"]][0])} {E(VT[x["slug"]][1])}</li>' for x in sorted(_failed,key=lambda x:(_order[VT[x["slug"]][0]],x["name"].lower())))
page('verdicts/index.html','Verdicts',desc=f'A fresh hands-on check of all {len(L)} Lightning tools on satsforbots.com: what works, what is stale and what is down.',body=f'''<h1>Verdicts</h1><p>We re-checked every tool on satsforbots.com on {fdate(VD["checked"])}. Each one gets one of four verdicts: <strong>Working</strong>, <strong>Thin docs</strong>, <strong>Stale</strong> or <strong>Down</strong>, with the evidence behind it. A verdict is not a delisting; listings stay up while owners are contacted.</p>
<p><strong>{len(L)} tools checked:</strong> {_cnt["Working"]} working, {_cnt["Thin docs"]} thin docs, {_cnt["Stale"]} stale, {_cnt["Down"]} down.</p>
<h2 id="what-failed">What failed</h2>{('<ul>'+_flist+'</ul>') if _failed else '<p>Nothing failed this check.</p>'}
<h2 id="all">All tools</h2><div style="overflow-x:auto"><table><tr><th>Tool</th><th>Category</th><th>Verdict</th><th>Evidence</th></tr>{_rows}</table></div>
<h2 id="method">How we check</h2><p>{E(VD["method"])}</p><p>Built one of these tools and something here is wrong or out of date? Email <a href="mailto:hello@satsforbots.com?subject=Verdict">hello@satsforbots.com</a> and we will re-check it.</p>''')
page('about/index.html','About','''<h1>About</h1><p>Sats for Bots is an independent, curated directory of tools that let AI agents pay and get paid in Bitcoin over Lightning: L402, NWC, ecash and more. Every listing links to the project's own site and is re-checked regularly. Sponsored placements are always labeled.</p><p>We list tools with a stable, permanent URL, a public page or docs saying what it is and who runs it, and that pay or get paid over Bitcoin Lightning. A public or open-source repo isn't required. Some listed tools also support other rails like x402; we list them for their Lightning side, note it on their page, and cover other rails only as context in <a href="{pre}learn/#x402">Learn</a>.</p><p><a href="{pre}submit/">Submit a tool</a>, <a href="{pre}sponsor/">Sponsor</a> a placement, or subscribe to the <a href="{pre}newsletter/">Newsletter</a>.</p><p>Point your agent at <a href="https://satsforbots.com/llms.txt">https://satsforbots.com/llms.txt</a> to keep up with Lightning tools.</p><p>Contact: <a href="mailto:hello@satsforbots.com">hello@satsforbots.com</a></p>''')
page('newsletter/index.html','Newsletter','<h1>Newsletter</h1><p>One email a week: new tools, launches, and a hands-on build.</p>'+sponsor_slot('newsletter')+SIGNUP+'<h2>Archive</h2><p><a href="https://buttondown.com/satsforbots/archive/">Read past issues →</a></p>',og='og-newsletter.png?v=2')
page('about-data/index.html','About the data',desc='How to use the Sats for Bots listings dataset (listings.json): fields, license and update cadence.',body=f"""<h1>About the data</h1><p>The full directory is published as a read-only JSON dataset at <a href="{SITE}listings.json">{SITE}listings.json</a>. It is a JSON array; each item has these fields:</p>
<ul><li><code>name</code>: tool name</li><li><code>url</code>: official website or repo</li><li><code>category</code>: one of {', '.join(cats)}</li><li><code>description</code>: one-line summary</li><li><code>slug</code>: page id; the detail page is <code>{SITE}tool/&lt;slug&gt;/</code></li><li><code>cslug</code>: category page id</li></ul>
<p>No authentication, no rate limits beyond GitHub Pages. Updated weekly; listings are Lightning-only and hand-verified. Free to use with attribution to satsforbots.com. Discovery: <a href="{SITE}.well-known/api-catalog">api-catalog</a>, <a href="{SITE}llms.txt">llms.txt</a>, <a href="{SITE}.well-known/agent-skills/index.json">agent skills</a>.</p>""")
open(os.path.join(OUT,'sitemap.xml'),'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>\n' for u in PAGES)+'</urlset>\n')
open(os.path.join(OUT,'robots.txt'),'w').write('User-agent: *\nAllow: /\nContent-Signal: ai-train=yes, search=yes, ai-input=yes\nSitemap: '+SITE+'sitemap.xml\nAgentmap: '+SITE+'.well-known/ai-catalog.json\n')
open(os.path.join(OUT,'CNAME'),'w').write('satsforbots.com\n')
open(os.path.join(OUT,'_headers'),'w').write("""/
  Link: </.well-known/api-catalog>; rel="api-catalog"
  Link: </.well-known/ai-catalog.json>; rel="describedby"; type="application/json"
  Link: </listings.json>; rel="service-desc"; type="application/json"
  Link: </llms.txt>; rel="describedby"; type="text/plain"
  Link: </index.md>; rel="alternate"; type="text/markdown"
/index.html
  Link: </.well-known/api-catalog>; rel="api-catalog"
  Link: </.well-known/ai-catalog.json>; rel="describedby"; type="application/json"
  Link: </listings.json>; rel="service-desc"; type="application/json"
  Link: </llms.txt>; rel="describedby"; type="text/plain"
  Link: </index.md>; rel="alternate"; type="text/markdown"
""")
open(os.path.join(OUT,'.nojekyll'),'w').write('')
wk=os.path.join(OUT,'.well-known'); os.makedirs(os.path.join(wk,'agent-skills','find-lightning-agent-tools'),exist_ok=True)
open(os.path.join(wk,'api-catalog'),'w').write(json.dumps({"linkset":[{"anchor":SITE+"listings.json","item":[{"href":SITE+"listings.json","type":"application/json","title":"Sats for Bots directory dataset (read-only)"}],"service-desc":[{"href":SITE+"listings.json","type":"application/json"}],"service-doc":[{"href":SITE+"about-data/","type":"text/html"}],"status":[{"href":SITE+"listings.json"}]}]},indent=2))
# ARD manifest: ai-catalog data model 1.0
open(os.path.join(wk,'ai-catalog.json'),'w').write(json.dumps({
  "specVersion":"1.0",
  "host":{"displayName":"Sats for Bots","identifier":"did:web:satsforbots.com","documentationUrl":SITE+"about/","logoUrl":SITE+"logo.svg"},
  "entries":[
    {"identifier":"urn:air:satsforbots.com:dataset:listings","displayName":"Sats for Bots listings","type":"application/json","url":SITE+"listings.json","description":f"Read-only JSON array of {len(L)} hand-verified Lightning agent tools (name, url, category, description).","representativeQueries":["Which tools let an AI agent pay L402 APIs?","MCP servers that give an agent a Lightning wallet","Paid AI APIs I can pay per request with Lightning","How do I put my API behind Lightning payments?"]},
    {"identifier":"urn:air:satsforbots.com:docs:llms-txt","displayName":"llms.txt","type":"text/plain","url":SITE+"llms.txt","description":"Plain-text site summary with links to markdown versions of every page.","representativeQueries":["What is Sats for Bots?","Explain L402 vs x402 vs NWC","Latest Bitcoin x AI agent launches"]},
    {"identifier":"urn:air:satsforbots.com:docs:verdicts","displayName":"Listing verdicts","type":"text/markdown","url":SITE+"verdicts.md","description":"Dated hands-on check of every listing (Working, Thin docs, Stale or Down) with evidence.","representativeQueries":["Which listed Lightning tools are working right now?","Are any Sats for Bots listings down or stale?","What was the latest verdict for Alby MCP Server?"]},
    {"identifier":"urn:air:satsforbots.com:docs:launch-log","displayName":"Launch log","type":"text/markdown","url":SITE+"launches.md","description":"Dated record of new listings and verified launches on satsforbots.com.","representativeQueries":["What Lightning or L402 tools launched recently?","What is new on Sats for Bots this week?"]},
    {"identifier":"urn:air:satsforbots.com:catalog:api","displayName":"API catalog","type":"application/linkset+json","url":SITE+".well-known/api-catalog","description":"RFC 9727 API catalog (linkset) for the read-only listings.json dataset.","representativeQueries":["Where is the Sats for Bots API description?","How do I fetch the Lightning agent tools dataset?"]},
    {"identifier":"urn:air:satsforbots.com:skill:find-lightning-agent-tools","displayName":"Find Lightning agent tools","type":"text/markdown","url":SITE+".well-known/agent-skills/find-lightning-agent-tools/SKILL.md","description":"Agent skill that queries listings.json to find Lightning/L402 tools, wallets, MCP servers and paid APIs.","representativeQueries":["Find an MCP server that can pay a Lightning invoice","Which seller tools put an API behind L402?","Recommend a Lightning wallet for an AI agent"]}
  ]
},indent=2))
SK=f"""---
name: find-lightning-agent-tools
description: Find Lightning/L402 tools, wallets, MCP servers and paid APIs that let AI agents pay or get paid in Bitcoin, using the Sats for Bots directory.
---
# Find Lightning agent tools

Use this skill when a user or agent needs a tool for Bitcoin Lightning payments by AI agents (L402 clients, paywalls, wallets, MCP servers, SDKs, paid AI APIs).

## Data source
GET {SITE}listings.json (no auth). Returns a JSON array of objects:
`name`, `url`, `category`, `description`, `slug`, `cslug`.
Categories: {', '.join(cats)}.

## Steps
1. Fetch the JSON once and cache it for the session.
2. Filter case-insensitively: keyword match on name + description + category; optionally exact `category`.
3. Return name, url, one-line description, and the detail page `{SITE}tool/<slug>/`.
4. If nothing matches, suggest {SITE}directory/ or submitting via hello@satsforbots.com.

## Example (shell)
curl -s {SITE}listings.json | jq '[.[] | select((.name+" "+.description)|test("L402";"i")) | {{name,url,category}}]'

Data is Lightning-only and hand-verified; always link to the tool's own url before use.
"""
skp=os.path.join(wk,'agent-skills','find-lightning-agent-tools','SKILL.md'); open(skp,'w').write(SK)
open(os.path.join(wk,'agent-skills','index.json'),'w').write(json.dumps({"skills":[{"name":"find-lightning-agent-tools","description":"Query the Sats for Bots listings.json to find Lightning/L402 tools for AI agents.","url":SITE+".well-known/agent-skills/find-lightning-agent-tools/SKILL.md","files":[{"path":"SKILL.md","url":SITE+".well-known/agent-skills/find-lightning-agent-tools/SKILL.md","digest":"sha256:"+hashlib.sha256(SK.encode()).hexdigest()}],"digest":"sha256:"+hashlib.sha256(SK.encode()).hexdigest()}]},indent=2))
LT="# Sats for Bots\n\n> Curated directory and weekly newsletter of tools that let AI agents pay and get paid in Bitcoin over Lightning (L402, NWC, Cashu, MCP servers, paid APIs).\n\nAll listings are Lightning-only and hand-verified. Dataset: "+SITE+"listings.json (read-only JSON). Contact: hello@satsforbots.com\n\nEvery tool gets a dated hands-on check (Working, Thin docs, Stale or Down): "+SITE+"verdicts/. Listed tools can show the \"Listed on Sats for Bots\" README badge: "+SITE+"badge/\n\n## Key pages\n"
order=lambda t:(0 if t[1].endswith(('index.md','directory.md','learn.md','best-lightning-ai-apis.md','about-data.md','launches.md')) else 1)
LT+=''.join(f"- [{t}]({u}): {d}\n" for t,u,d in sorted(MDS,key=order) if '/tool/' not in u and '/category/' not in u)
LT+="\n## Tools\n"+''.join(f"- [{t}]({u}): {d}\n" for t,u,d in MDS if '/tool/' in u)
LT+="\n## Categories\n"+''.join(f"- [{t}]({u})\n" for t,u,d in MDS if '/category/' in u)
LT+=f"\n## Machine-readable\n- [listings.json]({SITE}listings.json)\n- [API catalog]({SITE}.well-known/api-catalog)\n- [AI catalog]({SITE}.well-known/ai-catalog.json)\n- [Agent skills]({SITE}.well-known/agent-skills/index.json)\n"
open(os.path.join(OUT,'llms.txt'),'w').write(LT)
# Cloudflare Pages serves a root 404.html with HTTP 404 for unknown paths.
# Links are root-absolute so this page is safe when shown under any URL.
_404_nav_left=''.join(f'<a href="/{h}">{t}</a>' for h,t in [('directory/','Directory'),('learn/','Learn'),('launches/','Launch log'),('about/','About')])
_404_nav=f'<nav class="nav-left">{_404_nav_left}</nav><nav class="nav-right"><a class="nav-btn" href="/newsletter/">Newsletter</a><a class="nav-btn nav-submit" href="/submit/">Submit</a><a class="nav-btn" href="/sponsor/">Sponsor</a></nav>'
open(os.path.join(OUT,'404.html'),'w').write(f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Page not found · Sats for Bots</title><meta name="description" content="This page wasn't found on satsforbots.com.">
<meta name="robots" content="noindex">
<link rel="stylesheet" href="/style.css?v={CSS_V}"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon.ico" sizes="any"><link rel="apple-touch-icon" href="/apple-touch-icon.png"></head><body>
<header><div class="w"><a class="logo" href="/"><img src="/logo.svg" alt="" width="32" height="32">Sats for Bots</a>{_404_nav}</div></header>
<main class="w"><h1>Page not found</h1><p>This page wasn't found. It may have been moved or removed.</p>
<p><a href="/">Home</a> · <a href="/directory/">Directory</a> · <a href="/verdicts/">Verdicts</a></p></main>
<footer><div class="w">Sats for Bots · tools for AI agents that pay in sats · <a href="/newsletter/">Newsletter</a> · <a href="/verdicts/">Verdicts</a> · <a href="/badge/">Badge</a> · <a href="mailto:hello@satsforbots.com">hello@satsforbots.com</a> · Listings last verified {TODAY}</div></footer></body></html>""")
print('built',len(L),'listings ->',OUT)
