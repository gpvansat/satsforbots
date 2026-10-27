"""Per-tool Open Graph cards (1200x630) for Sats for Bots."""
from PIL import Image, ImageDraw, ImageFont
import textwrap
FONT='/usr/share/fonts/truetype/sand-box/google/Inter/Inter-VariableFont_opsz,wght.ttf'
OR=(247,147,26);BG=(17,17,17);CREAM=(251,250,247)
def F(sz,w='Bold'):
    f=ImageFont.truetype(FONT,sz)
    try: f.set_variation_by_name(w)
    except Exception: pass
    return f
def logo(d,x,y,s):  # Bolt Visor, 512-unit viewbox scaled by s
    P=lambda a,b:(x+a*s,y+b*s)
    d.rounded_rectangle([*P(0,0),*P(512,512)],radius=112*s,fill=(34,34,34))
    d.line([P(256,58),P(256,112)],fill=OR,width=max(2,int(18*s)));d.ellipse([*P(236,32),*P(276,72)],fill=OR)
    d.rounded_rectangle([*P(96,112),*P(416,412)],radius=72*s,outline=OR,width=max(2,int(26*s)))
    d.rounded_rectangle([*P(66,210),*P(96,306)],radius=12*s,fill=OR);d.rounded_rectangle([*P(416,210),*P(446,306)],radius=12*s,fill=OR)
    d.polygon([P(286,150),P(188,282),P(250,282),P(222,378),P(330,232),P(266,232)],fill=OR)
def fit(d,text,maxw,start,minsz):
    sz=start
    while sz>minsz and d.textlength(text,font=F(sz))>maxw: sz-=4
    return F(sz)
def make(name,category,tagline,out):
    im=Image.new('RGB',(1200,630),BG);d=ImageDraw.Draw(im)
    d.rectangle([0,0,1200,10],fill=OR)
    logo(d,70,60,0.16);d.text((165,72),'Sats for Bots',font=F(38),fill=OR)
    d.text((165,118),'satsforbots.com',font=F(24,'Regular'),fill=(170,170,170))
    cf=F(26,'SemiBold');cw=d.textlength(category,font=cf)
    d.rounded_rectangle([70,200,70+cw+44,248],radius=24,fill=(255,243,227));d.text((92,208),category,font=cf,fill=(138,66,0))
    nf=fit(d,name,1060,92,48);d.text((70,272),name,font=nf,fill=CREAM)
    tf=F(34,'Regular');lines=textwrap.wrap(tagline,58)
    if len(lines)>3: lines=lines[:3];lines[2]=lines[2].rstrip(' ,.;:')+'…'
    for i,l in enumerate(lines): d.text((70,400+i*46),l,font=tf,fill=(205,205,205))
    d.text((70,570),'Lightning tools for AI agents that pay in Bitcoin',font=F(24,'Regular'),fill=(140,140,140))
    logo(d,1040,520,0.15)
    im.save(out,optimize=True)
