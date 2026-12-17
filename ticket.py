"""Make a 3.5x2.5in printable movie ticket (300 dpi PNG, 1050x750) in Chris's Apple Wallet ticket styles.
usage: python3 -I ticket.py OUT.png --chain amc|cinemark --title "Ink" --date 2026-12-14 --poster poster.jpg
        [--time "4:20 PM"] [--theater "AMC Columbia 14"] [--aud 12] [--seat C6] [--tickets "1 ADULT"]
Logos (amc-logo.png, cinemark-logo.png) are cut from Chris's own Wallet screenshots and live next to this script.
"""
import argparse,datetime,os
from PIL import Image,ImageDraw,ImageFont
W,H=1050,750
HERE=os.path.dirname(os.path.abspath(__file__))
FD=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts')+'/'
mono=lambda s:ImageFont.truetype(FD+'JetBrainsMono-Regular.ttf',s)
monob=lambda s:ImageFont.truetype(FD+'JetBrainsMono-SemiBold.ttf',s)
sans=lambda s:ImageFont.truetype(FD+'Inter-Regular.otf',s)
DEFAULT_THEATER={'amc':'AMC Columbia 14','cinemark':'Cinemark Egyptian 24 and XD'}
OTHER={ # generic ticket for rarer theaters: header text, background
 'regal':('REGAL',(250,100,0),(255,226,200)),'alamo':('Alamo Drafthouse',(28,28,32)),'drive-in':('Drive-In',(18,34,64)),
 'penn-cinema':('Penn Cinema',(40,24,60)),'rc-theatres':('R/C Theatres',(24,48,44)),'other':('Admit One',(40,40,48))}
def fit(d,txt,font,size,maxw,minsize=26):
    while size>minsize and d.textlength(txt,font=font(size))>maxw: size-=2
    return font(size)
def title(d,xy,txt,font,size,maxw,minsize,fill):
    # one line if it fits at >=80% size, else wrap onto two lines
    if d.textlength(txt,font=font(int(size*.8)))<=maxw:
        d.text(xy,txt,font=fit(d,txt,font,size,maxw),fill=fill); return 0
    w=txt.split(); best=None
    for i in range(1,len(w)):
        a,b=' '.join(w[:i]),' '.join(w[i:]); m=max(d.textlength(a,font=font(10)),d.textlength(b,font=font(10)))
        if best is None or m<best[0]: best=(m,a,b)
    _,a,b=best; sz=size
    while sz>minsize and max(d.textlength(a,font=font(sz)),d.textlength(b,font=font(sz)))>maxw: sz-=2
    d.text(xy,a,font=font(sz),fill=fill); d.text((xy[0],xy[1]+int(sz*1.1)),b,font=font(sz),fill=fill); return int(sz*1.1)-10
def poster(a,box):
    if a.poster: return Image.open(a.poster).convert('RGB').resize(box,Image.LANCZOS)
def notch(d): d.ellipse((W/2-105,-95,W/2+105,35),fill=(255,255,255))

def amc(a,other=None):
    bg,lab,val=(205,51,61),(250,210,120),(255,255,255)
    if other: bg=other[1]; lab=other[2] if len(other)>2 else lab
    im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im)
    lgf=f'{HERE}/assets/{a.chain}-logo.png'
    if other and os.path.exists(lgf):
        lg=Image.open(lgf).convert('RGBA'); im.paste(lg,(36,24),lg)
        wf=f'{HERE}/assets/{a.chain}-word.png'
        if os.path.exists(wf): wd=Image.open(wf).convert('RGBA'); im.paste(wd,(36+lg.width+24,24+(lg.height-wd.height)//2),wd)
        else: d.text((36+lg.width+22,24+lg.height//2),other[0],font=ImageFont.truetype(FD+'Inter-Bold.otf',78),fill=val,anchor='lm')
    elif other: d.text((40,40),other[0],font=fit(d,other[0],lambda z:ImageFont.truetype(FD+'Inter-Bold.otf',z),70,W/2-80),fill=val)
    else: im.paste(Image.open(f'{HERE}/assets/amc-logo.png').convert('RGB'),(28,28))
    notch(d)
    dt=datetime.date.fromisoformat(a.date)
    d.text((W-40,40),dt.strftime('%a, %b ').upper()+str(dt.day),font=mono(38),fill=lab,anchor='ra')
    if a.time: d.text((W-40,88),a.time.upper(),font=mono(54),fill=val,anchor='ra')
    px,y=W-40-185,215; th=a.theater.upper()
    d.text((40,y),th,font=fit(d,th,mono,38,px-70),fill=lab)
    ex=title(d,(40,y+44),a.title,sans,62,px-70,40,val)
    y+=ex; d.text((40,y+160),"DON'T FORGET YOUR PHOTO ID!",font=mono(36),fill=lab)
    d.text((40,y+206),a.name,font=sans(62),fill=val)
    p=poster(a,(173,260))
    if p: py=y-ex; d.rectangle((px-6,py-12,px+179,py+254),fill=(212,175,80)); im.paste(p,(px,py-6))
    cols=[(k,v) for k,v in (('AUDITORIUM',a.aud),('SEATS',a.seat),('TICKETS',a.tickets or '1 ADULT')) if v]
    for (k,v),x in zip(cols,[40,450,740] if len(cols)==3 else [40,740]):
        d.text((x,y+320),k,font=mono(36),fill=lab); d.text((x,y+366),str(v),font=sans(62),fill=val)
    return im

def cinemark(a):
    im=Image.new('RGB',(W,H),(255,255,255)); d=ImageDraw.Draw(im)
    for y in range(260): g=int(246+9*y/260); d.line((0,y,W,y),fill=(g,g,g))  # Wallet's soft top gradient
    lg=Image.open(f'{HERE}/assets/cinemark-logo.png'); im.paste(lg,(35,9),lg); notch(d)
    dt=datetime.date.fromisoformat(a.date)
    st=f'{dt.month}/{dt.day}/{dt:%y}'+(f' – {a.time.upper()}' if a.time else '')
    d.text((W-40,30),'SHOWTIME',font=monob(32),fill=0,anchor='ra')
    d.text((W-40,68),st,font=mono(34),fill=0,anchor='ra')
    px,y=W-40-182,220; th=a.theater.upper()
    d.text((40,y+4),th,font=fit(d,th,monob,32,px-70),fill=0)
    ex=title(d,(40,y+48),a.title,sans,74,px-70,44,0)
    p=poster(a,(182,238))
    if p: im.paste(p,(px,y))
    y2=y+300+max(0,ex-40)
    lab='TICKETS'+(f' (AUDITORIUM {a.aud})' if a.aud else '')
    d.text((40,y2),lab,font=monob(32),fill=0); d.text((40,y2+38),a.tickets or '1 Adult',font=sans(54),fill=0)
    if a.seat:
        sx=W-40-d.textlength('SEATS',font=monob(32))
        d.text((sx,y2),'SEATS',font=monob(32),fill=0); d.text((sx,y2+38),a.seat,font=sans(54),fill=0)
    return im

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('out');ap.add_argument('--title',required=True);ap.add_argument('--date',required=True)
    ap.add_argument('--chain',default='amc',choices=['amc','cinemark']+list(OTHER));ap.add_argument('--poster');ap.add_argument('--time')
    ap.add_argument('--theater');ap.add_argument('--aud');ap.add_argument('--seat')
    ap.add_argument('--short',action='store_true',help='3.5x2in business-card size');ap.add_argument('--tickets');ap.add_argument('--name',default='Chris LaMonica')
    a=ap.parse_args(); a.theater=a.theater or DEFAULT_THEATER.get(a.chain) or OTHER[a.chain][0]
    im=amc(a,OTHER[a.chain]) if a.chain in OTHER else {'amc':amc,'cinemark':cinemark}[a.chain](a)
    if a.short:  # trim dead space at bottom, scale to 2in tall, pad sides with the ticket's own background
        from PIL import ImageChops
        bgc=im.getpixel((5,H-1)); diff=ImageChops.difference(im,Image.new('RGB',(W,H),bgc)).convert('L').point(lambda v:255 if v>40 else 0)
        bottom=min(H,max(640,diff.getbbox()[3]+40)); nw=round(W*600/bottom)
        im=im.crop((0,0,W,bottom)).resize((nw,600),Image.LANCZOS)
        c=Image.new('RGB',(W,600),bgc); c.paste(im,((W-nw)//2,0))
        ImageDraw.Draw(c).ellipse((W/2-90,-80,W/2+90,30),fill=(255,255,255)); im=c
    im.save(a.out,dpi=(300,300))
