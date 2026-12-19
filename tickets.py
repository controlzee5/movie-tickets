"""Auto-make binder tickets for Chris's theater visits.
usage: python3 -I tickets.py [--since YYYY-MM-DD] [--redo]
- Reads Letterboxd diary RSS (control_zee). A diary entry gets a ticket if its entry page has a chain tag
  (amc / cinemark) or the Apple "Movies" calendar has a same-day event at an AMC/Cinemark location.
- Calendar event (matched by date + title) gives showtime + theater. Otherwise: chain default theater, no time.
- Writes tickets/<date>-<slug>.png, adds them to pending.json and rebuilds current-page.pdf (all unprinted). State in done.json.
- --printed: clear the page after Chris prints it.
"""
import sys,os,re,json,subprocess,datetime,difflib,html,io,argparse,xml.etree.ElementTree as E
HERE=os.path.dirname(os.path.abspath(__file__)); POSTERS=os.path.join(HERE,'posters')
_cf=os.path.join(HERE,'calendar-url.txt')
CAL=os.environ.get('CAL_URL') or (open(_cf).read().strip() if os.path.exists(_cf) else '')
get=lambda u:subprocess.run(['curl','-sSfL','-m','40','-A','Mozilla/5.0',u],capture_output=True,check=True).stdout
THEATERS=[ # (location substring, chain, theater name)
 ('little patuxent','amc','AMC Columbia 14'),('amc columbia','amc','AMC Columbia 14'),
 ('honeygo','amc','AMC White Marsh 16'),('1998 broadway','amc','AMC Lincoln Square 13'),
 ('cinemark egyptian','cinemark','Cinemark Egyptian 24 and XD'),('arundel mills','cinemark','Cinemark Egyptian 24 and XD'),
 ('regal','regal',None),('alamo','alamo',None),('drafthouse','alamo',None),('drive-in','drive-in',None),('drive in','drive-in',None),
 ('penn cinema','penn-cinema',None),('r/c theat','rc-theatres',None),('rc theat','rc-theatres',None),('r/c ','rc-theatres',None)]
def norm(s): return re.sub(r'[^a-z0-9]','',re.sub(r'^cinemark:\s*','',s.lower()))
def calendar():
    if not CAL: return []
    t=get(CAL).decode('utf-8','replace').replace('\r\n ','').replace('\n ','')
    ev=[]
    for e in t.split('BEGIN:VEVENT')[1:]:
        g=lambda k:(re.search(r'^'+k+r'[^:\n]*:(.*)$',e,re.M) or [None,''])[1].strip()
        s=g('DTSTART'); loc=g('LOCATION').replace('\\,',',').replace('\\n',' ')
        if len(s)>=8: ev.append({'date':f'{s[:4]}-{s[4:6]}-{s[6:8]}','time':s[9:13] if 'T' in s else '','title':g('SUMMARY').replace('\\,',','),'loc':loc})
    return ev
def theater(loc):
    l=loc.lower()
    for k,c,n in THEATERS:
        if k in l: return c,(n or loc.split(',')[0])
    return None,None
def ftime(hhmm):
    if not hhmm: return None
    return datetime.datetime.strptime(hhmm,'%H%M').strftime('%-I:%M %p')
def poster(slug):
    os.makedirs(POSTERS,exist_ok=True); p=f'{POSTERS}/{slug}.jpg'
    if not os.path.exists(p):
        from PIL import Image
        pg=get(f'https://letterboxd.com/film/{slug}/').decode('utf-8','replace')
        src=re.search(r'https://a\.ltrbxd\.com/resized/film-poster/[^"?]+-0-600-0-900-crop\.jpg[^"]*',pg).group(0)
        Image.open(io.BytesIO(get(src))).convert('RGB').resize((400,600)).save(p,quality=90)
    return p
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--since'); ap.add_argument('--redo',action='store_true'); ap.add_argument('--printed',action='store_true'); a=ap.parse_args()
    if a.printed:
        PF=f'{HERE}/pending.json'; pend=json.load(open(PF)) if os.path.exists(PF) else []
        LF=f'{HERE}/printed.json'; log=json.load(open(LF)) if os.path.exists(LF) else []
        log.append({'date':str(datetime.date.today()),'tickets':pend}); json.dump(log,open(LF,'w'),indent=1)
        json.dump([],open(PF,'w'))
        if os.path.exists(f'{HERE}/current-page.pdf'): os.remove(f'{HERE}/current-page.pdf')
        print(f'marked {len(pend)} tickets printed; next page starts fresh'); return
    SF=f'{HERE}/done.json'; done=json.load(open(SF)) if os.path.exists(SF) else {}
    cal=calendar(); ns={'l':'https://letterboxd.com'}; made=[]; notes=[]
    for i in reversed(list(E.fromstring(get('https://letterboxd.com/control_zee/rss/')).iter('item'))):
        gid=i.findtext('guid'); d=i.findtext('l:watchedDate',namespaces=ns); title=i.findtext('l:filmTitle',namespaces=ns)
        if not d or not title or (a.since and d<a.since) or (gid in done and not a.redo): continue
        link=i.findtext('link'); slug=re.search(r'/film/([^/]+)/',link).group(1)
        try: tags=set(re.findall(r'/tag/([a-z0-9-]+)/',get(link).decode('utf-8','replace')))
        except Exception: tags=set(); notes.append(f'(could not read tags for {title} {d}; used calendar only)')
        same=[e for e in cal if e['date']==d]
        ev=max(same,key=lambda e:difflib.SequenceMatcher(None,norm(e['title']),norm(title)).ratio(),default=None)
        if ev:  # must really be the same film: near-exact title, or one title contains the other (e.g. '... IMAX Early Access')
            a_,b_=norm(ev['title']),norm(title)
            if not (difflib.SequenceMatcher(None,a_,b_).ratio()>=0.9 or (len(b_)>3 and b_ in a_) or (len(a_)>3 and a_ in b_)): ev=None
        chain,th=theater(ev['loc']) if ev else (None,None)
        TAGS={'amc':'amc','cinemark':'cinemark','regal':'regal','alamo':'alamo','alamo-drafthouse':'alamo','drive-in':'drive-in','drivein':'drive-in',
              'penn-cinema':'penn-cinema','penncinema':'penn-cinema','rc-theaters':'rc-theatres','rc-theatres':'rc-theatres','rc':'rc-theatres','r-c-theatres':'rc-theatres','rctheaters':'rc-theatres'}
        tagchain=next((TAGS[x] for x in tags if x in TAGS),None)
        chain=chain or tagchain
        if not chain: done[gid]=None; continue
        out=f'tickets/{d}-{slug}.png'; os.makedirs(f'{HERE}/tickets',exist_ok=True)
        cmd=[sys.executable,'-I',f'{HERE}/ticket.py',os.path.join(HERE,out),'--chain',chain,'--title',title,'--date',d,'--poster',poster(slug)]
        if th: cmd+=['--theater',th]
        if ev and ev['time']: cmd+=['--time',ftime(ev['time'])]
        subprocess.run(cmd,check=True); done[gid]=out; made.append(out)
        notes.append(f'{title} ({d}): {th or "default "+chain+" theater"}, {ftime(ev["time"]) if ev and ev["time"] else "no showtime"}')
    json.dump(done,open(SF,'w'),indent=1)
    if made:
        PF=f'{HERE}/pending.json'; pend=json.load(open(PF)) if os.path.exists(PF) else []
        pend+= [m for m in made if m not in pend]; json.dump(pend,open(PF,'w'),indent=1)
        subprocess.run([sys.executable,'-I',f'{HERE}/sheet.py',f'{HERE}/current-page.pdf']+[os.path.join(HERE,x) for x in pend],check=True)
        print('PDF',f'{HERE}/current-page.pdf',f'({len(pend)} unprinted tickets)')
    open(f'{HERE}/last-run.txt','w').write('\n'.join(notes)+'\n' if made else '')
    print('\n'.join(notes) or 'no new tickets')
main()
