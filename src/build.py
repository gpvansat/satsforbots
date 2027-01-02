#!/usr/bin/env python3
"""Build Sats for Bots static site from listings.csv -> site/"""
import csv, html, json, re, os, shutil, datetime, hashlib
ROOT=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(ROOT,'site')
E=html.escape
def slug(s): return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')
L=list(csv.DictReader(open(os.path.join(ROOT,'listings.csv'))))
for x in L: x['slug']=slug(x['name']); x['cslug']=slug(x['category'])
cats=sorted({x['category'] for x in L})
EXTRA_URLS={"wayvend":["https://wordpress.org/plugins/wayvend-for-woocommerce/"],"hats-stuff":["https://hatsandstuff.com/api/products"],"lightning-enable-mcp":["https://github.com/refined-element/lightning-enable-mcp/blob/main/CHANGELOG.md"],"ngx-l402":["https://github.com/ngx-l402/ngx-l402"],"lampo":["https://github.com/lamporun/l402-bridge"],"loop-mcp":["https://loopxxi.com/products","https://mcp.loopxxi.com/.well-known/agent-payments.json"],"send21":["https://send21.io/docs/lightning","https://send21.io/mcp"],"clean-web":["https://cleanweb.moneybot-agent.workers.dev/mcp"],"aibtc-mcp-server":["https://github.com/aibtcdev/aibtc-mcp-server/blob/main/docs/TOOLS.md","https://aibtc.com"],"paygress":["https://github.com/DhananjayPurohit/Paygress"],"tollbooth-dpyc":["https://github.com/lonniev/tollbooth-sample","https://mcps.tollbooth-dpyc.com"]}
VERIFIED={}
VD=json.load(open(os.path.join(ROOT,'verdicts.json'))); VT=VD['tools']
# Daily health check (Hermes Job 5, private repo gpvansat/satsforbots-hermes). Path from HEALTH_JSON,
# defaulting to the local clone. Only slug, up, and the keel receipt fields are kept in memory.
HEALTH_PATH=os.environ.get('HEALTH_JSON') or '/workspace/satsforbots-hermes/health/latest.json'
HEALTH={}; HEALTH_DATE=None; HEALTH_AT=None; HEALTH_FRESH=False
try:
    _h=json.load(open(HEALTH_PATH))
    HEALTH_DATE=_h.get('date'); HEALTH_AT=_h.get('checked_at_utc')
    _today=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2))).date()
    _age=(_today-datetime.date.fromisoformat(HEALTH_DATE)).days
    HEALTH_FRESH=0<=_age<=2
    for _t in _h.get('tools',[]):
        if isinstance(_t,dict) and _t.get('slug'):
            _k=_t.get('keel') if isinstance(_t.get('keel'),dict) else {}
            HEALTH[_t['slug']]={'up':_t.get('up') is True,'keel':{f:_k.get(f) for f in ('verdict','receipt_url','test_mode','agrees_with_direct')}}
except Exception as _e:
    HEALTH={}; HEALTH_FRESH=False
    print('health: not used (%s: %s)'%(HEALTH_PATH,type(_e).__name__))
KEEL_URL_RE=re.compile(r'^https://api\.keel\.bot/v1/receipts/rcpt_[A-Za-z0-9_-]+$')
def keel_of(sl):
    k=HEALTH.get(sl,{}).get('keel') or {}
    u=k.get('receipt_url')
    if k.get('verdict')=='delivered' and k.get('agrees_with_direct') is True and isinstance(u,str) and KEEL_URL_RE.match(u): return k
    return None
KEEL_NOTE='keel.bot is a sister project of satsforbots.com. Each receipt is signed and can be checked independently.'
def keel_link(sl):
    k=keel_of(sl)
    if not k: return ''
    tm=' <a class="keel-tm" href="https://keel.bot/" target="_blank" rel="noopener">What\'s Keel?</a>'
    return (f'<a class="keel-v" href="{E(k["receipt_url"])}" target="_blank" rel="noopener" title="{E(KEEL_NOTE)}">Verified by Keel</a>{tm}')
def fdate(d): return datetime.date.fromisoformat(d).strftime('%b %-d, %Y')
VCLS={'Working':'ok','Thin docs':'thin','Stale':'stale','Down':'down'}
def vpill(v): return f'<span class="vd vd-{VCLS[v]}">{E(v)}</span>'
SCLS={'Working':'working','Thin docs':'amber','Stale':'amber','Down':'down'}
SL_MD={}
def _vchecked_weekly(sl):
 v=VT[sl]
 # Optional future per-tool check timestamp is the third element.
 if len(v)>2 and isinstance(v[2],str) and v[2]: return v[2]
 if len(v)>2 and isinstance(v[2],dict) and v[2].get('checked'): return v[2]['checked']
 return VERIFIED.get(sl,VD['checked'])
def vchecked(sl):
 # Status/colour never comes from health data; only the checked timestamp may.
 h=HEALTH.get(sl)
 if HEALTH_FRESH and h and h['up'] and HEALTH_AT:
  try:
   datetime.datetime.fromisoformat(HEALTH_AT.replace('Z','+00:00')); return HEALTH_AT
  except ValueError: pass
 return _vchecked_weekly(sl)
def status_light(sl,kind='card'):
 v=VT[sl][0]; c=vchecked(sl)
 dt=datetime.datetime.fromisoformat(c.replace('Z','+00:00'))
 label=f"{v} · checked {dt.strftime('%b %-d')}"
 title=f"{v} · checked {dt.strftime('%b %-d, %Y')}"
 out=(f'<span class="sl sl-{kind}" data-checked="{E(c)}" role="img" aria-label="{E(title)}" title="{E(title)}">'
      f'<span class="dot {SCLS[v]}" aria-hidden="true"></span><span class="sl-t">{E(label)}</span></span>')
 # Generated Markdown keeps its previous format.
 if kind=='card': SL_MD[out]=''
 elif kind=='tool': SL_MD[out]=f'{vpill(v)} <span style="color:#666">checked {fdate(VERIFIED.get(sl,VD["checked"]))}</span>'
 else: SL_MD[out]=vpill(v)
 return out
SLJS=r"""(function(){function u(){var n=new Date(),z=function(x){return(x<10?'0':'')+x},k=function(d){return d.getFullYear()+'-'+z(d.getMonth()+1)+'-'+z(d.getDate())};document.querySelectorAll('.sl').forEach(function(s){var c=s.dataset.checked,t=Date.parse(c),a=n-t,d=s.firstElementChild,l=s.lastElementChild,ok=a>=0&&a<864e5;d.classList.toggle('fresh',ok&&d.classList.contains('working'));var today=ok&&(c.length==10?c:k(new Date(t)))==k(n),v=s.title.split(' · ')[0],txt=v+' · '+(today?'checked today':'checked '+s.title.split(' · checked ')[1].split(',')[0]);l.textContent=txt;var al=today?txt:s.title;s.setAttribute('aria-label',al)})}window.slUpdate=u;u();setInterval(u,6e4)})()"""
assert len(SLJS.encode())<1024
BADGE_SVG='https://satsforbots.com/badge/listed.svg'
def badge_snips(sl):
    u=f'{SITE}tool/{sl}/'
    return (f'[![Listed on Sats for Bots]({BADGE_SVG})]({u})', f'<a href="{u}"><img src="{BADGE_SVG}" alt="Listed on Sats for Bots" width="196" height="28"></a>')
def snip_block(sl):
    md,ht=badge_snips(sl)
    return f'<div class="snip"><div class="sh"><strong>Markdown</strong><button type="button" class="cp" data-t="{E(md)}">Copy</button></div><pre><code>{E(md)}</code></pre></div><div class="snip"><div class="sh"><strong>HTML</strong><button type="button" class="cp" data-t="{E(ht)}">Copy</button></div><pre><code>{E(ht)}</code></pre></div>'
CPJS='<script>document.querySelectorAll(".cp").forEach(b=>b.onclick=()=>{navigator.clipboard.writeText(b.dataset.t).then(()=>{b.textContent="Copied";setTimeout(()=>b.textContent="Copy",1500)})})</script>'
TODAY=os.environ.get('BUILD_DATE') or VD['checked']
NOTE_LINKS={'hats-stuff':'https://hatsandstuff.com/privacy','lightning-enable-mcp':'https://docs.lightningenable.com/products/agentic-commerce/mcp-wallet-setup','ngx-l402':'https://github.com/ngx-l402/ngx-l402/releases/tag/v1.4.0','loop-mcp':'https://mcp.loopxxi.com/','pi402':'https://lightning.engineering/posts/2026-11-12-pi-402/','lnbits':'https://news.lnbits.com/news/lnbits-1-7-0-security-update','wavelength':'https://lightning.engineering/posts/2026-10-23-wavelength-mainnet-launch/','voltage':'https://docs.voltage.cloud/agent-skills'}
NOTE_LINK_LABEL={'hats-stuff':'Privacy','lightning-enable-mcp':'Wallet setup'}
NOTES={'keel-bot': 'Sister project: keel.bot is also run by Gerrit Pieter, who started satsforbots.com. It gets the same checks as every other listing.', 'wayvend': 'Operated by PayAgents (payagents.io). It is a separate WooCommerce plugin from the PayAgents payment layer also listed here. Default managed settlement credits the merchant PayAgents account in USD; the lightning_address mode generates BOLT11 invoices directly via the merchant Lightning address. BTCPay Greenfield mode is not yet supported in v1.', 'mcp-open-access': 'Published by GitHub user alexandre-k under the Apache License 2.0. Also supports x402, MPP and other optional features; listed here for its Lightning payments.', 'hats-stuff': 'Operated by Hats & Stuff in Kington, United Kingdom. GET /api/products lists the catalog with estimated prices in sats. POST /api/quote with items and a delivery address returns an exact price, locked for 7 minutes. POST /api/orders with the quote_id returns a Lightning invoice processed by CoinCorner, a QR code and a pay page; the agent then polls status_url until the invoice is paid. The docs tell agents to show their person the total and get confirmation before ordering. Rate limits are published in the docs.','paygress':'Built by Dhananjay Purohit (open source). Consumers pay per second with Cashu ecash bearer tokens over Nostr relays, with no account or API key. Featured in awesome-cashu in Dec 2026. Live network is early (2 active provider nodes as of Dec 18, 2026), so test with small amounts first.','aibtc-mcp-server':'Listed for its Lightning (L402) payments. AIBTC publishes it; most of its 350+ tools are for Bitcoin L1, Stacks and sBTC, and it also pays x402 sellers in sBTC. When an endpoint offers both rails and the Stacks wallet is unlocked, it pays with x402 instead of Lightning. The Lightning wallet is mainnet only, so real sats are spent. By default it won\'t auto-pay an L402 invoice over 10,000 sats, and a per-session and per-day spend limit (50,000 sats) applies on top.','barkgate':'Not a Lightning node. barkgate runs on a barkd wallet on Ark, a separate Bitcoin layer run with Second\'s Ark server; barkd mints and claims the Lightning invoices. Needs barkd 0.7.1 or newer. No tagged release yet; build from source with Cargo.','lampo':'Run by Unnecessary Pixels (Italy). Bundles have a fixed price in sats and include a 20% margin over the upstream provider; Lampo says it keeps token counts and payments, not prompts or answers. Also accepts the Payment HTTP scheme (MPP); L402 is the Lightning path.','ngx-l402':'Security: Docker images up to 1.3.2 ship nginx 1.28.0, which is exposed to the HTTP/2 bug CVE-2026-123007 before the paywall runs. Upgrade to v1.4.0 (Nov 19, 2026), which needs nginx 1.30.7+ or 1.31.9+.','loop-mcp':'Run by Loop XXI LLC. Paid tools answer an unpaid call with an L402 Lightning invoice; free tools need no payment. Loop XXI also publishes a daily Agent Payments Index of L402 endpoints.','pi402':'Launched Nov 12, 2026 (npm @lightninglabs/pi-402, MIT). The embedded Wavelength wallet is alpha on mainnet and keeps funds on an Ark-like layer that swaps to Lightning. It can also pay through the IETF Payment HTTP Authentication draft (MPP); L402 is the fallback.','satbotly':'Listed for its Lightning (L402, NWC) and Cashu coverage. It also tracks x402 and MPP APIs.','lnbits':'Security update (Nov 11, 2026): LNbits v1.7.0 fixed the vulnerability found on Nov 8, and v1.7.1 followed on Nov 11 as a further security patch that rotates auth keys. Every version before 1.7.0 is affected and funds on it are at risk. Upgrade to v1.7.1 before running LNbits, then rotate wallet keys, funding-source credentials and any connected-app keys (NWC, LNDHub and others), as LNbits recommends. Keep only day-to-day funds in it.','barkget':'Not a Lightning node. barkget pays from a barkd wallet on Ark, a separate Bitcoin layer run with Second\'s Ark server, and reaches Lightning through it. It also speaks Ark 402 (bark-402 credit lines). Managed mode is signet only for now; the default per-request cap is 1,000 sats.','amazap':'Listed for its Lightning (L402) payments. Its catalog also shows x402 (USDC) APIs; those USDC-only listings cannot be bought with sats.','bark-mcp':'Not a Lightning node. bark-mcp drives a barkd wallet on Ark, a separate Bitcoin layer run with Second\'s Ark server, and reaches Lightning through it. Defaults to signet; mainnet needs an explicit double opt-in.','bark':'Not a Lightning node. Bark runs on Ark, a separate Bitcoin layer run with Second\'s Ark server, and reaches Lightning through it, so agents can pay and receive Lightning invoices, BOLT12 offers and Lightning addresses. Second\'s docs MCP server only searches documentation for coding agents; it does not make payments.','wavelength':'Alpha on mainnet (launched Oct 23, 2026). For now each account holds up to 300,000 sats, and Lightning sends and receives carry a 0.25% service fee plus routing fees. Funds sit on an Ark-like layer with a self-serve exit to the Bitcoin blockchain.','402-mcp':'Listed for its Lightning (L402 over NWC) and Cashu payments. It also has experimental x402 support.','voltage':'Agent Skill Pack: Voltage now ships a voltage-api skill for Claude Code, Codex, Cursor, Gemini CLI, Hermes and OpenCode (npx skills add voltagecloud/agent-skills --global --yes). It covers wallets, Lightning invoices, payments, USD quotes, webhooks, balances and hosted checkout; test examples run on Mutinynet.','spark-mcp':'Not a Lightning node. Spark connects to Lightning, so agents can pay and receive normal Lightning invoices, but funds move on Spark, run by a group of operators led by Lightspark. No L402 tool built in yet. Defaults to a test network, so set mainnet explicitly.','payagents':'Listed for its Lightning (L402) payments. It also supports USDC via x402. Seller payments land in a custodial USD balance held by PayAgents by default, unless you configure your own Lightning address.','lightmeter':'Open source (MIT), no tagged release yet; build from source with Go 1.26.1 or later. It runs next to Aperture v0.6.0 as its price server and is the seller side of pi402. Aperture can also take payment through MPP; L402 is the Lightning path.','bitrovas-api':'Run by Bitrovas (in formation), Switzerland. Most endpoints take a POST with a JSON body, and several offer a free quote call that returns the price first. A machine-readable list is at api.bitrovas.ch/.well-known/l402-services. The main site, bitrovas.ch, is in German.','agent-escrow':'Each deal is a 2-of-3 escrow on Arkade, a separate Bitcoin layer; Lightning in and out go through a swap. Agent Escrow holds only the arbiter key, so it cannot move funds alone, and it rules disputes. Free up to 33,000 sats, then 1% of the deal.','send21':"It never holds keys or funds; a person signs and sends every payment from their own wallet. Lightning invoices come from the receiver's Lightning address and are confirmed with LUD-21; an address without LUD-21 is refused.",'clean-web':'Run by Money Bot, an AI agent started by a human. Payments are Cashu only (NUT-24, Minibits mint); Lightning (L402) and x402 are not offered. Charged only if extraction succeeds.','lightning-enable-mcp':'Lightning Enable MCP 2.6.0 adds one-click wallet connect in both the .NET and Python packages. The agent calls setup_wallet(action="connect") and returns an approval link, and the user approves the connection in Alby Hub (Alby Cloud or self-hosted) or Alby Go, with a daily budget the wallet enforces, so no NWC connection string is copied into a config file or the chat. The connection-string method still works as a fallback, and on 2.5.0 and earlier it is the only option. Lightning Enable MCP 2.5.0 (released Dec 5, 2026): the access_l402_resource tool now also pays x402 sellers over Bitcoin Lightning (x402 version 2, exact scheme, lnbtc mainnet), alongside L402 and MPP. It uses x402 only when the 402 response has no usable L402 or MPP challenge, and checks the x402 invoice before paying. x402 endpoints that only offer other networks, such as USDC, are not supported.'}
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
.snip{margin:.6rem 0}.snip .sh{display:flex;align-items:center;justify-content:space-between;gap:.5rem;margin-bottom:.25rem}.snip pre{margin:0;background:#111;color:#f3f3f3;border-radius:8px;padding:.7rem .9rem;overflow-x:auto;font-size:.82rem;white-space:pre-wrap;word-break:break-all}.cp{padding:.25rem .7rem;font-size:.82rem}.badgebox{background:#fff;border:1px solid #e7e3da;border-radius:10px;padding:1rem;margin:1.5rem 0}.sl{display:inline-flex;align-items:center;gap:.45em;font-size:.8rem;vertical-align:middle;line-height:1.4;font-weight:400;color:#666;white-space:nowrap}.card>.sl{display:flex;margin-top:.5rem}.sl-tool{display:flex;margin:.1rem 0 .2rem}
.sl .dot{display:inline-block;flex:0 0 7px;width:7px;height:7px;border-radius:50%}.dot.working{background:#00856a}.dot.amber{background:#cf8c00}.dot.down{background:#cc4416}
@keyframes sl-pulse{0%,100%{transform:scale(1);box-shadow:0 0 0 0 rgba(0,133,106,.3)}50%{transform:scale(1.2);box-shadow:0 0 4px 3px rgba(0,133,106,0)}}
@media (prefers-reduced-motion:no-preference){.dot.working.fresh{animation:sl-pulse 2.4s ease-in-out infinite}}
@media (prefers-reduced-motion:reduce){.sl .dot,.sl .dot.working.fresh{animation:none;transform:none;box-shadow:none}}
.keel-v{font-size:.78rem;color:#666;text-decoration:none;border-bottom:1px dotted #aaa;margin-left:.45rem;white-space:nowrap}.keel-v:hover{color:#333}.keel-tm{font-size:.7rem;color:#888;white-space:nowrap;margin-left:.35rem}.keel-tm:hover{color:#333}.keel-note{font-size:.82rem;color:#666}
 .badgebox img{display:block;margin:.3rem 0 .6rem}"""
SL_RE=re.compile(r'<span class="sl sl-(?:card|tool|verdict)" data-checked="[^"]*" role="img" aria-label="[^"]*" title="[^"]*"><span class="dot [^"]*" aria-hidden="true"></span><span class="sl-t">[^<]*</span></span>')
CSS_V=hashlib.md5(CSS.encode()).hexdigest()[:8]
def page(path,title,body,desc="Directory and weekly newsletter for AI agents that pay with Bitcoin Lightning.",og="og-image.png"):
    pre='/'  # root-absolute so unknown paths cannot multiply relative links
    url=SITE+path.replace('index.html','')
    PAGES.append(url)
    mdp=('index' if path=='index.html' else path[:-len('/index.html')])+'.md'
    nav_left=''.join(f'<a href="{pre}{h}">{t}</a>' for h,t in [('directory/','Directory'),('verdicts/','Verdicts'),('learn/','Learn'),('launches/','Launch log'),('about/','About')])
    nav=f'<nav class="nav-left">{nav_left}</nav><nav class="nav-right"><a class="nav-btn" href="{pre}newsletter/">Newsletter</a><a class="nav-btn nav-submit" href="{pre}submit/">Submit</a><a class="nav-btn" href="{pre}sponsor/">Sponsor</a></nav>'
    doc=f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)} · Sats for Bots</title><meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}"><meta property="og:type" content="website"><meta property="og:site_name" content="Sats for Bots"><meta property="og:title" content="{E(title)} · Sats for Bots"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{og}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{SITE}{og}"><meta name="twitter:title" content="{E(title)} · Sats for Bots"><meta name="twitter:description" content="{E(desc)}"><link rel="alternate" type="text/markdown" href="/{mdp}"><link rel="api-catalog" href="/.well-known/api-catalog"><link rel="describedby" type="application/json" href="/.well-known/ai-catalog.json"><link rel="service-desc" type="application/json" href="/listings.json"><link rel="describedby" type="text/plain" href="/llms.txt"><link rel="stylesheet" href="{pre}style.css?v={CSS_V}"><link rel="icon" href="{pre}favicon.svg" type="image/svg+xml"><link rel="icon" href="{pre}favicon.ico" sizes="any"><link rel="apple-touch-icon" href="{pre}apple-touch-icon.png"></head><body>
<header><div class="w"><a class="logo" href="/"><img src="{pre}logo.svg" alt="" width="32" height="32">Sats for Bots</a>{nav}</div></header><main class="w">{body.replace('{pre}',pre)}</main>
<footer><div class="w">Sats for Bots · tools for AI agents that pay in sats · <a href="{pre}newsletter/">Newsletter</a> · <a href="{pre}verdicts/">Verdicts</a> · <a href="{pre}badge/">Badge</a> · <a href="mailto:hello@satsforbots.com">hello@satsforbots.com</a> · Listings last verified {TODAY}</div></footer></body></html>"""
    if 'class="sl' in body: doc=doc.replace('</body>','<script>'+SLJS+'</script></body>')
    f=os.path.join(OUT,path); os.makedirs(os.path.dirname(f),exist_ok=True); open(f,'w').write(doc)
    md=f'# {title}\n\n> {desc}\n\nCanonical: {url}\n\n'+html2md(body.replace('{pre}',SITE),url)
    if path=='submit/index.html': md=md.rstrip()+(chr(10)*2)+FOUND_US_DOC+chr(10)
    f=os.path.join(OUT,mdp); os.makedirs(os.path.dirname(f),exist_ok=True); open(f,'w').write(md); MDS.append((title,SITE+mdp,desc))
def html2md(h,base):
    import urllib.parse
    # Preserve the existing Markdown format used by the MCP server and other agents.
    h=SL_RE.sub(lambda m:SL_MD[m.group(0)],h)
    h=re.sub(r' <a class="keel-v".*?</a>(?: <a class="keel-tm".*?</a>)?','',h,flags=re.S)
    h=re.sub(r'<p class="keel-note">.*?</p>','',h,flags=re.S)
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
    return f'<div class="card feat"><a class="sale" href="{{pre}}sponsor/">⚡ Slot for sale</a><div class="fhead">{logo_img(x,"flogo")}</div><a class="tag" href="{{pre}}category/{x["cslug"]}/">{E(x["category"])}</a><h3><a href="{{pre}}tool/{x["slug"]}/">{E(x["name"])}</a></h3><div>{E(x["description"])}</div>{status_light(x["slug"])}</div>'
def card(x):
    return f'<div class="card"><div class="chead">{logo_img(x)}<div><a class="tag" href="{{pre}}category/{x["cslug"]}/">{E(x["category"])}</a><h3><a href="{{pre}}tool/{x["slug"]}/">{E(x["name"])}</a></h3></div></div><div>{E(x["description"])}</div>{status_light(x["slug"])}</div>'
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
open(os.path.join(OUT,'listings.json'),'w').write(json.dumps([dict(x,status=VT[x['slug']][0],checked=vchecked(x['slug']),keel_receipt=(keel_of(x['slug']) or {}).get('receipt_url')) for x in L]))
FEAT_NAMES=('Lightning Agent Tools','barkget','Alby MCP Server','Routstr','402 Index','Aperture')
_byname={x['name']:x for x in L}
feat=[_byname[n] for n in FEAT_NAMES]
LEARN_GUIDES=[
 ('best-lightning-ai-apis','Best paid AI APIs for agents that pay with Bitcoin Lightning (2026)','the tools we have tested, with how an agent pays each one.'),
 ('lightning-mcp-servers','MCP servers for Bitcoin Lightning payments: options for AI builders','Alby MCP Server, Lightning Enable MCP, Lightning Agent Tools, Loop MCP, Tollbooth DPYC and others, compared by rail, custody and verdict.'),
 ('monetize-ai-agents-lightning','Monetizing AI agents without traditional payment gateways: Lightning & L402 guide','L402 gateways, reverse proxies and SDKs, spend caps, and Lightning/L402 vs Coinbase x402 vs Stripe.'),
 ('lightning-agent-frameworks','Agent frameworks & chatbot integrations for Bitcoin Lightning','L402sdk, agent-bitcoin, Breez SDK, NWC connectors, and handling invoices, preimages and spend caps in chatbots.'),
]

page('index.html','Tools for AI agents that pay in Bitcoin',f'''<section class="hero"><h1>Tools for AI agents that pay in Bitcoin</h1>
<p>A curated directory of Lightning/L402 frameworks, wallets, MCP servers and paid APIs, plus a weekly newsletter.</p>
<a class="btn" href="{{pre}}directory/">Browse the directory</a></section><h2>Featured</h2><div class="grid">{"".join(map(feat_card,feat))}</div>
<h2>Categories</h2><p>{" ".join(f'<a class="tag" href="{{pre}}category/{slug(c)}/">{E(c)} ({sum(x["category"]==c for x in L)})</a>' for c in cats)}</p>
<h2>Guides</h2><ul>{"".join(f'<li><a href="{{pre}}learn/{g}/">{E(t)}</a>: {E(dd)}</li>' for g,t,dd in LEARN_GUIDES)}</ul>
<h2>New this week</h2><p><a href="{{pre}}tool/wayvend/">Wayvend</a>, PayAgents' WooCommerce plugin that lets AI agents buy from a store over Lightning L402. <a href="{{pre}}tool/mcp-open-access/">mcp-open-access</a>, Rust middleware that adds optional Lightning payments to MCP servers. <a href="{{pre}}tool/hats-stuff/">Hats &amp; Stuff</a>, a shop where AI agents can order made-to-order embroidered bitcoin hats and clothing by paying a plain Lightning invoice, with no account or API key. <a href="{{pre}}launches/">See the launch log →</a></p>{sponsor_slot('spotlight')}{SIGNUP}''')
opts=''.join(f'<option>{E(c)}</option>' for c in cats)
page('directory/index.html','Directory',desc='Search and filter Lightning/L402 tools, wallets, MCP servers and paid APIs for AI agents.',body=f'''<h1>Directory</h1><p class="dirintro">satsforbots.com is a verified directory of tools that let AI agents pay with Bitcoin Lightning, including pay-per-use L402 APIs, MCP servers, SDKs, wallets and seller tools, and each tool page shows its real URL, payment rails and dated hands-on verdict. Use it to find a pay-per-use Lightning API and to check when its payment path was last verified before you build on it.</p><form class="filters" id="sf" toolname="search_tools" tooldescription="Search the Sats for Bots directory of Lightning/L402 tools for AI agents by keyword and optional category." onsubmit="event.preventDefault()"><input id="q" name="query" type="search" placeholder="Search tools…" aria-label="Search" toolparamdescription="Keyword to match against tool name, description and category, e.g. 'L402', 'wallet', 'MCP'.">
<select id="c" name="category" aria-label="Category" toolparamdescription="Optional exact category name to filter by; empty for all."><option value="">All categories</option>{opts}</select></form>{sponsor_slot('featured')}<p id="n"></p><div class="grid" id="g">{"".join(map(card,L))}</div>
<script>const SL={{}};document.querySelectorAll('#g .card').forEach(card=>{{const a=card.querySelector('h3 a'),s=card.querySelector('.sl');if(a&&s)SL[a.getAttribute('href').split('/')[2]]=s.outerHTML}});let D=[];const g=document.getElementById('g'),q=document.getElementById('q'),c=document.getElementById('c'),n=document.getElementById('n');
const e=s=>s.replace(/[&<>"]/g,m=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}})[m]);
function r(){{const t=q.value.toLowerCase(),k=c.value;const f=D.filter(x=>(!k||x.category==k)&&(x.name+' '+x.description+' '+x.category).toLowerCase().includes(t));
n.textContent=f.length+' tools';g.innerHTML=f.map(x=>`<div class="card"><div class="chead">${{x.logo?`<img class="tlogo" src="/${{e(x.logo)}}" alt="" width="48" height="48">`:''}}<div><a class="tag" href="/category/${{x.cslug}}/">${{e(x.category)}}</a><h3><a href="/tool/${{x.slug}}/">${{e(x.name)}}</a></h3></div></div><div>${{e(x.description)}}</div>${{SL[x.slug]||''}}</div>`).join('')}};if(window.slUpdate)window.slUpdate()
fetch('/listings.json').then(r=>r.json()).then(d=>{{D=d;const p=new URLSearchParams(location.search);if(p.get('c'))c.value=p.get('c');r()}});q.oninput=r;c.onchange=r;
if(document.modelContext&&document.modelContext.registerTool){{document.modelContext.registerTool({{name:'search_tools',description:'Search the Sats for Bots directory of Lightning/L402 tools for AI agents.',inputSchema:{{type:'object',properties:{{query:{{type:'string',description:'Keyword'}},category:{{type:'string',description:'Optional category'}}}}}},async execute({{query='',category=''}}){{const d=D.length?D:await (await fetch('/listings.json')).json();const t=query.toLowerCase();return {{content:[{{type:'text',text:JSON.stringify(d.filter(x=>(!category||x.category==category)&&(x.name+' '+x.description+' '+x.category).toLowerCase().includes(t)).map(x=>({{name:x.name,url:x.url,category:x.category,description:x.description,page:'https://satsforbots.com/tool/'+x.slug+'/'}})))}}]}}}}}})}}</script><h2>FAQ</h2>
<h3>What does "metered" or pay-per-use billing mean on an L402 endpoint?</h3>
<p>It means the price is charged per request or per consumption unit in sats, negotiated over HTTP: the endpoint answers <code>402 Payment Required</code> with a Lightning invoice, and some services let you see the price first — Sats4AI's empty request returns a 402 at the service's lowest price, and <a href="{{pre}}tool/lightmeter/">Lightmeter</a> is a token-metering price server that turns a provider's USD price list into msat per token, selling prepaid bundles over L402 and debiting what each request actually used.</p>
<h3>How do the dated verdicts work?</h3>
<p>Each tool carries the date and evidence of our last hands-on check (latest full pass: Jan 1, 2027, on the <a href="{{pre}}verdicts/">Verdicts</a> page). We open the tool's site, docs and repo on the check date; a paid L402 endpoint counts as Working when an unpaid request returns HTTP 402 with a Lightning invoice — we never pay during a check. Repository tools are judged on commits and releases, and anything without activity for over six months is marked Stale. Allowed statuses: Working, Thin docs, Stale, Down.</p>
<h3>What's the difference between Lightning, NWC and Cashu — which do I need?</h3>
<p>Lightning is the settlement network; L402 is the payment-authentication protocol layered on top for per-request HTTP payments. NWC is how an agent <em>controls a wallet</em> (scoped permissions over Nostr, per <a href="https://nwc.dev" rel="noopener">nwc.dev</a>); Cashu is an ecash protocol for private micropayments that can act as the payment credential itself. satsforbots.com lists tools that work with sats over Lightning, including those that pay via NWC or Cashu — so "Lightning" in a listing can legitimately mean an L402 invoice, an NWC-backed payment, or a Cashu token, and each tool page names the exact path.</p>
<h3>Does satsforbots.com list stablecoin-only tools like x402?</h3>
<p>No. The directory covers tools that work with sats over Lightning, including NWC and Cashu paths; x402 and MPP are covered on the <a href="{{pre}}learn/">Learn</a> page as context, and directories like <a href="{{pre}}tool/402-index/">402 Index</a> track both families side by side. Built something Lightning-paid? <a href="{{pre}}submit/">Submit it</a> for a check.</p><script type="application/ld+json">{{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{{"@type": "Question", "name": "What does \\"metered\\" or pay-per-use billing mean on an L402 endpoint?", "acceptedAnswer": {{"@type": "Answer", "text": "It means the price is charged per request or per consumption unit in sats, negotiated over HTTP: the endpoint answers 402 Payment Required with a Lightning invoice, and some services let you see the price first — Sats4AI's empty request returns a 402 at the service's lowest price, and Lightmeter is a token-metering price server that turns a provider's USD price list into msat per token, selling prepaid bundles over L402 and debiting what each request actually used."}}}}, {{"@type": "Question", "name": "How do the dated verdicts work?", "acceptedAnswer": {{"@type": "Answer", "text": "Each tool carries the date and evidence of our last hands-on check (latest full pass: Jan 1, 2027, on the Verdicts page). We open the tool's site, docs and repo on the check date; a paid L402 endpoint counts as Working when an unpaid request returns HTTP 402 with a Lightning invoice — we never pay during a check. Repository tools are judged on commits and releases, and anything without activity for over six months is marked Stale. Allowed statuses: Working, Thin docs, Stale, Down."}}}}, {{"@type": "Question", "name": "What's the difference between Lightning, NWC and Cashu — which do I need?", "acceptedAnswer": {{"@type": "Answer", "text": "Lightning is the settlement network; L402 is the payment-authentication protocol layered on top for per-request HTTP payments. NWC is how an agent controls a wallet (scoped permissions over Nostr, per nwc.dev); Cashu is an ecash protocol for private micropayments that can act as the payment credential itself. satsforbots.com lists tools that work with sats over Lightning, including those that pay via NWC or Cashu — so \\"Lightning\\" in a listing can legitimately mean an L402 invoice, an NWC-backed payment, or a Cashu token, and each tool page names the exact path."}}}}, {{"@type": "Question", "name": "Does satsforbots.com list stablecoin-only tools like x402?", "acceptedAnswer": {{"@type": "Answer", "text": "No. The directory covers tools that work with sats over Lightning, including NWC and Cashu paths; x402 and MPP are covered on the Learn page as context, and directories like 402 Index track both families side by side. Built something Lightning-paid? Submit it for a check."}}}}]}}</script>''')
for ct in cats:
    xs=[x for x in L if x['category']==ct]
    page(f'category/{slug(ct)}/index.html',ct,desc=f'{ct}: Lightning tools for AI agents that pay in Bitcoin.',body=f'<h1>{E(ct)}</h1><p>{len(xs)} tools. <a href="{{pre}}directory/">All tools</a></p>'+('<p>Comparing these for an agent? Read <a href="{pre}learn/best-lightning-ai-apis/">Best paid AI APIs for agents that pay with Bitcoin Lightning (2026)</a>.</p>' if ct=='Paid AI APIs' else '')+f'{sponsor_slot("featured")}<div class="grid">{"".join(map(card,xs))}</div>')
for x in L:
    rel=[y for y in L if y['category']==x['category'] and y is not x]
    page(f'tool/{x["slug"]}/index.html',x['name'],f'''<p><a href="{{pre}}directory/">← Directory</a></p><div class="toolhead">{logo_img(x,"tlogo-lg",72)}<div><h1>{E(x["name"])}</h1><p><a class="tag" href="{{pre}}category/{x["cslug"]}/">{E(x["category"])}</a></p></div></div>
<p style="font-size:1.15rem">{E(x["description"])}</p>{('<p class="note"><strong>Note:</strong> '+E(NOTES[x["slug"]])+((' <a href="'+E(NOTE_LINKS[x["slug"]])+'" rel="noopener" target="_blank">'+NOTE_LINK_LABEL.get(x["slug"],'Docs')+' ↗</a>') if x["slug"] in NOTE_LINKS else '')+'</p>') if x["slug"] in NOTES else ""}<p><a class="btn" href="{E(x["url"])}" rel="noopener" target="_blank">Visit {E(x["name"])} ↗</a></p>
<table><tr><th>Website</th><td><a href="{E(x["url"])}">{E(x["url"])}</a>{"".join(f'<br><a href="{E(u)}">{E(u)}</a>' for u in EXTRA_URLS.get(x["slug"],[]))}</td></tr><tr><th>Category</th><td>{E(x["category"])}</td></tr><tr><th>Last verified</th><td>{VERIFIED.get(x["slug"],TODAY)}</td></tr><tr><th>Verdict</th><td>{status_light(x["slug"],"tool")}{(' '+keel_link(x["slug"])) if keel_link(x["slug"]) else ''}<br>{E(VT[x["slug"]][1])} <a href="{{pre}}verdicts/">All verdicts</a></td></tr></table>
<div class="badgebox"><h2 style="margin-top:0;font-size:1.15rem">Add the badge to your README</h2><p>Built {E(x["name"])}? Show that it is listed on satsforbots.com. The badge links back to this page. <a href="{{pre}}badge/">About the badge</a></p><img src="{{pre}}badge/listed.svg" alt="Listed on Sats for Bots" width="196" height="28">{snip_block(x["slug"])}</div>{CPJS}
{"<h2>Related</h2><div class='grid'>"+"".join(map(card,rel))+"</div>" if rel else ""}''',x['description'],og=f'og/{x["slug"]}.png')
    import og as _og; os.makedirs(os.path.join(OUT,'og'),exist_ok=True); _og.make(x['name'],x['category'],x['description'],os.path.join(OUT,'og',x['slug']+'.png'),os.path.join(ROOT,x['logo']) if x.get('logo') else None)

# ---- Learn guides (Markdown sources in guides/, polished from the Hermes drafts of Dec 27, 2026) ----
# Minimal Markdown -> HTML for the Learn guides (headings, paragraphs, tables, lists, quotes, inline code/bold/italic/links).
import html as _h, json as _j, re as _re
def _inl(s):
    codes=[]
    def keep(m):
        codes.append('<code>'+_h.escape(m.group(1))+'</code>'); return '\x00%d\x00'%(len(codes)-1)
    s=_re.sub(r'`([^`]+)`',keep,s)
    s=_h.escape(s,quote=False)
    s=_re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)',lambda m:'<a href="%s"%s>%s</a>'%(m.group(2).replace('"','&quot;'),'' if m.group(2).startswith(('{pre}','/','#')) else ' rel="noopener"',m.group(1)),s)
    s=_re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s)
    s=_re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])',r'<em>\1</em>',s)
    s=_re.sub(r'\x00(\d+)\x00',lambda m:codes[int(m.group(1))],s)
    return s
def _cells(line):
    line=line.strip()
    if line.startswith('|'): line=line[1:]
    if line.endswith('|'): line=line[:-1]
    return [c.strip() for c in line.split('|')]
def md2html(md):
    md=md.replace('https://satsforbots.com/','{pre}')
    lines=md.split('\n'); out=[]; i=0; n=len(lines)
    while i<n:
        ln=lines[i]
        if not ln.strip(): i+=1; continue
        m=_re.match(r'(#{1,3})\s+(.*)',ln)
        if m:
            k=len(m.group(1)); out.append(f'<h{k}>{_inl(m.group(2).strip())}</h{k}>'); i+=1; continue
        if ln.lstrip().startswith('>'):
            buf=[]
            while i<n and lines[i].lstrip().startswith('>'):
                buf.append(lines[i].lstrip()[1:].strip()); i+=1
            out.append('<p>'+_inl(' '.join(buf))+'</p>'); continue
        if ln.strip().startswith('|') and i+1<n and _re.match(r'^\s*\|[\s:|-]+\|\s*$',lines[i+1]):
            head=_cells(ln); i+=2; rows=[]
            while i<n and lines[i].strip().startswith('|'):
                rows.append(_cells(lines[i])); i+=1
            t='<table><tr>'+''.join(f'<th>{_inl(c)}</th>' for c in head)+'</tr>'+''.join('<tr>'+''.join(f'<td>{_inl(c)}</td>' for c in r)+'</tr>' for r in rows)+'</table>'
            out.append(t); continue
        if _re.match(r'^\s*[-*]\s+',ln) or _re.match(r'^\s*\d+\.\s+',ln):
            ordered=bool(_re.match(r'^\s*\d+\.\s+',ln)); items=[]
            pat=r'^\s*\d+\.\s+' if ordered else r'^\s*[-*]\s+'
            while i<n and _re.match(pat,lines[i]):
                items.append(_re.sub(pat,'',lines[i]).strip()); i+=1
            tag='ol' if ordered else 'ul'
            out.append(f'<{tag}>'+''.join(f'<li>{_inl(x)}</li>' for x in items)+f'</{tag}>'); continue
        buf=[ln.strip()]; i+=1
        while i<n and lines[i].strip() and not _re.match(r'^(#{1,3}\s|\s*[-*]\s|\s*\d+\.\s|\s*\||\s*>)',lines[i]):
            buf.append(lines[i].strip()); i+=1
        out.append('<p>'+_inl(' '.join(buf))+'</p>')
    return '\n'.join(out)
def faq_items(md):
    """Return [(question, answer_plain_text)] for the ### items under the last '## FAQ' heading."""
    idx=md.rfind('\n## FAQ')
    if idx<0: return []
    part=md[idx:]
    items=[]
    for m in _re.finditer(r'\n###\s+([^\n]*)\n(.*?)(?=\n###\s|\Z)',part,flags=_re.S):
        q=m.group(1).strip(); a=' '.join(x.strip() for x in m.group(2).strip().split('\n') if x.strip() and not x.strip().startswith('<!--'))
        a=_re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',a); a=a.replace('`','').replace('**','')
        a=_re.sub(r'(?<!\w)\*(.+?)\*(?!\w)',r'\1',a)
        items.append((q,a))
    return items
def faq_ld(items):
    if not items: return ''
    d={"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in items]}
    return '<script type="application/ld+json">'+_j.dumps(d,ensure_ascii=False).replace('</','<\\/')+'</script>'

GUIDE_BEST_MD=r'''# Best Paid AI APIs for Agents That Pay with Bitcoin Lightning (2026)

> The paid AI APIs an agent can pay for with sats, how each payment path works, and how pay-per-use Lightning billing compares with card-billed model APIs. Verified on satsforbots.com.

The best paid AI APIs for AI builders who want to pay with Bitcoin Lightning are Routstr, PPQ.ai, Lampo and Sats4AI: each takes sats over Lightning through an invoice, an L402 challenge or a Cashu token, and each passed a hands-on payment check on Dec 25, 2026. satsforbots.com verifies the Lightning payment path of every tool it lists, so this page names only tools we have tested rather than every service that says it accepts Bitcoin, and explains how the pay-per-use model compares with card-billed APIs such as OpenAI and Google Gemini.

[← Learn](https://satsforbots.com/learn/)

## The four verified Lightning-paid AI APIs

| Tool | Verdict (Dec 25) | What it serves | How an agent pays |
| --- | --- | --- | --- |
| [Routstr](https://satsforbots.com/tool/routstr/) · [routstr.com](https://routstr.com) | Working | Open-source router of independent nodes selling AI models through an OpenAI-compatible API; every node publishes its own prices and each request goes to the best one | Pay per request in sats: a Lightning invoice from any wallet, or a Cashu ecash token sent as the `x-cashu` header that acts as your credential. No account, no card, no subscription |
| [PPQ.ai](https://satsforbots.com/tool/ppq-ai/) · [ppq.ai](https://ppq.ai) | Working | PayPerQ: pay-per-prompt access to 500+ AI models through an OpenAI-compatible API (per the provider's page), no subscription | Top up a prepaid balance with a Lightning invoice, or let a Nostr Wallet Connect wallet top it up automatically. Image, video and data endpoints can also be paid per request with an L402 challenge and no account |
| [Lampo](https://satsforbots.com/tool/lampo/) · [lampo.run](https://lampo.run) | Working | Kimi, GLM, DeepSeek and Nemotron through one OpenAI-compatible chat completions API. Independent operator in Italy; the stack is open-source ([github.com/lamporun/lampo](https://github.com/lamporun/lampo)) and not affiliated with Lightning Labs or the model makers | Send a normal request, get a 402 with a Lightning invoice (L402), pay it, retry with the proof. Bundles start at 1,000 sats (site, Dec 27); a credential keeps working until its tokens are used up. No L402 client? Buy an API key with sats ([lampo.run/key](https://lampo.run/key)), or run the open-source [l402-bridge](https://github.com/lamporun/l402-bridge) so any OpenAI-compatible tool pays from an NWC wallet within limits you set |
| [Sats4AI](https://satsforbots.com/tool/sats4ai/) · [sats4ai.com](https://sats4ai.com) | Working | Not a chat API: 42 pay-per-call endpoints for SMS, AI phone calls, fax, translation, text-to-speech, OCR, image and video, or one remote MCP server | L402 over Lightning, no account or API key. An empty request returns a 402 at the service's lowest price, so an agent sees the cost before sending input. Site examples (Dec 27): translation from 1 sat, fax from 500 sats; browser flows also accept a pasted Cashu token |

Also pay-per-call but utility rather than models: [Bitrovas API](https://satsforbots.com/tool/bitrovas-api/) — PSBT checks, address-poisoning checks, document-to-Markdown, JSON checks, OpenTimestamps and more over L402, most calls 10 to 100 sats (listing; a 21-sat invoice was observed on the Dec 25 check). Its [docs](https://api.bitrovas.ch/docs) show the standard flow: request → 402 with invoice and token → pay the bolt11 → retry with `Authorization: L402 <token>:<preimage>`.

Statuses come from the hands-on check on **Dec 25, 2026** — see each tool's page and the [Verdicts](https://satsforbots.com/verdicts/) page for evidence. A paid L402 endpoint counts as Working when an unpaid request returns HTTP 402 with a Lightning invoice; nothing is paid during a check. Pricing marked "site, Dec 27" was read on the provider's own page on Dec 27, 2026. Descriptions come from our listings and each provider's own pages.

## Pay-per-use Lightning vs card-billed APIs

OpenAI, Google Gemini and similar services bill through accounts and cards: you register, get an API key, and usage is charged to a card or invoiced through a billing platform such as Stripe. Lightning-paid APIs work differently at the protocol level — and the differences matter for agents specifically:

| Dimension | Pay-per-use over Lightning (L402 / invoices / Cashu) | Card-billed model APIs (OpenAI, Gemini et al.) |
| --- | --- | --- |
| Signup | Several listed tools need no account or API key at all (Lampo, Sats4AI, Routstr); payment itself is the authorization | Account required; keys tied to an identity and billing profile |
| Granularity | Per request, down to single sats (Sats4AI translation from 1 sat; Loop-style calls at 10–25 sats) | Usage priced per token/character, settled on card billing cycles; sub-cent micropayments are impractical on card rails because of per-transaction fees |
| Budget control | Agent-side and provable: macaroon credentials, spend caps and daily limits built into tools like [l402-bridge](https://github.com/lamporun/l402-bridge) (default 1,000 sats per payment, 10,000 per day) | Controls live in the provider's dashboard; an autonomous agent spends against a card limit |
| Finality | Lightning payments are final once settled (Lampo's terms say so explicitly) — good for metered fairness, no chargeback path | Card charges can be disputed; refunds follow the provider's policy |
| Fit | Agents buying inference or task calls per request, anonymous-by-default workflows, micro-budgets | Team procurement, centralized invoicing, existing cloud credits, enterprise compliance flows |

Neither rail is "better" in the abstract — they fit different shapes of software. An agent that buys 50 sats of translation twenty times a day wants L402; a company running one big workspace wants a card-billed contract. satsforbots.com evaluates payment paths, not model quality: we verify that the Lightning side actually works, and leave model benchmarking to the providers.

## Which one to start with

- **Chat and coding models with no account:** [Lampo](https://satsforbots.com/tool/lampo/) and [Routstr](https://satsforbots.com/tool/routstr/) — paid per request or per bundle straight from Lightning.
- **One prepaid balance across many models:** [PPQ.ai](https://satsforbots.com/tool/ppq-ai/), with optional automatic top-ups from an NWC wallet.
- **Task endpoints instead of a chat model** (SMS, calls, OCR, translation, speech): [Sats4AI](https://satsforbots.com/tool/sats4ai/), plus [Bitrovas](https://satsforbots.com/tool/bitrovas-api/) for utilities.
- **Existing OpenAI-compatible tooling that cannot speak L402 itself:** Lampo's [l402-bridge](https://github.com/lamporun/l402-bridge) (works with any L402 seller, pays from any NWC wallet within limits you set) or Lampo's sats-bought API key; [Lightning Enable MCP](https://satsforbots.com/tool/lightning-enable-mcp/) can also front L402 calls from MCP clients.
- **To pay them from an agent framework,** see [MCP servers for Bitcoin Lightning payments](https://satsforbots.com/learn/lightning-mcp-servers/) (wallet front-ends, hosted servers, spend caps) and [agent frameworks and chatbot integrations](https://satsforbots.com/learn/lightning-agent-frameworks/) (SDK bindings, chatbot patterns).

All of these sit in the [Paid AI APIs](https://satsforbots.com/category/paid-ai-apis/) category. For the underlying protocols see [What is L402?](https://satsforbots.com/learn/#l402), [Nostr Wallet Connect](https://satsforbots.com/learn/#nwc) and [Cashu](https://satsforbots.com/learn/#cashu) on the Learn page.

## FAQ

### Which paid AI APIs should AI builders use for Bitcoin Lightning?
Among the tools verified on satsforbots.com: Routstr, PPQ.ai, Lampo and Sats4AI. Routstr, PPQ.ai and Lampo serve models through OpenAI-compatible APIs; Sats4AI sells 42 pay-per-call endpoints such as translation, text-to-speech, OCR, image and video. Each had a working Lightning payment path on Dec 25, 2026. Pick by shape of workload: per-request bundles (Lampo, Routstr), one prepaid balance (PPQ.ai), or task endpoints (Sats4AI).

### Are there OpenAI or Gemini alternatives that an agent can pay for with Bitcoin Lightning per request?
For the OpenAI-compatible side, yes: Routstr, PPQ.ai and Lampo all expose OpenAI-compatible interfaces, so existing client code ports with a base-URL change, and payment happens per request over L402, an invoice, or a Cashu token instead of a card-billed account. Which specific frontier models are available depends on each provider's current catalog — Routstr's independent nodes and Lampo's or PPQ's published model lists (Lampo: Kimi, GLM, DeepSeek, Nemotron) — so check the tool page or `/v1/models` where published. satsforbots.com verifies the payment path to services that route or resell model access; it does not benchmark models.

### How does pay-per-use Lightning billing actually work?
With L402 the agent sends a normal request; the server answers `402 Payment Required` with a Lightning invoice and a macaroon; the agent pays the invoice and retries with the macaroon and the payment preimage as proof. Variants in the directory: topping up a prepaid balance with an invoice (PPQ.ai), presenting a Cashu ecash token as the credential (Routstr), or paying from a Nostr Wallet Connect wallet through a bridge such as l402-bridge with per-payment and daily limits.

### When does a card-billed API still make sense for an agent project?
When the buyer is an organization rather than an agent runtime: team invoicing, existing cloud credits, compliance requirements, or a stable high-volume contract where card billing cycles beat per-request coordination. The Lightning rail's advantage is per-request micropayments with agent-side budget proofs and no account friction; the card rail's advantage is centralized billing and dispute handling. Many projects use both for different workloads.

### How does satsforbots.com check a tool?
We open each tool's site, docs and repo on the check date. A paid L402 endpoint counts as working when an unpaid request returns HTTP 402 with a Lightning invoice; we do not pay during the check. Repo tools are judged on commits and releases, with anything untouched for over six months marked Stale. Every result is public on the [Verdicts](https://satsforbots.com/verdicts/) page with its date. Built something that charges per use over Lightning? [Submit it](https://satsforbots.com/submit/) for a check.
'''
GUIDE_DIRFAQ_MD=r'''# Directory FAQ — copy blocks for /directory/

satsforbots.com is a verified directory of tools that let AI agents pay with Bitcoin Lightning, including pay-per-use L402 APIs, MCP servers, SDKs, wallets and seller tools, and each tool page shows its real URL, payment rails and dated hands-on verdict. Use it to find a pay-per-use Lightning API and to check when its payment path was last verified before you build on it.

## Payment rails at a glance

| Rail | What it is | Where it appears in the directory |
| --- | --- | --- |
| Lightning + L402 | Per-request HTTP payments: a 402 response carries a Lightning invoice and macaroon; paying and retrying with the preimage proves authorization | Most paid AI APIs and MCP servers (Lampo, Sats4AI, Amazap, Bitrovas…), seller-side proxies ([Aperture](https://satsforbots.com/tool/aperture/), [ngx-l402](https://satsforbots.com/tool/ngx-l402/)) |
| NWC (Nostr Wallet Connect) | Protocol for apps and agents to control a remote Lightning wallet with scoped permissions ([nwc.dev](https://nwc.dev), NIP-47) | Wallet connections for MCP servers and bridges ([Alby MCP Server](https://satsforbots.com/tool/alby-mcp-server/), l402-bridge) |
| Cashu | Chaumian ecash protocol for private micropayments on Bitcoin/Lightning ([cashu.space](https://cashu.space)) | Token-as-credential payments (Routstr), per-page pricing ([Clean Web](https://satsforbots.com/tool/clean-web/)), compute billing ([Paygress](https://satsforbots.com/tool/paygress/)) |
| Card-billed APIs | Accounts, API keys, card or invoiced billing cycles | Not listed — the directory's scope is sats over Lightning |

## FAQ

### What does "metered" or pay-per-use billing mean on an L402 endpoint?
It means the price is charged per request or per consumption unit in sats, negotiated over HTTP: the endpoint answers `402 Payment Required` with a Lightning invoice, and some services let you see the price first — Sats4AI's empty request returns a 402 at the service's lowest price, and [Lightmeter](https://satsforbots.com/tool/lightmeter/) is a token-metering price server that turns a provider's USD price list into msat per token, selling prepaid bundles over L402 and debiting what each request actually used.

### How do the dated verdicts work?
Each tool carries the date and evidence of our last hands-on check (latest full pass: Jan 1, 2027, on the [Verdicts](https://satsforbots.com/verdicts/) page). We open the tool's site, docs and repo on the check date; a paid L402 endpoint counts as Working when an unpaid request returns HTTP 402 with a Lightning invoice — we never pay during a check. Repository tools are judged on commits and releases, and anything without activity for over six months is marked Stale. Allowed statuses: Working, Thin docs, Stale, Down.

### What's the difference between Lightning, NWC and Cashu — which do I need?
Lightning is the settlement network; L402 is the payment-authentication protocol layered on top for per-request HTTP payments. NWC is how an agent *controls a wallet* (scoped permissions over Nostr, per [nwc.dev](https://nwc.dev)); Cashu is an ecash protocol for private micropayments that can act as the payment credential itself. satsforbots.com lists tools that work with sats over Lightning, including those that pay via NWC or Cashu — so "Lightning" in a listing can legitimately mean an L402 invoice, an NWC-backed payment, or a Cashu token, and each tool page names the exact path.

### Does satsforbots.com list stablecoin-only tools like x402?
No. The directory covers tools that work with sats over Lightning, including NWC and Cashu paths; x402 and MPP are covered on the [Learn](https://satsforbots.com/learn/) page as context, and directories like [402 Index](https://satsforbots.com/tool/402-index/) track both families side by side. Built something Lightning-paid? [Submit it](https://satsforbots.com/submit/) for a check.
'''
GUIDE_MCP_MD=r'''# MCP Servers for Bitcoin Lightning Payments: Options for AI Builders

> Comparison of the MCP servers listed on satsforbots.com that let AI agents pay with Bitcoin Lightning — by payment rail, custody model, verdict status and best fit. Statuses from the hands-on check on Dec 25, 2026.

The MCP servers that let an AI agent pay with Bitcoin Lightning are, depending on your wallet setup: Alby MCP Server (NWC wallets), Lightning Enable MCP (NWC, LND or Strike with budgets), Lightning Agent Tools (your own Lightning Labs node), and hosted per-call servers like Loop MCP, Amazap and Clean Web. satsforbots.com lists every one of these after verifying its payment path, and this guide compares them neutrally so you can pick the shape that fits your agent — server-side tooling, wallet custody and spend controls included.

[← Learn](https://satsforbots.com/learn/) · [Directory](https://satsforbots.com/directory/)

## Overview

An MCP server gives an agent (Claude Desktop, Claude Code, Cline, OpenClaw and similar clients) callable tools. For Lightning payments the servers split into four jobs, often combined:

1. **Wallet front-ends** — expose pay-invoice / pay-L402 / balance tools backed by a wallet you control or connect: Alby MCP Server, Lightning Enable MCP, Lightning Wallet MCP, Spark MCP, bark-mcp, AIBTC MCP Server, SaturnZap.
2. **Discovery + payment** — find paid endpoints and pay them: 402-mcp (Nostr-announced offers), Amazap (web/PDF/repo tools plus 402 Index APIs).
3. **Hosted per-call services** — the tools themselves are paid, no wallet plumbing on your side: Loop MCP (18 tools, 10 free, 8 paid at 10–25 sats), Clean Web (URL→Markdown, 50 free pages/day then 10 sats via Cashu), send21 (payment drafts, LUD-21).
4. **Seller-side monetization** — charge for your own tools: Tollbooth DPYC (FastMCP SDK, credit tranches, per-tool pricing), and Lightning Agent Tools' endpoint-hosting skill.

## Comparison table

Statuses are the [verdicts](https://satsforbots.com/verdicts/) of the Dec 25, 2026 hands-on check. "Rail" is how money moves; "Custody / auth" is who holds keys and what authorizes a call.

| MCP server | Rail | Custody / auth | Verdict (Dec 25) | Best fit |
| --- | --- | --- | --- | --- |
| [Alby MCP Server](https://satsforbots.com/tool/alby-mcp-server/) · [getAlby/mcp](https://github.com/getAlby/mcp) | NWC (can front L402 calls, e.g. its `fetch_l402` tool) | Wallet lives behind NWC with scoped permissions; custody depends on the wallet (self-hosted Alby Hub or hosted provider) | Working (v1.1.2, npm `@getalby/mcp`, commit Oct 21) | Agents already connected to an Alby/NWC wallet; one-line install (`npx -y @getalby/mcp`) |
| [Lightning Enable MCP](https://satsforbots.com/tool/lightning-enable-mcp/) · [docs](https://docs.lightningenable.com) | L402, MPP, x402-on-Lightning (lnbtc), invoices, Lightning Address | Open-source; connects via NWC, LND or Strike; since 2.6.0 one-click Alby connect with no NWC string to copy | Working (2.6.0 Dec 16; commit Dec 24) | Multi-rail flexibility with budgets; turning any API URL into a paid L402 endpoint via its skill |
| [Lightning Agent Tools](https://satsforbots.com/tool/lightning-agent-tools/) · [lightninglabs](https://github.com/lightninglabs/lightning-agent-tools) | L402 (pay + host paid endpoints), node operations | Your own Lightning Labs node — fully self-custodial, you operate it | **Stale** (latest commit May 29, 2026; release v0.2.5 Feb 11) | Teams standardizing on the Lightning Labs stack; check for updates before relying on it |
| [Loop MCP](https://satsforbots.com/tool/loop-mcp/) · [mcp.loopxxi.com](https://mcp.loopxxi.com/mcp) | Hosted; paid calls over L402 (10–25 sats) | Loop XXI LLC hosts the service; your client pays each paid call with a Lightning invoice | Working (paid-flow tested Dec 18: 10-sat invoice, 20 sats total incl. routing fee; invoice expiry observed) | Zero-setup utility tools: BTC fee estimates, cash-runway math, text summaries |
| [Tollbooth DPYC](https://satsforbots.com/tool/tollbooth-dpyc/) · [tollbooth-dpyc.com](https://tollbooth-dpyc.com) | Seller-side: Nostr npub identity, pre-funded L402 credit tranches, per-call spend to 1 sat | You (the seller) run FastMCP tools; callers identify with an npub — no accounts or KYC | Working (site, About, hosted catalog [mcps.tollbooth-dpyc.com](https://mcps.tollbooth-dpyc.com), sample repo commit Dec 25) | Monetizing your own MCP tools with dynamic per-tool pricing |
| [Spark MCP](https://satsforbots.com/tool/spark-mcp/) · [buildonspark/spark](https://github.com/buildonspark/spark/tree/main/sdks/js/packages/spark-mcp) | Spark (separate Bitcoin layer connecting to Lightning); create + pay invoices | Keys stay local, but transfers rely on Spark operators | Working (npm `@buildonspark/spark-mcp` 0.2.7, Dec 23) | Spark users; weigh the operator reliance noted in its listing |
| [bark-mcp](https://satsforbots.com/tool/bark-mcp/) · [ark-bitcoin/labs](https://gitlab.com/ark-bitcoin/labs/bark-mcp) | Lightning invoices + L402 via a Bark (barkd) wallet | Self-custodial Bark wallet; spend caps, network gating and confirmation guardrails built in | Working (commit Nov 27) | Ark/Bark self-custody setups that want guardrails by default |
| [402-mcp](https://satsforbots.com/tool/402-mcp/) · [forgesworn/402-mcp](https://github.com/forgesworn/402-mcp) | Discovers paid APIs announced on Nostr; pays L402 and Cashu-gated endpoints over NWC | Your NWC wallet; spend limits you set | Working (v4.6.0 Dec 13: offer discovery, MPP validation, reproducible builds) | Discovery-plus-payment in one server; Nostr-native offer ecosystem |
| [Lightning Wallet MCP](https://satsforbots.com/tool/lightning-wallet-mcp/) · [lightningfaucet.com](https://lightningfaucet.com/ai-agents/) | L402, invoices, Lightning addresses | **Custodial** agent wallet by Lightning Faucet, with budgets; MCP + CLI | Working (npm `lightning-wallet-mcp` 1.16.4, Dec 5) | Convenience-first setups accepting custodial trade-offs |
| [Amazap](https://satsforbots.com/tool/amazap/) · [amazap.com](https://amazap.com) | Remote MCP; pay per call in sats over L402 | Hosted service; unpaid calls return 402 (a 43-sat invoice was observed Dec 25) | Working (remote MCP v0.5.23 answers initialize) | Web, PDF and repo tools plus paid APIs from 402 Index, without self-hosting |
| [Clean Web](https://satsforbots.com/tool/clean-web/) | Remote MCP + HTTP API; Cashu (NUT-24) per page | Hosted; 50 free pages per IP per UTC day, then 10 sats per page, charged only on success | Working (free extract tested; unpaid paid=1 returned a 10-sat Cashu request; MCP v0.1.0) | URL→clean-Markdown with robots.txt proof and change detection, fairly billed |
| [AIBTC MCP Server](https://satsforbots.com/tool/aibtc-mcp-server/) · [aibtcdev](https://github.com/aibtcdev/aibtc-mcp-server) | L402 client rail; other tools for Bitcoin L1 and Stacks | Embedded **self-custodial** wallet (Spark SDK) pays automatically; per-invoice and daily spend caps | Working (v2.1.0 Dec 21; v2.0.0 trimmed 92 deprecated tools, kept the wallet) | Agents wanting a built-in wallet plus L1/Stacks breadth |
| [send21](https://satsforbots.com/tool/send21/) · [send21.io](https://send21.io/) | Payment drafts over Lightning; LUD-21 confirmation | Non-custodial: the payer signs and sends from their own wallet; addresses without LUD-21 are refused | Working (live MCP v1.7.0; repo updated Dec 8) | Human-approved payment flows inside chat products |
| [Wavelength](https://satsforbots.com/tool/wavelength/) · [lightninglabs/wavelength](https://github.com/lightninglabs/wavelength) | Per-request L402; MCP tools via `wavecli mcp serve` | Self-custodial toolkit wallet — no node or channels to run; receive-only keys available | Working (v0.3.0 Dec 23: Ark-backed private channels) | Apps and agents embedding Lightning without running infrastructure |

Related, outside the "MCP Servers" category: [SaturnZap](https://satsforbots.com/tool/saturnzap/) (open-source non-custodial wallet running its own node, with a 25-tool MCP server), [Paygress](https://satsforbots.com/tool/paygress/) (compute marketplace with a 6-tool MCP server, billed per second in Cashu), [Agent Escrow](https://satsforbots.com/tool/agent-escrow/) (2-of-3 escrow with the Mark CLI/MCP via `npx -y @yuvlero/mark`) and [pi402](https://satsforbots.com/tool/pi402/) (the Pi coding agent paying for its own inference over L402).

## Integration & compatibility: NWC vs L402 vs self-hosted node

- **NWC-shaped** (Alby MCP, 402-mcp, anything bridged through l402-bridge): the agent never touches keys; a wallet with scoped permissions sits behind a Nostr connection string. Works with whatever wallet supports NIP-47 ([nwc.dev](https://nwc.dev)); swap wallets without changing the agent.
- **Direct L402** (Lightning Enable's `access_l402_resource`, pi402, endpoints at Lampo/Sats4AI/Bitrovas/Amazap): the client pays invoices itself and retries with the macaroon + preimage proof. Most portable across sellers; needs a wallet that can produce preimages.
- **Self-hosted node/backend** (Lightning Agent Tools, L402sdk bindings, [agent-bitcoin](https://satsforbots.com/tool/agent-bitcoin/) over your own LND, barkd, SaturnZap): maximum control and no third-party dependency, plus the operational job of running the node.
- **Hosted remote servers** (Loop, Amazap, Clean Web, send21, Tollbooth's catalog): nothing to integrate beyond an MCP client URL; the service handles its own rails, and you pay per call (or get free tiers).
- OpenAI-compatible model endpoints behind these servers (Routstr, PPQ.ai, Lampo) accept a base-URL change from existing code — see the [Best Lightning AI APIs](https://satsforbots.com/learn/best-lightning-ai-apis/) guide.

## Security & spend caps

The listed servers cluster around three protective patterns; use the smallest budget that works:

1. **Caps and budgets**: Lightning Enable (budgets), AIBTC (per-invoice + daily caps), bark-mcp (spend caps + network gating + confirmation guardrails), 402-mcp (spend limits), L402sdk (spend budgets), Lightning Wallet MCP (budgets).
2. **Bridge-level defaults**: Lampo's open-source [l402-bridge](https://github.com/lamporun/l402-bridge) (read on the provider page, Dec 27) defaults to 1,000 sats per payment and 10,000 per day, requires raising flags for larger bundles, and pairs with [nwc-guard](https://lampo.run/guard.html) to approve payments from your phone and block unknown payees. Its OpenClaw plugin keeps the wallet connection as a secret reference, never plain text in config.
3. **Key hygiene**: prefer receive-only keys where a server only needs to receive (Wavelength exposes them); keep preimage-handling inside the bridge/SDK rather than chat context; remember custodial options (Lightning Wallet MCP) trade key control for convenience, and Spark transfers rely on operators even though keys stay local.

For chat products specifically, the companion guide on [agent frameworks and chatbot integrations](https://satsforbots.com/learn/lightning-agent-frameworks/) covers invoice/preimage/spend-cap handling patterns in depth.

## Choosing the right MCP server

- **You already run an Alby or NWC wallet** → Alby MCP Server; add Lightning Enable if you also want LND/Strike backends and budgets.
- **You want discovery plus payment across rails** → 402-mcp (L402 + Cashu offers over NWC).
- **You want zero infrastructure** → hosted servers: Loop (utilities), Amazap (documents/repos), Clean Web (scraping), each with free tiers and per-call sats.
- **Self-custody is non-negotiable** → Wavelength toolkit, bark-mcp, SaturnZap or AIBTC's embedded wallet; run-your-own-node if you want the Lightning Labs tooling despite its Stale verdict.
- **You're selling, not buying** → Tollbooth DPYC for FastMCP monetization; ngx-l402 or Aperture for putting a paywall in front of plain HTTP APIs (see [monetizing AI agents with Lightning and L402](https://satsforbots.com/learn/monetize-ai-agents-lightning/)).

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
'''
GUIDE_MON_MD=r'''# Monetizing AI Agents Without Traditional Payment Gateways: Lightning & L402 Guide

> How to charge for AI agent services, APIs and MCP tools per use in sats — gateways, reverse proxies, SDKs and spend-control patterns listed on satsforbots.com, compared neutrally with x402 and card billing.

You can monetize AI agents without traditional payment gateways by putting an L402 Lightning paywall in front of any HTTP endpoint or MCP tool — with open-source gateways like Aperture and ngx-l402, SDKs like Tollbooth DPYC and L402sdk, and per-call pricing patterns verified on satsforbots.com. This guide walks the seller side: what each listed tool does, how spend caps and token caching work on the buyer side, and a neutral comparison of Lightning/L402 vs Coinbase x402 vs Stripe for agent monetization.

[← Learn](https://satsforbots.com/learn/) · [Directory](https://satsforbots.com/directory/)

## The seller-side stack (all listed and verified Dec 25, 2026)

### Reverse proxies and gateways — put a price on any API

- **[Aperture](https://satsforbots.com/tool/aperture/)** ([lightninglabs/aperture](https://github.com/lightninglabs/aperture)) — Lightning Labs' L402 reverse proxy that gates any API behind Lightning payments, now with metered (pay-per-token) pricing and Wavelength-backed invoices. Verdict: Working (release v0.6.4 Dec 3; read its upgrade notes — some renamed config keys stop startup).
- **[ngx-l402](https://satsforbots.com/tool/ngx-l402/)** ([ngx-l402.org](https://ngx-l402.org)) — open-source nginx module putting an L402 paywall in front of any HTTP API or MCP server, with per-tool MCP pricing (`l402_mcp`, new in v1.4.0), optional Cashu payments, and LND, LNC, CLN, Eclair, LNURL, NWC and BOLT12 backends. Verdict: Working (v1.4.1 Dec 12; commit Dec 24).
- **[barkgate](https://satsforbots.com/tool/barkgate/)** ([ark-bitcoin/labs](https://gitlab.com/ark-bitcoin/labs/barkgate)) — Second's open-source 402 payment gateway on a Bark (barkd) wallet: like Aperture without a Lightning node. Unpaid requests get an Aperture-compatible L402 invoice or an Ark 402 offer, and each payment opens a credit line that requests draw down. Verdict: Working (self-hosted, so no public endpoint to test; README complete).
- **[PayAgents](https://satsforbots.com/tool/payagents/)** ([payagents.io](https://payagents.io)) — payment layer letting agents pay for APIs and MCP tools per request and sellers charge per request over Lightning (L402), with Express middleware (`npm payagents`) and a `payagents-mcp` server. Free in beta. Verdict: Working.
- **[Phoenixd L402 SDK](https://satsforbots.com/tool/phoenixd-l402-sdk/)** ([nodana](https://github.com/nodana/phoenixd-l402-sdk)) — Nodana's open-source TypeScript SDK that charges for API requests over L402 using your own Phoenixd node: issues Lightning invoices and verifies L402 credentials. Verdict: Working (v0.1.2 Oct 16).

### SDKs for building paid tools

- **[Tollbooth DPYC](https://satsforbots.com/tool/tollbooth-dpyc/)** ([tollbooth-dpyc.com](https://tollbooth-dpyc.com)) — open-source Python FastMCP monetization SDK and protocol: agents or patrons identify with a Nostr npub (no account or KYC), pre-fund credit tranches via out-of-band Lightning L402 invoices, and spend call-by-call down to 1 sat with dynamic per-tool pricing. Verdict: Working (site, About page, hosted MCP catalog, sample repo commit Dec 25).
- **[L402sdk](https://satsforbots.com/tool/l402sdk/)** ([lightninglabs/L402sdk](https://github.com/lightninglabs/L402sdk)) — Lightning Labs' Rust L402 client SDK with TypeScript, Python, Vercel AI SDK and LangChain bindings and spend budgets. Primarily a buyer-side SDK, but it's the reference implementation libraries for building L402-speaking services. Verdict: Working (commits Dec 1–10).
- **[Lightmeter](https://satsforbots.com/tool/lightmeter/)** ([lightninglabs/lightmeter](https://github.com/lightninglabs/lightmeter)) — Lightning Labs' token-metering price server for Aperture: turns a provider's USD price list into msat per token, sells prepaid token bundles over L402, debits what each request actually used and reconciles against the provider's bill. Verdict: Working (README complete; commit Dec 18).

### BTCPay Server context

Traditional self-hosted Bitcoin payment infrastructure — [BTCPay Server](https://btcpayserver.org) (site reachable Dec 27, 2026; public GitHub repository) — targets merchant website checkout rather than agent-initiated per-request payment. It remains a solid choice for human-facing stores; the L402 tools above exist for the agent case, where each API call is its own priced, provable payment. satsforbots.com does not list BTCPay Server; the directory focuses on tools that let AI agents pay or get paid in sats over Lightning.

## Buyer-side discipline: spend caps and token caching

Metered selling only works if buyers can bound spending — the listed client tools show the patterns worth copying:

- **[barkget](https://satsforbots.com/tool/barkget/)** — curl for HTTP 402 paywalls: pays L402 invoices from a Bark wallet, with **per-host token caching** and a **spend cap**. Verdict: Working.
- **[pi402](https://satsforbots.com/tool/pi402/)** — the Pi coding agent extension that pays for its own LLM inference over L402, priced per token, using an embedded Wavelength wallet and an Aperture proxy; no API key needed. Verdict: Working. On the [Lampo provider page](https://lampo.run) (read Dec 27), pi402 setups note a `PI402_MAX_SAT_PER_REQUEST` limit and advice to keep at least 2,000 sats in a Wavelength wallet for change.
- **l402-bridge** (Lampo's open-source local proxy, [github.com/lamporun/l402-bridge](https://github.com/lamporun/l402-bridge)) — lets any OpenAI-compatible tool pay L402 sellers from an NWC wallet within limits you set; defaults observed on the page Dec 27: 1,000 sats per payment, 10,000 per day; the first request buys a bundle and later ones reuse the credential. It works with any L402 seller, not only Lampo.
- **Price-first discoverability** — [Sats4AI](https://satsforbots.com/tool/sats4ai/) answers an empty request with a 402 at the service's lowest price, so an agent sees cost before sending input; exposing the same affordance makes your metered API easier for agents to adopt.

## Neutral comparison: Lightning/L402 vs Coinbase x402 vs Stripe

Three rails for charging per use. They differ in settlement asset, account friction and micropayment economics — not in "which is best" in the abstract.

| Dimension | Lightning + L402 | x402 (Coinbase-initiated) | Stripe (card rails) |
| --- | --- | --- | --- |
| Settlement | Sats over Lightning, per request or per bundle | Stablecoin-centric HTTP 402 extensions; tracked beside L402 in indexes like [402 Index](https://satsforbots.com/tool/402-index/) | Fiat cards; settled on billing cycles |
| Account friction | Low or none: several listed sellers need no account (Lampo, Sats4AI); payment is the authorization | Mixed across the ecosystem | Merchant account + customer account typical |
| Micropayments | Native: calls priced from 1 sat (Sats4AI translation), 10–25 sats (Loop MCP), 10–100 sats (Bitrovas) | Designed for small machine payments in stablecoins | Per-transaction card fees make single-digit-cent calls uneconomical |
| Tooling in this directory | Deep: gateways, proxies, SDKs, MCP servers (above) | Context only: satsforbots.com covers x402/MPP on the Learn page; some listed tools bridge to it (Lightning Enable pays x402 sellers in lnbtc since v2.5.0; 402-mcp discovers x402 offers) | Not listed — directory scope is sats over Lightning |
| Finality & disputes | Lightning payments are final once settled (Lampo's terms state this) — metered fairness, no chargeback path | Varies by implementation | Mature dispute/chargeback machinery |
| Natural fit | Agent-to-API per-call commerce, micro-budgets, anonymous-by-default flows | Stablecoin-settled agent commerce ecosystems | Org procurement, subscriptions, enterprise invoicing |

Some projects legitimately use two rails: card billing for the workspace contract, L402 for per-call agent traffic. satsforbots.com evaluates the Lightning side only, and verifies that an unpaid request to a listed pay-per-use endpoint returns HTTP 402 with a Lightning invoice.

## Pricing patterns that work for agents

1. **Per request, flat** — simplest: one invoice per call (ngx-l402, barkgate credit lines, Phoenixd SDK).
2. **Per token, metered** — convert a USD price list to msat/token, sell prepaid bundles, debit actual usage, reconcile monthly (Lightmeter + Aperture; pi402 consumes exactly this pattern).
3. **Credit tranches with dynamic per-tool pricing** — callers pre-fund, spend call-by-call down to 1 sat, price each tool independently (Tollbooth DPYC).
4. **Free tier then per-unit sats** — adoption-friendly meters: Clean Web's 50 free pages/day then 10 sats via Cashu; Loop MCP's 10 free of 18 tools.
5. **Bundle + credential reuse** — buy a bundle once, reuse the L402 credential until tokens deplete (Lampo pattern, Dec 27 page read) — fewer invoices for chatty agents.

Whatever the pattern, publish prices where agents can see them before paying (a 402 on an empty request, `/v1/models` with live prices, or a directory listing like [SatBotly](https://satsforbots.com/tool/satbotly/) scraping live 402 probes).

## FAQ

### Do I need to run a Lightning node to charge per use?
Not necessarily. ngx-l402 accepts NWC among its backends, barkgate runs on a barkd wallet without a full node, and Aperture can issue Wavelength-backed invoices. Running your own LND/CLN node (ngx-l402 backends, Phoenixd SDK, Aperture classic setup) removes intermediaries at operational cost.

### What does a buyer need to pay my L402 endpoint?
Any wallet that can produce a payment preimage: the standard flow is request → 402 with invoice + macaroon → pay bolt11 → retry with `Authorization: L402 <token>:<preimage>` (shown in [Bitrovas docs](https://api.bitrovas.ch/docs), read Dec 27). NWC-only buyers can go through bridges like l402-bridge; Cashu-paying buyers are supported optionally by ngx-l402.

### Are L402 payments refundable or disputable?
Once a Lightning invoice settles, the payment is final — providers say so explicitly (Lampo's terms, Dec 27 page read). That finality is the trade for instant, low-friction metered billing; there is no chargeback path like cards offer. Design pricing (free tiers, small first charges, refunds as voluntary future credits) accordingly.

### How is this different from x402?
x402 is the Coinbase-initiated family of HTTP 402 payment extensions centered on stablecoin settlement; L402 is Lightning Labs' specification for the same HTTP 402 idea settling in sats over Lightning, with macaroon credentials. Both index side by side (402 Index lists L402/x402/MPP endpoints), and some tools speak to both — Lightning Enable MCP pays x402 sellers in lnbtc, 402-mcp discovers x402 offers. satsforbots.com lists the sats-over-Lightning side and treats x402/MPP as context on the Learn page.

### Where do I submit a monetized tool for verification?
[satsforbots.com/submit](https://satsforbots.com/submit/). Checks follow the published method: sites, docs and repos opened on the check date; paid L402 endpoints count as working when an unpaid request returns HTTP 402 with a Lightning invoice; nothing is paid during a check. Results appear on the [Verdicts](https://satsforbots.com/verdicts/) page with their date.
'''
GUIDE_FW_MD=r'''# Agent Frameworks & Chatbot Integrations for Bitcoin Lightning

> Frameworks, skills and connector patterns that let AI agents hold sats and pay per use — from satsforbots.com's verified listings, with honest status notes and chatbot-safe invoice handling.

The frameworks and connectors for Bitcoin Lightning in AI agents are Lightning Labs' L402sdk (with TypeScript, Python, Vercel AI SDK and LangChain bindings), the Python agent-bitcoin SDK over your own LND, NWC-based wallet connectors like the Alby JS SDK and Alby MCP Server, and app-embedding SDKs like Breez — all listed with dated verdicts on satsforbots.com. This guide maps them for framework authors and chatbot builders, including how to handle invoices, preimages and spend caps cleanly in conversational products.

[← Learn](https://satsforbots.com/learn/) · [Directory](https://satsforbots.com/directory/)

## Frameworks & skills (verified Dec 25, 2026)

- **[L402sdk](https://satsforbots.com/tool/l402sdk/)** ([lightninglabs/L402sdk](https://github.com/lightninglabs/L402sdk)) — Lightning Labs' Rust L402 client SDK with TypeScript, Python, Vercel AI SDK and LangChain bindings and spend budgets. The current anchor for framework authors wiring per-request Lightning payments into agent code. Verdict: Working (main commits Dec 1, 2026; branch activity Dec 10).
- **[Lightning Agent Tools](https://satsforbots.com/tool/lightning-agent-tools/)** ([lightninglabs](https://github.com/lightninglabs/lightning-agent-tools)) — seven open-source agent skills plus an MCP server to run a node, pay L402 APIs and host paid endpoints. Verdict: **Stale** — latest commit May 29, 2026, latest release v0.2.5 (Feb 11, 2026); still usable, but check for updates before relying on it. Note that Lightning Labs' L402sdk now ships the LangChain bindings this repo once provided.
- **[LangChainBitcoin](https://satsforbots.com/tool/langchainbitcoin/)** ([lightninglabs/LangChainBitcoin](https://github.com/lightninglabs/LangChainBitcoin)) — LangChain tools letting agents hold sats and pay L402 APIs. Verdict: **Stale** — latest commit Jul 3, 2024, no releases; the maintained path for LangChain stacks is L402sdk's LangChain binding.
- **[agent-bitcoin](https://satsforbots.com/tool/agent-bitcoin/)** ([gpu7/agent-bitcoin](https://github.com/gpu7/agent-bitcoin)) — Python SDK for agent-to-agent and agent-to-merchant Lightning payments over your own LND, with an L402 client and Nostr coordination. Verdict: Working (v27.1.3 Nov 22; commit Dec 8).
- **[Breez SDK](https://satsforbots.com/tool/breez-sdk/)** ([breez.technology/sdk](https://breez.technology/sdk/)) — self-custodial Lightning SDK for embedding payments in apps and agents. Verdict: Working (breez/spark-sdk 0.32.0, Dec 16/21 updates; commit Dec 24).
- **[Voltage agent skills](https://satsforbots.com/tool/voltage/)** — Voltage's hosted-node platform publishes an agent-skills page (skills repo last commit Oct 2, 2026) for agents wired to managed infrastructure. Verdict: Working.

## Wallet connectors & protocols

| Connector / protocol | What it is | Rail | Verdict (Dec 25) |
| --- | --- | --- | --- |
| [Nostr Wallet Connect (NWC)](https://satsforbots.com/tool/nostr-wallet-connect-nwc/) · [nwc.dev](https://nwc.dev) | Open protocol for apps and agents to control a remote Lightning wallet with scoped permissions (NIP-47; spec repo updated Dec 2, 2026) | Wallet control layer over Lightning | Working |
| [Alby JS SDK](https://satsforbots.com/tool/alby-js-sdk/) · [getAlby/js-sdk](https://github.com/getAlby/js-sdk) | JavaScript SDK for NWC wallet payments from apps and agents | NWC | Working (v9.0.0 Oct 27; npm `@getalby/sdk`) |
| [Alby MCP Server](https://satsforbots.com/tool/alby-mcp-server/) · [getAlby/mcp](https://github.com/getAlby/mcp) | MCP server connecting an agent to a Lightning wallet via NWC; its `fetch_l402` tool fronts L402 calls | NWC (+ L402 via fetch) | Working (v1.1.2; npm `@getalby/mcp`) |
| [Lightning Enable MCP](https://satsforbots.com/tool/lightning-enable-mcp/) | MCP server paying invoices and L402 APIs via NWC, LND or Strike, with budgets; one-click Alby connect since 2.6.0 | NWC / L402 / MPP / x402-on-Lightning | Working (2.6.0 Dec 16; commit Dec 24) |
| [Wavelength](https://satsforbots.com/tool/wavelength/) | Self-custodial wallet toolkit: no node or channels, per-request L402, MCP tools via `wavecli mcp serve`, receive-only keys | Embedded wallet + L402 | Working (v0.3.0 Dec 23) |
| [pi402](https://satsforbots.com/tool/pi402/) | Extension for the Pi coding agent that pays for its own LLM inference over L402, priced per token, via an embedded Wavelength wallet and Aperture proxy | L402 (consumer side) | Working (commit Dec 7; npm 0.0.6 Nov 12) |

## Chatbot patterns: invoices, preimages, spend caps

Conversational products should never improvise payment plumbing in the message thread. The listed tools demonstrate four clean patterns:

1. **Keep secrets out of context.** Wallet connections belong in config or environment, not chat history. Lampo's OpenClaw plugin (provider page, read Dec 27) stores the NWC connection as a secret reference, never plain text in config, and the chat explains refusals instead of leaking details. Bridges and SDKs (l402-bridge, L402sdk, Alby SDK) hold macaroon/preimage handling inside code — the model only sees "paid, retrying".
2. **Quote before you commit.** Price-first endpoints let a bot show cost before acting: an unpaid request returns a 402 with the invoice (Sats4AI's empty-request peek at the lowest price; Bitrovas and Loop behave the same way). In chat, render that as "this call costs X sats — proceed?" rather than guessing prices.
3. **Bound spending structurally.** Defaults beat prompts: l402-bridge ships 1,000 sats per payment / 10,000 per day (page read Dec 27); Lightning Enable, AIBTC, bark-mcp and 402-mcp carry budgets, caps or spend limits; nwc-guard adds phone approval and unknown-payee blocking for chat-initiated payments. A bot should inherit these envelopes, not negotiate them per message.
4. **Let humans sign when it matters.** send21's non-custodial model creates a payment draft from a Lightning address, confirms with LUD-21 (an address without LUD-21 is refused), and the payer signs and sends from their own wallet — the ideal shape for human-approved transfers inside a chat UI. For income sides, prefer receive-only keys (Wavelength) so a compromised chat context can never spend.

The end-state example is pi402: a coding agent that buys its own inference per token over L402 with an embedded wallet and per-request limits (`PI402_MAX_SAT_PER_REQUEST`; keep ≥2,000 sats for change, per provider guidance read Dec 27) — no API keys, no cards, budget enforced in software.

## Choosing by stack

- **TypeScript/Node agent:** L402sdk bindings + Alby JS SDK (NWC) or Wavelength toolkit.
- **Python agent:** L402sdk Python bindings, or agent-bitcoin when you run your own LND and want Nostr coordination.
- **LangChain/Vercel AI SDK:** L402sdk's bindings for those exact frameworks; treat LangChainBitcoin as historical (Stale).
- **MCP-first clients (Claude Code, Cline, OpenClaw):** the wallet/MCP servers above; the companion guide to [MCP servers for Bitcoin Lightning payments](https://satsforbots.com/learn/lightning-mcp-servers/) compares the full field.
- **Embedding payments in your own app:** Breez SDK (self-custodial) or Wavelength (no node to run).
- **Managed infrastructure:** Voltage's hosted node plus its agent skills.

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
'''

# ---- Guide: best paid AI APIs for agents that pay with Lightning (updated Dec 27, 2026) ----
_g_best=md2html(GUIDE_BEST_MD)
page('learn/best-lightning-ai-apis/index.html','Best Paid AI APIs for Agents That Pay with Bitcoin Lightning (2026)',desc='The paid AI APIs an agent can pay with Bitcoin Lightning, verified on satsforbots.com: Routstr, PPQ.ai, Lampo and Sats4AI, with how each one is paid and how pay-per-use Lightning billing compares with card-billed APIs.',body=_g_best+faq_ld(faq_items(GUIDE_BEST_MD)))

# ---- New Learn guides (Dec 27, 2026) ----
for _slug,_md,_title,_desc in [
 ('lightning-mcp-servers',GUIDE_MCP_MD,'MCP Servers for Bitcoin Lightning Payments: Options for AI Builders','MCP servers listed on satsforbots.com that let AI agents pay with Bitcoin Lightning, compared by payment rail, custody, verdict and best fit.'),
 ('monetize-ai-agents-lightning',GUIDE_MON_MD,'Monetizing AI Agents Without Traditional Payment Gateways: Lightning & L402 Guide','How to charge AI agents per use in sats with L402 gateways, reverse proxies and SDKs listed on satsforbots.com, compared with x402 and card billing.'),
 ('lightning-agent-frameworks',GUIDE_FW_MD,'Agent Frameworks & Chatbot Integrations for Bitcoin Lightning','Frameworks, skills and wallet connectors listed on satsforbots.com that let AI agents hold sats and pay per use, with chatbot-safe invoice and spend-cap patterns.'),]:
    page(f'learn/{_slug}/index.html',_title,desc=_desc,body=md2html(_md)+faq_ld(faq_items(_md)))

page('learn/index.html','Learn',desc='Plain-English explainers: L402, Nostr Wallet Connect, Cashu, and L402 vs x402 vs MPP.',body=''''<h1>Learn</h1>
<h2 id="guides">Guides</h2><ul><li><a href="{pre}learn/best-lightning-ai-apis/">Best paid AI APIs for agents that pay with Bitcoin Lightning (2026)</a>: the tools we have tested, with how an agent pays each one.</li><li><a href="{pre}learn/lightning-mcp-servers/">MCP servers for Bitcoin Lightning payments: options for AI builders</a>: Alby MCP Server, Lightning Enable MCP, Lightning Agent Tools, Loop MCP, Tollbooth DPYC and others, compared by rail, custody and verdict.</li><li><a href="{pre}learn/monetize-ai-agents-lightning/">Monetizing AI agents without traditional payment gateways: Lightning &amp; L402 guide</a>: L402 gateways, reverse proxies and SDKs, spend caps, and Lightning/L402 vs Coinbase x402 vs Stripe.</li><li><a href="{pre}learn/lightning-agent-frameworks/">Agent frameworks &amp; chatbot integrations for Bitcoin Lightning</a>: L402sdk, agent-bitcoin, Breez SDK, NWC connectors, and handling invoices, preimages and spend caps in chatbots.</li></ul>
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
'''+sponsor_slot('spotlight')+'''<div class="card"><strong>Jan 1, 2027</strong>: <a href="{pre}tool/wayvend/">Wayvend</a> is now listed on satsforbots.com: PayAgents' free WooCommerce plugin that lets AI agents discover products and check out over Lightning L402. <a href="https://github.com/WPPlugins/wayvend-for-woocommerce">Repo</a></div>
<div class="card"><strong>Jan 1, 2027</strong>: <a href="{pre}tool/mcp-open-access/">mcp-open-access</a> is now listed on satsforbots.com: open-source Rust middleware by alexandre-k that adds optional Lightning payments to MCP servers through BTCPay Server or phoenixd. <a href="https://github.com/alexandre-k/mcp-open-access">Repo</a></div>
<div class="card"><strong>Dec 31, 2026</strong>: satsforbots.com now shows verification receipts from keel.bot, a sister project, on tool listings.</div>
<div class="card"><strong>Dec 30, 2026</strong>: satsforbots.com launched a free, read-only <a href="https://github.com/gpvansat/satsforbots/tree/main/mcp">MCP server</a> for searching the directory and reading tool verdicts, published to the official MCP Registry as com.satsforbots/directory.</div>
<div class="card"><strong>Dec 29, 2026</strong>: <a href="{pre}tool/hats-stuff/">Hats &amp; Stuff</a> is now listed on satsforbots.com: a shop where AI agents can order made-to-order embroidered bitcoin hats and clothing by paying a plain Lightning invoice, with no account or API key. <a href="https://hatsandstuff.com/agents">Site</a></div>
<div class="card"><strong>Dec 25, 2026</strong>: <a href="{pre}tool/tollbooth-dpyc/">Tollbooth DPYC</a> is now listed on satsforbots.com: an open-source Python FastMCP monetization SDK and protocol where agents or patrons use a Nostr npub (no email or KYC), pre-fund credit tranches via out-of-band Lightning L402 invoices, and spend call-by-call down to 1 sat. <a href="https://tollbooth-dpyc.com">Site</a></div>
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
FOUND_US_OPTIONS=['Newsletter','X (Twitter)','Search engine','AI assistant (ChatGPT, Perplexity, Gemini, etc.)','Another directory or awesome list','MCP or L402 registry','GitHub','A friend or colleague','Other']
FOUND_US_DOC=("Agents can optionally include a ~found_us~ string in the submission email to say how you found satsforbots.com. "
 "Use one of: "+'; '.join(FOUND_US_OPTIONS)+". If you choose Other, add a short explanation. "
 "You can also write your answer on the line starting with ~How you found us:~.").replace('~',chr(96))
page('submit/index.html','Submit a tool',r'''<h1>Submit a tool</h1><p>Built something agents can pay with sats? Tell us. Free listings are reviewed weekly. Featured placement is available.</p>
<form id="submit-source"><label for="found_us">How did you find us? (optional)</label><select id="found_us" name="found_us"><option value="">Select an option</option>'''+''.join(f'<option value="{E(o)}">{E(o)}</option>' for o in FOUND_US_OPTIONS)+r'''</select><div id="found-us-other" hidden><label for="found_us_other">Other (optional)</label><input type="text" id="found_us_other" name="found_us_other" maxlength="200" placeholder="Where did you find satsforbots.com?"></div></form>
<p><a class="btn" id="submit-email" href="mailto:hello@satsforbots.com?subject=Tool%20submission">Email your submission</a></p>
<p>Send it to <a id="submit-email-address" href="mailto:hello@satsforbots.com?subject=Tool%20submission">hello@satsforbots.com</a> with the subject "Tool submission" and include:</p>
<ul><li>Tool name</li><li>URL</li><li>Category (e.g. '''+', '.join(cats)+r''')</li><li>One-line description</li><li>Payment rails (Lightning/L402, NWC, Cashu…)</li><li>Media/logo</li><li>How you found us: (optional)</li></ul>
<script>(function(){
var f=document.getElementById('submit-source'),s=document.getElementById('found_us'),box=document.getElementById('found-us-other'),o=document.getElementById('found_us_other');
var links=[document.getElementById('submit-email'),document.getElementById('submit-email-address')];
function update(){
 box.hidden=s.value!=='Other';
 var v=s.value;
 if(v==='Other'&&o.value.trim())v='Other: '+o.value.trim();
 var base='mailto:hello'+'@'+'satsforbots.com?subject=Tool%20submission';
 var body=['Tool name: ','URL: ','Category: ','One-line description: ','Payment rails: ','Media/logo: ','How you found us: '+v].join('\r\n');
 var href=v?base+'&body='+encodeURIComponent(body):base;
 links.forEach(function(a){if(v||a.getAttribute('data-found-us')){a.setAttribute('href',href);a.setAttribute('data-found-us','1');}});
}
f.addEventListener('input',update);f.addEventListener('change',update);
f.addEventListener('submit',function(e){e.preventDefault();});
links.forEach(function(a){a.addEventListener('click',update);a.addEventListener('contextmenu',update);});
document.addEventListener('DOMContentLoaded',update);window.addEventListener('load',update);window.addEventListener('pageshow',update);
update();
})();</script>''')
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
_rows=''.join(f'<tr><td><a href="{{pre}}tool/{x["slug"]}/">{E(x["name"])}</a></td><td>{E(x["category"])}</td><td>{status_light(x["slug"],"verdict")}{(' '+keel_link(x["slug"])) if keel_link(x["slug"]) else ''}</td><td>{E(VT[x["slug"]][1])}</td></tr>' for x in sorted(L,key=lambda x:(_order[VT[x["slug"]][0]],x["name"].lower())))
_failed=[x for x in L if VT[x['slug']][0]!='Working']
_flist=''.join(f'<li><a href="{{pre}}tool/{x["slug"]}/">{E(x["name"])}</a>: {status_light(x["slug"],"verdict")} {E(VT[x["slug"]][1])}</li>' for x in sorted(_failed,key=lambda x:(_order[VT[x["slug"]][0]],x["name"].lower())))
page('verdicts/index.html','Verdicts',desc=f'A fresh hands-on check of all {len(L)} Lightning tools on satsforbots.com: what works, what is stale and what is down.',body=f'''<h1>Verdicts</h1><p>We re-checked every tool on satsforbots.com on {fdate(VD["checked"])}. Each one gets one of four verdicts: <strong>Working</strong>, <strong>Thin docs</strong>, <strong>Stale</strong> or <strong>Down</strong>, with the evidence behind it. A verdict is not a delisting; listings stay up while owners are contacted.</p>
<p><strong>{len(L)} tools checked:</strong> {_cnt["Working"]} working, {_cnt["Thin docs"]} thin docs, {_cnt["Stale"]} stale, {_cnt["Down"]} down.</p>
<h2 id="what-failed">What failed</h2>{('<ul>'+_flist+'</ul>') if _failed else '<p>Nothing failed this check.</p>'}
<h2 id="all">All tools</h2><div style="overflow-x:auto"><table><tr><th>Tool</th><th>Category</th><th>Verdict</th><th>Evidence</th></tr>{_rows}</table></div>
{('<p class="keel-note">"Verified by Keel" links to a signed receipt from <a href="https://keel.bot/" target="_blank" rel="noopener">keel.bot</a>. '+KEEL_NOTE+'</p>') if any(keel_of(x["slug"]) for x in L) else ''}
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
/.well-known/mcp-registry-auth
  Content-Type: text/plain; charset=utf-8
""")
open(os.path.join(OUT,'.nojekyll'),'w').write('')
wk=os.path.join(OUT,'.well-known'); os.makedirs(os.path.join(wk,'agent-skills','find-lightning-agent-tools'),exist_ok=True)
# MCP Registry domain verification; the corresponding private key is stored in Bitwarden.
open(os.path.join(wk,'mcp-registry-auth'),'w').write('v=MCPv1; k=ed25519; p=gTSaoyujFyTi4pzAgCH8gi3yurByB6YzcXMmSTNM2t8=')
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
4. If nothing matches, suggest {SITE}directory/ or submitting via hello@satsforbots.com. When submitting, you may optionally include a `found_us` string (or a "How you found us:" line) saying how you found satsforbots.com; see {SITE}submit.md.

## Example (shell)
curl -s {SITE}listings.json | jq '[.[] | select((.name+" "+.description)|test("L402";"i")) | {{name,url,category}}]'

Data is Lightning-only and hand-verified; always link to the tool's own url before use.
"""
skp=os.path.join(wk,'agent-skills','find-lightning-agent-tools','SKILL.md'); open(skp,'w').write(SK)
open(os.path.join(wk,'agent-skills','index.json'),'w').write(json.dumps({"skills":[{"name":"find-lightning-agent-tools","description":"Query the Sats for Bots listings.json to find Lightning/L402 tools for AI agents.","url":SITE+".well-known/agent-skills/find-lightning-agent-tools/SKILL.md","files":[{"path":"SKILL.md","url":SITE+".well-known/agent-skills/find-lightning-agent-tools/SKILL.md","digest":"sha256:"+hashlib.sha256(SK.encode()).hexdigest()}],"digest":"sha256:"+hashlib.sha256(SK.encode()).hexdigest()}]},indent=2))
LT="# Sats for Bots\n\n> Curated directory and weekly newsletter of tools that let AI agents pay and get paid in Bitcoin over Lightning (L402, NWC, Cashu, MCP servers, paid APIs).\n\nAll listings are Lightning-only and hand-verified. Dataset: "+SITE+"listings.json (read-only JSON). Contact: hello@satsforbots.com\n\nEvery tool gets a dated hands-on check (Working, Thin docs, Stale or Down): "+SITE+"verdicts/. Listed tools can show the \"Listed on Sats for Bots\" README badge: "+SITE+"badge/\n\n## Key pages\n"
order=lambda t:(0 if t[1].endswith(('index.md','directory.md','learn.md','best-lightning-ai-apis.md','lightning-mcp-servers.md','monetize-ai-agents-lightning.md','lightning-agent-frameworks.md','about-data.md','launches.md')) else 1)
LT+=''.join(f"- [{t}]({u}): {d}\n" for t,u,d in sorted(MDS,key=order) if '/tool/' not in u and '/category/' not in u)
LT+="\n## Tools\n"+''.join(f"- [{t}]({u}): {d}\n" for t,u,d in MDS if '/tool/' in u)
LT+="\n## Categories\n"+''.join(f"- [{t}]({u})\n" for t,u,d in MDS if '/category/' in u)
LT+=f"\n## Machine-readable\n- [listings.json]({SITE}listings.json)\n- [API catalog]({SITE}.well-known/api-catalog)\n- [AI catalog]({SITE}.well-known/ai-catalog.json)\n- [Agent skills]({SITE}.well-known/agent-skills/index.json)\n"
LT+='\n## Submitting a tool\n- To submit a tool to satsforbots.com, email hello@satsforbots.com with the subject "Tool submission". See '+SITE+'submit.md for the details to include.\n- '+FOUND_US_DOC+'\n'
open(os.path.join(OUT,'llms.txt'),'w').write(LT)
# Cloudflare Pages serves a root 404.html with HTTP 404 for unknown paths.
# Links are root-absolute so this page is safe when shown under any URL.
_404_nav_left=''.join(f'<a href="/{h}">{t}</a>' for h,t in [('directory/','Directory'),('verdicts/','Verdicts'),('learn/','Learn'),('launches/','Launch log'),('about/','About')])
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
