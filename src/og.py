"""Per-tool Open Graph cards (1200x630) for Sats for Bots."""
from PIL import Image, ImageDraw, ImageFont
import os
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
def _corner_alpha(im):
    px=im.load(); w,h=im.size
    return sum(px[x,y][3] for x,y in ((0,0),(w-1,0),(0,h-1),(w-1,h-1)))/4
def _avg_luma(im):
    acc=n=0
    for r,g,b,a in im.get_flattened_data():
        if a>16:
            acc += (r*0.299+g*0.587+b*0.114)*(a/255); n+=1
    return acc/n if n else 255
def _fill(im):
    data=im.get_flattened_data()
    return sum(1 for p in data if p[3]>16)/len(data)
def paste_logo(im, path, x, y, size, radius):
    src=Image.open(path).convert('RGBA')
    lw,lh=src.size
    scale=min(size/lw,size/lh)
    nw,nh=max(1,round(lw*scale)),max(1,round(lh*scale))
    src=src.resize((nw,nh),Image.Resampling.LANCZOS)
    already=_corner_alpha(src)<32
    tile=Image.new('RGBA',(size,size),(0,0,0,0))
    tile.paste(src,((size-nw)//2,(size-nh)//2),src)
    if not already:
        mask=Image.new('L',(size,size),0)
        ImageDraw.Draw(mask).rounded_rectangle([0,0,size-1,size-1],radius=radius,fill=255)
        rounded=Image.new('RGBA',(size,size),(0,0,0,0))
        rounded.paste(tile,(0,0),mask)
        tile=rounded
    # Dark fills and thin line-art marks (e.g. Lightning Labs) sit on a plate
    # so they don't disappear into the #111 background.
    needs_plate=_avg_luma(tile)<50 or _fill(tile)<0.20
    if needs_plate:
        plate=Image.new('RGBA',(size,size),(0,0,0,0))
        ImageDraw.Draw(plate).rounded_rectangle([0,0,size-1,size-1],radius=radius,fill=(42,42,42,255))
        im.paste(plate,(x,y),plate)
    im.paste(tile,(x,y),tile)
    if not already or needs_plate:
        ImageDraw.Draw(im).rounded_rectangle([x,y,x+size-1,y+size-1],radius=radius,outline=(70,70,70),width=2)
def make(name,category,tagline,out,logo_path=None):
    im=Image.new('RGB',(1200,630),BG);d=ImageDraw.Draw(im)
    d.rectangle([0,0,1200,10],fill=OR)
    logo(d,48,36,0.12);d.text((122,44),'Sats for Bots',font=F(28),fill=OR)
    d.text((122,80),'satsforbots.com',font=F(18,'Regular'),fill=(170,170,170))
    LSIZE=260; radius=52
    nf=fit(d,name,1040,72,44)
    name_h=d.textbbox((0,0),name,font=nf)[3]-d.textbbox((0,0),name,font=nf)[1]
    cf=F(24,'SemiBold');cw=d.textlength(category,font=cf)
    badge_h=44
    if logo_path and os.path.exists(logo_path):
        stack=LSIZE+24+name_h+18+badge_h
        top=130+max(0,(430-stack)//2)
        lx=(1200-LSIZE)//2
        paste_logo(im,logo_path,lx,top,LSIZE,radius)
        name_y=top+LSIZE+24
    else:
        stack=name_h+18+badge_h
        name_y=130+max(0,(430-stack)//2)
    nw=d.textlength(name,font=nf)
    d.text(((1200-nw)/2,name_y),name,font=nf,fill=CREAM)
    badge_y=name_y+name_h+18
    bx=(1200-cw-40)/2
    d.rounded_rectangle([bx,badge_y,bx+cw+40,badge_y+badge_h],radius=22,fill=(255,243,227))
    d.text((bx+20,badge_y+8),category,font=cf,fill=(138,66,0))
    foot='Lightning tools for AI agents that pay in Bitcoin'
    fw=d.textlength(foot,font=F(22,'Regular'))
    d.text(((1200-fw)/2,578),foot,font=F(22,'Regular'),fill=(140,140,140))
    im.save(out,optimize=True)

def make_newsletter(out):
    """Homepage-style 1200x630 card for /newsletter/, distinct from og-image.png."""
    GREY=(180,180,180); CREAM_BADGE=(255,243,227); BADGE_TXT=(138,66,0)
    im=Image.new('RGB',(1200,630),BG);d=ImageDraw.Draw(im)
    d.rectangle([0,0,1200,12],fill=OR)
    d.rectangle([0,618,1200,630],fill=OR)
    d.rectangle([0,0,14,630],fill=OR)
    logo(d,54,44,0.12);d.text((130,54),'Sats for Bots',font=F(30),fill=OR)
    def size(text,font):
        b=d.textbbox((0,0),text,font=font); return b[2]-b[0],b[3]-b[1],b
    def centered(text,y,font,fill):
        w,h,b=size(text,font); d.text(((1200-w)/2,y-b[1]),text,font=font,fill=fill); return h
    badge='NEWSLETTER'; bf=F(44,'Bold'); bw,bh,bb=size(badge,bf)
    pad_x,pad_y=40,18; badge_h=bh+pad_y*2
    title='Sats for Bots Newsletter'; tf=F(58,'Bold'); _,th,_=size(title,tf)
    sub='Weekly: new Lightning tools for AI agents'; sf=F(32,'Regular'); _,sh,_=size(sub,sf)
    foot='Free every Saturday  ·  satsforbots.com/newsletter'; ff=F(26,'Regular'); _,fh,_=size(foot,ff)
    gap1,gap2,gap3=28,18,36
    stack=badge_h+gap1+th+gap2+sh+gap3+fh
    y=120+max(0,(490-stack)//2)
    bx=(1200-bw-pad_x*2)/2
    d.rounded_rectangle([bx,y,bx+bw+pad_x*2,y+badge_h],radius=badge_h/2,fill=CREAM_BADGE)
    d.text((bx+pad_x,y+pad_y-bb[1]),badge,font=bf,fill=BADGE_TXT)
    y=y+badge_h+gap1; centered(title,y,tf,CREAM)
    y=y+th+gap2; centered(sub,y,sf,CREAM)
    y=y+sh+gap3; centered(foot,y,ff,GREY)
    im.save(out,optimize=True)
